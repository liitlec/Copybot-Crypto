"""Banc Lot X (PRIORITES 16/12, demande écrite de Baptiste) : les grilles gratuites de l'ami de Baptiste (MQL5 Market,
vendeur Lucas I. I. Karabulut, v1.0) rejouées d'après leur DESCRIPTION PUBLIQUE, seules puis avec bt_or v10.
DESCRIPTIF (aucun placebo) ; CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL.

JLK GOLD (page 217417), tel que décrit :
 - sens : EMA 21 contre EMA 50 des clôtures M30 (dernière M30 fermée) ; un seul panier à la fois, dans ce sens ;
 - nouveau panier seulement de 03:05 à 18:00 serveur (heure de la bougie M5) ; ajouts et sorties à toute heure
   (hypothèse : la description ne dit pas que les heures bloquent la gestion d'un panier ouvert) ;
 - +1 position à chaque pas de grille CONTRE le prix (achat : ask <= dernière entrée − pas ; vente : bid >= dernière
   entrée + pas), lot du niveau n = lot de départ x 1,4^(n−1) arrondi à 0,01 (au moins 0,01), 25 positions au plus ;
 - sortie du panier entier quand le prix revient au prix moyen pondéré + 2 $ (20 pips) dans le bon sens ;
 - stop global : valeur <= 70 % du solde (−30 %) OU niveau de marge < 150 % (marge d'un lot = 0,413 x prix USC,
   mesurée sur le compte réel cent : 345 USC pour 0,22 lot à 3 794 $) -> tout est fermé au prix du moment ; la grille
   reprend le jour serveur suivant (hypothèse, pour compter les stops) ; solde jamais sous 0 (protection du courtier
   contre le solde négatif) ; sous 5 % de son capital de départ, la grille s'arrête pour de bon ;
 - NON publiés -> testés : pas = 2 / 5 / 10 / 20 $ ; lot de départ 0,01 (fixe) ou 0,01 par 10 000 USC du capital de
   la grille (choisi à l'ouverture de chaque panier).
 Moteur : bougies M5 or du jeu habituel (06/08/2025 -> 11/11/2026), chaque bougie en 4 temps (ouverture ; bas puis haut
 si elle monte, haut puis bas sinon ; clôture), spread de la bougie (et doublé) ; compte cent : 0,01 lot = 1 USC par $.
H3a GOLD GRID (page 217423) : NON rejoué : objectif de panier « dynamique » et table de lots non décrits ; tout chiffre
 serait inventé. Dit tel quel dans l'avis.
ENSEMBLE AVEC BT_OR V10 : deux sous-comptes sur le même compte de 20 000 USC : part x à la grille (0 / 25 / 50 / 75 /
 100 %), le reste à bt_or v10 (bt_or_plus v4 + sortie au temps + R12 + budget 1/3, son budget et son arrêt sur sa part ;
 résultats proportionnels à sa part) ; ARRÊT DU COMPTE −34 % du plus haut de la valeur TOTALE (contrôlé en fin de jour
 pour la somme ; chaque robot garde ses propres sécurités).
MESURES : rejeu historique 08/2025 -> 31/08/2026 (principal) et 01/09 -> 11/11/2026 (réserve), spread doublé ;
 corrélation des gains journaliers grille / bt_or ; stops −30 % de la grille (date, perte) et gain de bt_or le jour même
 et les 5 jours suivants ; 2 000 parcours de 12 mois (mêmes semaines que bt_or ; pour la grille, les bougies des
 semaines tirées sont raccordées bout à bout, prix décalé pour être continu, EMA recalculée) : P(arrêt), médiane,
 10e centile, nombre moyen de stops −30 % de la grille.
Usage : python3 banc_lotx.py
"""
import os, json, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_lott as LT, banc_lots as S
M, G, LL = LT.M, LT.G, LT.LL
ICI = os.path.dirname(os.path.abspath(__file__))
try:
    from numba import njit
except ImportError:                       # sans numba : même calcul, beaucoup plus lent
    def njit(*a, **k):
        return (lambda f: f) if not (len(a) == 1 and callable(a[0])) else a[0]

PAS = (2.0, 5.0, 10.0, 20.0)
PARTS = (0.0, 0.25, 0.5, 0.75, 1.0)


