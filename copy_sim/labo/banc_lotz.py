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


# ------------------------------------------------------------------------------------------------ parcours (Z1, Z3)
_J = {}


def _chemin(a):
    """Une semaine tirée après l'autre (bougies raccordées) ; renvoie valeur et cumul retiré par jour, stops, ruine."""
    i, cf, lot0, C0, retrait, mk = a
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
    pb, ps_ = _J["masq"][mk][0][ix], _J["masq"][mk][1][ix]
    E, R, st, nb, ret, rech, ru = Y.grille2(o, h, l, c, sp, T, dirn, pb, ps_, cf["pas"], lot0, cf["m"], cf["N"], cf["x"],
                                            cf["tps"], 0, C0, nd, retrait, 0)
    return X.remplir(E, C0), X.remplir(R, 0.0), len(st), ru


def mc_grille(cf, lot0, C0=20000.0, retrait=0, mk="jlk"):
    import multiprocessing as mp_
    with mp_.get_context("fork").Pool(4) as pool:
        Rs = pool.map(_chemin, [(i, cf, lot0, C0, retrait, mk) for i in range(len(_J["B"]))], chunksize=50)
    return np.array([r[0] for r in Rs]), np.array([r[1] for r in Rs]), np.array([r[2] for r in Rs])


def preparer(n_mc=2000, avec_bt=False):
    d, k = X.donnees()
    C1 = LT.LL.courtes([]); P7 = LT.simule_t(d, **k)
    sem0, w0 = M.par_semaine(P7, C1); B = M.tirages(len(sem0), n_mc)
    P9 = LT.simule_t(d, tps=(4, 0.25, None), **k)
    tod = d.heure.values % 86400
    jl = (tod >= 3 * 3600 + 300) & (tod < 18 * 3600)
    _J.update(d=d, B=B, w0=w0, masq={"jlk": (jl, jl)}, P9=P9)
    Eb = None
    if avec_bt:
        import banc_lots as S_
        CS1 = S_.courtes_s(); VS1 = S_.variantes(CS1, P7)
        Ca = VS1["R12_LES_DEUX"][0]; arg = dict(LT.V7, **VS1["R12_LES_DEUX"][1], q=1 / 3)
        sa, wa = M.par_semaine(P9, Ca)
        sem = sa
        if wa != w0:
            sem = [[] for _ in range(wa - w0)] + sem if wa > w0 else sem[w0 - wa:]
        sem = sem[:len(sem0)] + [[] for _ in range(len(sem0) - len(sem))]
        X._J.update(sem=sem, B=B, P=P9, arg=arg)
        import multiprocessing as mp_
        with mp_.get_context("fork").Pool(4) as pool:
            Rb = pool.map(X._bt, range(len(B)), chunksize=50)
        Eb = (np.array([r[0] for r in Rb]), float(np.mean([r[1] for r in Rb])))
    return d, jl, Eb


def mesure_periode(d, debut, fin, cf, lot0, chauffe_j=5, perm_extra=None):
    x, perm = periode(d, debut, fin, chauffe_j)
    if perm_extra is not None:
        perm = perm & perm_extra(x)
    E, sj, nb = rejoue(x, perm, cf, lot0)
    mo, tot = par_mois(E, sj, debut)
    nm = max(len(mo), 1)
    return dict(jour_median=tot["jour_median"], jours_1pct=tot["jours_1pct"], stops_mois=tot["stops"] / nm, x=tot["x"],
                compose_jour=tot["compose_jour"], pire_mois=float(mo.resultat_pct.min()) if len(mo) else np.nan)


