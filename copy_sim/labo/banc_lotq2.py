"""Banc « Ajout au lot Q » (PRIORITES 04/12 21 h 50, Baptiste : « je ne veux pas fermer à 0 dans ces cas-là ») :
plancher au-dessus du point mort, seul puis combiné au meilleur plafond du lot Q.
CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL DE CES VARIANTES (écrit avant d'avoir lu le tableau du lot Q).

CADRE : celui des lots M, P et Q (banc_lotm_astra.py, banc_lotq.py) : or M5 06/08/2025 -> 11/11/2026, 20 000 USC, base
v3 0,05, règles courtes, garde-fou −5 %/jour, arrêt −34 % (equity flottante horaire), 2 000 parcours de 12 mois
(mêmes tirages), rejeu principal (-> 31/08/2026) + réserve, spread réel puis doublé.
RÉFÉRENCE = V7 (robot réel) : budget 1/3 + renfort réduit plafonné à la base (B33), point mort dès 4 positions.
VARIANTES (6) :
  F10, F15, F20 : dès 4 positions (pyramide virtuelle), plancher = prix moyen + spread + 0,10 / 0,15 / 0,20 ATR
                  (au-dessous en vente) au lieu de prix moyen + spread (le plus protecteur avec la sortie v4 s'applique ;
                  moteur du lot M, plancher=("F", k)) ;
  F10Q, F15Q, F20Q : la même chose + le MEILLEUR plafond du lot Q, choisi ainsi (règle fixée avant lecture) : parmi
                  les 8 plafonds du lot Q, celui à la plus haute equity médiane parmi ceux dont P(arrêt) <= V7 ; s'il n'y
                  en a aucun, celui à la plus haute médiane. Mécanique de banc_lotq (extrême de chaque bougie M5).
MESURES : P(arrêt), médiane, 10e centile (écarts à V7, IC 90 %) ; rejeu : total, gain÷pire baisse, Sharpe (principal),
  total et gain÷pire baisse (réserve), total au spread doublé ; GRANDS PANIERS COUPÉS TROP TÔT = paniers V7 >= +5 R
  (moteur, principal) que la variante finit à moins de la moitié (coupés par le plafond comptés comme coupés trop tôt) ;
  paniers V7 de >= 4 positions finis entre −0,25 et +0,25 R (« sortis à 0 ») et ce que la variante en fait.
PLACEBOS (Holm sur les 6) :
  F : signes des différences appariées de gain (R, paniers de même ouverture, principal) tirés au hasard, 2 000 tirages
      (comme le lot M plancher) ; p = part des sommes >= réelle.
  FQ : celui du lot Q sur le moteur F correspondant (fermetures totales à des marques horaires tirées au hasard, même
      fréquence que les coupes réelles, 100 tirages de 400 parcours, statistique = equity médiane, graine 0412).
ADOPTION (même jugement que le lot Q) : médiane >= V7 ET P(arrêt) <= V7 ET p Holm < 0,05.
PANIERS RÉELS (descriptif) : 27/11 (0,02 @ 3 563,54 / 0,04 @ 3 598,58 / 0,06 @ 3 648,08 / 0,08 @ 3 677,30, ATR 110,19)
  et 04/12 (0,04 @ 3 707,32 / 0,08 @ 3 739,43 / 0,04 @ 3 766,43 / 0,04 @ 3 788,90, ATR 109,62 = 73,08 / 0,6667,
  spread 0,41) : niveau du plancher pour chaque k et gain gardé si le prix y redescend (prix moyen réel des jambes).
Si une variante est adoptée : préparer la v8 réelle SANS la publier ; accord écrit de Baptiste avant publication.
Usage : python3 banc_lotq2.py
"""
import os, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_loth as H, banc_lotg as G, banc_lotl as LL
import banc_lotm_astra as M
import banc_lotq as Q

ICI = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(M.GRAINE + 412)
KS = {"F10": 0.10, "F15": 0.15, "F20": 0.20}


def meilleur_q():
    T = pd.read_csv(os.path.join(ICI, "donnees", "lotq.csv"), index_col=0)
    a0 = T.loc["V7", "p_arret"]; c = T.loc[Q.HUIT]
    ok = c[c.p_arret <= a0]
    nom = (ok if len(ok) else c).mediane.idxmax()
    return nom, Q.CONF[nom]