@njit(cache=True)
def sens_m30(c, T):
    """+1 / −1 selon EMA21 contre EMA50 des clôtures M30 fermées (0 tant que 50 M30 ne sont pas vues)."""
    n = len(c); out = np.zeros(n, np.int8)
    a21, a50 = 2.0 / 22.0, 2.0 / 51.0
    e21 = 0.0; e50 = 0.0; k = 0; g = T[0] // 1800; last = c[0]; d = 0
    for i in range(n):
        gi = T[i] // 1800
        if gi != g:
            if k == 0:
                e21 = last; e50 = last
            else:
                e21 += a21 * (last - e21); e50 += a50 * (last - e50)
            k += 1; g = gi
            d = 0 if k < 50 else (1 if e21 > e50 else -1)
        out[i] = d; last = c[i]
    return out


@njit(cache=True)
def grille(o, h, l, c, sp, T, dirn, heure_ok, pas, lot0, prop, C0, ndays):
    """Rejoue JLK Gold. Renvoie valeur et solde en fin de jour (jour = T // 86400, 0..ndays-1), et les stops."""
    bal = C0; n = 0; side = 0; sl = 0.0; slp = 0.0; last = 0.0; lot_b = 0.01; halt = -1
    Ev = np.full(ndays, np.nan); Bv = np.full(ndays, np.nan)
    stops = np.zeros((2000, 3))       # jour, perte, type (1 = −30 %, 2 = marge)
    ns = 0; nb = 0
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
            if n == 0:
                if q == 0 and day > halt and heure_ok[i] and dirn[i] != 0:
                    side = dirn[i]
                    if prop:
                        lot_b = max(0.01, np.floor(0.01 * bal / 10000.0 / 0.01 + 1e-9) * 0.01)
                    else:
                        lot_b = lot0
                    e = ask if side > 0 else bid
                    n = 1; sl = lot_b; slp = lot_b * e; last = e
                continue
            avg = slp / sl
            if side > 0:
                if bid >= avg + 2.0:
                    bal += (sl * (avg + 2.0) - slp) * 100.0; n = 0; nb += 1
                    continue
                while n < 25 and ask <= last - pas:
                    e = last - pas
                    lt = max(0.01, np.round(lot_b * 1.4 ** n, 2))
                    sl += lt; slp += lt * e; last = e; n += 1
                fl = (sl * bid - slp) * 100.0
            else:
                if ask <= avg - 2.0:
                    bal += (slp - sl * (avg - 2.0)) * 100.0; n = 0; nb += 1
                    continue
                while n < 25 and bid >= last + pas:
                    e = last + pas
                    lt = max(0.01, np.round(lot_b * 1.4 ** n, 2))
                    sl += lt; slp += lt * e; last = e; n += 1
                fl = (slp - sl * ask) * 100.0
            eq = bal + fl
            marge = sl * 0.413 * bid
            typ = 0
            if eq <= 0.7 * bal:
                typ = 1
            elif marge > 0 and eq / marge < 1.5:
                typ = 2
            if typ > 0:
                if ns < 2000:
                    stops[ns, 0] = day; stops[ns, 1] = fl; stops[ns, 2] = typ
                ns += 1
                bal = max(bal + fl, 0.0); n = 0; halt = day
                if bal < 0.05 * C0:          # compte de la grille vidé : plus rien
                    halt = 1 << 40
        if day < ndays:
            if n > 0:
                Ev[day] = bal + ((sl * c[i] - slp) * 100.0 if side > 0 else (slp - sl * (c[i] + sp[i])) * 100.0)
            else:
                Ev[day] = bal
            Bv[day] = bal
    return Ev, Bv, stops[:min(ns, 2000)], nb


def remplir(E, depart):
    """Jours sans bougie : valeur de la veille."""
    out = np.empty_like(E); v = depart
    for j in range(len(E)):
        if E[j] == E[j]:
            v = E[j]
        out[j] = v
    return out


def donnees():
    d, k = G.jeu_m5(); k.pop("bars_h")
    t = d.heure.values.astype(np.int64)
    tod = t % 86400
    d["heure_ok"] = (tod >= 3 * 3600 + 300) & (tod < 18 * 3600)
    return d, k


