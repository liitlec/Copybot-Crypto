"""Banc Lot U (PRIORITES 05/12 12 h 30, demande écrite de Baptiste : « quand on se rapproche du temps, on attend que
ce soit en positif, même un peu, et on coupe »). CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL.

CADRE : celui des lots S/T (banc_lotm_astra) : or M5 06/08/2025 -> 11/11/2026, 20 000 USC, garde-fou −5 %/jour,
arrêt −34 %, 2 000 parcours de 12 mois (mêmes tirages que le lot T), rejeu principal (-> 31/08/2026) + réserve
(01/09 -> 11/11/2026), spread doublé. RÉFÉRENCE = V9 (robot réel publié) : bt_or_plus v4 + sortie au temps T1 (à 4 h,
panier fermé à la clôture M5 si meilleur prix - 1re entrée < 0,25 ATR jour) + règles courtes R12 + budget 1/3.
Toutes les décisions se prennent à la clôture d'une bougie M5 (comme le robot). « net » = gain moyen par unité de
mise si l'on fermait à cette clôture (spread compris) ; « >= 0 net » = net >= 0 ; « +0,05 ATR » = net >= 0,05 ATR jour.
« prog » = meilleur prix (bougie en cours comprise) - 1re entrée. Un panier « candidat » est un panier qui échoue (ou
risque d'échouer) au test des 4 h.
VARIANTES (15) :
 U1_3h / U1_3h30 FENÊTRE AVANT : de 3 h (3 h 30) à 4 h, si prog < 0,25 ATR et net >= 0 -> fermé ; à 4 h, test V9
   (fermé si meilleur - 1re entrée < 0,25 ATR, quoi qu'il arrive).
 U2_{1,2,4}h_{s0,s05}_{G,F} ATTENTE APRÈS : à 4 h, si le panier échoue au test V9 : fermé tout de suite s'il est
   >= seuil (s0 : 0 net ; s05 : +0,05 ATR), sinon on attend 1 / 2 / 4 h : fermé dès qu'il est >= seuil ; à la fin de
   l'attente, fermé quoi qu'il arrive ; stop et renforts inchangés. G : s'il atteint prog >= 0,25 ATR pendant
   l'attente (vérifié avant le seuil), il est gardé (plus de sortie au temps) ; F : pas de cas à part.
 U3 SEUIL POSITIF : à 4 h, s'il échoue au test V9 : fermé seulement s'il est >= 0 net ; sinon gardé (stop suiveur).
MESURES : P(arrêt), médiane, 10e centile (écarts à V9, IC 90 %) ; rejeu principal total, réserve, spread doublé ;
  paniers candidats : part finie à >= 0 (gain du panier, toute sortie) et perte moyenne (R) des autres ; nombre de
  fermetures « en positif ».
PLACEBO (graine 0512, 200 tirages, statistique = total du rejeu principal, argent V9) : même règle, mêmes fenêtres et
  mêmes fermetures obligées, mais la condition « >= seuil » est remplacée par un tirage au hasard à chaque bougie, de
  probabilité calibrée pour donner le même nombre de fermetures « en positif » ; p = part des placebos >= réel ;
  Holm sur les 15.
ADOPTION : médiane >= V9 ET P(arrêt) <= V9 ET p Holm < 0,05 ; rapportés : réserve, spread doublé, 10e centile.
REJEU RÉEL 26/11 -> 04/12 (descriptif) : paniers V9 et variantes sur les bougies M5 du courtier (mt5/donnees/
  xau_m5_rejeu) ; si une variante est adoptée, aussi rejeu_reel.py (vrai code du robot) avec la v10.
Si une variante est adoptée : préparer la v10 réelle SANS la publier (la meilleure médiane des adoptées).
Usage : python3 banc_lotu.py
"""
import os, time, pickle, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_lott as LT, banc_lots as S
M, G, LL, H = LT.M, LT.G, LT.LL, LT.H
ICI = os.path.dirname(os.path.abspath(__file__))
GU = 5122026 + 21
TPS = (4, 0.25, None)


