"""Banc Lot V (PRIORITES 11/12 8 h 30, demande écrite de Baptiste : « tirer plus des grandes tendances » ; cas réel :
panier vendeur du 10-11/12 à +1 250 USC latents dont le 3e renfort a été sauté par le budget). CONTRAT FIGÉ ET POUSSÉ
AVANT TOUT CALCUL.

CADRE : celui des lots T/U (banc_lotm_astra) : or M5 06/08/2025 -> 11/11/2026, 20 000 USC, garde-fou −5 %/jour,
arrêt −34 %, 2 000 parcours de 12 mois (mêmes tirages), rejeu principal (-> 31/08/2026) + réserve (01/09 ->
11/11/2026), spread doublé. RÉFÉRENCES : V9 (robot réel publié : bt_or_plus v4 + sortie au temps 4 h / 0,25 ATR +
règles courtes R12 + budget q = 1/3, renfort réduit plafonné à la base) et V9_q40 (même chose, q = 0,4).
Budget (rappel) : recul jusqu'aux stops de secours de toutes les jambes + l'ordre <= q x (valeur − 0,66 x plus haut).
VARIANTES :
 RÉGLAGES (pas de placebo ; adoption : médiane >= V9 ET arrêt <= V9 ET réserve >= V9 ET spread doublé >= V9) :
  V1 ARGENT DE LA MAISON : dans le budget, le risque d'un panier ouvert = max(0, − gain du panier s'il finissait à son
     stop de secours) (ce qui le ferait finir sous son équilibre) au lieu du recul depuis le prix actuel ; un panier
     sécurisé compte 0. L'ordre nouveau compte comme avant.
  V2_0 / V2_05 RENFORT FINANCÉ PAR LE GAIN : un renfort refusé par le budget V9 est pris EN ENTIER (taille de la
     pyramide) si le panier, renfort compris, finit encore >= 0 (V2_05 : >= +0,5 R, R = base x 0,6667 ATR jour) à son
     stop de secours ; sinon règle V9 (réduit au plus gros volume admissible <= base, ou sauté).
  V1V2_0 : V1 + V2_0.
 ENCAISSER (placebo + Holm sur 5 ; adoption : médiane >= V9 ET arrêt <= V9 ET p Holm < 0,05) :
  V3_3R / V3_4R / V3_6R : panier entier fermé dès +k R latents (k x 0,6667 ATR jour de gain sur la mise de base,
     pyramide comprise), au niveau exact touché dans la bougie ;
  V3_5P / V3_7P : dès +5 % / +7 % du solde, traduit en R avec la base nominale (0,05 lot x solde / 20 000) :
     k = X x 6 000 / ATR jour ; puis reprise normale aux heures fixes.
  PLACEBO (graine 0512, 200 tirages, statistique = total du rejeu principal, argent V9) : même nombre de paniers
     fermés au hasard (probabilité par bougie calibrée) parmi les paniers à >= +1 R latent, à la clôture.
MESURES : P(arrêt), médiane, 10e centile (écarts à V9, IC 90 %) ; rejeu : total, gain÷pire baisse ; réserve ; spread
  doublé ; renforts réduits / sautés / financés par le gain (moyenne par parcours) ; paniers encaissés.
REJEU RÉEL 26/11 -> 11/12 (descriptif) : paniers bt_or_plus V9 et variantes sur les bougies M5 du courtier
  (mt5/donnees/xau_m5_v), sans les règles courtes, argent V9 depuis 20 000 USC, décisions du budget par renfort
  (pris / réduit / sauté / financé), en particulier le vendeur du 10-11/12.
Si une variante est adoptée : préparer la v10 réelle SANS la publier (la meilleure médiane des adoptées).
Usage : python3 banc_lotv.py
"""
import os, time, pickle, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_lott as LT, banc_lots as S
M, G, LL, H = LT.M, LT.G, LT.LL, LT.H
ICI = os.path.dirname(os.path.abspath(__file__))
GV = 5122026 + 31
TPS = (4, 0.25, None)


def configs():
    K = {"V9": dict(fam="ref", eng={}, arg={}), "V9_q40": dict(fam="ref", eng={}, arg=dict(q=0.4)),
         "V1": dict(fam="reglage", eng={}, arg=dict(maison=True)),
         "V2_0": dict(fam="reglage", eng={}, arg=dict(renf_gain=0.0)),
         "V2_05": dict(fam="reglage", eng={}, arg=dict(renf_gain=0.5)),
         "V1V2_0": dict(fam="reglage", eng={}, arg=dict(maison=True, renf_gain=0.0))}
    for k in (3, 4, 6):
        K["V3_%dR" % k] = dict(fam="V3", eng=dict(encaisse=("R", float(k))), arg={})
    for x in (5, 7):
        K["V3_%dP" % x] = dict(fam="V3", eng=dict(encaisse=("pct", x / 100.0)), arg={})
    return K


_W = {}


def _total(P):
    W = _W
    sem, w0 = M.par_semaine(P, W["C"])
    return M.mes_eq(M.rejeu(sem, P, w0, **W["arg"])[:M.FIN])["total"]


def _plac(a):
    pe, i = a
    W = _W
    return _total(LT.simule_t(W["d"], tps=TPS, enc_p=pe, graine=GV + 1000 * i, **W["k"]))


