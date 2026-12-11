"""Banc Lot R (PRIORITES 04/12 22 h et 22 h 15, Baptiste : « regarde si on peut se servir des supports et résistances »,
puis « des entrées qui suivent le marché en continu au lieu des heures fixes »).
CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL.

CADRE : celui des lots M, P, Q (banc_lotm_astra.py) : or M5 du courtier 06/08/2025 -> 11/11/2026 ; RÉFÉRENCE = V7 (robot
réel : bt_or_plus v4, sens EMA 576, heures fixes, pyramide 1-5, sortie v4, point mort dès 4 positions, budget 1/3 + renfort
réduit plafonné à la base) + les 5 règles courtes ; 20 000 USC, garde-fou −5 %/jour, arrêt −34 % sur equity flottante
horaire ; 2 000 parcours de 12 mois en blocs de semaines (mêmes tirages pour tous) ; rejeu principal (-> 31/08/2026) +
réserve (01/09 -> 11/11/2026) ; spread réel puis doublé.

NIVEAUX (connus à la clôture de la bougie, données passées seulement), table sur la grille M5 :
  fractales 5 bougies (sommet / creux plus haut / plus bas que les 2 bougies de chaque côté, connu 2 bougies après) en
  M15 et en H1 (rééchantillonnées du M5) : les 3 derniers sommets et les 3 derniers creux de chaque unité ;
  plus haut / plus bas de la veille et de la semaine précédente (jour et semaine du serveur) ; VWAP du jour (prix typique
  pondéré par le volume en ticks, depuis 00:00 serveur) ; EMA 576 M5 ; chiffres ronds : multiples de 25 $ (les
  multiples de 50 en font partie) autour du prix. Un niveau sous le prix est un support, au-dessus une résistance.
  ATR = ATR jour 20 j (celui de bt_or) ; pour les règles courtes, celui de leur unité (banc_lotg.atr_jour).
  Unités des règles courtes : niveaux pris à la dernière bougie M5 close avant leur décision (asof).

VARIANTES (23) — une seule chose change à la fois par rapport à V7 :
 A. bt_or, sortie et renforts (moteur simule) :
  A1 SUP   : dès 4 positions, plancher = (support le plus haut situé entre prix moyen + spread et le bid) − 0,1 ATR, jamais
             sous le point mort ; repli sur le point mort s'il n'y a pas de tel support (au-dessus / ask en vente) ; ne
             redescend jamais. Rapportés à côté, sans test : F10 / F15 / F20 (prix moyen + 0,10 / 0,15 / 0,20 ATR).
  A2 SUIV  : niveau de sortie = (support le plus proche sous le meilleur prix) − 0,05 ATR, borné pour que la distance au
             meilleur prix reste entre 0,4 et 1,0 ATR, au lieu du recul 0,6667 ATR et des paliers ; point mort dès 4
             positions gardé ; ne redescend jamais ; secours chez le courtier calculé comme en v7 sur ce niveau.
  A2P SUIVP: idem, mais seulement une fois le panier à +2 R (remplace les paliers ; avant : sortie v4).
  A3S RENS : renfort dont le prix d'entrée est à 0,15 ATR ou moins sous une résistance (au-dessus d'un support en vente)
             : sauté (rang virtuel continu, comme un saut de budget).
  A3R RENR : même condition : renfort réduit à 1 x la base.
 B. Règles courtes (mêmes 5 règles, mêmes tenues ; seule change la condition d'entrée ou l'objectif) :
  B4F FILTRE : aucune entrée des 5 règles si un niveau se trouve contre elle à 0,2 ATR ou moins (résistance au-dessus
               d'un achat, support sous une vente, mesuré depuis la clôture de décision).
  B4R REBOND : retour_court_ar seulement si un support (achat) / une résistance (vente) est à 0,2 ATR ou moins de
               l'autre côté (rebond / rejet) ; les 4 autres règles inchangées.
  B4C CASSURE: cassure_m15 seulement si la bougie de cassure a franchi un niveau (niveau entre la clôture précédente et
               la clôture) ; les 4 autres inchangées.
  B5O OBJ    : objectif de retour_court_ar = prochaine résistance au-dessus de l'entrée (support sous une vente), si
               elle est au-delà du spread ; sinon pas d'objectif (au lieu du milieu de la journée).
 C. bt_or, MOMENT D'OUVERTURE seulement (sens EMA 576, pyramide, sortie v4, budget, un panier par sens comme V7) :
  C6a CAS5 / C6b CAS15 : clôture M5 / M15 au-dessus de la résistance la plus proche qui était au-dessus de la clôture
               précédente (achat, clôture > EMA 576 ; symétrique en vente) ;
  C6c CAS5G / C6d CAS15G : idem + amplitude de la bougie de cassure >= 1 ATR 14 de son unité ;
  C7a X0 / C7b X10 / C7c X25 : la clôture M5 franchit EMA 576 ± 0 / 0,10 / 0,25 ATR (la précédente était de l'autre
               côté) ; sens = celui du franchissement ;
  C8a REP25 / C8b REP50 : M15, sens EMA 576 : recul >= 0,25 / 0,5 ATR depuis le plus haut des 24 dernières M15
               (plus bas en vente), avec un bas (haut) touchant la zone entre EMA 20 et EMA 50 M15 dans les 8 dernières
               M15, puis reprise = clôture M15 au-dessus du plus haut de la M15 précédente (au-dessous du plus bas) ;
  C9 ELAN    : M15 : le signe du rendement sur 12 M15 (règle elan_m15) passe dans le sens de l'EMA 576 ;
  C10a-d MIX : heures fixes v7 OU signal (le premier qui arrive), avec CAS15, X10, REP25, ELAN.
  Un signal pendant qu'un panier du même sens est ouvert est ignoré.

MESURES : P(arrêt), equity médiane, 10e centile (écarts à V7, IC 90 %) ; rejeu : total, gain÷pire baisse, Sharpe
  (principal), total et gain÷pire baisse (réserve), total au spread doublé ; pour A et C : nombre de paniers, part des
  paniers « stoppés au départ » (1 seule position, sortis en perte), paniers V7 >= +5 R finis à moins de la moitié (A).
PLACEBOS (graine 0412, 200 tirages ; statistique = total du rejeu principal en USC, réglage d'argent V7) :
  A et B : mêmes règles, NIVEAUX DÉCALÉS AU HASARD : chaque jour, chaque colonne de niveaux décalée d'un tirage uniforme
           dans [−0,5 ; +0,5] ATR, et la grille des chiffres ronds décalée d'un tirage uniforme dans [0 ; 25 $[ ;
  C      : même nombre d'ouvertures que la variante (rejeu complet), à des bougies M5 tirées au hasard parmi toutes les
           bougies à EMA et ATR valides, sens EMA 576 (pour MIX : heures fixes v7 + le nombre d'ouvertures hors heures).
  p = part des placebos >= réel ; Holm sur les 23.
ADOPTION (même jugement que les lots P / Q) : médiane >= V7 ET P(arrêt) <= V7 ET p Holm < 0,05 ; rapportés : réserve,
  spread doublé.
REJEU DES PANIERS RÉELS DU 27/11 ET DU 04/12 (descriptif) sur les bougies M5 du courtier demandées au pont démo
  (xau_m5_dec) : niveaux présents, plancher SUP, sortie SUIV, renforts RENS ; 04/12 : creux ≈ 3 640 $ vers 14 h Paris,
  achat réel 3 707 $ à 14 h 50 : instant d'ouverture qu'auraient donné les variantes C. Si les bougies n'arrivent pas,
  seuls les niveaux calculables (veille, ronds, prix moyen) sont rapportés.
Si une variante est adoptée : préparer la v8 réelle SANS la publier ; accord écrit de Baptiste avant publication.
Usage : python3 banc_lotr.py
"""
import os, time, json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_loth as H, banc_lotg as G, banc_lotl as LL, banc_lotj as LJ
import banc_lotm_astra as M
import banc_lotq as Q