def variantes():
    V = {"V9": {"mode": "avant", "debut": 4.0}}           # fenêtre vide : identique à V9 (vérifié)
    for d_ in (3.0, 3.5):
        V["U1_%s" % ("3h" if d_ == 3.0 else "3h30")] = {"mode": "avant", "debut": d_, "seuil": 0.0}
    for h in (1, 2, 4):
        for sv, sn in ((0.0, "s0"), (0.05, "s05")):
            for gd in (True, False):
                V["U2_%dh_%s_%s" % (h, sn, "G" if gd else "F")] = {"mode": "apres", "attente": h, "seuil": sv, "garde": gd}
    V["U3"] = {"mode": "positif", "seuil": 0.0}
    return V


_W = {}


def _total(P):
    W = _W
    sem, w0 = M.par_semaine(P, W["C"])
    return M.mes_eq(M.rejeu(sem, P, w0, **W["arg"])[:M.FIN])["total"]


def _plac(a):
    nom, pu, i = a
    W = _W
    P = LT.simule_t(W["d"], tps=TPS, u=W["V"][nom], u_p=pu, graine=GU + 1000 * i, **W["k"])
    return _total(P)


def _npos(P):
    return int((P.raison == "u_pos").sum())


def calibre(d, k, u, cible):
    p = 0.02
    for j in range(8):
        n = _npos(LT.simule_t(d, tps=TPS, u=u, u_p=p, graine=GU, **k))
        p = min(0.95, p * max(cible, 0.5) / max(n, 0.5))
    return p


def cand(P):
    c = P[P.cand]
    return dict(candidats=len(c), part_pos=float((c.g >= 0).mean()) if len(c) else np.nan,
                perte_moy_R=float(c.g[c.g < 0].mean()) if (c.g < 0).any() else 0.0,
                fermes_pos=_npos(P), fermes_fin=int((P.raison == "u_fin").sum()), fermes_temps=int((P.raison == "temps").sum()))


