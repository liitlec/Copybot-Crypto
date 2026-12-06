"""Rejeu du compte RÉEL (PRIORITES « 05/12 11 h 20 », demande écrite de Baptiste relayée par la session principale :
« rejoue depuis le début du réel ce que ça aurait donné les deux »). CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL.

PRINCIPE : le VRAI code du robot réel (robot.py + bt_or.py tels que publiés, pris dans git) tourne contre un courtier
simulé qui imite les fonctions du pont (compte, symbole, prix, bougies, positions, ouvrir, fermer, modifier, noter,
garde_fou, arret_demande), minute par minute sur les bougies or du courtier demandées au pont démo
(mt5/donnees/xau_m1_rejeu, xau_m5_rejeu, xau_m15_rejeu ; D1 = bougies M5 regroupées par jour serveur).
PÉRIODE : du démarrage réel (25/11/2026 21:49 UTC) à la dernière bougie du vendredi 04/12 ; heures serveur = UTC + 2.
COURTIER SIMULÉ :
 - chaque minute M1 en 4 temps : ouverture, puis bas et haut (bas d'abord si la bougie monte, haut d'abord sinon),
   puis clôture ; à chaque temps : stops et objectifs touchés (au prix du stop, ou au prix courant s'il a sauté au-delà),
   puis un tour du robot ; bid = prix de la bougie, ask = bid + spread de la bougie ;
 - compte cent USC : profit = sens x (sortie - entrée) x lots x 1 once x 100 ; ni swap ni commission ;
 - plafonds du pont réel : 10 positions, lots par position = plafond local (0,10 jusqu'au 26/11 18:17 UTC, puis 0,25 :
   historique de etat.json) ; garde-fou du jour (heure de Paris) : perte réalisée + flottant < −5 % de la valeur du
   début du jour -> ouvertures bloquées ; arrêt du pont à −34 % du plus haut de la valeur -> plus aucun ordre ;
 - un dossier neuf par version installée (comme le lanceur : la mémoire du robot repart de zéro, reprise par les codes
   des stops).
SCÉNARIOS (départ 20 000 USC, comme le réel 20 000,11) :
 (a) TEL QUE JOUÉ : v1 -> v7 aux heures d'installation réelles (journal du robot : 25/11 21:49, 26/11 17:55, 19:44,
     27/11 08:19, 28/11 12:54, 01/12 11:27, 04/12 07:07 UTC) ; comparé au réel (solde et valeur de etat.json en fin de
     jour UTC, paniers et règles courtes du journal réel) pour valider le rejeu ;
 (a7) v7 du début à la fin (référence à code égal) ;
 (b) v8 publiée (R12, SORTIE_TEMPS = None) du début à la fin ;
 (c) v8 avec SORTIE_TEMPS = (4, 0.25) (R12 + sortie au temps) du début à la fin.
MESURES : par jour UTC : solde et valeur en fin de jour ; par panier bt_or_plus : ouverture, sens, positions, sortie,
  profit USC, raison ; par règle courte : trades et somme USC ; total et pire recul de la valeur. Descriptif (9 jours) :
  aucun verdict statistique.
Usage : python3 rejeu_reel.py
"""
import bisect
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time as _time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
DON = os.path.join(ICI, "mt5", "donnees")
DEC = 7200                                  # heure serveur = UTC + 2 h (hiver)
PARIS = ZoneInfo("Europe/Paris")
SYM = "XAUUSD.c"
DEBUT = int(datetime(2026, 11, 25, 21, 49, tzinfo=timezone.utc).timestamp()) + DEC
INSTALLS = [(1, "2026-11-25T21:49"), (2, "2026-11-26T17:55"), (3, "2026-11-26T19:44"), (4, "2026-11-27T08:19"),
            (5, "2026-11-28T12:54"), (6, "2026-12-01T11:27"), (7, "2026-12-04T07:07")]
PLAFOND_025 = int(datetime(2026, 11, 26, 18, 17, tzinfo=timezone.utc).timestamp()) + DEC
COMMITS = {1: "9eb2e0c1", 2: "0a9664a0", 3: "8998dfba", 4: "fd3ce6cc", 5: "7b554951", 6: "832bfc25",
           7: "f440e481", 8: "1680bc6a"}


