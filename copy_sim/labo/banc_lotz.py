"""Banc Lot Z (PRIORITES 16/12 soir, demande écrite de Baptiste : « trouve et analyse comment on peut y arriver »,
1 %/jour avec la grille ; selon lui ≈ 1 %/jour de 02 à 09/2026 avec seulement 3 stops). CONTRAT FIGÉ ET POUSSÉ AVANT
TOUT CALCUL. Moteur : banc_loty.grille2 (JLK Gold rejoué d'après sa description, remplissage corrigé du lot X).

Z0 REPRODUIRE : JLK Gold d'origine (×1,4, 25 niveaux, stop −30 % du solde, marge < 150 %, heures 03:05-18:00, lot
   0,01, sens EMA 21/50 M30), départ 20 000 USC le 01/02/2026 (EMA chauffée sur les jours d'avant, aucun panier avant le
   01/02), jusqu'au 30/09/2026 ; pas 2 / 5 / 10 / 15 / 20 / 30 $. Par mois : stops −30 %, jour médian et part de jours
   >= +1 % (jours de bourse, gain du jour / valeur de la veille), résultat du mois ; total (x) et rendement composé
   par jour de bourse ; quel pas donne « 3 stops et ≈ +1 %/jour » (jour médian >= +0,8 % et 2 à 4 stops sur la
   période ; s'il n'y en a pas : dit tel quel).
Z1 LEVIER LOT / PAS : pas 10 / 15 / 20 / 25 / 30 $, lot de départ 0,01 / 0,02 / 0,03 / 0,04 (sur 20 000 USC),
   multiplicateur 1,2 / 1,3 / 1,4, niveaux max 8 / 12 / 25, stop −30 % (180 réglages). RÉGLAGE sur 02-09/2026 (départ
   20 000 le 01/02) : réglages « cibles » = jour médian >= +1 % ET <= 0,5 stop par mois ; s'il n'y en a pas, les 5 plus
   proches (classés par : stops/mois <= 0,5 d'abord, puis jour médian). JUGEMENT HORS ÉCHANTILLON, séparé : 08/2025 ->
   01/2026 (départ 20 000 le 06/08/2025 + chauffe) et 10 -> 11/2026 (départ 20 000 le 01/10/2026) : mêmes mesures, et
   2 000 parcours de 12 mois sur tout l'historique (P(arrêt −34 % de la grille), médiane).
Z2 POURQUOI 02-09/2026 : par mois de tout l'historique : ATR jour moyen, amplitude du jour / ATR, part des jours à
   tendance (|clôture − ouverture| > 1 ATR), efficacité directionnelle (|variation du mois| / somme des |variations
   journalières|), nombre de trous > 5 $ à l'ouverture des bougies, annonces ; corrélation avec le résultat mensuel de
   la grille du réglage Z1 retenu (ou JLK pas 10 $ s'il n'y en a pas). RÈGLE « marché favorable » (jour par jour, connue
   la veille) : la grille n'ouvre que si l'efficacité directionnelle des 10 jours précédents est sous un seuil ; seuil =
   la médiane de cette mesure sur la période de réglage ; réglée sur 08/2025-01/2026 puis jugée sur 02-11/2026, et
   l'inverse ; PLACEBO : même nombre de jours interdits tirés au hasard (200 tirages, graine 0512).
Z3 BASCULE : grille (réglage Z1 retenu) seulement les jours « favorables » (règle Z2) ET sans panier bt_or v10 de
   >= 2 positions ; sinon bt_or seul ; deux sous-comptes (25 % grille / 75 % bt_or), poche à retraits chaque soir en
   option ; 2 000 parcours : P(arrêt −34 % du compte total), médiane, 10e centile, argent net retiré ; à comparer à
   bt_or seul (89 200 ; 5,5 %).
Avis franc, en premier sur le sur-ajustement (8 mois de réglage). Rien en réel (réel arrêté).
Usage : python3 banc_lotz.py z0 | z1 | z2 | z3
"""
import os, sys, json, time, itertools, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_lotx as X, banc_loty as Y
import banc_lott as LT
M, G = LT.M, LT.G
ICI = os.path.dirname(os.path.abspath(__file__))
JLK = dict(m=1.4, N=25, x=0.30, tps=0)


