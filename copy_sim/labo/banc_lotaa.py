"""Banc Lot AA (PRIORITES 19/12, demande écrite de Baptiste : « essaye ça [couverture proportionnelle] et essaye aussi de
réussir à détecter une grosse tendance et à agir selon elle pour en tirer un maximum »). CONTRAT FIGÉ ET POUSSÉ AVANT
TOUT CALCUL. Rien en réel (réel arrêté) ; ce qui tient -> variante démo _opt préparée SANS publier.

CADRE COMMUN : bougies M5 or 06/08/2025 -> 11/11/2026 ; 20 000 USC ; 2 000 parcours de 12 mois (semaines tirées comme
pour bt_or ; pour la grille, bougies raccordées) ; rejeu principal (-> 31/08/2026), réserve (01/09 -> 11/11/2026),
spread doublé ; rejeu descriptif des paniers 25/11 -> 14/12/2026 sur les bougies du courtier (mt5/donnees/xau_m5_w).

AA1 COUVERTURE PROPORTIONNELLE DE LA GRILLE (moteur banc_loty.grille2 + couverture, grille seule sur 20 000 USC) :
 grilles : G10 / G20 / G25 = JLK d'origine (×1,4, 25 niveaux, stop −30 %, lot 0,01) au pas de 10 / 20 / 25 $ ; Z1 = pas
 25 $, lot 0,04, ×1,3, 8 niveaux (réglage du lot Z).
 déclencheur : le panier de la grille atteint k niveaux (k = 3 / 5 / 7) OU sa perte latente atteint y % du solde
 (y = 5 / 10 / 15) — 6 déclencheurs ; une couverture au plus par panier.
 couverture : position dans le sens du mouvement (contraire au panier), au prix du marché, taille h × lots totaux du
 panier à ce moment (h = 0,5 / 1 / 1,5 ; au moins 0,01), stop suiveur bt_or : recul 0,6667 ATR jour depuis le
 meilleur prix, 0,5 ATR au-delà de +2 R et 0,35 ATR au-delà de +4 R (R = 0,6667 ATR) ; elle vit jusqu'à son suiveur,
 même après la fin du panier.
 modes : (i) GARDÉE : la grille continue (ses niveaux, sa sortie au prix moyen + 2 $ ; son stop −30 % porte sur la
 valeur du sous-compte, couverture comprise ; il ferme la grille, pas la couverture) ; (ii) FERMÉE : le panier de la
 grille est fermé au marché à l'ouverture de la couverture.
 => 4 grilles x 6 déclencheurs x 3 tailles x 2 modes = 144 variantes, chacune comparée à SA grille sans couverture.
 PLACEBO (graine 0512, 200 tirages, statistique = total du rejeu principal) : couverture déclenchée au hasard (à
 l'ouverture d'une bougie, panier ouvert non couvert, probabilité calibrée pour le même nombre de couvertures), même
 taille et même mode. Holm sur les 144.
 ADOPTION : médiane >= sa grille sans couverture ET P(arrêt −34 %) <= sa grille ET p Holm < 0,05 ; rapporté aussi
 contre bt_or v10 seul (89 200 ; 5,5 %).
AA2 DÉTECTER UNE GROSSE TENDANCE TÔT :
 moments candidats : chaque clôture d'heure (bougie M5 qui finit l'heure) où le prix a fait entre 0,5 et 1 ATR jour
 sur les 4 h précédentes ; sens s = sens de ce mouvement.
 cible : à partir de la clôture, le prix fait >= 2 ATR (cible 2) / >= 3 ATR (cible 3) dans le sens s avant de reculer
 de 0,6667 ATR depuis son meilleur prix (horizon 10 jours ; sinon échec).
 variables (connues au moment) : vitesse 1 h et 4 h (ATR), cassure du plus haut / bas des 12 h précédentes, expansion
 de volatilité (amplitude moyenne des 3 et 12 dernières M5 / celle des 288 dernières), alignement (nombre de
 variations 15 min / 1 h / 4 h / 24 h dans le sens s), volume de ticks (12 dernières M5 / 288), écart à l'EMA 576 dans
 le sens s (ATR), heure (sin, cos), annonce US dans les 2 h précédentes.
 modèle : régression logistique (variables centrées-réduites sur l'apprentissage, pénalité L2 = 1) ; apprentissage
 08/2025-01/2026, jugement 02-11/2026, puis l'inverse. Mesures : AUC ; précision des 10 % de scores les plus hauts
 contre le taux de base (hasard) et contre « sens de l'EMA 576 seul » (candidats où s = sens EMA) ; rappel.
AA3 AGIR SELON LE DÉTECTEUR (bt_or v10, argent v10) : signal = candidat dont le score (modèle appris sur
 08/2025-01/2026, cible 2) dépasse le 90e centile des scores d'apprentissage. Au signal : bt_or ouvre tout de suite un
 panier dans le sens s s'il n'en a pas déjà un dans ce sens (hors heures fixes), mêmes règles de sortie et de
 renforts ; variantes : AA3_ouvre (base normale), AA3_b15 / AA3_b2 (base de ce panier x1,5 / x2), AA3_b15_libre /
 AA3_b2_libre (en plus : renforts de ce panier sans budget tant que son secours est au-delà de son prix moyen —
 panier sécurisé). Références : V10 et V10_q40.
 PLACEBO (graine 0512, 200 tirages) : même nombre de signaux tirés au hasard parmi les candidats ; Holm sur 5.
 ADOPTION : médiane >= V10 ET P(arrêt) <= V10 ET p Holm < 0,05 ; rapportés : réserve, spread doublé, 10e centile ;
 le signal est appris sur 08/2025-01/2026 : le rejeu 02-11/2026 est rapporté à part (hors apprentissage).
 Grille arrêtée / couverte au signal : seulement si une variante AA1 est adoptée (sinon la grille n'est pas utilisée).
Usage : python3 banc_lotaa.py aa1 | aa2 | aa3
"""
import os, sys, json, time, itertools, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_lotx as X, banc_loty as Y
import banc_lott as LT, banc_lots as S
M, G, LL, H = LT.M, LT.G, LT.LL, LT.H
njit = X.njit
ICI = os.path.dirname(os.path.abspath(__file__))
GA = 5122026 + 91
GRILLES = {"G10": dict(pas=10.0, m=1.4, N=25, x=0.30, lot=0.01), "G20": dict(pas=20.0, m=1.4, N=25, x=0.30, lot=0.01),
           "G25": dict(pas=25.0, m=1.4, N=25, x=0.30, lot=0.01), "Z1": dict(pas=25.0, m=1.3, N=8, x=0.30, lot=0.04)}