ICI = os.path.dirname(os.path.abspath(__file__))
GR = 4122026
V7 = dict(Q.V7)
NCOL = 18


# ------------------------------------------------------------------------------------------------ niveaux
def _fractales(t, hi, lo, pas):
    """Sommets / creux fractals 5 bougies de l'unité `pas` (s) rééchantillonnée : (heure de disponibilité, valeur)."""
    g = t // pas
    df = pd.DataFrame({"g": g, "h": hi, "l": lo}).groupby("g").agg(h=("h", "max"), l=("l", "min"))
    gi, h, l = df.index.values, df.h.values, df.l.values
    sh, sl = [], []
    for j in range(2, len(h) - 2):
        dispo = (gi[j + 2] + 1) * pas                      # clôture de la 2e bougie après
        if h[j] > max(h[j - 2], h[j - 1], h[j + 1], h[j + 2]):
            sh.append((dispo, h[j]))
        if l[j] < min(l[j - 2], l[j - 1], l[j + 1], l[j + 2]):
            sl.append((dispo, l[j]))
    return sh, sl


def _derniers(tc, liste, n=3):
    """Pour chaque clôture tc, les n dernières valeurs disponibles (NaN si absentes)."""
    out = np.full((len(tc), n), np.nan)
    if not liste:
        return out
    dis = np.array([a for a, _ in liste]); val = np.array([b for _, b in liste])
    k = np.searchsorted(dis, tc, side="right")
    for m in range(n):
        ix = k - 1 - m; ok = ix >= 0
        out[ok, m] = val[ix[ok]]
    return out


