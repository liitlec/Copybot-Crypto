"""Banc Lot W (PRIORITES 14/12 8 h 20, demande écrite de Baptiste) : les faux départs avec renfort. CONTRAT FIGÉ ET
POUSSÉ AVANT TOUT CALCUL (règles choisies avant de regarder le diagnostic et les résultats).

CADRE : lots T-V (banc_lotm_astra) : or M5 06/08/2025 -> 11/11/2026, 20 000 USC, garde-fou −5 %/jour, arrêt −34 %,
2 000 parcours de 12 mois (mêmes tirages), rejeu principal (-> 31/08/2026) + réserve (01/09 -> 11/11/2026), spread
doublé. RÉFÉRENCE = V10 (= V9 sans coupure : bt_or_plus v4 + sortie au temps 4 h / 0,25 ATR + R12 + budget 1/3).
1. DIAGNOSTIC (descriptif) : au 1er renfort de chaque panier qui en a un : âge (h), progrès max depuis la 1re entrée
   (ATR jour), heure serveur, amplitude du jour jusque-là / ATR 20 j, distance du prix à l'EMA 576 (ATR, dans le sens),
   pente de l'EMA 576 sur 1 h (ATR), nombre de renforts du panier. Groupes : FAUX DÉPART AVEC RENFORT (>= 2 positions,
   gain < 0) ; GRANDE TENDANCE (gain >= +3 R) ; autres. Historique (rejeu V10) et paniers réels 25/11 -> 14/12
   (journal du robot réel, bougies du courtier mt5/donnees/xau_m5_w).
2. RÈGLES (6, figées ici) — décisions à la clôture M5 ; « en attente » = le renfort n'est pas pris et son niveau reste
   le prochain (pris plus tard s'il est encore à moins de 0,5 pas du niveau, sinon sauté comme d'habitude) :
   W1_1h   : 1er renfort en attente tant que le panier a moins de 1 h ;
   W2_M15  : 1er renfort seulement à la clôture d'une bougie M15 (au-delà du niveau) ;
   W2_H1   : 1er renfort seulement à la clôture d'une bougie H1 (au-delà du niveau) ;
   W3_EMA  : tout renfort en attente tant que le prix est à moins de 0,5 ATR jour de l'EMA 576 (dans le sens) ;
   W4_8h   : 2e test au temps : à 8 h, panier fermé si meilleur prix − 1re entrée < 0,75 ATR jour ;
   W5_PM2  : dès 2 positions, si le progrès max a atteint 0,5 ATR jour, niveau de sortie jamais sous le prix moyen
             (spread compris) — point mort dès 2 positions.
3. JUGEMENT : P(arrêt), médiane, 10e centile (écarts à V10, IC 90 %) ; rejeu, réserve, spread doublé.
   PLACEBO (graine 0512, 200 tirages, statistique = total du rejeu principal, argent V10) : même mécanique, condition
   remplacée par un tirage au hasard calibré : W1-W3 : attente au hasard aux mêmes moments (1er renfort pour W1/W2,
   tous pour W3), même nombre total de renforts pris ; W4 : fermeture au hasard à 8 h, même nombre ; W5 : point mort
   à 2 positions activé au hasard, même nombre de paniers. Holm sur 6.
   ADOPTION : médiane >= V10 ET P(arrêt) <= V10 ET p Holm < 0,05 ET les 2 grandes tendances réelles (achat du 04/12,
   vente du 10-11/12) INTACTES au rejeu sur les bougies du courtier (même sortie, R au moins celui de V10 − 0,1 R) ;
   une tendance que le rejeu V10 ne reproduit pas (bougies démo différentes) est signalée, pas jugée.
Si une règle est adoptée : préparer la v11 réelle SANS la publier (meilleure médiane des adoptées).
Usage : python3 banc_lotw.py
"""
import os, time, json, pickle, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_lott as LT, banc_lots as S
M, G, LL, H = LT.M, LT.G, LT.LL, LT.H
ICI = os.path.dirname(os.path.abspath(__file__))
GW = 5122026 + 41
TPS = (4, 0.25, None)
REGLES = {"V10": None, "W1_1h": {"mode": "age", "h": 1.0}, "W2_M15": {"mode": "m15"}, "W2_H1": {"mode": "h1"},
          "W3_EMA": {"mode": "ema", "k": 0.5}, "W4_8h": {"mode": "test8", "h": 8, "x": 0.75},
          "W5_PM2": {"mode": "pm2", "mfe": 0.5}}