TRIG = {"k3": (3, 0.0), "k5": (5, 0.0), "k7": (7, 0.0), "y5": (0, 0.05), "y10": (0, 0.10), "y15": (0, 0.15)}


# ================================================================================================ AA1
@njit(cache=True)
def grille_couv(o, h, l, c, sp, T, dirn, perm, atr, pas, lot0, m, nmax, xstop, C0, ndays, tk, ty, hh, mode, pplac, graine):
    """Grille JLK + couverture proportionnelle. Renvoie valeur par jour, nombre de stops, de paniers, de couvertures."""
    np.random.seed(graine)
    bal = C0; n = 0; side = 0; sl = 0.0; slp = 0.0; last = 0.0; halt = -1; couvert = False
    hn = 0.0; hs = 0; he = 0.0; hb = 0.0; hA = 0.0
    Ev = np.full(ndays, np.nan); ns = 0; nb = 0; nc = 0
    pts = np.zeros(4)
    for i in range(len(o)):
        day = T[i] // 86400
        pts[0] = o[i]
        if c[i] >= o[i]:
            pts[1] = l[i]; pts[2] = h[i]
        else:
            pts[1] = h[i]; pts[2] = l[i]
        pts[3] = c[i]
        for q in range(4):
            bid = pts[q]; ask = bid + sp[i]
            # --- couverture : suiveur bt_or
            if hn > 0:
                px = bid if hs > 0 else ask
                if hs > 0:
                    hb = max(hb, bid)
                else:
                    hb = min(hb, ask)
                gR = hs * (hb - he) / (0.6667 * hA)
                rec = 0.35 * hA if gR >= 4 else (0.5 * hA if gR >= 2 else 0.6667 * hA)
                niv = hb - hs * rec
                if (hs > 0 and bid <= niv) or (hs < 0 and ask >= niv):
                    sortie = px if q == 0 else niv
                    bal += hs * (sortie - he) * hn * 100.0; hn = 0.0
            fh = 0.0
            if hn > 0:
                fh = hs * ((bid if hs > 0 else ask) - he) * hn * 100.0
            if n == 0:
                if q == 0 and day > halt and dirn[i] != 0 and perm[i]:
                    side = dirn[i]
                    e = ask if side > 0 else bid
                    n = 1; sl = lot0; slp = lot0 * e; last = e; couvert = False
                continue
            avg = slp / sl
            if side > 0 and bid >= avg + 2.0:
                bal += (sl * (avg + 2.0) - slp) * 100.0; n = 0; nb += 1
                continue
            if side < 0 and ask <= avg - 2.0:
                bal += (slp - sl * (avg - 2.0)) * 100.0; n = 0; nb += 1
                continue
            saut = q == 0
            typ = 0; fill = 0.0
            while True:
                if side > 0:
                    pstop = (slp - (xstop * bal + fh) / 100.0) / sl        # bid où la valeur (couverture comprise) = 70 %
                    nxt = last - pas
                    if n < nmax and ask <= nxt and (saut or nxt - sp[i] > pstop):
                        e = ask if saut else nxt
                        lt = max(0.01, np.round(lot0 * m ** n, 2))
                        sl += lt; slp += lt * e; last = e; n += 1
                        if saut:
                            break
                        continue
                    if bid <= pstop:
                        typ = 1; fill = bid if saut else pstop
                    break
                else:
                    pstop = (slp + (xstop * bal + fh) / 100.0) / sl
                    nxt = last + pas
                    if n < nmax and bid >= nxt and (saut or nxt + sp[i] < pstop):
                        e = bid if saut else nxt
                        lt = max(0.01, np.round(lot0 * m ** n, 2))
                        sl += lt; slp += lt * e; last = e; n += 1
                        if saut:
                            break
                        continue
                    if ask >= pstop:
                        typ = 1; fill = ask if saut else pstop
                    break
            if typ == 0:
                fl = (sl * bid - slp) * 100.0 if side > 0 else (slp - sl * ask) * 100.0
                marge = sl * 0.413 * bid
                if marge > 0 and (bal + fl) / marge < 1.5:
                    typ = 2; fill = bid if side > 0 else ask
            if typ > 0:
                fl = (sl * fill - slp) * 100.0 if side > 0 else (slp - sl * fill) * 100.0
                ns += 1; bal = max(bal + fl, 0.0); n = 0; halt = day
                if bal < 0.05 * C0:
                    halt = 1 << 40
                continue
            fl = (sl * bid - slp) * 100.0 if side > 0 else (slp - sl * ask) * 100.0
            # --- déclencheur de couverture
            if not couvert and hn == 0:
                go = False
                if pplac >= 0:
                    go = q == 0 and np.random.random() < pplac
                else:
                    go = (tk > 0 and n >= tk) or (ty > 0 and fl <= -ty * bal)
                if go and atr[i] > 0:
                    couvert = True; nc += 1
                    hs = -side; hn = max(0.01, np.round(hh * sl, 2)); he = ask if hs > 0 else bid; hb = he; hA = atr[i]
                    if mode == 2:
                        bal += fl; n = 0; nb += 1
                        continue
        if day < ndays:
            v = bal
            if n > 0:
                v += (sl * c[i] - slp) * 100.0 if side > 0 else (slp - sl * (c[i] + sp[i])) * 100.0
            if hn > 0:
                v += hs * ((c[i] if hs > 0 else c[i] + sp[i]) - he) * hn * 100.0
            Ev[day] = v
    return Ev, ns, nb, nc