def etude(n_mc=2000, n_plac=2000, n_qp=100, n_b=400):
    t0 = time.time()
    qn, qkw = meilleur_q(); print("meilleur plafond du lot Q :", qn, qkw, flush=True)
    d, k = G.jeu_m5(); k.pop("bars_h")
    C1, C2 = LL.courtes([]), LL.courtes([], mult=2.0)
    E1 = {"V7": M.simule(d, creux=True, **k)[0]}; E2 = {"V7": M.simule(d, mult=2.0, creux=True, **k)[0]}
    for v, kk in KS.items():
        E1[v] = M.simule(d, creux=True, plancher=("F", kk), **k)[0]
        E2[v] = M.simule(d, mult=2.0, creux=True, plancher=("F", kk), **k)[0]
    CONF = {"V7": ("V7", {})}
    for v in KS:
        CONF[v] = (v, {})
    for v in KS:
        CONF[v + "Q"] = (v, qkw)
    S1 = {v: M.par_semaine(E1[v], C1) for v in E1}; S2 = {v: M.par_semaine(E2[v], C2) for v in E2}
    B = M.tirages(len(S1["V7"][0]), n_mc)
    princ = lambda P: P[P.d1 <= M.FIN]
    ref = E1["V7"]; pr0 = princ(ref)
    grands = pr0[pr0.g >= 5]; zero = pr0[(pr0.npos >= 4) & (pr0.g.abs() <= 0.25)]
    L, MC = [], {}
    for v, (eng, kw0) in CONF.items():
        kw = dict(Q.V7, **kw0); P = E1[eng]; sem, w0 = S1[eng]
        MC[v] = M.mc_par(sem, P, B, **kw)
        x1 = M.rejeu(sem, P, w0, **kw); x2 = M.rejeu(S2[eng][0], E2[eng], S2[eng][1], **kw)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        cp = []; M.chemin(sem, list(range(len(sem))), P, arret=False, coupes=cp, **kw)
        g = P.assign(g=P.g.where(~P.index.isin(cp), -np.inf))      # coupé par le plafond = coupé trop tôt
        gi = princ(g).set_index("t0").g
        row = dict(variante=v, total=hp["total"], g_creux=hp["g_creux"], sharpe=hp["sharpe"], res_total=hr["total"],
                   res_g_creux=hr["g_creux"], total_x2=h2["total"], coupes_rejeu=len(cp),
                   grands_coupes="%d/%d" % ((gi.reindex(grands.t0).fillna(-np.inf) < 0.5 * grands.g.values).sum(), len(grands)),
                   zero_n=len(zero), zero_v7_R=zero.g.mean(),
                   zero_var_R=princ(P).set_index("t0").g.reindex(zero.t0).mean())
        if v in KS:
            m = pr0.merge(princ(P), on="t0", suffixes=("_r", "_v")); dif = (m.g_v - m.g_r).values
            row["placebo_p"] = float((np.array([(dif * rng.choice((-1, 1), len(dif))).sum() for _ in range(n_plac)])
                                      >= dif.sum()).mean())
        elif v != "V7":
            Bp = B[:n_b]; R4 = M.mc_par(sem, P, Bp, **kw); reel = np.median(R4.final)
            pq = R4.coupes.sum() / max(R4.marques.sum(), 1)
            st = [np.median(M.mc_par(sem, P, Bp, graine=Q.GQ + 500 * (i + 1), plafond_hasard=pq, **kw).final)
                  for i in range(n_qp)]
            row.update(placebo_p=float((np.array(st) >= reel).mean()), med_400=reel, p_marque=pq)
        L.append(row); print(v, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L).set_index("variante")
    a0, f0 = MC["V7"].arret.values.astype(float), MC["V7"].final.values
    for v in CONF:
        a, fv = MC[v].arret.values.astype(float), MC[v].final.values
        T.loc[v, "p_arret"] = a.mean(); T.loc[v, "d_arret"] = "%+.3f [%.3f ; %.3f]" % M.ic(a0, a, np.mean)
        T.loc[v, "mediane"] = np.median(fv); T.loc[v, "d_med"] = "%+.0f [%.0f ; %.0f]" % M.ic(f0, fv, np.median)
        T.loc[v, "p10"] = np.quantile(fv, 0.1)
    six = [v for v in CONF if v != "V7"]
    T.loc[six, "p_holm"] = H.holm(T.loc[six, "placebo_p"].values)
    r0 = T.loc["V7"]
    T["adoptee"] = [bool(v in six and r.mediane >= r0.mediane and r.p_arret <= r0.p_arret and r.p_holm < 0.05)
                    for v, r in T.iterrows()]
    T["plafond_q"] = qn
    return T


def paniers_reels():
    out = []
    for nom, l, p, A, sp in (("27/11", [0.02, 0.04, 0.06, 0.08], [3563.54, 3598.58, 3648.08, 3677.30], 110.19, 0.20),
                             ("04/12", [0.04, 0.08, 0.04, 0.04], [3707.32, 3739.43, 3766.43, 3788.90], 73.08 / 0.6667, 0.41)):
        l, p = np.array(l), np.array(p); moy = (l * p).sum() / l.sum()
        for kk in (0.0, 0.10, 0.15, 0.20):
            niv = moy + sp + kk * A
            out.append(dict(panier=nom, k_ATR=kk, plancher=round(niv, 2), gain_USC=round(float((l * 100 * (niv - p)).sum()), 1)))
    return pd.DataFrame(out)


if __name__ == "__main__":
    pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
    print(paniers_reels().to_string(index=False), flush=True)
    T = etude(); T.to_csv(os.path.join(ICI, "donnees", "lotq2.csv"))
    print(T.round(3).to_string())