def calibre(d, k, cible):
    p = 0.01
    for _ in range(8):
        n = int((LT.simule_t(d, tps=TPS, enc_p=p, graine=GV, **k).raison == "encaisse").sum())
        p = min(0.95, p * max(cible, 0.5) / max(n, 0.5))
    return p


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
    arg9 = dict(LT.V7, **VS1["R12_LES_DEUX"][1], q=1 / 3)
    def aligne(s_, w_):
        if w_ != w0:
            s_ = [[] for _ in range(w_ - w0)] + s_ if w_ > w0 else s_[w0 - w_:]
        return s_[:len(sem0)] + [[] for _ in range(len(sem0) - len(s_))]
    K = configs()
    _W.update(d=d, k=k, C=Ca, arg=arg9)
    SV = os.environ.get("LOTV_SAUVE", os.path.join(ICI, "donnees", "lotv_reprise")); os.makedirs(SV, exist_ok=True)
    L, MC = [], {}
    for nom, cf in K.items():
        fp = os.path.join(SV, nom + ".pkl")
        if os.path.exists(fp):
            row, MC[nom] = pickle.load(open(fp, "rb")); L.append(row); continue
        P1 = LT.simule_t(d, tps=TPS, **k, **cf["eng"]); P2 = LT.simule_t(d, tps=TPS, mult=2.0, **k, **cf["eng"])
        arg = dict(arg9, **cf["arg"])
        sa, wa = M.par_semaine(P1, Ca); sb, wb = M.par_semaine(P2, Cb)
        MC[nom] = M.mc_par(aligne(sa, wa), P1, B, **arg)
        x1 = M.rejeu(sa, P1, wa, **arg); x2 = M.rejeu(sb, P2, wb, **arg)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        mc = MC[nom]
        row = dict(variante=nom, famille=cf["fam"], total=hp["total"], g_creux=hp["g_creux"], sharpe=hp["sharpe"],
                   res_total=hr["total"], total_x2=h2["total"], paniers=len(P1),
                   encaisses=int((P1.raison == "encaisse").sum()),
                   renf_reduits=mc.reduit_renfort.mean(), renf_sautes=mc.saut.mean(),
                   renf_finances=mc["renf_gain"].fillna(0).mean() if "renf_gain" in mc else 0.0)
        if cf["fam"] == "V3":
            pe = calibre(d, k, row["encaisses"])
            with mp_.get_context("fork").Pool(4) as pool:
                st = pool.map(_plac, [(pe, i) for i in range(n_plac)])
            row.update(placebo_p=float((np.array(st) >= hp["total"]).mean()), placebo_med=float(np.median(st)), enc_p=pe)
        pickle.dump((row, MC[nom]), open(fp, "wb"))
        L.append(row); print(nom, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L).set_index("variante")
    a0, f0 = MC["V9"].arret.values.astype(float), MC["V9"].final.values
    for v in K:
        a, fv = MC[v].arret.values.astype(float), MC[v].final.values
        T.loc[v, "p_arret"] = a.mean(); T.loc[v, "d_arret"] = "%+.3f [%.3f ; %.3f]" % M.ic(a0, a, np.mean)
        T.loc[v, "mediane"] = np.median(fv); T.loc[v, "d_med"] = "%+.0f [%.0f ; %.0f]" % M.ic(f0, fv, np.median)
        T.loc[v, "p10"] = np.quantile(fv, 0.1)
    v3 = [v for v in K if K[v]["fam"] == "V3"]
    T.loc[v3, "p_holm"] = H.holm(T.loc[v3, "placebo_p"].values)
    r0 = T.loc["V9"]
    def adopte(v, r):
        fam = K[v]["fam"]
        if fam == "ref":
            return False
        base = r.mediane >= r0.mediane and r.p_arret <= r0.p_arret
        if fam == "reglage":
            return bool(base and r.res_total >= r0.res_total and r.total_x2 >= r0.total_x2)
        return bool(base and r.p_holm < 0.05)
    T["adoptee"] = [adopte(v, r) for v, r in T.iterrows()]
    return T


def reels():
    """Paniers bt_or_plus du 26/11 au 11/12 sur les bougies M5 du courtier, argent V9 et variantes (sans courtes)."""
    import rejeu_reel as RR
    d = RR.charge("xau_m5_v"); d["sp"] = d["spread_points"] * 0.01
    k = dict(span=576, heures=G.BR.H_M5, debut=600)
    vide = pd.DataFrame(columns=["t", "g"])
    t26 = pd.Timestamp("2026-11-26").timestamp()
    L, D = [], []
    for nom, cf in configs().items():
        P = LT.simule_t(d, tps=TPS, **k, **cf["eng"])
        P = P[P.t1 >= t26].reset_index(drop=True)
        sem, w0 = M.par_semaine(P, vide)
        cpt = []
        r = M.chemin(sem, list(range(len(sem))), P, arret=False, compte=cpt, **dict(dict(LT.V7, q=1 / 3), **cf["arg"]))
        for rang, h, quoi, prevu, pris, kk in cpt:
            D.append(dict(variante=nom, panier=int(kk), ouvert=pd.to_datetime(P.t0.iloc[kk], unit="s") - pd.Timedelta(hours=1),
                          sens=int(P.s.iloc[kk]), rang=int(rang), decision=quoi, lots_prevus=prevu, lots_pris=pris))
        L.append(dict(variante=nom, final=r["final"], paniers=len(P), R=round(P.g.sum(), 2)))
    return pd.DataFrame(L), pd.DataFrame(D)


if __name__ == "__main__":
    pd.set_option("display.width", 360); pd.set_option("display.max_columns", 40)
    if os.path.exists(os.path.join(ICI, "mt5", "donnees", "xau_m5_v.csv.gz")):
        R, D = reels()
        R.to_csv(os.path.join(ICI, "donnees", "lotv_reels.csv"), index=False)
        D.to_csv(os.path.join(ICI, "donnees", "lotv_reels_decisions.csv"), index=False)
        print(R.to_string()); print(D[D.ouvert >= pd.Timestamp("2026-12-09")].to_string())
    T = etude(); T.to_csv(os.path.join(ICI, "donnees", "lotv.csv"))
    print(T.round(3).to_string())