def niveaux(d, span=576):
    """Table (n x 18) des niveaux connus à la clôture de chaque bougie M5 + ATR jour + jour (pour les placebos)."""
    t, hi, lo, c = (d[x].values for x in ("heure", "haut", "bas", "cloture"))
    vol = d["volume_ticks"].values.astype(float)
    tc = t + 300
    cols = []
    for pas in (900, 3600):
        sh, sl = _fractales(t, hi, lo, pas)
        cols += [_derniers(tc, sh), _derniers(tc, sl)]
    jour = t // 86400
    dj = pd.DataFrame({"j": jour, "h": hi, "l": lo}).groupby("j").agg(h=("h", "max"), l=("l", "min"))
    jprev = pd.Series(dj.index.values[:-1], index=dj.index.values[1:])
    pdh = dj.h.reindex(jprev.reindex(jour).values).values; pdl = dj.l.reindex(jprev.reindex(jour).values).values
    sem = (jour + 3) // 7
    ds = pd.DataFrame({"w": sem, "h": hi, "l": lo}).groupby("w").agg(h=("h", "max"), l=("l", "min"))
    wprev = pd.Series(ds.index.values[:-1], index=ds.index.values[1:])
    pwh = ds.h.reindex(wprev.reindex(sem).values).values; pwl = ds.l.reindex(wprev.reindex(sem).values).values
    tp = (hi + lo + c) / 3.0
    s = pd.DataFrame({"j": jour, "pv": tp * vol, "v": vol})
    vw = (s.groupby("j").pv.cumsum() / s.groupby("j").v.cumsum().replace(0, np.nan)).values
    ema = d["cloture"].ewm(span=span, min_periods=span).mean().values
    LV = np.column_stack(cols + [pdh, pdl, pwh, pwl, vw, ema])
    assert LV.shape[1] == NCOL
    jj = pd.DataFrame({"jour": jour, "h": hi, "l": lo, "c": c}).groupby("jour").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr = np.maximum(jj.h - jj.l, np.maximum((jj.h - jj.c.shift(1)).abs(), (jj.l - jj.c.shift(1)).abs()))
    atr = tr.rolling(20).mean().shift(1).reindex(jour).values
    return LV, atr, jour


class Niv:
    """Requêtes sur les niveaux (avec décalages de placebo éventuels)."""

    def __init__(self, LV, atr, jour, graine=None):
        self.LV = LV.copy(); self.r0 = np.zeros(len(LV))
        if graine is not None:                                  # placebo : niveaux décalés au hasard, par jour et colonne
            g = np.random.default_rng(graine)
            uj, inv = np.unique(jour, return_inverse=True)
            off = g.uniform(-0.5, 0.5, (len(uj), LV.shape[1]))
            a = np.nan_to_num(atr, nan=np.nanmedian(atr))
            self.LV = self.LV + off[inv] * a[:, None]
            self.r0 = g.uniform(0, 25, len(uj))[inv]
        self.rows = [r[~np.isnan(r)] for r in self.LV]

    def tous(self, i, x):
        k = np.floor((x - self.r0[i]) / 25.0)
        ronds = self.r0[i] + 25.0 * np.arange(k - 2, k + 4)
        return np.concatenate((self.rows[i], ronds))

    def sous(self, i, x, borne=-np.inf):
        v = self.tous(i, x); v = v[(v < x) & (v > borne)]
        return v.max() if len(v) else None

    def dessus(self, i, x, borne=np.inf):
        v = self.tous(i, x); v = v[(v > x) & (v < borne)]
        return v.min() if len(v) else None