def etude(n_mc=2000, n_plac=200):
    import multiprocessing as mp_
    t0 = time.time()
    d, k = G.jeu_m5(); k.pop("bars_h")
    C1 = LL.courtes([])
    P1v7 = LT.simule_t(d, **k)
    sem0, w0 = M.par_semaine(P1v7, C1); B = M.tirages(len(sem0), n_mc)
    CS1, CS2 = S.courtes_s(), S.courtes_s(mult=2.0)
    VS1, VS2 = S.variantes(CS1, P1v7), S.variantes(CS2, P1v7, mult=2.0)
    Ca, Cb = VS1["R12_LES_DEUX"][0], VS2["R12_LES_DEUX"][0]
    arg = dict(LT.V7, **VS1["R12_LES_DEUX"][1], q=1 / 3)
    def aligne(s_, w_):
        if w_ != w0:
            s_ = [[] for _ in range(w_ - w0)] + s_ if w_ > w0 else s_[w0 - w_:]
        return s_[:len(sem0)] + [[] for _ in range(len(sem0) - len(s_))]
    V = variantes()
    # contrôle : V9 par le chemin u == V9 du lot T (u=None)
    Pa = LT.simule_t(d, tps=TPS, **k); Pb = LT.simule_t(d, tps=TPS, u=V["V9"], **k)
    assert len(Pa) == len(Pb) and np.allclose(Pa.usd.values, Pb.usd.values), "V9 par u différent du lot T"
    _W.update(d=d, k=k, V=V, C=Ca, arg=arg)
    SV = os.environ.get("LOTU_SAUVE", os.path.join(ICI, "donnees", "lotu_reprise")); os.makedirs(SV, exist_ok=True)
    L, MC = [], {}
    for nom, u in V.items():
        fp = os.path.join(SV, nom + ".pkl")
        if os.path.exists(fp):
            row, MC[nom] = pickle.load(open(fp, "rb")); L.append(row); continue
        P1 = LT.simule_t(d, tps=TPS, u=u, **k); P2 = LT.simule_t(d, tps=TPS, u=u, mult=2.0, **k)
        sa, wa = M.par_semaine(P1, Ca); sb, wb = M.par_semaine(P2, Cb)
        MC[nom] = M.mc_par(aligne(sa, wa), P1, B, **arg)
        x1 = M.rejeu(sa, P1, wa, **arg); x2 = M.rejeu(sb, P2, wb, **arg)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        row = dict(variante=nom, total=hp["total"], g_creux=hp["g_creux"], sharpe=hp["sharpe"], res_total=hr["total"],
                   total_x2=h2["total"], paniers=len(P1), **cand(P1[P1.t1 <= pd.Timestamp(M.FIN).timestamp()]))
        if nom != "V9":
            pu = calibre(d, k, u, row["fermes_pos"])
            with mp_.get_context("fork").Pool(4) as pool:
                st = pool.map(_plac, [(nom, pu, i) for i in range(n_plac)])
            row.update(placebo_p=float((np.array(st) >= hp["total"]).mean()), placebo_med=float(np.median(st)), u_p=pu)
        pickle.dump((row, MC[nom]), open(fp, "wb"))
        L.append(row); print(nom, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L).set_index("variante")
    a0, f0 = MC["V9"].arret.values.astype(float), MC["V9"].final.values
    for v in V:
        a, fv = MC[v].arret.values.astype(float), MC[v].final.values
        T.loc[v, "p_arret"] = a.mean(); T.loc[v, "d_arret"] = "%+.3f [%.3f ; %.3f]" % M.ic(a0, a, np.mean)
        T.loc[v, "mediane"] = np.median(fv); T.loc[v, "d_med"] = "%+.0f [%.0f ; %.0f]" % M.ic(f0, fv, np.median)
        T.loc[v, "p10"] = np.quantile(fv, 0.1)
    te = [v for v in V if v != "V9"]
    T.loc[te, "p_holm"] = H.holm(T.loc[te, "placebo_p"].values)
    r0 = T.loc["V9"]
    T["adoptee"] = [bool(v in te and r.mediane >= r0.mediane and r.p_arret <= r0.p_arret and r.p_holm < 0.05)
                    for v, r in T.iterrows()]
    return T


def reels():
    """Paniers du 26/11 au 04/12 sur les bougies M5 du courtier (descriptif)."""
    import rejeu_reel as RR
    d = RR.charge("xau_m5_rejeu")
    d["sp"] = d["spread_points"] * 0.01
    k = dict(span=576, heures=G.BR.H_M5, debut=600)
    out = []
    for nom, u in variantes().items():
        P = LT.simule_t(d, tps=TPS, u=u, **k)
        for r in P.itertuples():
            j0, j1 = pd.to_datetime(r.t0, unit="s"), pd.to_datetime(r.t1, unit="s")
            if j1 < pd.Timestamp("2026-11-26") and j0 < pd.Timestamp("2026-11-26"):
                continue
            out.append(dict(variante=nom, ouvert=j0 - pd.Timedelta(hours=1), sens=r.s, positions=r.npos,
                            ferme=j1 - pd.Timedelta(hours=1), R=round(r.g, 2), raison=r.raison))
    return pd.DataFrame(out)


if __name__ == "__main__":
    pd.set_option("display.width", 360); pd.set_option("display.max_columns", 40)
    R = reels(); R.to_csv(os.path.join(ICI, "donnees", "lotu_paniers_reels.csv"), index=False)
    print(R.groupby("variante").R.agg(["count", "sum"]).round(2))
    T = etude(); T.to_csv(os.path.join(ICI, "donnees", "lotu.csv"))
    print(T.round(3).to_string())
