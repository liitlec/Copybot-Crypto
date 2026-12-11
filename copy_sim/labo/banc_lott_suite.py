"""Lot T, suite prévue au contrat (banc_lott.py) :
 T8 COMBINAISON : variantes adoptées, la meilleure médiane de chaque piste, ensemble. Adoptées au lot T :
    T1 -> T1_x25_N4 (T1_x25_N4P identique : aucun panier de plus de 2 positions à 4 h sans +0,25 ATR) ;
    T5 -> T5_R12_LES_DEUX_q40 ; T3, T6 : aucune. Donc T8 = sortie au temps 4 h / 0,25 ATR + jeu R12 + q = 0,4.
    Rapporté aussi (information, pas une variante du contrat) : T8b = sortie au temps + R12 + q = 1/3 (= v8 + T1).
    Mêmes tirages (2 000 parcours, graine du lot), même rejeu, spread doublé. Jugée contre V7 avec la règle des
    réglages (médiane >= V7, arrêt <= V7, réserve >= V7, spread doublé >= V7) : ses deux morceaux ont déjà passé
    chacun leur test ; pas de nouveau placebo.
 REJEU RÉEL 26/11 -> 04/12 (descriptif) : paniers V7 et variantes T1_x25_N4, T3_A0, T3_AM, T6_W3, T6_N3 sur les bougies
    M5 du courtier (xau_m5_dec), heures de Paris (serveur - 1 h).
Usage : python3 banc_lott_suite.py
"""
import os, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_lott as LT, banc_lots as S
M, G, LL = LT.M, LT.G, LT.LL
ICI = os.path.dirname(os.path.abspath(__file__))


def t8():
    d, k = G.jeu_m5(); k.pop("bars_h")
    C1 = LL.courtes([])
    P1 = LT.simule_t(d, **k)
    sem0, w0 = M.par_semaine(P1, C1); B = M.tirages(len(sem0), 2000)
    def aligne(s_, w_):
        if w_ != w0:
            s_ = [[] for _ in range(w_ - w0)] + s_ if w_ > w0 else s_[w0 - w_:]
        return s_[:len(sem0)] + [[] for _ in range(len(sem0) - len(s_))]
    eng = dict(tps=(4, 0.25, None))
    Pa, Pb = LT.simule_t(d, **k, **eng), LT.simule_t(d, mult=2.0, **k, **eng)
    CS1, CS2 = S.courtes_s(), S.courtes_s(mult=2.0)
    VS1, VS2 = S.variantes(CS1, Pa), S.variantes(CS2, Pb, mult=2.0)
    L = []
    for nom, q in (("T8_T1x25N4_R12_q40", 0.4), ("T8b_T1x25N4_R12_q33", 1 / 3)):
        Ca, Cb = VS1["R12_LES_DEUX"][0], VS2["R12_LES_DEUX"][0]
        arg = dict(LT.V7, **VS1["R12_LES_DEUX"][1], q=q)
        sa, wa = M.par_semaine(Pa, Ca); sb, wb = M.par_semaine(Pb, Cb)
        mc = M.mc_par(aligne(sa, wa), Pa, B, **arg)
        x1 = M.rejeu(sa, Pa, wa, **arg); x2 = M.rejeu(sb, Pb, wb, **arg)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        L.append(dict(variante=nom, total=hp["total"], g_creux=hp["g_creux"], sharpe=hp["sharpe"], res_total=hr["total"],
                      res_g_creux=hr["g_creux"], total_x2=h2["total"], p_arret=mc.arret.mean(),
                      mediane=mc.final.median(), p10=mc.final.quantile(0.1), fermes_regle=Pa.attrs.get("nferme", 0)))
        print(L[-1], flush=True)
    T = pd.DataFrame(L).set_index("variante")
    r0 = pd.read_csv(os.path.join(ICI, "donnees", "lott.csv"), index_col=0).loc["V7"]
    T["adoptee"] = (T.mediane >= r0.mediane) & (T.p_arret <= r0.p_arret) & (T.res_total >= r0.res_total) \
                   & (T.total_x2 >= r0.total_x2)
    return T


def reels():
    d = G.BR.charge("xau_m5_dec"); k = dict(span=576, heures=G.BR.H_M5, debut=600)
    P0 = LT.simule_t(d, **k)
    vs = {"V7": (dict(), None), "T1_x25_N4": (dict(tps=(4, 0.25, None)), None),
          "T6_W3": (dict(vendredi=3), None), "T6_N3": (dict(annonce=("N3", LT.annonces())), None),
          "T3_A0": (dict(), {i for i in range(len(P0)) if P0.s.iloc[i] < 0}),
          "T3_AM": (dict(), set(LT.am_coupes(P0, d)))}
    out = []
    for v, (eng, coupes) in vs.items():
        P = LT.simule_t(d, **k, **eng) if eng else P0
        for i, r in enumerate(P.itertuples()):
            j0, j1 = pd.to_datetime(r.t0, unit="s"), pd.to_datetime(r.t1, unit="s")
            if j1 < pd.Timestamp("2026-11-26") and j0 < pd.Timestamp("2026-11-26"):
                continue
            out.append(dict(variante=v, ouvert=j0 - pd.Timedelta(hours=1), sens=r.s, positions=r.npos,
                            ferme=j1 - pd.Timedelta(hours=1), R=round(r.g, 2),
                            saute=bool(coupes is not None and i in coupes)))
    T = pd.DataFrame(out)
    T["R_compte"] = np.where(T.saute, 0.0, T.R)
    return T


if __name__ == "__main__":
    pd.set_option("display.width", 300); pd.set_option("display.max_columns", 30)
    R = reels(); R.to_csv(os.path.join(ICI, "donnees", "lott_paniers_reels.csv"), index=False)
    print("heures de Paris"); print(R.to_string(index=False))
    print(R.groupby("variante").R_compte.agg(["count", "sum"]).round(2))
    T = t8(); T.to_csv(os.path.join(ICI, "donnees", "lott_t8.csv"))
    print(T.round(3).to_string())