# ------------------------------------------------------------------------------------------------ Z1
def z1():
    t0 = time.time()
    d, jl, _ = preparer()
    L = []
    for pas, k_, m, N in itertools.product((10.0, 15.0, 20.0, 25.0, 30.0), (1, 2, 3, 4), (1.2, 1.3, 1.4), (8, 12, 25)):
        cf = dict(pas=pas, m=m, N=N, x=0.30, tps=0)
        ins = mesure_periode(d, "2026-02-01", "2026-10-01", cf, 0.01 * k_)
        L.append(dict(pas=pas, lot=0.01 * k_, m=m, N=N, **{"in_" + a: b for a, b in ins.items()}))
    Z = pd.DataFrame(L)
    cible = Z[(Z.in_jour_median >= 0.01) & (Z.in_stops_mois <= 0.5)]
    if len(cible):
        sel = cible.sort_values("in_jour_median", ascending=False); choix = "cible atteinte"
    else:
        Z["_ok"] = Z.in_stops_mois <= 0.5
        sel = Z.sort_values(["_ok", "in_jour_median"], ascending=[False, False]).head(5); choix = "cible non atteinte : 5 plus proches"
    R = []
    for r in sel.head(10).itertuples():
        cf = dict(pas=r.pas, m=r.m, N=int(r.N), x=0.30, tps=0)
        a = mesure_periode(d, "2025-08-06", "2026-02-01", cf, r.lot, chauffe_j=2)
        b = mesure_periode(d, "2026-10-01", "2026-11-12", cf, r.lot)
        Eg, Rg, ns = mc_grille(cf, r.lot)
        hg = np.maximum.accumulate(np.maximum(Eg, 20000.0), axis=1)
        R.append(dict(pas=r.pas, lot=r.lot, m=r.m, N=int(r.N), **{"in_" + c: getattr(r, "in_" + c) for c in
                      ("jour_median", "jours_1pct", "stops_mois", "x", "compose_jour", "pire_mois")},
                      **{"hors1_" + c: v for c, v in a.items()}, **{"hors2_" + c: v for c, v in b.items()},
                      mc_arret=float((Eg <= 0.66 * hg).any(axis=1).mean()), mc_mediane=float(np.median(Eg[:, -1])),
                      mc_p10=float(np.quantile(Eg[:, -1], 0.1)), mc_stops_an=float(ns.mean())))
        print("Z1", len(R), "%.0f s" % (time.time() - t0), flush=True)
    Rd = pd.DataFrame(R)
    Z.drop(columns=[c for c in Z.columns if c.startswith("_")]).to_csv(os.path.join(ICI, "donnees", "lotz_z1_reglage.csv"), index=False)
    Rd.to_csv(os.path.join(ICI, "donnees", "lotz_z1_retenus.csv"), index=False)
    json.dump(dict(choix=choix, n_cibles=int(len(cible))), open(os.path.join(ICI, "donnees", "lotz_z1.json"), "w"))
    pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
    print(choix, len(cible)); print(Rd.round(4).to_string())


# ------------------------------------------------------------------------------------------------ Z2
def efficacite_10j(x):
    """Par bougie : efficacité directionnelle des 10 jours précédents (connue la veille)."""
    j = x.heure.values // 86400
    cj = pd.Series(x.cloture.values).groupby(j).last()
    ch = cj.diff().abs()
    eff = (cj - cj.shift(10)).abs() / ch.rolling(10).sum()
    return eff.shift(1).reindex(j).values


def reglage_z2():
    f = os.path.join(ICI, "donnees", "lotz_z1_retenus.csv")
    if os.path.exists(f):
        r = pd.read_csv(f).iloc[0]
        return dict(pas=float(r.pas), m=float(r.m), N=int(r.N), x=0.30, tps=0), float(r.lot)
    return dict(JLK, pas=10.0), 0.01


