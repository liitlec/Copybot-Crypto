"""Banc Lot T (PRIORITES 05/12 0 h 30, Baptiste : « teste tout »). CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL
(écrit pendant que le lot S tournait, sans en connaître les résultats).

CADRE : celui des lots M à S (banc_lotm_astra.py) : or M5 06/08/2025 -> 11/11/2026 ; RÉFÉRENCE = V7 (bt_or_plus v4,
budget 1/3 + renfort réduit plafonné à la base, 5 règles courtes) ; 20 000 USC, garde-fou −5 %/jour, arrêt −34 % sur
equity flottante horaire, 2 000 parcours de 12 mois (mêmes tirages), rejeu principal (-> 31/08/2026) + réserve
(01/09 -> 11/11/2026), spread réel puis doublé. 2022-24 : or H1 du courtier 08/2022 -> 11/2026 (moteur identique,
EMA 48 H1 = 2 jours, heures H1 de bt_or, marque horaire), bt_or_plus seul (pas de règles courtes avant 2025), argent
v7 ; rejeu séparé 08/2022 -> 31/12/2024 et 01/01/2025 -> 11/11/2026, et 2 000 parcours tirés des semaines 2022-24.

PISTES ET VARIANTES
 T1 SORTIE AU TEMPS : à la première bougie où le panier a N h (N = 4 / 8 / 12 / 24), s'il n'a pas progressé de
    x ATR (meilleur prix depuis la 1re entrée − 1re entrée < x ATR jour, x = 0,25 / 0,5 / 0,75), tout le panier est
    fermé à la clôture (bid / ask). TxNy = tous les paniers ; TxNyP = seulement s'il tient 1-2 positions à ce moment.
    24 variantes. + T1R : 1er renfort à 0,5 ATR au lieu de 0,25 (les suivants tous les 0,25 ATR ensuite).
 T2 F10 : plancher prix moyen + 0,10 ATR dès 4 positions (lot Q) : rapporté pour comparaison, pas testé.
 T3 ASYMÉTRIE DU SENS (acheteurs inchangés) : paniers vendeurs à base x 0,5 (A50) / x 0,25 (A25, au moins 0,01) /
    aucun (A0) ; AM : vendeurs seulement si clôture < EMA 576 ET clôture < moyenne des 50 dernières clôtures
    journalières (connues la veille). Résultats OBLIGATOIRES séparés 2022-24 et 2025-26 (H1, bt_or_plus seul).
 T4 MEILLEUR JEU DU LOT S, règle fixée d'avance : la variante S adoptée ; sinon, parmi les 38, celle à la plus haute
    médiane parmi celles dont P(arrêt) <= V7 ; s'il n'y en a pas, la plus basse P(arrêt) parmi celles dont la
    médiane >= V7 ; sinon V7. Nommée « S* ».
 T5 BUDGET RENDU À bt_or : {S*, sans exces_m1 ni retour_court_ar (E+C+X5)} x q = 1/3, 0,4, 1/2 (6 variantes).
    Objectif annoncé : arrêt <= 20 % ET médiane > V7.
 T6 VENDREDI ET ANNONCES :
    W3  : le vendredi à 22 h Paris (23:00 serveur), fermer les paniers de 1-3 positions ; WT : tous ; (aucun = V7).
    N3  : 30 min avant chaque annonce (emploi US et inflation US 08:30 New York = 15:30 serveur ; Fed 14:00 New York
          = 21:00 serveur), fermer les paniers de 1-3 positions ;
    NB  : de 30 min avant à 30 min après l'annonce, ni ouverture ni renfort (un renfort dont le niveau passe pendant
          la fenêtre est sauté, rang virtuel continu).
    Dates (calendrier officiel BLS, dates réelles après le report de l'automne 2025 ; Fed) :
      emploi : 2025-09-05, 2025-11-20, 2025-12-16, 2026-01-09, 2026-02-11, 2026-03-06, 2026-04-03, 2026-05-08,
               2026-06-05, 2026-07-02, 2026-08-07, 2026-09-04, 2026-10-02, 2026-11-06 ;
      inflation : 2025-08-12, 2025-09-11, 2025-10-24, 2025-12-18, 2026-01-13, 2026-02-13, 2026-03-11, 2026-04-10,
               2026-05-12, 2026-06-10, 2026-07-14, 2026-08-12, 2026-09-11, 2026-10-14, 2026-11-10 ;
      Fed : 2025-09-17, 2025-10-29, 2025-12-10, 2026-01-28, 2026-03-18, 2026-04-29, 2026-06-17, 2026-07-29,
            2026-09-16, 2026-10-28.
 T7 RETRAITS (règle d'argent, descriptive : la décision revient à Baptiste) : chaque fin de semaine (RS) ou de mois
    (RM), si l'equity est à un nouveau plus haut au-dessus de la valeur laissée au dernier retrait, retirer X = 25 /
    50 % de l'écart ; le plus haut (arrêt −34 % et budget) est remis à la valeur après retrait. Mesures : argent retiré
    cumulé à 12 mois (médiane, 10e centile), compte restant (médiane), retiré + compte (médiane), P(arrêt).
 T8 COMBINAISON : les variantes adoptées de T1, T3, T5, T6 (la meilleure médiane de chaque piste), ensemble.
MESURES : P(arrêt), médiane, 10e centile (écarts à V7, IC 90 %) ; rejeu : total, gain÷pire baisse, Sharpe (principal),
  total et gain÷pire baisse (réserve), total au spread doublé ; paniers fermés par la règle (T1, T6).
PLACEBOS (graine 0512, 200 tirages, statistique = total du rejeu principal en USC, argent V7) :
  T1 (temps) : au même âge N, fermer au hasard autant de paniers éligibles (vivants à N h ; 1-2 positions pour P) que
     la règle en ferme ;
  T3 : appliquer la même réduction (x 0,5 / x 0,25 / 0) à autant de paniers tirés au hasard, tous sens confondus ;
  T6 : W3 / WT / N3 : fermer autant de paniers éligibles (même taille) à des heures tirées au hasard ; NB : bloquer
     des fenêtres d'1 h tirées au hasard en même nombre.
  p = part des placebos >= réel ; Holm sur les 32 variantes à placebo (T1 x 24, T3 x 4, T6 x 4).
  Variantes de RÉGLAGE (T1R, T5) : pas de placebo ; à la place, réserve >= V7 ET spread doublé >= V7 exigés.
ADOPTION : médiane >= V7 ET P(arrêt) <= V7 ET (p Holm < 0,05, ou pour un réglage réserve et spread doublé >= V7) ;
  pour T3 en plus : rejeu 2022-24 (H1) total ET gain÷pire baisse >= V7 et P(arrêt) H1 2022-24 <= V7.
REJEU RÉEL 26/11 -> 04/12 (descriptif) : paniers V7 et des variantes T1 / T3 / T6 sur les bougies M5 du courtier
  (xau_m5_dec).
Si une variante est adoptée : préparer la v8 réelle SANS la publier ; accord écrit de Baptiste avant publication.
Usage : python3 banc_lott.py
"""
import os, time, json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_loth as H, banc_lotg as G, banc_lotl as LL, banc_lotj as LJ
import banc_lotm_astra as M
import banc_lotq as Q

