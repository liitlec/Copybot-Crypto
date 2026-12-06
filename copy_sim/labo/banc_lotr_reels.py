"""Lot R : rejeu descriptif des journées réelles du 27/11 et du 04/12 (bougies M5 du courtier, xau_m5_dec)."""
import numpy as np, pandas as pd, banc_lotg as G, banc_lotr as R
pd.set_option("display.width", 250)
d = G.BR.charge("xau_m5_dec"); k = dict(span=576, heures=G.BR.H_M5, debut=600)
LV, atr, jour = R.niveaux(d); N = R.Niv(LV, atr, jour); S = R.signaux(d, N, atr)
out = []
for v, (fam, x) in dict({"V7": ("V", {})}, **R.VARS).items():
    if fam == "B":
        continue
    if fam in ("V", "A"):
        P = R.simule_r(d, N=N, **k, **x)
    else:
        P = R.simule_r(d, go=S[x[0]], avec_heures=x[1], **k)
    for r in P.itertuples():
        j0 = pd.to_datetime(r.t0, unit="s")
        if j0.strftime("%m-%d") in ("11-27", "12-04") or pd.to_datetime(r.t1, unit="s").strftime("%m-%d") in ("11-27", "12-04"):
            out.append(dict(variante=v, ouvert=j0 - pd.Timedelta(hours=1), sens=r.s, prix=round(r.jambes[0][2], 2), positions=r.npos,
                            ferme=pd.to_datetime(r.t1, unit="s") - pd.Timedelta(hours=1), sortie=round(r.jambes[0][4], 2), R=round(r.g, 2)))
T = pd.DataFrame(out)
print("heures de Paris (serveur - 1 h)")
print(T.to_string(index=False))
T.to_csv("donnees/lotr_paniers_reels.csv", index=False)
# niveaux présents autour des paniers réels
for nom, t, px in (("27/11 12:00 Paris", "2026-11-27 13:00", 3677.3), ("04/12 17:50 Paris", "2026-12-04 18:50", 3766.4)):
    i = int(np.searchsorted(d.heure.values, pd.Timestamp(t).timestamp())) - 1
    v = np.sort(N.tous(i, px)); print(nom, "niveaux à ±60 $ :", [round(a, 1) for a in v if abs(a - px) <= 60], "ATR", round(atr[i], 2))