def historique(d, pas, prop, C0, mult=1.0):
    t = d.heure.values.astype(np.int64); T = t - t[0] // 86400 * 86400
    o, h, l, c = (d[x].values.astype(np.float64) for x in ("ouverture", "haut", "bas", "cloture"))
    sp = d.sp.values.astype(np.float64) * mult
    dirn = sens_m30(c, T)
    nd = int(T[-1] // 86400) + 1
    E, B, st, nb = grille(o, h, l, c, sp, T, dirn, d.heure_ok.values, pas, 0.01, prop, C0, nd)
    jours = pd.to_datetime(t[0] // 86400 * 86400 + np.arange(nd) * 86400, unit="s")
    return pd.Series(remplir(E, C0), index=jours), st, nb, jours


def chemin_grille(d, B_i, sem_w0, pas, prop, C0, mult=1.0):
    """Bougies des semaines tirées, raccordées (prix décalé pour être continu)."""
    t = d.heure.values.astype(np.int64)
    idx, Ts, off = [], [], []
    decal = 0.0; prev = None
    c_all = d.cloture.values; o_all = d.ouverture.values
    for kb, wi in enumerate(B_i):
        a = M.SEM0 + (sem_w0 + wi) * 604800
        i0, i1 = np.searchsorted(t, a), np.searchsorted(t, a + 604800)
        if i1 <= i0:
            continue
        if prev is not None:
            decal = prev - o_all[i0]
        idx.append(np.arange(i0, i1)); Ts.append(kb * 604800 + (t[i0:i1] - a)); off.append(np.full(i1 - i0, decal))
        prev = c_all[i1 - 1] + decal
    ix = np.concatenate(idx); T = np.concatenate(Ts).astype(np.int64); dc = np.concatenate(off)
    o = d.ouverture.values[ix] + dc; h = d.haut.values[ix] + dc; l = d.bas.values[ix] + dc; c = d.cloture.values[ix] + dc
    sp = d.sp.values[ix] * mult
    dirn = sens_m30(c, T)
    nd = len(B_i) * 7
    E, Bv, st, nb = grille(o, h, l, c, sp, T, dirn, d.heure_ok.values[ix], pas, 0.01, prop, C0, nd)
    return remplir(E, C0), st


_J = {}


def _bt(i):
    J = []
    r = M.chemin(_J["sem"], _J["B"][i], _J["P"], journal=J, **_J["arg"])
    nd = len(_J["B"][i]) * 7; E = np.full(nd, np.nan)
    for T_, e in J:
        j = int(T_ // 86400)
        if j < nd:
            E[j] = e
    return remplir(E, M.DEPART), bool(r["arret"])


def _gr(a):
    i, pas, prop, C0 = a
    return chemin_grille(_J["d"], _J["B"][i], _J["w0"], pas, prop, C0)


def total_mesures(Eb, Eg, part):
    """Somme des deux sous-comptes, arrêt −34 % du plus haut de la valeur totale (fin de jour)."""
    tot = (1 - part) * Eb + Eg
    haut = np.maximum.accumulate(np.maximum(tot, M.DEPART), axis=1)
    touche = tot <= 0.66 * haut
    arret = touche.any(axis=1)
    k = np.where(arret, touche.argmax(axis=1), tot.shape[1] - 1)
    fin = tot[np.arange(len(tot)), k]
    return arret, fin


def main(n_mc=2000):
    import multiprocessing as mp_
    t0 = time.time()
    d, k = donnees()
    C1 = LL.courtes([]); P7 = LT.simule_t(d, **k)
    sem0, w0 = M.par_semaine(P7, C1); B = M.tirages(len(sem0), n_mc)
    CS1, CS2 = S.courtes_s(), S.courtes_s(mult=2.0)
    VS1, VS2 = S.variantes(CS1, P7), S.variantes(CS2, P7, mult=2.0)
    Ca, Cb = VS1["R12_LES_DEUX"][0], VS2["R12_LES_DEUX"][0]
    arg = dict(LT.V7, **VS1["R12_LES_DEUX"][1], q=1 / 3)
    P9 = LT.simule_t(d, tps=(4, 0.25, None), **k); P9b = LT.simule_t(d, tps=(4, 0.25, None), mult=2.0, **k)
    sa, wa = M.par_semaine(P9, Ca); sb, wb = M.par_semaine(P9b, Cb)
    # --- historique : bt_or v10 et grilles
    xb = M.rejeu(sa, P9, wa, **arg); xb2 = M.rejeu(sb, P9b, wb, **arg)
    gb = xb.diff()
    H = []; STOPS = []
    for pas in PAS:
        for prop in (False, True):
            for part in PARTS[1:]:
                C0 = part * M.DEPART
                eg, st, nb, jours = historique(d, pas, prop, C0)
                eg2, st2, _, _ = historique(d, pas, prop, C0, mult=2.0)
                eg = eg.reindex(xb.index, method="ffill").fillna(C0); eg2 = eg2.reindex(xb.index, method="ffill").fillna(C0)
                tot = (1 - part) * xb + eg; tot2 = (1 - part) * xb2 + eg2
                hp, hr, h2 = M.mes_eq(tot[:M.FIN]), M.mes_eq(tot[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(tot2[:M.FIN])
                corr = float(eg.diff().corr(gb)) if part > 0 else np.nan
                pire = float((tot / tot.cummax() - 1).min())
                H.append(dict(pas=pas, lot="0,01/10k" if prop else "0,01", part_grille=part, total=hp["total"],
                              g_creux=hp["g_creux"], res_total=hr["total"], total_x2=h2["total"], pire_recul=pire,
                              corr_jour=corr, stops=len(st), stops_x2=len(st2), paniers_grille=nb,
                              grille_seule=float(eg[:M.FIN].iloc[-1] - C0), grille_seule_res=float(eg.iloc[-1] - eg[:M.R0].iloc[-1])))
                if part == 1.0:
                    for s_ in st:
                        j = jours[int(s_[0])]
                        bt_j = gb.reindex(pd.date_range(j, periods=6, freq="D")).fillna(0)
                        STOPS.append(dict(pas=pas, lot="0,01/10k" if prop else "0,01", jour=str(j.date()), perte=float(s_[1]),
                                          type="−30 %" if s_[2] == 1 else "marge", bt_or_jour=float(bt_j.iloc[0]),
                                          bt_or_5j_suivants=float(bt_j.iloc[1:].sum())))
        print("historique pas", pas, "%.0f s" % (time.time() - t0), flush=True)
    Hd = pd.DataFrame(H); Hd.to_csv(os.path.join(ICI, "donnees", "lotx_historique.csv"), index=False)
    pd.DataFrame(STOPS).to_csv(os.path.join(ICI, "donnees", "lotx_stops.csv"), index=False)
    # --- 2 000 parcours
    sem = sa
    if wa != w0:
        sem = [[] for _ in range(wa - w0)] + sem if wa > w0 else sem[w0 - wa:]
    sem = sem[:len(sem0)] + [[] for _ in range(len(sem0) - len(sem))]
    _J.update(sem=sem, B=B, P=P9, arg=arg, d=d, w0=w0)
    with mp_.get_context("fork").Pool(4) as pool:
        R = pool.map(_bt, range(len(B)), chunksize=50)
    Eb = np.array([r[0] for r in R])
    print("bt_or parcours %.0f s" % (time.time() - t0), flush=True)
    MC = []
    MC.append(dict(pas=np.nan, lot="-", part_grille=0.0, p_arret=float(np.mean([r[1] for r in R])),
                   mediane=float(np.median(Eb[:, -1])), p10=float(np.quantile(Eb[:, -1], 0.1)), stops_moy=0.0))
    for pas in PAS:
        for prop in (False, True):
            for part in PARTS[1:]:
                C0 = part * M.DEPART
                with mp_.get_context("fork").Pool(4) as pool:
                    G_ = pool.map(_gr, [(i, pas, prop, C0) for i in range(len(B))], chunksize=50)
                Eg = np.array([g[0] for g in G_]); ns = np.array([len(g[1]) for g in G_])
                ar, fin = total_mesures(Eb, Eg, part)
                MC.append(dict(pas=pas, lot="0,01/10k" if prop else "0,01", part_grille=part, p_arret=float(ar.mean()),
                               mediane=float(np.median(fin)), p10=float(np.quantile(fin, 0.1)), stops_moy=float(ns.mean()),
                               part_au_moins_1_stop=float((ns > 0).mean())))
            print("parcours pas", pas, "%.0f s" % (time.time() - t0), flush=True)
    MCd = pd.DataFrame(MC); MCd.to_csv(os.path.join(ICI, "donnees", "lotx_parcours.csv"), index=False)
    pd.set_option("display.width", 300); pd.set_option("display.max_columns", 30)
    print(Hd.round(3).to_string()); print(MCd.round(3).to_string())


if __name__ == "__main__":
    main()
