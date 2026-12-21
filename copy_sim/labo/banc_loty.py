"""Banc Lot Y (PRIORITES 16/12 soir, demande écrite de Baptiste : « trouve un moyen de les utiliser quand même et refaire
1 % par jour »). Base : JLK Gold rejoué (banc_lotx.py, remplissage corrigé). CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL.

MOTEUR : celui du lot X (bougies M5 or 06/08/2025 -> 11/11/2026, 4 temps par bougie, niveaux et stop au prix franchi,
trous au prix du marché, compte cent, marge 0,413 x prix par lot, marge < 150 % -> tout fermé), généralisé :
 multiplicateur m, niveaux max N, stop du panier = perte latente <= −x % du solde de la grille (x = 30 dans JLK),
 sortie au temps du panier (fermé au marché après H heures, 0 = jamais), permission d'ouvrir un panier par bougie et par
 sens (filtres), pause après un stop (jusqu'à la fin du jour = JLK, ou le jour suivant entier), poche à retraits.
PISTES :
 Y1 DÉSAMORCER LA MARTINGALE (grille seule, 20 000 USC) : m = 1,0 / 1,1 / 1,2 ; N = 5 / 8 / 12 ; stop −2 / −5 / −10 % ;
    sortie au temps aucune / 4 h ; pas 2 / 5 / 10 / 20 $ ; lot 0,01 (216 réglages). Référence JLK (1,4 ; 25 ; −30 %).
    CHOIX (règle écrite avant) : parmi les réglages SANS RUINE (2 000 parcours de 12 mois : P(arrêt −34 % de la
    grille) <= 5 % ET médiane >= 20 000), la plus haute part de jours >= +1 % sur l'historique (principal) ; égalité ->
    médiane la plus haute. S'il n'y en a aucun : dit tel quel, et Y2-Y4 partent du réglage au plus faible P(arrêt).
 Y2 FILTRES (sur le réglage choisi en Y1) : nouveaux paniers seulement en ASIE (02:00-10:00 serveur) / HORS ANNONCES
    (pas de nouveau panier de −1 h à +2 h autour de l'emploi, l'inflation, la Fed US) / ATR CALME (amplitude vraie de la
    veille < médiane des 20 jours précédents) / VETO BT_OR (pas de panier contre un panier bt_or v10 de 2 positions et
    plus) / PAUSE (après un stop, rien jusqu'à la fin du jour suivant). PLACEBO (graine 0512, 200 tirages, statistique
    = total du rejeu principal de la grille) : même masque d'interdiction décalé d'un nombre d'heures tiré au hasard
    (entre 1 jour et toute la période, circulaire) ; PAUSE : autant de jours interdits, tirés au hasard. Holm sur 5.
    Filtre retenu : P Holm < 0,05 ET part de jours >= +1 % et total du rejeu >= réglage Y1 sans filtre.
 Y3 POCHE À RETRAITS (réglage Y1 + filtres retenus) : grille sur une poche de 10 / 25 % du compte (lot 0,01 par
    tranche de 20 000 USC de poche, au moins 0,01), le reste à bt_or v10 ; chaque soir (ou chaque lundi), sans panier
    ouvert, ce qui dépasse le départ de la poche part au coffre ; après un stop, poche rechargée à son départ au plus
    0 / 1 / 2 fois par mois (pris au coffre puis au compte) ; poche vidée (< 5 %) sans recharge possible = ruine de la
    poche. Mesures : argent net sorti de la poche (retraits − recharges) à 12 mois, P(ruine de la poche), compte total.
 Y4 COMBINAISON : réglage Y1 + filtres retenus + meilleure poche Y3 (plus grand argent net sorti médian avec P(arrêt du
    compte total) <= celui de bt_or seul).
MESURES : jour médian et part de jours >= +1 % (gain du jour de la grille / valeur de la veille, jours de bourse),
 stops par mois ; 2 000 parcours de 12 mois (semaines de bt_or ; bougies raccordées) : P(arrêt −34 % du compte total),
 médiane, 10e centile ; rejeu principal, réserve, spread doublé. Avis franc. Rien en réel ; si une variante tient :
 variante démo _opt préparée SANS publier.
Usage : python3 banc_loty.py
"""
import os, time, json, itertools, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_lotx as X
import banc_lott as LT, banc_lots as S
M, G, LL = LT.M, LT.G, LT.LL
njit = X.njit
ICI = os.path.dirname(os.path.abspath(__file__))
GY = 5122026 + 61