def z2(n_plac=200):
    d, jl, _ = preparer(n_mc=10)
    cf, lot0 = reglage_z2()
    # caractéristiques mensuelles et résultat mensuel de la grille (départ 20 000 chaque mois)
    t = d.heure.values; j = t // 86400
    df = pd.DataFrame({"j": j, "o": d.ouverture.values, "h": d.haut.values, "l": d.bas.values, "c": d.cloture.values})
    D = df.groupby("j").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr = np.maximum(D.h - D.l, np.maximum((D.h - D.c.shift(1)).abs(), (D.l - D.c.shift(1)).abs()))
    D["atr"] = tr.rolling(20).mean().shift(1); D["ampl"] = (D.h - D.l) / D.atr; D["tend"] = (D.c - D.o).abs() > D.atr
    D["date"] = pd.to_datetime(D.index * 86400, unit="s"); D["mois"] = D.date.dt.to_period("M")
    gaps = pd.Series((np.abs(d.ouverture.values[1:] - d.cloture.values[:-1]) > 5), index=pd.to_datetime(t[1:], unit="s"))
    L = []
    for m_, g in D.groupby("mois"):
        deb, fin = m_.start_time, m_.end_time + pd.Timedelta(seconds=1)
        if deb < pd.Timestamp("2025-08-10"):
            continue
        r = mesure_periode(d, str(deb.date()), str(fin.date()), cf, lot0)
        L.append(dict(mois=str(m_), atr=float(g.atr.mean()), ampl=float(g.ampl.mean()), part_tendance=float(g.tend.mean()),
                      efficacite=float(abs(g.c.iloc[-1] - g.o.iloc[0]) / (g.c - g.o).abs().sum()),
                      trous_5=int(gaps[(gaps.index >= deb) & (gaps.index < fin)].sum()),
                      annonces=int(((LT.annonces() >= deb.timestamp()) & (LT.annonces() < fin.timestamp())).sum()),
                      grille_pct=r["x"] - 1, grille_stops=r["stops_mois"]))
    Mo = pd.DataFrame(L)
    corr = Mo[["atr", "ampl", "part_tendance", "efficacite", "trous_5", "annonces"]].corrwith(Mo.grille_pct).to_dict()
    # règle : efficacité 10 j < seuil (médiane sur la période de réglage) ; deux sens
    eff_all = efficacite_10j(d)
    R = []
    g = np.random.default_rng(5122026 + 71)
    for nom, (r0, r1), (t0_, t1_) in (("regle_2025_juge_2026", ("2025-08-06", "2026-02-01"), ("2026-02-01", "2026-11-12")),
                                      ("regle_2026_juge_2025", ("2026-02-01", "2026-11-12"), ("2025-08-06", "2026-02-01"))):
        msk = (t >= pd.Timestamp(r0).timestamp()) & (t < pd.Timestamp(r1).timestamp())
        seuil = float(np.nanmedian(eff_all[msk]))
        favor = lambda x: np.nan_to_num(efficacite_10j(x), nan=1.0) < seuil
        sans = mesure_periode(d, t0_, t1_, cf, lot0, chauffe_j=2 if t0_ < "2025-09" else 5)
        avec = mesure_periode(d, t0_, t1_, cf, lot0, chauffe_j=2 if t0_ < "2025-09" else 5, perm_extra=favor)
        x_, perm_ = periode(d, t0_, t1_, 2 if t0_ < "2025-09" else 5)
        fav = favor(x_); jx = x_.heure.values // 86400
        jours_u = np.unique(jx[perm_]); n_ban = len(np.unique(jx[perm_ & ~fav]))
        st = []
        for _ in range(n_plac):
            ban = g.choice(jours_u, min(n_ban, len(jours_u)), replace=False)
            E, sj, nb = rejoue(x_, perm_ & ~np.isin(jx, ban), cf, lot0)
            st.append(float(E.iloc[-1] / 20000.0))
        R.append(dict(regle=nom, seuil=seuil, jours_interdits=n_ban, **{"sans_" + a: b for a, b in sans.items()},
                      **{"avec_" + a: b for a, b in avec.items()}, placebo_p=float((np.array(st) >= avec["x"]).mean()),
                      placebo_med_x=float(np.median(st))))
    Rd = pd.DataFrame(R)
    Mo.to_csv(os.path.join(ICI, "donnees", "lotz_z2_mois.csv"), index=False)
    Rd.to_csv(os.path.join(ICI, "donnees", "lotz_z2_regle.csv"), index=False)
    json.dump(dict(reglage=cf, lot=lot0, correlations=corr), open(os.path.join(ICI, "donnees", "lotz_z2.json"), "w"), indent=1)
    pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
    print(Mo.round(3).to_string()); print(corr); print(Rd.round(4).to_string())


# ------------------------------------------------------------------------------------------------ Z3
def z3():
    d, jl, (Eb, b_arr) = preparer(avec_bt=True)
    cf, lot0 = reglage_z2()
    t = d.heure.values
    msk = (t >= pd.Timestamp("2025-08-06").timestamp()) & (t < pd.Timestamp("2026-02-01").timestamp())
    eff = efficacite_10j(d); seuil = float(np.nanmedian(eff[msk]))
    fav = np.nan_to_num(eff, nan=1.0) < seuil
    n2, _ = X.signaux(_J["P9"], t.astype(np.int64))
    vb = (n2 != -1) & (n2 != 2); vs = (n2 != 1) & (n2 != 2)
    _J["masq"]["bascule"] = (jl & fav & vb, jl & fav & vs)
    L = [dict(montage="bt_or seul", t_arret=b_arr, t_mediane=float(np.median(Eb[:, -1])), t_p10=float(np.quantile(Eb[:, -1], 0.1)))]
    for mk, retrait in (("jlk", 0), ("bascule", 0), ("bascule", 1)):
        part = 0.25; C0 = part * 20000.0
        Eg, Rg, ns = mc_grille(cf, max(0.01, round(lot0 * part, 2)), C0=C0, retrait=retrait, mk=mk)
        tot = (1 - part) * Eb + Eg + Rg
        haut = np.maximum.accumulate(np.maximum(tot, 20000.0), axis=1)
        touche = tot <= 0.66 * haut; arr = touche.any(axis=1)
        kk = np.where(arr, touche.argmax(axis=1), tot.shape[1] - 1)
        fin = tot[np.arange(len(tot)), kk]
        L.append(dict(montage="25 %% grille %s%s + 75 %% bt_or" % ("toujours" if mk == "jlk" else "en bascule",
                                                                  ", retrait le soir" if retrait else ""),
                      t_arret=float(arr.mean()), t_mediane=float(np.median(fin)), t_p10=float(np.quantile(fin, 0.1)),
                      grille_stops_an=float(ns.mean()), net_retire_med=float(np.median(Rg[:, -1]))))
    Rd = pd.DataFrame(L); Rd.to_csv(os.path.join(ICI, "donnees", "lotz_z3.csv"), index=False)
    print(dict(reglage=cf, lot=lot0, seuil=seuil)); print(Rd.round(3).to_string())


if __name__ == "__main__":
    {"z0": z0, "z1": z1, "z2": z2, "z3": z3}[sys.argv[1]]()