def _ts(s):
    return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()) + DEC


# ------------------------------------------------------------------------------------------------ bougies
def charge(ident):
    d = pd.read_csv(os.path.join(DON, ident + ".csv.gz"))
    return d.sort_values("heure").drop_duplicates("heure").reset_index(drop=True)


class Bougies:
    """Séries fermées par période + bougie en cours reconstruite des M1 jusqu'à l'instant (rien du futur)."""
    def __init__(self, m1, m5, m15):
        self.m1 = m1
        a = lambda d: d[["heure", "ouverture", "haut", "bas", "cloture", "volume_ticks", "spread_points"]].values
        self.s = {"M1": a(m1), "M5": a(m5), "M15": a(m15)}
        g = m5.assign(j=m5.heure // 86400).groupby("j")
        d1 = pd.DataFrame({"heure": g.heure.first() // 86400 * 86400, "ouverture": g.ouverture.first(),
                           "haut": g.haut.max(), "bas": g.bas.min(), "cloture": g.cloture.last(),
                           "volume_ticks": g.volume_ticks.sum(), "spread_points": g.spread_points.min()})
        self.s["D1"] = d1.values
        self.pas = {"M1": 60, "M5": 300, "M15": 900, "D1": 86400}
        self.t = {k: v[:, 0].astype(np.int64) for k, v in self.s.items()}
        self.m1a = a(m1); self.m1t = self.t["M1"]

    def liste(self, per, n, now, px):
        """n dernières bougies, la dernière étant celle en cours à `now` (partielle)."""
        pas = self.pas[per]
        debut_cours = now // pas * pas if per != "D1" else now // 86400 * 86400
        T, S = self.t[per], self.s[per]
        k = bisect.bisect_left(T, debut_cours)           # bougies fermées : heure < début de la bougie en cours
        fermees = S[max(0, k - (n - 1)):k]
        i0 = bisect.bisect_left(self.m1t, debut_cours); i1 = bisect.bisect_left(self.m1t, now // 60 * 60)
        part = self.m1a[i0:i1]
        o = part[0, 1] if len(part) else px
        h = max(part[:, 2].max(), px) if len(part) else px
        l = min(part[:, 3].min(), px) if len(part) else px
        cours = [int(debut_cours), float(o), float(h), float(l), float(px), 0, 0]
        out = [[int(x[0]), float(x[1]), float(x[2]), float(x[3]), float(x[4]), int(x[5]), int(x[6])] for x in fermees]
        return (out + [cours])[-n:]


# ------------------------------------------------------------------------------------------------ courtier
class Courtier:
    def __init__(self, bg, solde=20000.0):
        self.bg, self.solde = bg, solde
        self.pos, self.n, self.now, self.bid, self.ask = {}, 1000, DEBUT, None, None
        self.fermes, self.notes, self.arret = [], [], None
        self.plus_haut = solde
        self.garde = {"jour": None, "base": 0.0, "realise": 0.0}

    # --- marché
    def profit(self, p, bid=None, ask=None):
        bid = self.bid if bid is None else bid; ask = self.ask if ask is None else ask
        s = 1 if p["sens"] == "achat" else -1
        sortie = bid if s > 0 else ask
        return s * (sortie - p["prix_entree"]) * p["lots"] * 100.0

    def valeur(self):
        return self.solde + sum(self.profit(p) for p in self.pos.values())

    def _ferme(self, t, prix, raison):
        p = self.pos.pop(t)
        s = 1 if p["sens"] == "achat" else -1
        g = s * (prix - p["prix_entree"]) * p["lots"] * 100.0
        self.solde += g
        self._jour(); self.garde["realise"] += g
        self.fermes.append(dict(p, sortie=prix, profit=g, heure_sortie=self.now, raison=raison))
        return g

    def marche(self, now, bid, sp):
        self.now, self.bid, self.ask = now, bid, bid + sp
        for t, p in list(self.pos.items()):
            s = 1 if p["sens"] == "achat" else -1
            cote = self.bid if s > 0 else self.ask
            if p.get("stop") and s * (cote - p["stop"]) <= 0:
                self._ferme(t, cote if s * (cote - p["stop"]) < -0.5 else p["stop"], "stop")
            elif p.get("objectif") and s * (cote - p["objectif"]) >= 0:
                self._ferme(t, p["objectif"], "objectif")
        v = self.valeur()
        self.plus_haut = max(self.plus_haut, v)
        if not self.arret and v <= 0.66 * self.plus_haut:
            self.arret = "ARRET AUTOMATIQUE -34 %"

    def _jour(self):
        j = datetime.fromtimestamp(self.now - DEC, PARIS).date().isoformat()
        if self.garde["jour"] != j:
            self.garde = {"jour": j, "base": self.valeur() if self.bid else self.solde, "realise": 0.0,
                          "ouvertes_veille": {t for t in self.pos}}

    # --- fonctions du pont
    def compte(self):
        lm = 0.25 if self.now >= PLAFOND_025 else 0.10
        if self.arret:
            return {"ordres_autorises": False, "arret": self.arret}
        return {"ordres_autorises": True, "solde": round(self.solde, 2), "valeur": round(self.valeur(), 2),
                "marge_libre": round(self.valeur(), 2), "devise": "USC", "levier": 500, "lots_max": lm,
                "symbole_or": SYM, "mode": "reel", "arret": None}

    def symbole(self, s):
        return {"point": 0.01, "chiffres": 2, "lot_min": 0.01, "pas_lot": 0.01, "taille_contrat": 1.0,
                "niveau_stops_points": 0}

    def prix(self, s):
        return {"bid": self.bid, "ask": self.ask, "heure_serveur": int(self.now), "heure_serveur_ms": 0}

    def bougies(self, s, periode="M1", nombre=100):
        return self.bg.liste(periode, min(int(nombre), 5000), int(self.now), self.bid)

    def positions(self):
        out = []
        for p in self.pos.values():
            q = {k: p[k] for k in ("ticket", "symbole", "sens", "lots", "prix_entree", "stop", "objectif", "heure_serveur")}
            q["prix_actuel"] = self.bid if p["sens"] == "achat" else self.ask
            q["profit"] = round(self.profit(p), 2)
            out.append(q)
        return out

    def garde_fou(self):
        self._jour()
        flottant = sum(self.profit(p) for p in self.pos.values())
        perte = self.garde["realise"] + flottant
        return {"perte_du_jour": round(perte, 2), "seuil": -round(0.05 * self.garde["base"], 2),
                "ouvertures_bloquees": self.garde["base"] > 0 and perte < -0.05 * self.garde["base"]}

    def arret_demande(self):
        return False

    def noter(self, **k):
        self.notes.append(dict(k, t=int(self.now)))
        return True

    def ouvrir(self, symbole, sens, lots, stop, objectif=None, id="robot"):
        lm = 0.25 if self.now >= PLAFOND_025 else 0.10
        refus = None
        if self.arret:
            refus = "arret"
        elif not stop or stop <= 0:
            refus = "sans stop"
        elif lots < 0.01 - 1e-9 or lots > lm + 1e-9 or abs(round(lots / 0.01) * 0.01 - lots) > 1e-9:
            refus = "lots hors plafond"
        elif len(self.pos) >= 10:
            refus = "plafond positions"
        elif self.garde_fou()["ouvertures_bloquees"]:
            refus = "garde-fou du jour"
        elif (sens == "achat" and stop >= self.bid) or (sens == "vente" and stop <= self.ask):
            refus = "stop du mauvais cote du prix"
        if refus:
            return {"ok": False, "refus": refus}
        self.n += 1
        e = self.ask if sens == "achat" else self.bid
        self.pos[self.n] = {"ticket": self.n, "symbole": symbole, "sens": sens, "lots": round(lots, 2),
                            "prix_entree": e, "stop": stop, "objectif": objectif, "heure_serveur": int(self.now),
                            "id": id}
        return {"ok": True, "ticket": self.n, "prix_obtenu": e}

    def fermer(self, t):
        if t not in self.pos:
            return {"ok": False, "refus": "position absente"}
        p = self.pos[t]
        prix = self.bid if p["sens"] == "achat" else self.ask
        self._ferme(t, prix, "robot")
        return {"ok": True, "prix_obtenu": prix}

    def modifier(self, t, stop, objectif=None):
        if t not in self.pos or not stop or stop <= 0:
            return {"ok": False, "refus": "invalide"}
        self.pos[t]["stop"] = round(stop, 2); self.pos[t]["objectif"] = objectif or None
        return {"ok": True}


# ------------------------------------------------------------------------------------------------ versions
def code_version(v, dossier, sortie_temps=None):
    """robot.py et bt_or.py de la version v (git), dans `dossier`."""
    os.makedirs(dossier, exist_ok=True)
    for f in ("robot.py", "bt_or.py"):
        txt = subprocess.run(["git", "show", "%s:copy_sim/labo/mt5_reel/robot/%s" % (COMMITS[v], f)], cwd=RACINE,
                             capture_output=True, text=True, check=True).stdout
        if f == "robot.py" and sortie_temps is not None:
            import re
            txt, n = re.subn(r"^SORTIE_TEMPS = None", "SORTIE_TEMPS = %r" % (sortie_temps,), txt, flags=re.M)
            assert n == 1, "ligne SORTIE_TEMPS introuvable"
        open(os.path.join(dossier, f), "w", encoding="utf-8").write(txt)


def charger_robot(code, travail, pont):
    for m in ("robot", "bt_or"):
        sys.modules.pop(m, None)
    sys.path.insert(0, code)
    try:
        os.chdir(travail)
        robot = importlib.import_module("robot")
    finally:
        sys.path.remove(code)
    r = robot.Robot(pont)
    pont.noter(evenement="demarrage", version=robot.VERSION)
    return robot, r


def rejouer(nom, plan, bg, racine):
    """plan : liste (heure serveur de démarrage, version, sortie_temps)."""
    m1 = bg.m1[bg.m1.heure >= DEBUT // 60 * 60]
    pont = Courtier(bg)
    cwd = os.getcwd()
    jours, k_plan, actif, mod = {}, 0, None, None
    t0 = _time.time()
    try:
        for x in m1.itertuples(index=False):
            t = int(x.heure); sp = float(x.spread_points) * 0.01
            hausse = x.cloture >= x.ouverture
            for dt, prix in ((0, x.ouverture), (20, x.bas if hausse else x.haut), (40, x.haut if hausse else x.bas),
                             (59, x.cloture)):
                now = t + dt
                pont.marche(now, float(prix), sp)
                while k_plan < len(plan) and now >= plan[k_plan][0]:
                    _, v, st = plan[k_plan]
                    code = os.path.join(racine, "code_v%d%s" % (v, "_t" if st else ""))
                    if not os.path.exists(code):
                        code_version(v, code, st)
                    trav = os.path.join(racine, "%s_v%d" % (nom, v)); os.makedirs(trav, exist_ok=True)
                    mod, actif = charger_robot(code, trav, pont)
                    k_plan += 1
                if actif is None:
                    continue
                try:
                    actif.tour()
                except Exception as e:                     # comme le lanceur : l'erreur est notée, on continue
                    pont.noter(evenement="erreur", erreur="%s: %s" % (type(e).__name__, str(e)[:200]))
            j = datetime.fromtimestamp(t - DEC, timezone.utc).date().isoformat()
            jours[j] = (round(pont.solde, 2), round(pont.valeur(), 2), len(pont.pos))
    finally:
        os.chdir(cwd)
    print(nom, "%.0f s" % (_time.time() - t0), flush=True)
    return pont, jours


# ------------------------------------------------------------------------------------------------ lecture
def paniers(pont):
    """Paniers bt_or_plus (notes « sortie panier ») et trades des règles courtes (positions fermées)."""
    P = [dict(sortie=datetime.fromtimestamp(n["t"] - DEC, timezone.utc).strftime("%d/%m %H:%M"), sens=n.get("sens"),
              positions=n.get("positions"), profit=n.get("profit"), R=n.get("R"), raison=n.get("raison"))
         for n in pont.notes if n.get("evenement") == "sortie panier"]
    F = pd.DataFrame(pont.fermes)
    if len(F):
        F["regle"] = np.where(F.id.str.startswith("bt_or"), "bt_or_plus", F.id)
    return pd.DataFrame(P), F


def reel():
    """Réel : solde / valeur en fin de jour UTC (etat.json dans git) et journal du robot réel."""
    log = subprocess.run(["git", "log", "--format=%H", "--reverse", "--", "copy_sim/labo/mt5_reel/etat.json"],
                         cwd=RACINE, capture_output=True, text=True).stdout.split()
    jours = {}
    for h in log:
        try:
            e = json.loads(subprocess.run(["git", "show", h + ":copy_sim/labo/mt5_reel/etat.json"], cwd=RACINE,
                                          capture_output=True, text=True).stdout)
        except ValueError:
            continue
        if e.get("ecrit") and e.get("solde") is not None:
            jours[e["ecrit"][:10]] = (e["solde"], e["valeur"])
    J = [json.loads(l) for l in open(os.path.join(ICI, "mt5_reel", "robot_journal.jsonl"), encoding="utf-8") if l.strip()]
    pan = [dict(sortie=e["heure"][8:10] + "/" + e["heure"][5:7] + " " + e["heure"][11:16], sens=e.get("sens"),
                positions=e.get("positions"), profit=e.get("profit"), R=e.get("R"), raison=e.get("raison"))
           for e in J if e.get("evenement") == "sortie panier"]
    court = {}
    for e in J:
        if e.get("evenement") == "sortie" and e.get("hypothese"):
            p = e.get("profit") if e.get("profit") is not None else e.get("dernier_profit")
            if p is not None:
                c = court.setdefault(e["hypothese"], [0, 0.0]); c[0] += 1; c[1] += p
    return jours, pd.DataFrame(pan), court


def main():
    bg = Bougies(charge("xau_m1_rejeu"), charge("xau_m5_rejeu"), charge("xau_m15_rejeu"))
    racine = tempfile.mkdtemp(prefix="rejeu_reel_")
    plans = {"a_tel_que_joue": [(_ts(h), v, None) for v, h in INSTALLS],
             "a7_v7": [(DEBUT, 7, None)],
             "b_v8_R12": [(DEBUT, 8, None)],
             "c_v8_R12_temps": [(DEBUT, 8, (4, 0.25))]}
    R = {}
    for nom, plan in plans.items():
        R[nom] = rejouer(nom, plan, bg, racine)
    jr, pr, cr = reel()
    out = {"reel": {"jours": jr, "paniers": pr.to_dict("records"), "courtes": cr}}
    for nom, (pont, jours) in R.items():
        P, F = paniers(pont)
        court = F[F.regle != "bt_or_plus"].groupby("regle").profit.agg(["count", "sum"]).round(2) if len(F) else pd.DataFrame()
        out[nom] = {"jours": jours, "paniers": P.to_dict("records"),
                    "courtes": {k: [int(r["count"]), float(r["sum"])] for k, r in court.iterrows()},
                    "ouvertes_fin": [dict(sens=p["sens"], lots=p["lots"], entree=p["prix_entree"], id=p["id"])
                                     for p in pont.pos.values()],
                    "erreurs": [n for n in pont.notes if n.get("evenement") == "erreur"][:20],
                    "arret": pont.arret}
        F.to_csv(os.path.join(ICI, "donnees", "rejeu_reel_%s_trades.csv" % nom), index=False)
    json.dump(out, open(os.path.join(ICI, "donnees", "rejeu_reel.json"), "w"), indent=1, default=str, ensure_ascii=False)
    for nom in ["reel"] + list(R):
        o = out[nom]
        print("\n==", nom)
        for j, v in sorted(o["jours"].items()):
            if "2026-11-25" <= j <= "2026-12-04":
                print(" ", j, v)
        print("  paniers :"); [print("   ", p) for p in o["paniers"]]
        print("  courtes :", o["courtes"])
        if nom != "reel":
            print("  ouvertes fin :", o["ouvertes_fin"]); print("  erreurs :", o["erreurs"][:5]); print("  arret :", o["arret"])
    shutil.rmtree(racine, ignore_errors=True)


if __name__ == "__main__":
    main()