@njit(cache=True)
def grille2(o, h, l, c, sp, T, dirn, pb, ps_, pas, lot0, m, nmax, xstop, tps, pause, C0, ndays, retrait, rmax):
    """pb / ps_ : permission d'ouvrir un panier acheteur / vendeur (par bougie). Renvoie par jour : valeur, cumul
    (retraits − recharges), et stops (jour, perte), paniers, retraits, recharges, ruine (jour ou −1)."""
    bal = C0; n = 0; side = 0; sl = 0.0; slp = 0.0; last = 0.0; t0b = 0; halt = -1
    Ev = np.full(ndays, np.nan); Rv = np.full(ndays, np.nan)
    stops = np.zeros((4000, 2)); ns = 0; nb = 0
    ret = 0.0; rech = 0.0; nrech_mois = 0; mois = -1; ruine = -1; jour_prec = -1
    pts = np.zeros(4)
    for i in range(len(o)):
        day = T[i] // 86400
        if day != jour_prec:
            if jour_prec >= 0 and retrait > 0 and n == 0 and bal > C0 and ruine < 0:
                if retrait == 1 or day % 7 == 0:
                    ret += bal - C0; bal = C0
            jour_prec = day
        if day // 30 != mois:
            mois = day // 30; nrech_mois = 0
        pts[0] = o[i]
        if c[i] >= o[i]:
            pts[1] = l[i]; pts[2] = h[i]
        else:
            pts[1] = h[i]; pts[2] = l[i]
        pts[3] = c[i]
        for q in range(4):
            bid = pts[q]; ask = bid + sp[i]
            if n == 0:
                if q == 0 and day > halt and ruine < 0 and dirn[i] != 0:
                    okp = pb[i] if dirn[i] > 0 else ps_[i]
                    if okp:
                        side = dirn[i]
                        e = ask if side > 0 else bid
                        n = 1; sl = lot0; slp = lot0 * e; last = e; t0b = T[i]
                continue
            avg = slp / sl
            if side > 0 and bid >= avg + 2.0:
                bal += (sl * (avg + 2.0) - slp) * 100.0; n = 0; nb += 1
                continue
            if side < 0 and ask <= avg - 2.0:
                bal += (slp - sl * (avg - 2.0)) * 100.0; n = 0; nb += 1
                continue
            if tps > 0 and T[i] - t0b >= tps * 3600 and q == 3:
                bal += ((sl * bid - slp) if side > 0 else (slp - sl * ask)) * 100.0; n = 0; nb += 1
                continue
            saut = q == 0
            typ = 0; fill = 0.0
            while True:
                if side > 0:
                    pstop = (slp - xstop * bal / 100.0) / sl
                    nxt = last - pas
                    peut = n < nmax and ask <= nxt
                    if peut and (saut or nxt - sp[i] > pstop):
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
                    pstop = (slp + xstop * bal / 100.0) / sl
                    nxt = last + pas
                    peut = n < nmax and bid >= nxt
                    if peut and (saut or nxt + sp[i] < pstop):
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
                if ns < 4000:
                    stops[ns, 0] = day; stops[ns, 1] = fl
                ns += 1
                bal = max(bal + fl, 0.0); n = 0; halt = day + pause
                if bal < C0 and rmax > 0 and nrech_mois < rmax:
                    rech += C0 - bal; bal = C0; nrech_mois += 1
                elif bal < 0.05 * C0:
                    ruine = day; halt = 1 << 40
        if day < ndays:
            if n > 0:
                Ev[day] = bal + ((sl * c[i] - slp) * 100.0 if side > 0 else (slp - sl * (c[i] + sp[i])) * 100.0)
            else:
                Ev[day] = bal
            Rv[day] = ret - rech
    return Ev, Rv, stops[:min(ns, 4000)], nb, ret, rech, ruine