def periode(d, debut, fin, chauffe_j=5):
    """Bougies de (debut − chauffe) à fin ; permission d'ouvrir seulement à partir de debut (heures JLK)."""
    t0 = pd.Timestamp(debut).timestamp(); t1 = pd.Timestamp(fin).timestamp()
    x = d[(d.heure >= t0 - chauffe_j * 86400) & (d.heure < t1)].reset_index(drop=True)
    tod = x.heure.values % 86400
    perm = (tod >= 3 * 3600 + 300) & (tod < 18 * 3600) & (x.heure.values >= t0)
    return x, perm


def rejoue(x, perm, cf, lot0=0.01, C0=20000.0):
    t = x.heure.values.astype(np.int64); T = t - t[0] // 86400 * 86400
    o, h, l, c, sp = Y._arr(x)
    dirn = X.sens_m30(c, T); nd = int(T[-1] // 86400) + 1
    E, R, st, nb, ret, rech, ru = Y.grille2(o, h, l, c, sp, T, dirn, perm, perm, cf["pas"], lot0, cf["m"], cf["N"],
                                            cf["x"], cf["tps"], 0, C0, nd, 0, 0)
    jours = pd.to_datetime(t[0] // 86400 * 86400 + np.arange(nd) * 86400, unit="s")
    E = pd.Series(X.remplir(E, C0), index=jours)
    sj = pd.Series([jours[int(s[0])] for s in st], dtype="datetime64[ns]")
    return E, sj, nb


def par_mois(E, sj, debut):
    e = E[E.index >= pd.Timestamp(debut) - pd.Timedelta(days=1)]
    eb = e[e.index.dayofweek < 5]
    r = (eb.diff() / eb.shift(1)).dropna(); r = r[eb.shift(1).reindex(r.index) > 0]
    L = []
    for m_, g in r.groupby(r.index.to_period("M")):
        a = e[e.index < m_.start_time]
        v0 = a.iloc[-1] if len(a) else e.iloc[0]
        v1 = e[e.index <= m_.end_time].iloc[-1]
        L.append(dict(mois=str(m_), stops=int(((sj >= m_.start_time) & (sj <= m_.end_time)).sum()),
                      jour_median=float(g.median()), jours_1pct=float((g >= 0.01).mean()),
                      resultat=float(v1 - v0), resultat_pct=float(v1 / v0 - 1) if v0 > 0 else np.nan))
    tot = dict(mois="total", stops=int(len(sj)), jour_median=float(r.median()), jours_1pct=float((r >= 0.01).mean()),
               resultat=float(e.iloc[-1] - e.iloc[0]), x=float(e.iloc[-1] / e.iloc[0]),
               compose_jour=float((e.iloc[-1] / e.iloc[0]) ** (1 / max(len(r), 1)) - 1) if e.iloc[-1] > 0 else -1.0)
    return pd.DataFrame(L), tot


def z0():
    d, k = X.donnees()
    x, perm = periode(d, "2026-02-01", "2026-10-01")
    out, tots = [], []
    for pas in (2.0, 5.0, 10.0, 15.0, 20.0, 30.0):
        E, sj, nb = rejoue(x, perm, dict(JLK, pas=pas))
        mo, tot = par_mois(E, sj, "2026-02-01")
        mo.insert(0, "pas", pas); out.append(mo)
        tot.update(pas=pas, paniers=nb, dates_stops=[str(s.date()) for s in sj])
        tots.append(tot)
    Mo = pd.concat(out); To = pd.DataFrame(tots)
    To["reproduit"] = (To.jour_median >= 0.008) & (To.stops >= 2) & (To.stops <= 4)
    Mo.to_csv(os.path.join(ICI, "donnees", "lotz_z0_mois.csv"), index=False)
    To.to_csv(os.path.join(ICI, "donnees", "lotz_z0_total.csv"), index=False)
    pd.set_option("display.width", 300); pd.set_option("display.max_columns", 30)
    print(Mo.round(4).to_string()); print(To.round(4).to_string())


if __name__ == "__main__":
    {"z0": z0}[sys.argv[1]]()