ICI = os.path.dirname(os.path.abspath(__file__))
V7 = dict(Q.V7)
GT = 5122026
EMPLOI = ["2025-09-05", "2025-11-20", "2025-12-16", "2026-01-09", "2026-02-11", "2026-03-06", "2026-04-03", "2026-05-08",
          "2026-06-05", "2026-07-02", "2026-08-07", "2026-09-04", "2026-10-02", "2026-11-06"]
INFLATION = ["2025-08-12", "2025-09-11", "2025-10-24", "2025-12-18", "2026-01-13", "2026-02-13", "2026-03-11", "2026-04-10",
             "2026-05-12", "2026-06-10", "2026-07-14", "2026-08-12", "2026-09-11", "2026-10-14", "2026-11-10"]
FED = ["2025-09-17", "2025-10-29", "2025-12-10", "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29",
       "2026-09-16", "2026-10-28"]


def annonces():
    """Heures serveur (s) des annonces : 08:30 New York = 15:30 serveur ; Fed 14:00 New York = 21:00 serveur."""
    a = [pd.Timestamp(x + " 15:30").timestamp() for x in EMPLOI + INFLATION]
    a += [pd.Timestamp(x + " 21:00").timestamp() for x in FED]
    return np.array(sorted(a), dtype=np.int64)