# ------------------------------------------------------------------------------------------------ moteur bt_or (copie de M.simule, V7 + options du lot R)
def simule_r(d, span, heures, debut, mult=1.0, N=None, sortie=None, renfort=None, go=None, avec_heures=True,
             hasard=None, graine=None, marque=12, creux=False):
    """sortie : None / "SUP" / "SUIV" / "SUIVP" ; renfort : None / "RENS" / "RENR" ; go : signaux d'ouverture (+1/-1/0)
    par bougie ; avec_heures : heures fixes v7 ; hasard : probabilité d'un signal au hasard par bougie (placebo C)."""
    c, o, hi, lo, t = (d[x].values for x in ("cloture", "ouverture", "haut", "bas", "heure"))
    sp = d["sp"].values * mult
    hh, mm = (t // 3600) % 24, (t // 60) % 60
    ema = d["cloture"].ewm(span=span, min_periods=span).mean().values
    jour = t // 86400
    j = pd.DataFrame({"jour": jour, "h": hi, "l": lo, "c": c}).groupby("jour").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr = np.maximum(j.h - j.l, np.maximum((j.h - j.c.shift(1)).abs(), (j.l - j.c.shift(1)).abs()))
    atr = tr.rolling(20).mean().shift(1).reindex(jour).values
    g_ = np.random.default_rng(graine) if hasard else None
    P, ouvert = [], {}
    n_hors = 0

    def marq(s, i):
        return c[i] if s > 0 else c[i] + sp[i]

    def secours(p, s, niv):
        a = p["meilleur"] - s * 0.8333 * p["A"]; b = niv - s * 0.1667 * p["A"]
        return max(a, b) if s > 0 else min(a, b)

    for i in range(debut, len(c)):
        for s in list(ouvert):
            p = ouvert[s]; A = p["A"]
            niv = LJ.niveau_sortie({"pal": (2, 4)}, s, p["meilleur"], p["e"], p["w"], A, p["unite"], 0.0, sp[i])
            if sortie in ("SUIV", "SUIVP"):
                actif = sortie == "SUIV" or s * (p["meilleur"] - p["e"][0]) / p["unite"] >= 2
                if actif:
                    m_ = p["meilleur"]
                    lv = N.sous(i - 1, m_) if s > 0 else N.dessus(i - 1, m_)
                    ns = (lv - s * 0.05 * A) if lv is not None else m_ - s * 0.6667 * A
                    lo_, hi_ = (m_ - 1.0 * A, m_ - 0.4 * A) if s > 0 else (m_ + 0.4 * A, m_ + 1.0 * A)
                    ns = min(max(ns, lo_), hi_)
                    if p.get("ns") is not None:
                        ns = max(ns, p["ns"]) if s > 0 else min(ns, p["ns"])
                    p["ns"] = ns; niv = ns
            if len(p["e"]) >= 4:
                moyen = sum(w * e for w, e in zip(p["w"], p["e"])) / sum(p["w"])
                pm = moyen + s * sp[i]
                niv = max(niv, pm) if s > 0 else min(niv, pm)
                if sortie == "SUP":
                    x = c[i - 1] if s > 0 else c[i - 1] + sp[i - 1]
                    lv = N.sous(i - 1, x, borne=pm) if s > 0 else N.dessus(i - 1, x, borne=pm)
                    if lv is not None:
                        fl = lv - s * 0.1 * A
                        fl = max(fl, pm) if s > 0 else min(fl, pm)
                        if p.get("fl") is not None:
                            fl = max(fl, p["fl"]) if s > 0 else min(fl, p["fl"])
                        p["fl"] = fl
                    if p.get("fl") is not None:
                        niv = max(niv, p["fl"]) if s > 0 else min(niv, p["fl"])
            touche = (lo[i] <= niv) if s > 0 else (hi[i] + sp[i] >= niv)
            if creux:
                pire = niv if touche else (lo[i] if s > 0 else hi[i] + sp[i])
                if p.get("rec") is None or s * (pire - p["rec"]) < 0:
                    p["rec"] = pire
                    p["ev"].append((t[i], "creux", None, pire, o[i] if s > 0 else o[i] + sp[i]))
            if touche:
                usd = 0.0
                for jb in p["jambes"]:
                    if jb[3] is None:
                        jb[3], jb[4] = t[i], niv
                    usd += jb[0] * s * (jb[4] - jb[2])
                p["ev"].append((t[i], "fin", None, niv))
                P.append(dict(t0=t[p["i"]], t1=t[i], s=s, g=usd / p["unite"], usd=usd, npos=len(p["e"]), A=p["A"],
                              retire=False, jambes=p["jambes"], ev=p["ev"], heure=p["heure"], mfe=p["gmax"] / p["unite"],
                              hors=p["hors"]))
                del ouvert[s]
                continue
            p["meilleur"] = max(p["meilleur"], hi[i]) if s > 0 else min(p["meilleur"], lo[i])
            while len(p["e"]) < 5 and s * (c[i] - p["prochain"]) >= 0:
                if s * (c[i] - p["prochain"]) <= 0.5 * p["pas"]:
                    x = c[i] + (sp[i] if s > 0 else -sp[i]); n = float(len(p["w"]) + 1)
                    p["e"].append(x); p["w"].append(n)
                    p["jambes"].append([n, t[i], x, None, None])
                    ev = (t[i], "jambe", len(p["jambes"]) - 1, x, secours(p, s, niv), marq(s, i))
                    if renfort:
                        lv = N.dessus(i, x) if s > 0 else N.sous(i, x)
                        if lv is not None and abs(lv - x) <= 0.15 * p["A"]:
                            ev = ev + ("saute" if renfort == "RENS" else "base",)
                    p["ev"].append(ev)
                    p["rec"] = None
                p["prochain"] += s * p["pas"]
            p["gmax"] = max(p["gmax"], sum(jb[0] * s * (marq(s, i) - jb[2]) for jb in p["jambes"] if jb[3] is None))
            if (i - p["i"]) % marque == 0:
                p["ev"].append((t[i], "marque", None, marq(s, i), secours(p, s, niv)))
        if not (atr[i] == atr[i] and ema[i] == ema[i] and atr[i] > 0):
            continue
        s = 1 if c[i] > ema[i] else -1
        fixe = avec_heures and (hh[i], mm[i]) in heures
        sig = (go is not None and go[i] == s) or (hasard is not None and g_.random() < hasard)
        if (fixe or sig) and s not in ouvert:
            x = c[i] + (sp[i] if s > 0 else -sp[i]); A = atr[i]
            p = {"i": i, "e": [x], "w": [1.0], "meilleur": c[i], "A": A, "unite": 0.6667 * A, "pas": 0.25 * A,
                 "prochain": c[i] + s * 0.25 * A, "jambes": [[1.0, t[i], x, None, None]],
                 "heure": (int(hh[i]), int(mm[i])), "gmax": 0.0, "hors": not fixe}
            p["ev"] = [(t[i], "jambe", 0, x, c[i] - s * 0.8333 * A, marq(s, i))]
            ouvert[s] = p
    P = pd.DataFrame(P)
    P["d0"] = pd.to_datetime(P.t0, unit="s"); P["d1"] = pd.to_datetime(P.t1, unit="s"); P["jour"] = P.d1.dt.floor("D")
    return P


# ------------------------------------------------------------------------------------------------ règles courtes
DUREE = {"xau_m15_50k": 900, "xau_m5_90k": 300, "xau_m1_90k": 60}
_TF = {}


def _tf(fic, mult):
    cle = (fic, mult)
    if cle not in _TF:
        d = G.charge_tf(fic, pd.Timestamp("2025-08-06"))
        if mult != 1.0:
            d = d.assign(sp=d.sp * mult)
        _TF[cle] = d
    return _TF[cle]


def joue_r(d, sig, h, retour=False, obj_niv=None):
    """Copie de banc_lotg.joue (sans stop ATR) ; obj_niv(i, ent, s) -> objectif (lot R, B5O) au lieu du milieu du jour."""
    o, hi, lo, c = (d[x].values for x in ("ouverture", "haut", "bas", "cloture")); sp = d["sp"].values
    idx = d.index; jour = idx.floor("D")
    out, i, n = [], 0, len(c)
    while i < n - h - 1:
        s = sig[i]
        if not s:
            i += 1; continue
        e = i + 1; ent = o[e] + (sp[e] if s > 0 else 0.0)
        stop = obj = None
        if retour:
            if obj_niv is None:
                auj = slice(np.searchsorted(jour.values, jour.values[i]), i + 1)
                mil = (hi[auj].max() + lo[auj].min()) / 2
                obj = mil if s * (mil - ent) > sp[i] else None
            else:
                obj = obj_niv(i, ent, s, sp[i])
            ext = hi[i - 1:i + 1].max() + 0.5 if s < 0 else lo[i - 1:i + 1].min() - 0.5
            stop = ext
        x, prix = e + h - 1, None
        for j in range(e, e + h):
            if stop is not None and ((lo[j] <= stop) if s > 0 else (hi[j] + sp[j] >= stop)):
                x, prix = j, stop; break
            if obj is not None and ((hi[j] >= obj) if s > 0 else (lo[j] + sp[j] <= obj)):
                x, prix = j, obj; break
        if prix is None:
            prix = c[x] if s > 0 else c[x] + sp[x]
        out.append((idx[i], s, s * (prix - ent) if s > 0 else (ent - prix)))
        i = x
    return pd.DataFrame(out, columns=["t", "s", "g"])


def courtes_r(tc5, N=None, mode=None, mult=1.0):
    """Les 5 règles courtes (comme banc_lotl.courtes, mode None) ; mode B4F / B4R / B4C / B5O avec les niveaux N."""
    out = []
    for nom, (fic, regle, ks, hs, ref) in G.REGLES.items():
        d = _tf(fic, mult)
        sig = G.signal(d, regle, ref[0]).copy()
        ts = ((d.index - pd.Timestamp("1970-01-01")).total_seconds()).astype(np.int64).values
        row = np.searchsorted(tc5, ts + DUREE[fic], side="right") - 1
        c = d["cloture"].values; A = G.atr_jour(d)
        touche = (mode == "B4F") or (mode == "B4R" and regle == "retour") or (mode == "B4C" and regle == "cassure")
        if touche:
            for i in np.nonzero(sig)[0]:
                s, r_ = sig[i], row[i]
                if r_ < 0 or not A[i] == A[i]:
                    sig[i] = 0; continue
                x = c[i]
                if mode == "B4F":
                    lv = N.dessus(r_, x) if s > 0 else N.sous(r_, x)
                    if lv is not None and abs(lv - x) <= 0.2 * A[i]:
                        sig[i] = 0
                elif mode == "B4R":
                    lv = N.sous(r_, x) if s > 0 else N.dessus(r_, x)
                    if lv is None or abs(x - lv) > 0.2 * A[i]:
                        sig[i] = 0
                else:                                           # B4C : un niveau franchi par la bougie de cassure
                    if i == 0:
                        sig[i] = 0; continue
                    a, b = sorted((c[i - 1], x))
                    v = N.tous(r_, x)
                    if not ((v > a) & (v <= b)).any() if s > 0 else not ((v >= a) & (v < b)).any():
                        sig[i] = 0
        obj_niv = None
        if mode == "B5O" and regle == "retour":
            def obj_niv(i, ent, s, spi, row=row):
                if row[i] < 0:
                    return None
                lv = N.dessus(row[i], ent + spi) if s > 0 else N.sous(row[i], ent - spi)
                return lv
        T = joue_r(d, sig, ref[1], retour=(regle == "retour"), obj_niv=obj_niv)
        tt = ((T.t - pd.Timestamp("1970-01-01")).dt.total_seconds()).astype(np.int64).values
        for a, g in zip(tt, T.g.values):
            out.append((a, nom, g, False))
    C = pd.DataFrame(out, columns=["t", "regle", "g", "long"])
    C["d"] = pd.to_datetime(C.t, unit="s")
    return C


# ------------------------------------------------------------------------------------------------ signaux d'ouverture (C)
def _atr14(hi, lo, c):
    pc = np.r_[np.nan, c[:-1]]
    tr = np.nanmax(np.column_stack((hi - lo, np.abs(hi - pc), np.abs(lo - pc))), axis=1)
    return pd.Series(tr).rolling(14).mean().values


def signaux(d, N, atr, span=576):
    """Dict nom -> tableau (+1 / -1 / 0) sur la grille M5 (signal à la clôture de la bougie)."""
    t, o, hi, lo, c = (d[x].values for x in ("heure", "ouverture", "haut", "bas", "cloture"))
    n = len(c); ema = d["cloture"].ewm(span=span, min_periods=span).mean().values
    S = {}
    # --- M5 : cassure du niveau le plus proche
    a5 = _atr14(hi, lo, c)
    cas5, cas5g = np.zeros(n), np.zeros(n)
    for i in range(1, n):
        if not ema[i] == ema[i]:
            continue
        s = 1 if c[i] > ema[i] else -1
        lv = N.dessus(i - 1, c[i - 1]) if s > 0 else N.sous(i - 1, c[i - 1])
        if lv is not None and s * (c[i] - lv) > 0:
            cas5[i] = s
            if hi[i] - lo[i] >= a5[i]:
                cas5g[i] = s
    S["CAS5"], S["CAS5G"] = cas5, cas5g
    # --- M15 (bougies M5 qui ferment une M15)
    g15 = t // 900
    fin = np.nonzero(np.r_[g15[1:] != g15[:-1], True])[0]          # dernière M5 de chaque M15
    deb = np.r_[0, fin[:-1] + 1]
    h15 = np.array([hi[a:b + 1].max() for a, b in zip(deb, fin)]); l15 = np.array([lo[a:b + 1].min() for a, b in zip(deb, fin)])
    c15 = c[fin]; a15 = _atr14(h15, l15, c15)
    e20 = pd.Series(c15).ewm(span=20).mean().values; e50 = pd.Series(c15).ewm(span=50).mean().values
    cas15, cas15g, rep25, rep50, elan = (np.zeros(n) for _ in range(5))
    el = np.r_[np.zeros(12), np.sign(np.log(c15[12:]) - np.log(c15[:-12]))]
    for jx in range(30, len(fin)):
        i = fin[jx]; ip = fin[jx - 1]
        if not ema[i] == ema[i] or not atr[i] == atr[i]:
            continue
        s = 1 if c[i] > ema[i] else -1
        lv = N.dessus(ip, c15[jx - 1]) if s > 0 else N.sous(ip, c15[jx - 1])
        if lv is not None and s * (c15[jx] - lv) > 0:
            cas15[i] = s
            if h15[jx] - l15[jx] >= a15[jx]:
                cas15g[i] = s
        z_lo, z_hi = min(e20[jx - 1], e50[jx - 1]), max(e20[jx - 1], e50[jx - 1])
        zone = any(l15[m] <= max(e20[m], e50[m]) and h15[m] >= min(e20[m], e50[m]) for m in range(jx - 8, jx))
        reprise = (c15[jx] > h15[jx - 1]) if s > 0 else (c15[jx] < l15[jx - 1])
        if zone and reprise:
            if s > 0:
                recul = h15[jx - 24:jx].max() - l15[jx - 8:jx].min()
            else:
                recul = h15[jx - 8:jx].max() - l15[jx - 24:jx].min()
            if recul >= 0.25 * atr[i]:
                rep25[i] = s
            if recul >= 0.5 * atr[i]:
                rep50[i] = s
        if el[jx] == s and el[jx - 1] != s:
            elan[i] = s
    S.update(CAS15=cas15, CAS15G=cas15g, REP25=rep25, REP50=rep50, ELAN=elan)
    # --- franchissement de l'EMA 576 ± m ATR (M5)
    for m, nom in ((0.0, "X0"), (0.10, "X10"), (0.25, "X25")):
        x = np.zeros(n)
        dv = c - ema; mm = m * np.nan_to_num(atr)
        up = (np.r_[np.nan, dv[:-1]] <= np.r_[np.nan, mm[:-1]]) & (dv > mm)
        dn = (np.r_[np.nan, dv[:-1]] >= -np.r_[np.nan, mm[:-1]]) & (dv < -mm)
        x[up] = 1; x[dn] = -1
        S[nom] = x
    return S


# ------------------------------------------------------------------------------------------------ étude
VARS = {"A1_SUP": ("A", dict(sortie="SUP")), "A2_SUIV": ("A", dict(sortie="SUIV")), "A2P_SUIVP": ("A", dict(sortie="SUIVP")),
        "A3S_RENS": ("A", dict(renfort="RENS")), "A3R_RENR": ("A", dict(renfort="RENR")),
        "B4F_FILTRE": ("B", "B4F"), "B4R_REBOND": ("B", "B4R"), "B4C_CASSURE": ("B", "B4C"), "B5O_OBJ": ("B", "B5O")}
for nom in ("CAS5", "CAS15", "CAS5G", "CAS15G", "X0", "X10", "X25", "REP25", "REP50", "ELAN"):
    VARS["C_" + nom] = ("C", (nom, False))
for nom in ("CAS15", "X10", "REP25", "ELAN"):
    VARS["C10_MIX_" + nom] = ("C", (nom, True))
_W = {}


def _total(P, C):
    sem, w0 = M.par_semaine(P, C)
    return M.mes_eq(M.rejeu(sem, P, w0, **V7)[:M.FIN])["total"]


def _plac(args):
    v, i = args
    W = _W; fam, x = VARS[v]
    if fam == "A":
        Np = Niv(W["LV"], W["atr"], W["jour"], graine=GR + i)
        return _total(simule_r(W["d"], N=Np, **W["k"], **x), W["C1"])
    if fam == "B":
        Np = Niv(W["LV"], W["atr"], W["jour"], graine=GR + i)
        return _total(W["P1"], courtes_r(W["tc5"], Np, x))
    return _total(simule_r(W["d"], hasard=W["h"][v], graine=GR + i, avec_heures=x[1], **W["k"]), W["C1"])


def calibre(d, k, n_cible, mix, n_val):
    h = n_cible / n_val * 3.0 if not mix else 1e-4
    for _ in range(6):
        n = len(simule_r(d, hasard=h, graine=GR, avec_heures=mix, **k))
        if mix:
            n_h = len(simule_r(d, avec_heures=True, **k))
            if n <= n_h:
                h *= 2.0; continue
            h *= max(n_cible - n_h, 1) / max(n - n_h, 1)
        else:
            h *= n_cible / max(n, 1)
    return h


def etude(n_mc=2000, n_plac=200):
    import multiprocessing as mp
    t0 = time.time()
    d, k = G.jeu_m5(); k.pop("bars_h")
    LV, atr, jour = niveaux(d); N = Niv(LV, atr, jour); tc5 = d["heure"].values + 300
    S = signaux(d, N, atr)
    C1, C2 = courtes_r(tc5), courtes_r(tc5, mult=2.0)
    P1, P2 = simule_r(d, **k), simule_r(d, mult=2.0, **k)
    princ = lambda P: P[P.d1 <= M.FIN]
    pr0 = princ(P1); grands = pr0[pr0.g >= 5]
    sem0, _ = M.par_semaine(P1, C1); B = M.tirages(len(sem0), n_mc)
    n_val = int(np.isfinite(atr[k["debut"]:]).sum())
    _W.update(d=d, k=k, LV=LV, atr=atr, jour=jour, tc5=tc5, C1=C1, P1=P1, h={})
    jeux = {}
    for v, (fam, x) in VARS.items():
        if fam == "A":
            jeux[v] = (simule_r(d, N=N, **k, **x), simule_r(d, N=N, mult=2.0, **k, **x), C1, C2)
        elif fam == "B":
            jeux[v] = (P1, P2, courtes_r(tc5, N, x), courtes_r(tc5, N, x, mult=2.0))
        else:
            go = S[x[0]]
            Pv = simule_r(d, go=go, avec_heures=x[1], **k)
            jeux[v] = (Pv, simule_r(d, go=go, avec_heures=x[1], mult=2.0, **k), C1, C2)
            _W["h"][v] = calibre(d, k, len(Pv), x[1], n_val)
    jeux = dict({"V7": (P1, P2, C1, C2)}, **jeux)
    print("jeux prêts %.0f s" % (time.time() - t0), flush=True)
    L, MC = [], {}
    for v, (Pa, Pb, Ca, Cb) in jeux.items():
        sa, wa = M.par_semaine(Pa, Ca); sb, wb = M.par_semaine(Pb, Cb)
        if len(sa) != len(sem0):
            sa = sa[:len(sem0)] + [[] for _ in range(len(sem0) - len(sa))]
        MC[v] = M.mc_par(sa, Pa, B, **V7)
        x1 = M.rejeu(sa, Pa, wa, **V7); x2 = M.rejeu(sb, Pb, wb, **V7)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        pp = princ(Pa)
        row = dict(variante=v, total=hp["total"], g_creux=hp["g_creux"], sharpe=hp["sharpe"], res_total=hr["total"],
                   res_g_creux=hr["g_creux"], total_x2=h2["total"], paniers=len(pp), total_R=pp.g.sum(),
                   stoppes_depart=float(((pp.npos == 1) & (pp.g < 0)).mean()),
                   ouvertures_hors_heures=int(pp.hors.sum()) if "hors" in pp else 0)
        if v.startswith("A"):
            gi = pp.set_index("t0").g
            row["grands_coupes"] = "%d/%d" % ((gi.reindex(grands.t0).fillna(-np.inf) < 0.5 * grands.g.values).sum(), len(grands))
        if v != "V7":
            with mp.get_context("fork").Pool(4) as pool:
                st = pool.map(_plac, [(v, i) for i in range(n_plac)])
            row.update(placebo_p=float((np.array(st) >= hp["total"]).mean()), placebo_med=float(np.median(st)))
            if v in _W["h"]:
                row["p_hasard"] = _W["h"][v]
        L.append(row); print(v, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L).set_index("variante")
    a0, f0 = MC["V7"].arret.values.astype(float), MC["V7"].final.values
    for v in jeux:
        a, fv = MC[v].arret.values.astype(float), MC[v].final.values
        T.loc[v, "p_arret"] = a.mean(); T.loc[v, "d_arret"] = "%+.3f [%.3f ; %.3f]" % M.ic(a0, a, np.mean)
        T.loc[v, "mediane"] = np.median(fv); T.loc[v, "d_med"] = "%+.0f [%.0f ; %.0f]" % M.ic(f0, fv, np.median)
        T.loc[v, "p10"] = np.quantile(fv, 0.1)
    vv = list(VARS)
    T.loc[vv, "p_holm"] = H.holm(T.loc[vv, "placebo_p"].values)
    r0 = T.loc["V7"]
    T["adoptee"] = [bool(v in VARS and r.mediane >= r0.mediane and r.p_arret <= r0.p_arret and r.p_holm < 0.05)
                    for v, r in T.iterrows()]
    return T


if __name__ == "__main__":
    pd.set_option("display.width", 360); pd.set_option("display.max_columns", 40)
    T = etude(); T.to_csv(os.path.join(ICI, "donnees", "lotr.csv"))
    print(T.round(3).to_string())