# ------------------------------------------------------------------------------------------------ masques (filtres)
def masques(d, P9):
    t = d.heure.values.astype(np.int64); tod = t % 86400; n = len(t)
    jlk = (tod >= 3 * 3600 + 300) & (tod < 18 * 3600)                       # heures de JLK
    asie = (tod >= 2 * 3600) & (tod < 10 * 3600)
    ann = LT.annonces(); hors = np.ones(n, bool)
    for a in ann:
        hors &= ~((t >= a - 3600) & (t < a + 7200))
    j = t // 86400
    df = pd.DataFrame({"j": j, "h": d.haut.values, "l": d.bas.values, "c": d.cloture.values}).groupby("j").agg(
        h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr = np.maximum(df.h - df.l, np.maximum((df.h - df.c.shift(1)).abs(), (df.l - df.c.shift(1)).abs()))
    calme_j = (tr.shift(1) < tr.shift(2).rolling(20).median()).reindex(j).fillna(False).values
    n2, _ = X.signaux(P9, t)
    veto_b = n2 != -1; veto_s = n2 != 1                                       # pas d'achat contre un bt_or vendeur
    veto_b &= n2 != 2; veto_s &= n2 != 2
    return dict(jlk=jlk, asie=asie, hors_annonces=hors, atr_calme=calme_j, veto_b=veto_b, veto_s=veto_s)


# ------------------------------------------------------------------------------------------------ rejeux
def _arr(d, ix=None, dc=None, mult=1.0):
    if ix is None:
        ix = np.arange(len(d)); dc = np.zeros(len(d))
    o = d.ouverture.values[ix] + dc; h = d.haut.values[ix] + dc; l = d.bas.values[ix] + dc; c = d.cloture.values[ix] + dc
    return o, h, l, c, d.sp.values[ix] * mult


def run_hist(d, cf, pb, ps_, C0=20000.0, mult=1.0, retrait=0, rmax=0):
    t = d.heure.values.astype(np.int64); T = t - t[0] // 86400 * 86400
    o, h, l, c, sp = _arr(d, mult=mult)
    dirn = X.sens_m30(c, T); nd = int(T[-1] // 86400) + 1
    lot0 = max(0.01, np.floor(0.01 * C0 / 20000.0 / 0.01 + 1e-9) * 0.01)
    E, R, st, nb, ret, rech, ru = grille2(o, h, l, c, sp, T, dirn, pb, ps_, cf["pas"], lot0, cf["m"], cf["N"], cf["x"],
                                          cf["tps"], cf.get("pause", 0), C0, nd, retrait, rmax)
    jours = pd.to_datetime(t[0] // 86400 * 86400 + np.arange(nd) * 86400, unit="s")
    return pd.Series(X.remplir(E, C0), index=jours), pd.Series(X.remplir(R, 0.0), index=jours), st, nb, ret, rech, ru


def mesures_jour(E, R, st):
    """Gain du jour de la grille (retraits compris) / valeur de la veille, jours de bourse, principal."""
    v = (E + R)[:M.FIN]; v = v[v.index.dayofweek < 5]
    r = v.diff() / E[:M.FIN][E[:M.FIN].index.dayofweek < 5].shift(1)
    r = r.dropna(); r = r[E[:M.FIN].reindex(r.index) > 0]
    mois = max(len(v) / 21.0, 1e-9)
    return dict(jour_median=float(r.median()) if len(r) else np.nan, jours_1pct=float((r >= 0.01).mean()) if len(r) else 0.0,
                stops_mois=len(st) / mois)


_J = {}


def _path(a):
    i, cf, C0, mult, retrait, rmax, mk = a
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
    o, h, l, c, sp = _arr(d, ix, dc, mult)
    dirn = X.sens_m30(c, T); nd = len(_J["B"][i]) * 7
    pb, ps_ = _J["masq"][mk][0][ix], _J["masq"][mk][1][ix]
    lot0 = max(0.01, np.floor(0.01 * C0 / 20000.0 / 0.01 + 1e-9) * 0.01)
    E, R, st, nb, ret, rech, ru = grille2(o, h, l, c, sp, T, dirn, pb, ps_, cf["pas"], lot0, cf["m"], cf["N"], cf["x"],
                                          cf["tps"], cf.get("pause", 0), C0, nd, retrait, rmax)
    return X.remplir(E, C0), X.remplir(R, 0.0), len(st), ru


def mc(cf, C0, part, masque, Eb, retrait=0, rmax=0):
    import multiprocessing as mp_
    with mp_.get_context("fork").Pool(4) as pool:
        Rs = pool.map(_path, [(i, cf, C0, 1.0, retrait, rmax, masque) for i in range(len(_J["B"]))], chunksize=50)
    Eg = np.array([r[0] for r in Rs]); Rg = np.array([r[1] for r in Rs])
    ns = np.array([r[2] for r in Rs]); ru = np.array([r[3] for r in Rs])
    # grille seule (son compte) : arrêt −34 % de sa propre valeur (retraits compris)
    vg = Eg + Rg
    hg = np.maximum.accumulate(np.maximum(vg, C0), axis=1)
    ag = (vg <= 0.66 * hg).any(axis=1)
    out = dict(g_arret=float(ag.mean()), g_mediane=float(np.median(vg[:, -1])), g_p10=float(np.quantile(vg[:, -1], 0.1)),
               stops_an=float(ns.mean()), ruine_poche=float((ru >= 0).mean()), net_sorti_med=float(np.median(Rg[:, -1])),
               net_sorti_p10=float(np.quantile(Rg[:, -1], 0.1)))
    if part < 1.0:
        tot = (1 - part) * Eb + Eg + Rg
        haut = np.maximum.accumulate(np.maximum(tot, M.DEPART), axis=1)
        touche = tot <= 0.66 * haut; arr = touche.any(axis=1)
        k = np.where(arr, touche.argmax(axis=1), tot.shape[1] - 1)
        fin = tot[np.arange(len(tot)), k]
        out.update(t_arret=float(arr.mean()), t_mediane=float(np.median(fin)), t_p10=float(np.quantile(fin, 0.1)))
    return out


def main(n_mc=2000, n_plac=200):
    import multiprocessing as mp_
    t0 = time.time()
    d, k = X.donnees()
    C1 = LL.courtes([]); P7 = LT.simule_t(d, **k)
    sem0, w0 = M.par_semaine(P7, C1); B = M.tirages(len(sem0), n_mc)
    CS1 = S.courtes_s(); VS1 = S.variantes(CS1, P7)
    Ca = VS1["R12_LES_DEUX"][0]; arg = dict(LT.V7, **VS1["R12_LES_DEUX"][1], q=1 / 3)
    P9 = LT.simule_t(d, tps=(4, 0.25, None), **k)
    sa, wa = M.par_semaine(P9, Ca)
    xb = M.rejeu(sa, P9, wa, **arg)
    sem = sa
    if wa != w0:
        sem = [[] for _ in range(wa - w0)] + sem if wa > w0 else sem[w0 - wa:]
    sem = sem[:len(sem0)] + [[] for _ in range(len(sem0) - len(sem))]
    X._J.update(sem=sem, B=B, P=P9, arg=arg)
    with mp_.get_context("fork").Pool(4) as pool:
        Rb = pool.map(X._bt, range(len(B)), chunksize=50)
    Eb = np.array([r[0] for r in Rb])
    Mk = masques(d, P9)
    jl = Mk["jlk"]
    masq = {"base": (jl, jl), "asie": (jl & Mk["asie"], jl & Mk["asie"]),
            "hors_annonces": (jl & Mk["hors_annonces"], jl & Mk["hors_annonces"]),
            "atr_calme": (jl & Mk["atr_calme"], jl & Mk["atr_calme"]),
            "veto_bt_or": (jl & Mk["veto_b"], jl & Mk["veto_s"])}
    brut = {"asie": (Mk["asie"], Mk["asie"]), "hors_annonces": (Mk["hors_annonces"], Mk["hors_annonces"]),
            "atr_calme": (Mk["atr_calme"], Mk["atr_calme"]), "veto_bt_or": (Mk["veto_b"], Mk["veto_s"])}
    _J.update(d=d, B=B, w0=w0, masq=masq)
    print("préparation %.0f s" % (time.time() - t0), flush=True)
    # ---------------- Y1
    L = []
    cfs = [dict(nom="JLK", pas=p, m=1.4, N=25, x=0.30, tps=0) for p in X.PAS]
    for p, m, N, x, tp in itertools.product(X.PAS, (1.0, 1.1, 1.2), (5, 8, 12), (0.02, 0.05, 0.10), (0, 4)):
        cfs.append(dict(nom="Y1", pas=p, m=m, N=N, x=x, tps=tp))
    for cf in cfs:
        E, R, st, nb, ret, rech, ru = run_hist(d, cf, jl, jl)
        E2, R2, st2, _, _, _, _ = run_hist(d, cf, jl, jl, mult=2.0)
        mj = mesures_jour(E, R, st)
        row = dict(cf, total=float(E[:M.FIN].iloc[-1] - 20000), res=float(E.iloc[-1] - E[:M.R0].iloc[-1]),
                   total_x2=float(E2[:M.FIN].iloc[-1] - 20000), stops=len(st), paniers=nb, **mj)
        row.update(mc(cf, 20000.0, 1.0, "base", Eb))
        L.append(row)
    Y1 = pd.DataFrame(L); Y1.to_csv(os.path.join(ICI, "donnees", "loty_y1.csv"), index=False)
    print("Y1 %.0f s" % (time.time() - t0), flush=True)
    ok = Y1[(Y1.nom == "Y1") & (Y1.g_arret <= 0.05) & (Y1.g_mediane >= 20000)]
    if len(ok):
        best = ok.sort_values(["jours_1pct", "g_mediane"], ascending=False).iloc[0]; choix = "sans ruine"
    else:
        best = Y1[Y1.nom == "Y1"].sort_values(["g_arret", "g_mediane"], ascending=[True, False]).iloc[0]; choix = "aucun sans ruine"
    cf1 = {k_: best[k_] for k_ in ("pas", "m", "N", "x", "tps")}
    cf1["N"] = int(cf1["N"]); cf1["tps"] = int(cf1["tps"])
    # ---------------- Y2
    E0, R0_, st0, _, _, _, _ = run_hist(d, cf1, jl, jl)
    tot0 = float(E0[:M.FIN].iloc[-1] - 20000); mj0 = mesures_jour(E0, R0_, st0)
    L2 = []
    g = np.random.default_rng(GY)
    for f in ("asie", "hors_annonces", "atr_calme", "veto_bt_or", "pause"):
        cff = dict(cf1, pause=1) if f == "pause" else cf1
        mb, ms = masq["base"] if f == "pause" else masq[f]
        E, R, st, nb, ret, rech, ru = run_hist(d, cff, mb, ms)
        E2, R2, _, _, _, _, _ = run_hist(d, cff, mb, ms, mult=2.0)
        tot = float(E[:M.FIN].iloc[-1] - 20000); mj = mesures_jour(E, R, st)
        stp = []
        if f == "pause":
            npj = len(st)
            for _ in range(n_plac):
                jours_i = d.heure.values.astype(np.int64) // 86400
                uj = np.unique(jours_i); ban = g.choice(uj, min(npj, len(uj)), replace=False)
                msk = jl & ~np.isin(jours_i, ban)
                Ep, _, _, _, _, _, _ = run_hist(d, cf1, msk, msk); stp.append(float(Ep[:M.FIN].iloc[-1] - 20000))
        else:
            rb, rs = brut[f]
            for _ in range(n_plac):
                kk = int(g.integers(288, len(rb) - 288))
                Ep, _, _, _, _, _, _ = run_hist(d, cf1, jl & np.roll(rb, kk), jl & np.roll(rs, kk))
                stp.append(float(Ep[:M.FIN].iloc[-1] - 20000))
        row = dict(filtre=f, total=tot, res=float(E.iloc[-1] - E[:M.R0].iloc[-1]), total_x2=float(E2[:M.FIN].iloc[-1] - 20000),
                   stops=len(st), paniers=nb, placebo_p=float((np.array(stp) >= tot).mean()), placebo_med=float(np.median(stp)), **mj)
        if f != "pause":
            row.update(mc(cf1, 20000.0, 1.0, f, Eb))
        L2.append(row)
    Y2 = pd.DataFrame(L2)
    from banc_loth import holm
    Y2["p_holm"] = holm(Y2.placebo_p.values)
    Y2["retenu"] = (Y2.p_holm < 0.05) & (Y2.jours_1pct >= mj0["jours_1pct"]) & (Y2.total >= tot0)
    Y2.to_csv(os.path.join(ICI, "donnees", "loty_y2.csv"), index=False)
    print("Y2 %.0f s" % (time.time() - t0), flush=True)
    ret_f = [f for f in Y2[Y2.retenu].filtre if f != "pause"]
    pause = int("pause" in set(Y2[Y2.retenu].filtre))
    pb = jl.copy(); ps_ = jl.copy()
    for f in ret_f:
        pb &= masq[f][0]; ps_ &= masq[f][1]
    masq["retenus"] = (pb, ps_); _J["masq"] = masq
    cf2 = dict(cf1, pause=pause)
    # ---------------- Y3 et Y4
    L3 = []
    for part, retrait, rmax in itertools.product((0.10, 0.25), (1, 2), (0, 1, 2)):
        C0 = part * M.DEPART
        E, R, st, nb, ret, rech, ru = run_hist(d, cf2, pb, ps_, C0=C0, retrait=retrait, rmax=rmax)
        E2, R2, _, _, _, _, _ = run_hist(d, cf2, pb, ps_, C0=C0, mult=2.0, retrait=retrait, rmax=rmax)
        Eb_h = xb
        tot = (1 - part) * Eb_h + E.reindex(Eb_h.index, method="ffill").fillna(C0) + R.reindex(Eb_h.index, method="ffill").fillna(0)
        tot2 = (1 - part) * Eb_h + E2.reindex(Eb_h.index, method="ffill").fillna(C0) + R2.reindex(Eb_h.index, method="ffill").fillna(0)
        hp, hr = M.mes_eq(tot[:M.FIN]), M.mes_eq(tot[M.R0 - pd.Timedelta(days=1):])
        row = dict(part=part, retrait="soir" if retrait == 1 else "semaine", recharges_mois=rmax, net_sorti_hist=float(R[:M.FIN].iloc[-1]),
                   retraits=ret, recharges=rech, ruine_poche_hist=ru >= 0, total_compte=hp["total"], res_compte=hr["total"],
                   total_x2_compte=float(M.mes_eq(tot2[:M.FIN])["total"]), **mesures_jour(E, R, st))
        row.update(mc(cf2, C0, part, "retenus", Eb, retrait, rmax))
        L3.append(row)
    Y3 = pd.DataFrame(L3); Y3.to_csv(os.path.join(ICI, "donnees", "loty_y3.csv"), index=False)
    b_arr = float(np.mean([r[1] for r in Rb]))
    cand = Y3[Y3.t_arret <= b_arr]
    y4 = cand.sort_values("net_sorti_med", ascending=False).iloc[0].to_dict() if len(cand) else None
    res = dict(choix_y1=choix, reglage_y1=cf1, filtres_retenus=ret_f + (["pause"] if pause else []), y4=y4,
               bt_or_seul=dict(arret=b_arr, mediane=float(np.median(Eb[:, -1])), p10=float(np.quantile(Eb[:, -1], 0.1))),
               y1_sans_filtre=mj0)
    json.dump(res, open(os.path.join(ICI, "donnees", "loty_resume.json"), "w"), indent=1, default=str)
    pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
    print(json.dumps(res, indent=1, default=str))
    print(Y1.sort_values("jours_1pct", ascending=False).head(25).round(3).to_string())
    print(Y2.round(3).to_string()); print(Y3.round(3).to_string())
    print("fin %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