# ------------------------------------------------------------------------------------------------ diagnostic
def traits(d, P, span=576):
    """Caractéristiques au 1er renfort de chaque panier qui en a un."""
    t, c, hi, lo = (d[x].values for x in ("heure", "cloture", "haut", "bas"))
    ema = d["cloture"].ewm(span=span, min_periods=span).mean().values
    jour = t // 86400
    L = []
    for k, r in enumerate(P.itertuples()):
        if r.npos < 2:
            continue
        t0, t1 = r.jambes[0][1], r.jambes[1][1]
        i0, i1 = int(np.searchsorted(t, t0)), int(np.searchsorted(t, t1))
        s, A = r.s, r.A
        e0 = r.jambes[0][2]
        mfe = (hi[i0:i1 + 1].max() - e0) if s > 0 else (e0 - lo[i0:i1 + 1].min())
        dj = np.searchsorted(jour, jour[i1])
        L.append(dict(k=k, s=s, g=r.g, npos=r.npos, age_h=(t1 - t0) / 3600, mfe_atr=mfe / A, heure=int((t1 // 3600) % 24),
                      ampl_jour=(hi[dj:i1 + 1].max() - lo[dj:i1 + 1].min()) / A, dist_ema=s * (c[i1] - ema[i1]) / A,
                      pente_ema=s * (ema[i1] - ema[max(i1 - 12, 0)]) / A))
    T = pd.DataFrame(L)
    T["groupe"] = np.where(T.g >= 3, "grande tendance", np.where(T.g < 0, "faux depart avec renfort", "autre"))
    return T


def diag_hist():
    d, k = G.jeu_m5(); k.pop("bars_h")
    P = LT.simule_t(d, tps=TPS, **k)
    P = P[P.t1 <= pd.Timestamp(M.FIN).timestamp()]
    T = traits(d, P)
    cols = ["age_h", "mfe_atr", "ampl_jour", "dist_ema", "pente_ema", "npos", "g"]
    R = T.groupby("groupe")[cols].median().round(2)
    R["n"] = T.groupby("groupe").size(); R["somme_R"] = T.groupby("groupe").g.sum().round(1)
    R["part_heure_15_17"] = T.groupby("groupe").heure.apply(lambda h: ((h >= 15) & (h <= 17)).mean()).round(2)
    return T, R


def diag_reel():
    """Les paniers réels (journal du robot réel) et leurs traits sur les bougies du courtier."""
    import rejeu_reel as RR
    J = [json.loads(l) for l in open(os.path.join(ICI, "mt5_reel", "robot_journal.jsonl"), encoding="utf-8") if l.strip()]
    d = RR.charge("xau_m5_w"); t, c, hi, lo = (d[x].values for x in ("heure", "cloture", "haut", "bas"))
    ema = d["cloture"].ewm(span=576, min_periods=576).mean().values
    ouv, L = {}, []
    for e in J:
        if e.get("hypothese") != "bt_or_plus":
            continue
        ts = int(pd.Timestamp(e["heure"]).timestamp()) + RR.DEC
        if e.get("evenement") == "ouverture" and e.get("ok"):
            s = e.get("sens")
            if e.get("niveau") == 1:
                ouv[s] = {"t0": ts, "renf": [], "A": (e.get("distance_stop") or 0) / 0.6667}
            elif s in ouv:
                ouv[s]["renf"].append(ts)
        if e.get("evenement") == "sortie panier":
            s = e.get("sens"); o = ouv.pop(s, None)
            if not o:
                continue
            row = dict(ouvert=pd.to_datetime(o["t0"] - RR.DEC, unit="s"), ferme=e["heure"], sens=s,
                       positions=e.get("positions"), profit_usd=round((e.get("profit") or 0) / 100, 2), R=e.get("R"),
                       raison=e.get("raison"))
            if o["renf"] and o["A"] > 0:
                i0, i1 = int(np.searchsorted(t, o["t0"])), int(np.searchsorted(t, o["renf"][0]))
                A = o["A"]; e0 = c[max(i0 - 1, 0)]
                mfe = (hi[i0:i1 + 1].max() - e0) if s > 0 else (e0 - lo[i0:i1 + 1].min())
                row.update(age_h=round((o["renf"][0] - o["t0"]) / 3600, 2), mfe_atr=round(mfe / A, 2),
                           heure=int((o["renf"][0] // 3600) % 24), dist_ema=round(s * (c[i1] - ema[i1]) / A, 2),
                           pente_ema=round(s * (ema[i1] - ema[max(i1 - 12, 0)]) / A, 2))
            L.append(row)
    return pd.DataFrame(L)


# ------------------------------------------------------------------------------------------------ jugement
_W = {}


def _total(P):
    sem, w0 = M.par_semaine(P, _W["C"])
    return M.mes_eq(M.rejeu(sem, P, w0, **_W["arg"])[:M.FIN])["total"]


def _plac(a):
    nom, pw, i = a
    return _total(LT.simule_t(_W["d"], tps=TPS, w=REGLES[nom], w_p=pw, graine=GW + 1000 * i, **_W["k"]))


def _mesure(nom, P):
    m = REGLES[nom]["mode"]
    if m in ("age", "m15", "h1", "ema"):
        return int((P.npos - 1).sum())
    if m == "test8":
        return int((P.raison == "temps8").sum())
    return int(P.w_on.sum())


def calibre(d, k, nom, cible):
    m = REGLES[nom]["mode"]
    lo_, hi_ = 0.0, 0.99
    for _ in range(14):                                  # dichotomie (la mesure varie de façon monotone avec p)
        p = (lo_ + hi_) / 2
        n = _mesure(nom, LT.simule_t(d, tps=TPS, w=REGLES[nom], w_p=p, graine=GW, **k))
        trop = (n < cible) if m in ("age", "m15", "h1", "ema") else (n > cible)
        lo_, hi_ = (lo_, p) if trop else (p, hi_)
    return (lo_ + hi_) / 2


def etude(n_mc=2000, n_plac=200):
    import multiprocessing as mp_
    t0 = time.time()
    d, k = G.jeu_m5(); k.pop("bars_h")
    C1 = LL.courtes([])
    P7 = LT.simule_t(d, **k)
    sem0, w0 = M.par_semaine(P7, C1); B = M.tirages(len(sem0), n_mc)
    CS1, CS2 = S.courtes_s(), S.courtes_s(mult=2.0)
    VS1, VS2 = S.variantes(CS1, P7), S.variantes(CS2, P7, mult=2.0)
    Ca, Cb = VS1["R12_LES_DEUX"][0], VS2["R12_LES_DEUX"][0]
    arg = dict(LT.V7, **VS1["R12_LES_DEUX"][1], q=1 / 3)
    def aligne(s_, w_):
        if w_ != w0:
            s_ = [[] for _ in range(w_ - w0)] + s_ if w_ > w0 else s_[w0 - w_:]
        return s_[:len(sem0)] + [[] for _ in range(len(sem0) - len(s_))]
    _W.update(d=d, k=k, C=Ca, arg=arg)
    SV = os.environ.get("LOTW_SAUVE", os.path.join(ICI, "donnees", "lotw_reprise")); os.makedirs(SV, exist_ok=True)
    L, MC = [], {}
    for nom, w in REGLES.items():
        fp = os.path.join(SV, nom + ".pkl")
        if os.path.exists(fp):
            row, MC[nom] = pickle.load(open(fp, "rb")); L.append(row); continue
        P1 = LT.simule_t(d, tps=TPS, w=w, **k); P2 = LT.simule_t(d, tps=TPS, w=w, mult=2.0, **k)
        sa, wa = M.par_semaine(P1, Ca); sb, wb = M.par_semaine(P2, Cb)
        MC[nom] = M.mc_par(aligne(sa, wa), P1, B, **arg)
        x1 = M.rejeu(sa, P1, wa, **arg); x2 = M.rejeu(sb, P2, wb, **arg)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        Pp = P1[P1.t1 <= pd.Timestamp(M.FIN).timestamp()]
        fx = Pp[(Pp.npos >= 2) & (Pp.g < 0)]
        row = dict(variante=nom, total=hp["total"], g_creux=hp["g_creux"], res_total=hr["total"], total_x2=h2["total"],
                   paniers=len(P1), renforts=int((P1.npos - 1).sum()), faux_departs=len(fx), faux_departs_R=fx.g.sum(),
                   tendances_3R=int((Pp.g >= 3).sum()), tendances_R=Pp.g[Pp.g >= 3].sum())
        if w is not None:
            row["mesure"] = _mesure(nom, P1)
            pw = calibre(d, k, nom, row["mesure"])
            with mp_.get_context("fork").Pool(4) as pool:
                st = pool.map(_plac, [(nom, pw, i) for i in range(n_plac)])
            row.update(placebo_p=float((np.array(st) >= hp["total"]).mean()), placebo_med=float(np.median(st)), w_p=pw)
        pickle.dump((row, MC[nom]), open(fp, "wb"))
        L.append(row); print(nom, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L).set_index("variante")
    a0, f0 = MC["V10"].arret.values.astype(float), MC["V10"].final.values
    for v in REGLES:
        a, fv = MC[v].arret.values.astype(float), MC[v].final.values
        T.loc[v, "p_arret"] = a.mean(); T.loc[v, "d_arret"] = "%+.3f [%.3f ; %.3f]" % M.ic(a0, a, np.mean)
        T.loc[v, "mediane"] = np.median(fv); T.loc[v, "d_med"] = "%+.0f [%.0f ; %.0f]" % M.ic(f0, fv, np.median)
        T.loc[v, "p10"] = np.quantile(fv, 0.1)
    te = [v for v in REGLES if v != "V10"]
    T.loc[te, "p_holm"] = H.holm(T.loc[te, "placebo_p"].values)
    return T


def reels():
    """Rejeu des paniers 25/11 -> 14/12 sur les bougies du courtier (bt_or seul) : V10 et chaque règle."""
    import rejeu_reel as RR
    d = RR.charge("xau_m5_w"); d["sp"] = d["spread_points"] * 0.01
    k = dict(span=576, heures=G.BR.H_M5, debut=600)
    out = []
    for nom, w in REGLES.items():
        P = LT.simule_t(d, tps=TPS, w=w, **k)
        for r in P.itertuples():
            if r.t1 < pd.Timestamp("2026-11-26").timestamp():
                continue
            out.append(dict(variante=nom, ouvert=pd.to_datetime(r.t0, unit="s") - pd.Timedelta(hours=1), sens=r.s,
                            positions=r.npos, ferme=pd.to_datetime(r.t1, unit="s") - pd.Timedelta(hours=1),
                            R=round(r.g, 2), raison=r.raison))
    return pd.DataFrame(out)


if __name__ == "__main__":
    pd.set_option("display.width", 360); pd.set_option("display.max_columns", 40)
    Th, Rh = diag_hist(); Th.to_csv(os.path.join(ICI, "donnees", "lotw_traits_hist.csv"), index=False)
    print(Rh.to_string())
    if os.path.exists(os.path.join(ICI, "mt5", "donnees", "xau_m5_w.csv.gz")):
        Dr = diag_reel(); Dr.to_csv(os.path.join(ICI, "donnees", "lotw_paniers_reels.csv"), index=False)
        print(Dr.to_string())
        Rr = reels(); Rr.to_csv(os.path.join(ICI, "donnees", "lotw_rejeu_reels.csv"), index=False)
        print(Rr.groupby("variante").R.agg(["count", "sum"]).round(2))
    T = etude(); T.to_csv(os.path.join(ICI, "donnees", "lotw.csv"))
    print(T.round(3).to_string())