def atr_barres(d):
    j = d.heure.values // 86400
    df = pd.DataFrame({"j": j, "h": d.haut.values, "l": d.bas.values, "c": d.cloture.values}).groupby("j").agg(
        h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr = np.maximum(df.h - df.l, np.maximum((df.h - df.c.shift(1)).abs(), (df.l - df.c.shift(1)).abs()))
    return tr.rolling(20).mean().shift(1).reindex(j).fillna(0).values


def couv_hist(d, perm, atr, g, trig, hh, mode, mult=1.0, pplac=-1.0, graine=0, C0=20000.0):
    t = d.heure.values.astype(np.int64); T = t - t[0] // 86400 * 86400
    o, h, l, c, sp = Y._arr(d, mult=mult)
    dirn = X.sens_m30(c, T); nd = int(T[-1] // 86400) + 1
    tk, ty = TRIG[trig] if trig else (0, 0.0)
    E, ns, nb, nc = grille_couv(o, h, l, c, sp, T, dirn, perm, atr, g["pas"], g["lot"], g["m"], g["N"], g["x"], C0, nd,
                                tk, ty, hh, mode, pplac, graine)
    jours = pd.to_datetime(t[0] // 86400 * 86400 + np.arange(nd) * 86400, unit="s")
    return pd.Series(X.remplir(E, C0), index=jours), ns, nb, nc


_J = {}


def _chem_couv(a):
    i, g, trig, hh, mode = a
    d = _J["d"]; t = d.heure.values.astype(np.int64)
    idx, Ts, off = [], [], []; decal = 0.0; prev = None
    for kb, wi in enumerate(_J["B"][i]):
        s0 = M.SEM0 + (_J["w0"] + wi) * 604800
        i0, i1 = np.searchsorted(t, s0), np.searchsorted(t, s0 + 604800)
        if i1 <= i0:
            continue
        if prev is not None:
            decal = prev - d.ouverture.values[i0]
        idx.append(np.arange(i0, i1)); Ts.append(kb * 604800 + (t[i0:i1] - s0)); off.append(np.full(i1 - i0, decal))
        prev = d.cloture.values[i1 - 1] + decal
    ix = np.concatenate(idx); T = np.concatenate(Ts).astype(np.int64); dc = np.concatenate(off)
    o, h, l, c, sp = Y._arr(d, ix, dc)
    dirn = X.sens_m30(c, T); nd = len(_J["B"][i]) * 7
    tk, ty = TRIG[trig] if trig else (0, 0.0)
    E, ns, nb, nc = grille_couv(o, h, l, c, sp, T, dirn, _J["perm"][ix], _J["atr"][ix], g["pas"], g["lot"], g["m"], g["N"],
                                g["x"], 20000.0, nd, tk, ty, hh, mode, -1.0, 0)
    return X.remplir(E, 20000.0), ns


def mc_couv(g, trig, hh, mode):
    import multiprocessing as mp_
    with mp_.get_context("fork").Pool(4) as pool:
        R = pool.map(_chem_couv, [(i, g, trig, hh, mode) for i in range(len(_J["B"]))], chunksize=50)
    E = np.array([r[0] for r in R]); ns = np.array([r[1] for r in R])
    hg = np.maximum.accumulate(np.maximum(E, 20000.0), axis=1)
    return dict(arret=float((E <= 0.66 * hg).any(axis=1).mean()), mediane=float(np.median(E[:, -1])),
                p10=float(np.quantile(E[:, -1], 0.1)), stops_an=float(ns.mean()))


def _plac_couv(a):
    g, trig, hh, mode, p, i = a
    E, _, _, _ = couv_hist(_J["d"], _J["perm"], _J["atr"], g, trig, hh, mode, pplac=p, graine=GA + i)
    return float(E[:M.FIN].iloc[-1] - 20000.0)


def calibre_couv(g, trig, hh, mode, cible):
    lo_, hi_ = 0.0, 0.5
    for _ in range(14):
        p = (lo_ + hi_) / 2
        _, _, _, nc = couv_hist(_J["d"], _J["perm"], _J["atr"], g, trig, hh, mode, pplac=p, graine=GA)
        lo_, hi_ = (lo_, p) if nc > cible else (p, hi_)
    return (lo_ + hi_) / 2


def preparer(n_mc=2000):
    d, k = X.donnees()
    C1 = LL.courtes([]); P7 = LT.simule_t(d, **k)
    sem0, w0 = M.par_semaine(P7, C1); B = M.tirages(len(sem0), n_mc)
    tod = d.heure.values % 86400
    perm = (tod >= 3 * 3600 + 300) & (tod < 18 * 3600)
    _J.update(d=d, k=k, B=B, w0=w0, sem0=sem0, perm=perm, atr=atr_barres(d), P7=P7, C1=C1)
    return d, k


def aa1(n_plac=200):
    import multiprocessing as mp_
    t0 = time.time()
    d, k = preparer()
    L = []
    for gn, g in GRILLES.items():
        E, ns, nb, nc = couv_hist(d, _J["perm"], _J["atr"], g, None, 0, 1)
        E2, _, _, _ = couv_hist(d, _J["perm"], _J["atr"], g, None, 0, 1, mult=2.0)
        base = dict(grille=gn, trig="-", h=0, mode="sans couverture", total=float(E[:M.FIN].iloc[-1] - 20000),
                    res=float(E.iloc[-1] - E[:M.R0].iloc[-1]), total_x2=float(E2[:M.FIN].iloc[-1] - 20000), stops=ns,
                    couvertures=0, **mc_couv(g, None, 0, 1))
        L.append(base)
        for trig, hh, mode in itertools.product(TRIG, (0.5, 1.0, 1.5), (1, 2)):
            E, ns, nb, nc = couv_hist(d, _J["perm"], _J["atr"], g, trig, hh, mode)
            E2, _, _, _ = couv_hist(d, _J["perm"], _J["atr"], g, trig, hh, mode, mult=2.0)
            tot = float(E[:M.FIN].iloc[-1] - 20000)
            row = dict(grille=gn, trig=trig, h=hh, mode="gardée" if mode == 1 else "fermée", total=tot,
                       res=float(E.iloc[-1] - E[:M.R0].iloc[-1]), total_x2=float(E2[:M.FIN].iloc[-1] - 20000), stops=ns,
                       couvertures=nc, **mc_couv(g, trig, hh, mode))
            p = calibre_couv(g, trig, hh, mode, nc)
            with mp_.get_context("fork").Pool(4) as pool:
                st = pool.map(_plac_couv, [(g, trig, hh, mode, p, i) for i in range(n_plac)])
            row.update(placebo_p=float((np.array(st) >= tot).mean()), placebo_med=float(np.median(st)))
            row.update(base_mediane=base["mediane"], base_arret=base["arret"])
            L.append(row)
        print("AA1", gn, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L)
    v = T.trig != "-"
    T.loc[v, "p_holm"] = H.holm(T.loc[v, "placebo_p"].values)
    T["adoptee"] = v & (T.mediane >= T.base_mediane) & (T.arret <= T.base_arret) & (T.p_holm < 0.05)
    T["bat_bt_or"] = (T.mediane >= 89196.9) & (T.arret <= 0.055)
    T.to_csv(os.path.join(ICI, "donnees", "lotaa_aa1.csv"), index=False)
    pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
    print(T[T.trig == "-"].round(3).to_string())
    print(T.sort_values("mediane", ascending=False).head(20).round(3).to_string())
    print("adoptées :", int(T.adoptee.sum()), " battent bt_or :", int(T.bat_bt_or.sum()))


# ================================================================================================ AA2
def candidats(d, atr):
    t = d.heure.values.astype(np.int64); c = d.cloture.values; hi = d.haut.values; lo = d.bas.values
    mm = (t // 60) % 60
    ema = pd.Series(c).ewm(span=576, min_periods=576).mean().values
    tr = hi - lo; vol = d.volume_ticks.values.astype(float) if "volume_ticks" in d else np.ones(len(c))
    ann = LT.annonces()
    I = np.where((mm == 55) & (np.arange(len(c)) >= 600))[0]
    L = []
    for i in I:
        A = atr[i]
        if not A > 0:
            continue
        mv = (c[i] - c[i - 48]) / A
        if not 0.5 <= abs(mv) <= 1.0:
            continue
        s = 1 if mv > 0 else -1
        L.append(dict(i=i, t=t[i], s=s, v1=s * (c[i] - c[i - 12]) / A, v4=abs(mv),
                      cassure=float((c[i] > hi[i - 144:i - 48].max()) if s > 0 else (c[i] < lo[i - 144:i - 48].min())),
                      exp3=tr[i - 2:i + 1].mean() / max(tr[i - 287:i + 1].mean(), 1e-9),
                      exp12=tr[i - 11:i + 1].mean() / max(tr[i - 287:i + 1].mean(), 1e-9),
                      align=float((s * (c[i] - c[i - 3]) > 0) + (s * (c[i] - c[i - 12]) > 0) + (s * (c[i] - c[i - 48]) > 0)
                                  + (s * (c[i] - c[i - 288]) > 0)),
                      vol=vol[i - 11:i + 1].mean() / max(vol[i - 287:i + 1].mean(), 1e-9),
                      dist_ema=s * (c[i] - ema[i]) / A if ema[i] == ema[i] else 0.0,
                      h_sin=np.sin(2 * np.pi * ((t[i] // 3600) % 24) / 24), h_cos=np.cos(2 * np.pi * ((t[i] // 3600) % 24) / 24),
                      annonce=float(((ann <= t[i]) & (ann > t[i] - 7200)).any()), ema_sens=float(s == (1 if c[i] > ema[i] else -1)),
                      A=A))
    C = pd.DataFrame(L)
    # cibles
    for cible in (2, 3):
        y = []
        for r in C.itertuples():
            i, s, A = int(r.i), r.s, r.A
            c0 = c[i]; best = 0.0; ok = 0
            for j in range(i + 1, min(i + 2880, len(c))):
                fav = s * ((hi[j] if s > 0 else lo[j]) - c0); adv = s * ((lo[j] if s > 0 else hi[j]) - c0)
                if adv <= best - 0.6667 * A:
                    break
                best = max(best, fav)
                if best >= cible * A:
                    ok = 1; break
            y.append(ok)
        C["y%d" % cible] = y
    return C


VARS = ["v1", "v4", "cassure", "exp3", "exp12", "align", "vol", "dist_ema", "h_sin", "h_cos", "annonce"]


def logistique(Xa, ya, lam=1.0, it=3000, lr=0.1):
    mu, sd = Xa.mean(0), Xa.std(0) + 1e-9
    Z = (Xa - mu) / sd; w = np.zeros(Z.shape[1]); b = 0.0; n = len(ya)
    for _ in range(it):
        p = 1 / (1 + np.exp(-(Z @ w + b)))
        gw = Z.T @ (p - ya) / n + lam * w / n; gb = (p - ya).mean()
        w -= lr * gw; b -= lr * gb
    return lambda Xb: 1 / (1 + np.exp(-(((Xb - mu) / sd) @ w + b))), w


def auc(y, s):
    o = np.argsort(s); r = np.empty(len(s)); r[o] = np.arange(1, len(s) + 1)
    n1 = y.sum(); n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / max(n1 * n0, 1))


def aa2():
    d, k = preparer(n_mc=10)
    C = candidats(d, _J["atr"])
    C.to_csv(os.path.join(ICI, "donnees", "lotaa_candidats.csv"), index=False)
    cut = pd.Timestamp("2026-02-01").timestamp()
    R = []
    for cible in (2, 3):
        for nom, A_, B_ in (("08/25-01/26 -> 02-11/26", C.t < cut, C.t >= cut), ("02-11/26 -> 08/25-01/26", C.t >= cut, C.t < cut)):
            Xa, ya = C.loc[A_, VARS].values, C.loc[A_, "y%d" % cible].values
            Xb, yb = C.loc[B_, VARS].values, C.loc[B_, "y%d" % cible].values
            f, w = logistique(Xa, ya)
            sa, sb = f(Xa), f(Xb); seuil = np.quantile(sa, 0.9)
            top = sb >= seuil
            ema = C.loc[B_, "ema_sens"].values == 1
            R.append(dict(cible=cible, sens=nom, n_jugement=int(len(yb)), taux_base=float(yb.mean()), auc=auc(yb, sb),
                          precision_top10=float(yb[top].mean()) if top.any() else np.nan, part_signalee=float(top.mean()),
                          rappel_top10=float(yb[top].sum() / max(yb.sum(), 1)),
                          precision_ema=float(yb[ema].mean()), part_ema=float(ema.mean()),
                          poids=json.dumps({v: round(float(x), 3) for v, x in zip(VARS, w)})))
    Rd = pd.DataFrame(R); Rd.to_csv(os.path.join(ICI, "donnees", "lotaa_aa2.csv"), index=False)
    pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
    print(Rd.drop(columns="poids").round(3).to_string()); print(Rd.poids.tolist())


# ================================================================================================ AA3
def modele_aa3(C, cut=None):
    """Modèle appris sur 08/2025-01/2026 (cible 2) et seuil = 90e centile des scores d'apprentissage."""
    cut = cut or pd.Timestamp("2026-02-01").timestamp()
    A_ = C.t < cut
    f, _ = logistique(C.loc[A_, VARS].values, C.loc[A_, "y2"].values)
    return f, float(np.quantile(f(C.loc[A_, VARS].values), 0.9))


def signaux_aa3(C, hasard=None, Cs=None):
    f, seuil = modele_aa3(C)
    Cs = C if Cs is None else Cs
    sel = f(Cs[VARS].values) >= seuil
    if hasard is not None:
        n_ = int(sel.sum()); sel = np.zeros(len(Cs), bool); sel[hasard.choice(len(Cs), n_, replace=False)] = True
    return Cs.loc[sel, ["i", "s"]]


def det_array(n, sig):
    a = np.zeros(n, np.int8); a[sig.i.values.astype(int)] = sig.s.values.astype(np.int8)
    return a


VARIANTES3 = {"V10": (None, 1.0, False, {}), "V10_q40": (None, 1.0, False, {"q": 0.4}),
              "AA3_ouvre": (True, 1.0, False, {}), "AA3_b15": (True, 1.5, False, {}), "AA3_b2": (True, 2.0, False, {}),
              "AA3_b15_libre": (True, 1.5, True, {}), "AA3_b2_libre": (True, 2.0, True, {})}


def _arg3(P, f, libre, extra):
    a = dict(_J["arg"], **extra)
    if f != 1.0 and "det" in P:
        a["facteur"] = {int(k_): f for k_ in np.where(P.det.values)[0]}
    if libre and "det" in P:
        a["libres"] = set(int(k_) for k_ in np.where(P.det.values)[0])
    return a


def _plac3(a):
    nom, i = a
    det_on, f, libre, extra = VARIANTES3[nom]
    sig = signaux_aa3(_J["C"], hasard=np.random.default_rng(GA + 1000 * i))
    P = LT.simule_t(_J["d"], tps=(4, 0.25, None), det=det_array(len(_J["d"]), sig), **_J["k"])
    sem, w0 = M.par_semaine(P, _J["Ca"])
    return M.mes_eq(M.rejeu(sem, P, w0, **_arg3(P, f, libre, extra))[:M.FIN])["total"]


def aa3(n_plac=200):
    import multiprocessing as mp_
    t0 = time.time()
    d, k = preparer()
    f_ = os.path.join(ICI, "donnees", "lotaa_candidats.csv")
    C = pd.read_csv(f_) if os.path.exists(f_) else candidats(d, _J["atr"])
    sig = signaux_aa3(C); det = det_array(len(d), sig)
    CS1, CS2 = S.courtes_s(), S.courtes_s(mult=2.0)
    VS1, VS2 = S.variantes(CS1, _J["P7"]), S.variantes(CS2, _J["P7"], mult=2.0)
    Ca, Cb = VS1["R12_LES_DEUX"][0], VS2["R12_LES_DEUX"][0]
    _J.update(C=C, Ca=Ca, arg=dict(LT.V7, **VS1["R12_LES_DEUX"][1], q=1 / 3))
    sem0, w0 = _J["sem0"], _J["w0"]; B = _J["B"]
    def aligne(s_, w_):
        if w_ != w0:
            s_ = [[] for _ in range(w_ - w0)] + s_ if w_ > w0 else s_[w0 - w_:]
        return s_[:len(sem0)] + [[] for _ in range(len(sem0) - len(s_))]
    L, MC = [], {}
    for nom, (det_on, f, libre, extra) in VARIANTES3.items():
        P1 = LT.simule_t(d, tps=(4, 0.25, None), det=det if det_on else None, **k)
        P2 = LT.simule_t(d, tps=(4, 0.25, None), det=det if det_on else None, mult=2.0, **k)
        a1 = _arg3(P1, f, libre, extra); a2 = _arg3(P2, f, libre, extra)
        sa, wa = M.par_semaine(P1, Ca); sb, wb = M.par_semaine(P2, Cb)
        MC[nom] = M.mc_par(aligne(sa, wa), P1, B, **a1)
        x1 = M.rejeu(sa, P1, wa, **a1); x2 = M.rejeu(sb, P2, wb, **a2)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        hors = M.mes_eq(x1[pd.Timestamp("2026-01-31"):])["total"]
        row = dict(variante=nom, total=hp["total"], res_total=hr["total"], total_x2=h2["total"], total_0226_1126=hors,
                   paniers=len(P1), paniers_signal=int(P1.det.sum()) if "det" in P1 else 0,
                   R_signal=float(P1.g[P1.det].sum()) if "det" in P1 else 0.0)
        if det_on:
            with mp_.get_context("fork").Pool(4) as pool:
                st = pool.map(_plac3, [(nom, i) for i in range(n_plac)])
            row.update(placebo_p=float((np.array(st) >= hp["total"]).mean()), placebo_med=float(np.median(st)))
        L.append(row); print("AA3", nom, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L).set_index("variante")
    a0, f0 = MC["V10"].arret.values.astype(float), MC["V10"].final.values
    for v in VARIANTES3:
        a, fv = MC[v].arret.values.astype(float), MC[v].final.values
        T.loc[v, "p_arret"] = a.mean(); T.loc[v, "mediane"] = np.median(fv); T.loc[v, "p10"] = np.quantile(fv, 0.1)
        T.loc[v, "d_med"] = "%+.0f [%.0f ; %.0f]" % M.ic(f0, fv, np.median)
    te = [v for v in VARIANTES3 if VARIANTES3[v][0]]
    T.loc[te, "p_holm"] = H.holm(T.loc[te, "placebo_p"].values)
    r0 = T.loc["V10"]
    T["adoptee"] = [bool(v in te and r.mediane >= r0.mediane and r.p_arret <= r0.p_arret and r.p_holm < 0.05) for v, r in T.iterrows()]
    T.to_csv(os.path.join(ICI, "donnees", "lotaa_aa3.csv"))
    # rejeu réel 25/11 -> 14/12 (bt_or seul, bougies du courtier)
    import rejeu_reel as RR
    dw = RR.charge("xau_m5_w"); dw["sp"] = dw["spread_points"] * 0.01
    Cw = candidats(dw, atr_barres(dw)); sw = signaux_aa3(C, Cs=Cw)
    kw = dict(span=576, heures=G.BR.H_M5, debut=600)
    out = []
    for nom, dt in (("V10", None), ("AA3 (ouverture au signal)", det_array(len(dw), sw))):
        P = LT.simule_t(dw, tps=(4, 0.25, None), det=dt, **kw)
        P = P[P.t1 >= pd.Timestamp("2026-11-26").timestamp()]
        out.append(dict(variante=nom, paniers=len(P), R=round(P.g.sum(), 2), paniers_signal=int(P.det.sum()) if "det" in P else 0))
    pd.DataFrame(out).to_csv(os.path.join(ICI, "donnees", "lotaa_aa3_reel.csv"), index=False)
    pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
    print(T.round(3).to_string()); print(pd.DataFrame(out).to_string())


if __name__ == "__main__":
    {"aa1": aa1, "aa2": aa2, "aa3": aa3}[sys.argv[1]]()