def simule_t(d, span, heures, debut, mult=1.0, marque=12, tps=None, tps_p=None, pas1=None, vendredi=None, ven_p=None,
             annonce=None, ann_p=None, fen_hasard=None, graine=None, u=None, u_p=None, encaisse=None, enc_p=None,
             w=None, w_p=None, det=None):
    """Copie de banc_lotr.simule_r (V7) + options du lot T.
    tps = (N heures, x ATR, max positions ou None) ; tps_p : probabilité de fermeture au hasard à l'âge N (placebo).
    pas1 : distance du 1er renfort (ATR). vendredi = max positions (3 ou 5) fermées le vendredi 23:00 serveur ;
    ven_p = (probabilité par marque horaire, max positions) : fermetures à des heures au hasard (placebo W / N3).
    annonce = ("N3", ann) ou ("NB", ann) ; fen_hasard : débuts de fenêtres d'1 h au hasard (placebo NB).
    u (lot U, avec tps) : sortie au temps « en positif », voir banc_lotu.py ; u_p : probabilité par bougie qui remplace
    la condition « panier >= seuil net » (placebo). Sans u : identique au lot T.
    encaisse (lot V3) : ("R", k) panier entier fermé dès +k R latents (au niveau exact, touché par le haut / bas de la
    bougie) ; ("pct", X) idem avec k = X x 6 000 / ATR jour (X du solde avec la base nominale) ; enc_p : placebo,
    fermeture à la clôture avec cette probabilité par bougie pour un panier à >= +1 R latent.
    w (lot W, voir banc_lotw.py) : {"mode": "age"/"m15"/"h1"/"ema"/"test8"/"pm2", ...} ; w_p : placebo.
    det (lot AA3) : tableau par bougie (+1 / −1 / 0) : au signal, panier ouvert tout de suite dans ce sens s'il n'y en
    a pas déjà un (marqué det=True)."""
    c, o, hi, lo, t = (d[x].values for x in ("cloture", "ouverture", "haut", "bas", "heure"))
    sp = d["sp"].values * mult
    hh, mm = (t // 3600) % 24, (t // 60) % 60
    dow = ((t // 86400) + 3) % 7
    ema = d["cloture"].ewm(span=span, min_periods=span).mean().values
    jour = t // 86400
    j = pd.DataFrame({"jour": jour, "h": hi, "l": lo, "c": c}).groupby("jour").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr = np.maximum(j.h - j.l, np.maximum((j.h - j.c.shift(1)).abs(), (j.l - j.c.shift(1)).abs()))
    atr = tr.rolling(20).mean().shift(1).reindex(jour).values
    g_ = np.random.default_rng(graine)
    bloque = np.zeros(len(c), bool); avant = np.zeros(len(c), bool)
    if annonce is not None:
        typ, ann = annonce
        for a in ann:
            if typ == "NB":
                bloque |= (t + 300 > a - 1800) & (t < a + 1800)
            else:
                avant |= (t + 300 > a - 1800) & (t < a)
    if fen_hasard is not None:
        for a in fen_hasard:
            bloque |= (t + 300 > a) & (t < a + 3600)
    P, ouvert, nferme, nelig = [], {}, 0, 0

    def marq(s, i):
        return c[i] if s > 0 else c[i] + sp[i]

    def secours(p, s, niv):
        a = p["meilleur"] - s * 0.8333 * p["A"]; b = niv - s * 0.1667 * p["A"]
        return max(a, b) if s > 0 else min(a, b)

    def ferme(p, s, i, niv, raison):
        usd = 0.0
        for jb in p["jambes"]:
            if jb[3] is None:
                jb[3], jb[4] = t[i], niv
            usd += jb[0] * s * (jb[4] - jb[2])
        p["ev"].append((t[i], "fin", None, niv))
        P.append(dict(t0=t[p["i"]], t1=t[i], s=s, g=usd / p["unite"], usd=usd, npos=len(p["e"]), A=p["A"], retire=False,
                      jambes=p["jambes"], ev=p["ev"], heure=p["heure"], mfe=p["gmax"] / p["unite"], raison=raison,
                      cand=bool(p.get("cand")), w_on=bool(p.get("w_on")), det=bool(p.get("det"))))

    for i in range(debut, len(c)):
        for s in list(ouvert):
            p = ouvert[s]
            niv = LJ.niveau_sortie({"pal": (2, 4)}, s, p["meilleur"], p["e"], p["w"], p["A"], p["unite"], 0.0, sp[i])
            if w is not None and w["mode"] == "pm2" and len(p["e"]) >= 2:      # lot W5 : point mort dès 2 positions
                if not p.get("w_tire"):
                    if w_p is not None:
                        p["w_tire"] = True
                        p["w_on"] = g_.random() < w_p
                    elif s * (p["meilleur"] - p["e"][0]) >= w["mfe"] * p["A"]:
                        p["w_tire"] = p["w_on"] = True
                if p.get("w_on"):
                    moyen2 = sum(a * b for a, b in zip(p["w"], p["e"])) / sum(p["w"])
                    pm2 = moyen2 + s * sp[i]
                    niv = max(niv, pm2) if s > 0 else min(niv, pm2)
            if len(p["e"]) >= 4:
                moyen = sum(w * e for w, e in zip(p["w"], p["e"])) / sum(p["w"])
                pm = moyen + s * sp[i]
                niv = max(niv, pm) if s > 0 else min(niv, pm)
            touche = (lo[i] <= niv) if s > 0 else (hi[i] + sp[i] >= niv)
            if touche:
                ferme(p, s, i, niv, "v4"); del ouvert[s]; continue
            if w is not None and w["mode"] == "test8" and not p.get("w8") and t[i] - t[p["i"]] >= w["h"] * 3600:
                p["w8"] = True                                     # lot W4 : 2e test au temps
                ech = (g_.random() < w_p) if w_p is not None else (s * (p["meilleur"] - p["e"][0]) < w["x"] * p["A"])
                if ech:
                    p["w_on"] = True
                    ferme(p, s, i, marq(s, i), "temps8"); del ouvert[s]; nferme += 1; continue
            if encaisse is not None or enc_p is not None:
                W_ = sum(p["w"]); moy = sum(w * e for w, e in zip(p["w"], p["e"])) / W_
                if enc_p is None:
                    kR = encaisse[1] if encaisse[0] == "R" else encaisse[1] * 6000.0 / p["A"]
                    cible = moy + s * kR * p["unite"] / W_
                    if (hi[i] >= cible) if s > 0 else (lo[i] + sp[i] <= cible):
                        ferme(p, s, i, cible, "encaisse"); del ouvert[s]; nferme += 1; continue
                else:
                    gR = sum(w * s * (marq(s, i) - e) for w, e in zip(p["w"], p["e"])) / p["unite"]
                    if gR >= 1.0 and g_.random() < enc_p:
                        ferme(p, s, i, marq(s, i), "encaisse"); del ouvert[s]; nferme += 1; continue
            regle = None
            if u is not None:
                regle = _regle_u(u, u_p, g_, p, s, i, t, hi, lo, marq(s, i), tps)
                if regle is not None:
                    nferme += 1
            if u is not None:
                pass
            elif tps is not None and not p.get("tchk") and t[i] - t[p["i"]] >= tps[0] * 3600:
                p["tchk"] = True
                ok_pos = tps[2] is None or len(p["e"]) <= tps[2]
                if ok_pos:
                    nelig += 1
                    if tps_p is None:
                        if s * (p["meilleur"] - p["e"][0]) < tps[1] * p["A"]:
                            regle = "temps"
                    elif g_.random() < tps_p:
                        regle = "temps"
            if regle is None and vendredi is not None and dow[i] == 4 and hh[i] == 23 and mm[i] == 0 and len(p["e"]) <= vendredi:
                regle = "vendredi"
            if regle is None and avant[i] and len(p["e"]) <= 3:
                regle = "annonce"
            if regle is None and ven_p is not None and (i - p["i"]) % 12 == 0 and len(p["e"]) <= ven_p[1] and g_.random() < ven_p[0]:
                regle = "hasard"
            if regle is not None:
                ferme(p, s, i, marq(s, i), regle); del ouvert[s]; nferme += 0 if u is not None else 1; continue
            p["meilleur"] = max(p["meilleur"], hi[i]) if s > 0 else min(p["meilleur"], lo[i])
            while len(p["e"]) < 5 and s * (c[i] - p["prochain"]) >= 0:
                if w is not None and w["mode"] in ("age", "m15", "h1", "ema") and s * (c[i] - p["prochain"]) <= 0.5 * p["pas"]:
                    premier = len(p["e"]) == 1
                    if w["mode"] == "ema" or premier:                  # lot W1-W3 : renfort en attente
                        if w_p is not None:
                            att = g_.random() < w_p
                        elif w["mode"] == "age":
                            att = t[i] - t[p["i"]] < w["h"] * 3600
                        elif w["mode"] == "m15":
                            att = mm[i] % 15 != 10
                        elif w["mode"] == "h1":
                            att = mm[i] != 55
                        else:
                            att = s * (c[i] - ema[i]) < w["k"] * p["A"]
                        if att:
                            p["w_on"] = True
                            break
                if s * (c[i] - p["prochain"]) <= 0.5 * p["pas"]:
                    x = c[i] + (sp[i] if s > 0 else -sp[i]); n = float(len(p["w"]) + 1)
                    p["e"].append(x); p["w"].append(n)
                    p["jambes"].append([n, t[i], x, None, None])
                    ev = (t[i], "jambe", len(p["jambes"]) - 1, x, secours(p, s, niv), marq(s, i))
                    if bloque[i]:
                        ev = ev + ("saute",)
                    p["ev"].append(ev)
                p["prochain"] += s * p["pas"]
            p["gmax"] = max(p["gmax"], sum(jb[0] * s * (marq(s, i) - jb[2]) for jb in p["jambes"] if jb[3] is None))
            if (i - p["i"]) % marque == 0:
                p["ev"].append((t[i], "marque", None, marq(s, i), secours(p, s, niv)))
        sig_ = int(det[i]) if det is not None else 0
        if ((hh[i], mm[i]) in heures or sig_ != 0) and atr[i] == atr[i] and ema[i] == ema[i] and atr[i] > 0 and not bloque[i]:
            s = sig_ if sig_ != 0 else (1 if c[i] > ema[i] else -1)
            if s not in ouvert:
                x = c[i] + (sp[i] if s > 0 else -sp[i]); A = atr[i]
                d1 = (pas1 if pas1 else 0.25) * A
                p = {"i": i, "e": [x], "w": [1.0], "meilleur": c[i], "A": A, "unite": 0.6667 * A, "pas": 0.25 * A,
                     "prochain": c[i] + s * d1, "jambes": [[1.0, t[i], x, None, None]],
                     "heure": (int(hh[i]), int(mm[i])), "gmax": 0.0}
                p["ev"] = [(t[i], "jambe", 0, x, c[i] - s * 0.8333 * A, marq(s, i))]
                if sig_ != 0:
                    p["det"] = True
                ouvert[s] = p
    P = pd.DataFrame(P)
    P["d0"] = pd.to_datetime(P.t0, unit="s"); P["d1"] = pd.to_datetime(P.t1, unit="s"); P["jour"] = P.d1.dt.floor("D")
    P.attrs["nferme"] = nferme; P.attrs["nelig"] = nelig
    return P


# ------------------------------------------------------------------------------------------------ étude
def meilleur_s():
    import banc_lots as S
    T = pd.read_csv(os.path.join(ICI, "donnees", "lots.csv"), index_col=0)
    r0 = T.loc["V7"]; c = T.drop(index="V7")
    if c.adoptee.any():
        return c[c.adoptee].mediane.idxmax()
    ok = c[c.p_arret <= r0.p_arret]
    if len(ok):
        return ok.mediane.idxmax()
    ok = c[c.mediane >= r0.mediane]
    return ok.p_arret.idxmin() if len(ok) else "V7"


def configs(P1, d):
    """nom -> dict(fam, eng (options moteur), arg (options d'argent), jeu (nom du jeu de courtes ou None))."""
    K = {"V7": dict(fam="ref", eng={}, arg={})}
    for N in (4, 8, 12, 24):
        for x in (0.25, 0.5, 0.75):
            for mp, suf in ((None, ""), (2, "P")):
                K["T1_x%02d_N%d%s" % (round(x * 100), N, suf)] = dict(fam="T1", eng=dict(tps=(N, x, mp)), arg={})
    K["T1R_renfort05"] = dict(fam="reglage", eng=dict(pas1=0.5), arg={})
    ventes = [k for k in range(len(P1)) if P1.s.iloc[k] < 0]
    for nom, f in (("T3_A50", 0.5), ("T3_A25", 0.25), ("T3_A0", 0.0)):
        K[nom] = dict(fam="T3", eng={}, arg=dict(facteur={k: f for k in ventes}), f=f)
    K["T3_AM"] = dict(fam="T3", eng={}, arg=dict(facteur={k: 0.0 for k in am_coupes(P1, d)}), f=0.0)
    for nom, kw in (("T6_W3", dict(vendredi=3)), ("T6_WT", dict(vendredi=5)), ("T6_N3", dict(annonce=("N3", annonces()))),
                    ("T6_NB", dict(annonce=("NB", annonces())))):
        K[nom] = dict(fam="T6", eng=kw, arg={})
    for x in (0.25, 0.5):
        for per, nm in ((1, "S"), (4, "M")):
            K["T7_R%s%d" % (nm, round(x * 100))] = dict(fam="T7", eng={}, arg=dict(retrait=(x, per)))
    return K


def _regle_u(u, u_p, g_, p, s, i, t, hi, lo, mq, tps):
    """Lot U : décision à la clôture de la bougie i pour un panier déjà ouvert. Renvoie la raison de fermeture ou None.
    prog = s x (meilleur prix jusqu'à la bougie i comprise - 1re entrée) ; net = gain moyen par unité, sortie à la
    clôture (spread compris) ; seuil en ATR. Le test des 4 h et les fenêtres suivent banc_lotu.py."""
    N, x = tps[0], tps[1]
    age = t[i] - t[p["i"]]
    best = max(p["meilleur"], hi[i]) if s > 0 else min(p["meilleur"], lo[i])
    prog = s * (best - p["e"][0])
    W = sum(p["w"]); net = sum(w * s * (mq - e) for w, e in zip(p["w"], p["e"])) / W
    pos = (g_.random() < u_p) if u_p is not None else (net >= u.get("seuil", 0.0) * p["A"])
    if p.get("u_fini"):
        return None
    mode = u["mode"]
    if mode == "avant":
        if age >= u["debut"] * 3600 and age < N * 3600 and prog < x * p["A"]:
            p["cand"] = True
            if pos:
                p["u_fini"] = True; return "u_pos"
        if age >= N * 3600:
            p["u_fini"] = True
            if s * (p["meilleur"] - p["e"][0]) < x * p["A"]:
                p["cand"] = True; return "temps"
        return None
    if mode == "apres":
        if p.get("u_fin") is None:
            if age < N * 3600:
                return None
            if s * (p["meilleur"] - p["e"][0]) >= x * p["A"]:
                p["u_fini"] = True; return None
            p["cand"] = True
            if pos:
                p["u_fini"] = True; return "u_pos"
            p["u_fin"] = t[i] + u["attente"] * 3600
            return None
        if u.get("garde") and prog >= x * p["A"]:
            p["u_fini"] = True; return None
        if pos:
            p["u_fini"] = True; return "u_pos"
        if t[i] >= p["u_fin"]:
            p["u_fini"] = True; return "u_fin"
        return None
    if mode == "positif":
        if age < N * 3600:
            return None
        p["u_fini"] = True
        if s * (p["meilleur"] - p["e"][0]) >= x * p["A"]:
            return None
        p["cand"] = True
        return "u_pos" if pos else None
    raise ValueError(mode)


def am_coupes(P, d, span=576):
    """Paniers vendeurs qui n'auraient pas été ouverts avec le filtre AM (clôture >= moyenne 50 j des clôtures)."""
    t, c = d["heure"].values, d["cloture"].values
    jour = t // 86400
    cj = pd.Series(c).groupby(jour).last()
    m50 = cj.rolling(50).mean().shift(1)                 # connue la veille
    out = []
    for k, r in enumerate(P.itertuples()):
        if r.s < 0:
            i = int(np.searchsorted(t, r.t0)); m = m50.get(jour[i], np.nan)
            if not (m == m and c[i] < m):
                out.append(k)
    return out


_W = {}


def _total(P, C, **arg):
    sem, w0 = M.par_semaine(P, C)
    return M.mes_eq(M.rejeu(sem, P, w0, **dict(V7, **arg))[:M.FIN])["total"]


def _plac(args):
    nom, i = args
    W = _W; cf = W["K"][nom]; g = np.random.default_rng(GT + 1000 * i)
    if cf["fam"] == "T1":
        P = simule_t(W["d"], tps=cf["eng"]["tps"], tps_p=W["prob"][nom], graine=GT + i, **W["k"])
        return _total(P, W["C1"])
    if cf["fam"] == "T3":
        n = len(cf["arg"]["facteur"]); ks = g.choice(len(W["P1"]), n, replace=False)
        return _total(W["P1"], W["C1"], facteur={int(k): cf["f"] for k in ks})
    if nom == "T6_NB":
        t = W["d"]["heure"].values
        fen = g.uniform(t[W["k"]["debut"]], t[-1], len(annonces()))
        return _total(simule_t(W["d"], fen_hasard=fen, **W["k"]), W["C1"])
    mp = 3 if nom in ("T6_W3", "T6_N3") else 5
    return _total(simule_t(W["d"], ven_p=(W["prob"][nom], mp), graine=GT + i, **W["k"]), W["C1"])


def calibre_ven(d, k, cible, mp):
    p = 0.002
    for _ in range(6):
        n = simule_t(d, ven_p=(p, mp), graine=GT, **k).attrs["nferme"]
        p *= cible / max(n, 1)
    return p


def etude(n_mc=2000, n_plac=200):
    import multiprocessing as mp_
    import banc_lots as S
    t0 = time.time()
    d, k = G.jeu_m5(); k.pop("bars_h")
    C1, C2 = LL.courtes([]), LL.courtes([], mult=2.0)
    P1, P2 = simule_t(d, **k), simule_t(d, mult=2.0, **k)
    K = configs(P1, d)
    s_star = meilleur_s(); print("meilleur jeu du lot S :", s_star, flush=True)
    CS1 = S.courtes_s(); CS2 = S.courtes_s(mult=2.0)
    VS1, VS2 = S.variantes(CS1, P1), S.variantes(CS2, P2, mult=2.0)
    for jeu in dict.fromkeys([s_star, "S_E+C+X5"]):
        for q in (1 / 3, 0.4, 0.5):
            K["T5_%s_q%02d" % (jeu, round(q * 100))] = dict(fam="reglage", eng={}, arg=dict(VS1[jeu][1], q=q), jeu=jeu)
    sem0, w0 = M.par_semaine(P1, C1); B = M.tirages(len(sem0), n_mc)
    def aligne(s_, w_):
        if w_ != w0:
            s_ = [[] for _ in range(w_ - w0)] + s_ if w_ > w0 else s_[w0 - w_:]
        return s_[:len(sem0)] + [[] for _ in range(len(sem0) - len(s_))]
    prob = {}
    for nom, cf in K.items():
        if cf["fam"] == "T1":
            Pv = simule_t(d, **k, **cf["eng"]); prob[nom] = Pv.attrs["nferme"] / max(Pv.attrs["nelig"], 1)
        elif nom in ("T6_W3", "T6_WT", "T6_N3"):
            Pv = simule_t(d, **k, **cf["eng"]); prob[nom] = calibre_ven(d, k, Pv.attrs["nferme"], 3 if nom != "T6_WT" else 5)
    _W.update(d=d, k=k, C1=C1, P1=P1, K=K, prob=prob)
    print("calibrage %.0f s" % (time.time() - t0), flush=True)
    L, MC = [], {}
    import pickle
    SV = os.environ.get("LOTT_SAUVE", os.path.join(ICI, "donnees", "lott_reprise")); os.makedirs(SV, exist_ok=True)
    for nom, cf in K.items():
        fp = os.path.join(SV, nom + ".pkl")
        if os.path.exists(fp):                         # reprise (mêmes graines, même calcul)
            row, MC[nom] = pickle.load(open(fp, "rb")); L.append(row); continue
        Pa = simule_t(d, **k, **cf["eng"]) if cf["eng"] else P1
        Pb = simule_t(d, mult=2.0, **k, **cf["eng"]) if cf["eng"] else P2
        Ca, Cb = (VS1[cf["jeu"]][0], VS2[cf["jeu"]][0]) if cf.get("jeu") else (C1, C2)
        arg = dict(V7, **cf["arg"])
        sa, wa = M.par_semaine(Pa, Ca); sb, wb = M.par_semaine(Pb, Cb)
        MC[nom] = M.mc_par(aligne(sa, wa), Pa, B, **arg)
        x1 = M.rejeu(sa, Pa, wa, **arg); x2 = M.rejeu(sb, Pb, wb, **arg)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        row = dict(variante=nom, famille=cf["fam"], total=hp["total"], g_creux=hp["g_creux"], sharpe=hp["sharpe"],
                   res_total=hr["total"], res_g_creux=hr["g_creux"], total_x2=h2["total"], paniers=len(Pa),
                   fermes_regle=Pa.attrs.get("nferme", 0),
                   retire_med=MC[nom].retire.median(), retire_p10=MC[nom].retire.quantile(0.1),
                   retire_plus_compte_med=(MC[nom].retire + MC[nom].final).median())
        if cf["fam"] in ("T1", "T3", "T6"):
            with mp_.get_context("fork").Pool(4) as pool:
                st = pool.map(_plac, [(nom, i) for i in range(n_plac)])
            row.update(placebo_p=float((np.array(st) >= hp["total"]).mean()), placebo_med=float(np.median(st)))
        pickle.dump((row, MC[nom]), open(fp, "wb"))
        L.append(row); print(nom, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L).set_index("variante")
    a0, f0 = MC["V7"].arret.values.astype(float), MC["V7"].final.values
    for v in K:
        a, fv = MC[v].arret.values.astype(float), MC[v].final.values
        T.loc[v, "p_arret"] = a.mean(); T.loc[v, "d_arret"] = "%+.3f [%.3f ; %.3f]" % M.ic(a0, a, np.mean)
        T.loc[v, "mediane"] = np.median(fv); T.loc[v, "d_med"] = "%+.0f [%.0f ; %.0f]" % M.ic(f0, fv, np.median)
        T.loc[v, "p10"] = np.quantile(fv, 0.1)
    pl = [v for v in K if K[v]["fam"] in ("T1", "T3", "T6")]
    T.loc[pl, "p_holm"] = H.holm(T.loc[pl, "placebo_p"].values)
    H1 = h1_asym(K, n_mc)
    T = T.join(H1, how="left")
    r0 = T.loc["V7"]
    def adopte(v, r):
        fam = K[v]["fam"]
        if fam in ("ref", "T7"):
            return False
        base = r.mediane >= r0.mediane and r.p_arret <= r0.p_arret
        if fam == "reglage":
            return bool(base and r.res_total >= r0.res_total and r.total_x2 >= r0.total_x2)
        ok = base and r.p_holm < 0.05
        if fam == "T3":
            ok = ok and r.h1_2224_total >= H1.loc["V7", "h1_2224_total"] and r.h1_2224_g_creux >= H1.loc["V7", "h1_2224_g_creux"] \
                 and r.h1_2224_arret <= H1.loc["V7", "h1_2224_arret"]
        return bool(ok)
    T["adoptee"] = [adopte(v, r) for v, r in T.iterrows()]
    T["s_star"] = s_star
    return T


def h1_asym(K, n_mc):
    """T3 sur H1 08/2022 -> 11/2026, bt_or_plus seul : rejeux séparés (départ 20 000 USC chacun) 08/2022 -> 2024 et
    2025 -> 11/2026, et parcours de 12 mois tirés des semaines 2022-24."""
    d, k = G.jeu_h1(); k.pop("bars_h")
    P = simule_t(d, marque=1, **k)
    vide = pd.DataFrame(columns=["t", "g"])
    out = {}
    for per, Pp in (("2224", P[P.t0 < pd.Timestamp("2025-01-01").timestamp()].reset_index(drop=True)),
                    ("2526", P[P.t0 >= pd.Timestamp("2025-01-01").timestamp()].reset_index(drop=True))):
        v = [i for i in range(len(Pp)) if Pp.s.iloc[i] < 0]
        fac = {"V7": None, "T3_A50": {i: 0.5 for i in v}, "T3_A25": {i: 0.25 for i in v}, "T3_A0": {i: 0.0 for i in v},
               "T3_AM": {i: 0.0 for i in am_coupes(Pp, d, span=48)}}
        s, w = M.par_semaine(Pp, vide)
        B = M.tirages(len(s), n_mc, graine=GT + 7) if per == "2224" else None
        for nom, f in fac.items():
            x = M.rejeu(s, Pp, w, facteur=f, **V7); m = M.mes_eq(x)
            o = out.setdefault(nom, {"variante": nom})
            o["h1_%s_total" % per] = m["total"]; o["h1_%s_g_creux" % per] = m["g_creux"]
            o["h1_%s_pire_baisse_pct" % per] = float((x / x.cummax() - 1).min())
            if B is not None:
                mc = M.mc_par(s, Pp, B, facteur=f, **V7)
                o["h1_2224_arret"] = mc.arret.mean(); o["h1_2224_mediane"] = mc.final.median()
    return pd.DataFrame(list(out.values())).set_index("variante")


if __name__ == "__main__":
    pd.set_option("display.width", 360); pd.set_option("display.max_columns", 50)
    T = etude(); T.to_csv(os.path.join(ICI, "donnees", "lott.csv"))
    print(T.round(3).to_string())
