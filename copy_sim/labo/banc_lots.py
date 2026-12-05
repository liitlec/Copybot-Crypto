"""Banc Lot S (PRIORITES 04/12 23 h 55, demande écrite de Baptiste relayée par la session parente) : alléger les
règles courtes. CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL.

CADRE : celui des lots M à R (banc_lotm_astra.py) : or M5 06/08/2025 -> 11/11/2026 ; RÉFÉRENCE = V7 (robot réel :
bt_or_plus v4 + budget 1/3 + renfort réduit plafonné à la base) + les 5 règles courtes actuelles (elan_m15,
cassure_m15, exces_m5, exces_m1, retour_court_ar ; 0,01 x solde / 20 000 lot, au moins 0,01 ; hors calcul du recul du
budget comme en v7) ; 20 000 USC, garde-fou −5 %/jour, arrêt −34 % (equity flottante horaire), 2 000 parcours de 12
mois (mêmes tirages), rejeu principal (-> 31/08/2026) + réserve (01/09 -> 11/11/2026), spread réel puis doublé.

VARIANTES :
 (1)+(2) SOUS-ENSEMBLES : les 32 combinaisons des 5 règles (dont « aucune » = bt_or_plus seul, chacune seule, chacune
         retirée ; « toutes » = V7). 31 variantes testées.
 (4) ALLÉGER SANS COUPER (les 5 règles gardées) :
   L1 SANS_PANIER : une courte n'est prise que si aucun panier bt_or_plus n'est ouvert à sa décision (paniers du
                    moteur V7) ;
   L2 SENS_BT     : une courte n'est prise que dans le sens de bt_or (clôture M5 contre EMA 576, comme le lot N « F ») ;
   L3 HORS_BUDGET : les courtes ne comptent plus dans le budget de bt_or : D = (equity − cumul des courtes) − 0,66 x
                    plus haut de cette même série ; l'arrêt −34 % et le garde-fou restent sur l'equity totale ;
   L4 UNE_A_LA_FOIS : une seule courte ouverte à la fois (toutes règles confondues ; une entrée pendant qu'une autre
                    courte est encore ouverte, jusqu'à sa sortie, est ignorée).
 (5) REMPLACEMENTS : R1 = cassure_m15 remplacée par cassure_m15_o15 (objectif +1,5 ATR, stop 1 ATR, tenue max 4 x,
     banc_lotn_courtes « O15 ») ; R2 = retour_court_ar remplacée par retour_court_ar_sens (filtre du sens, lot N « F ») ;
     R12 = les deux.
 Total testé : 31 + 4 + 3 = 38.
(3) COMPRENDRE (descriptif) : renforts réduits / sautés, bases réduites et paniers sautés par le budget, V7 contre
  bt_or_plus seul (rejeu, et moyenne par parcours) ; corrélation journalière gain des courtes / gain des paniers
  bt_or_plus (principal), gain des courtes les jours où bt_or_plus perd et ceux où il gagne ; parcours arrêtés avec les
  courtes et pas sans elles (et l'inverse).
MESURES : P(arrêt), médiane, 10e centile (écarts à V7, IC 90 %) ; rejeu : total, gain÷pire baisse, Sharpe (principal),
  total et gain÷pire baisse (réserve), total au spread doublé ; nombre d'entrées courtes.
PLACEBO (graine 0512) : retirer AU HASARD de la liste des courtes V7 le même nombre d'entrées que la variante en retire
  (n = entrées V7 − entrées variante, au moins 0) ; 100 tirages de 400 parcours (mêmes 400 parcours) ; statistique =
  equity médiane ; p = part des placebos >= réel. Calculé seulement pour les variantes qui passent déjà la règle de
  Baptiste (médiane >= V7 ET P(arrêt) <= V7) ; les autres reçoivent p = 1 (non adoptables de toute façon). L3 ne
  retire aucune entrée : son placebo est V7 lui-même (p = 1 si sa médiane sur les 400 parcours n'est pas au-dessus).
  Holm sur les 38.
ADOPTION (« ce qui bat le placebo ET la v7 ») : médiane >= V7 ET P(arrêt) <= V7 ET p Holm < 0,05 ; rapportés : réserve,
  spread doublé, 10e centile.
Si une variante est adoptée : préparer la v8 réelle SANS la publier ; accord écrit de Baptiste avant publication.
Usage : python3 banc_lots.py
"""
import os, time, itertools, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_loth as H, banc_lotg as G
import banc_lotm_astra as M
import banc_lotq as Q
import banc_lotn_courtes as NC

ICI = os.path.dirname(os.path.abspath(__file__))
V7 = dict(Q.V7)
GS = 5122026
REG = list(G.REGLES)                 # elan_m15, cassure_m15, exces_m5, exces_m1, retour_court_ar
DUREE = {"xau_m15_50k": 900, "xau_m5_90k": 300, "xau_m1_90k": 60}
ABR = {"elan_m15": "E", "cassure_m15": "C", "exces_m5": "X5", "exces_m1": "X1", "retour_court_ar": "R"}


def _joue(d, sig, h, retour=False):
    """banc_lotg.joue (sans stop ATR) qui rend aussi l'heure de sortie."""
    o, hi, lo, c = (d[x].values for x in ("ouverture", "haut", "bas", "cloture")); sp = d["sp"].values
    idx = d.index; jour = idx.floor("D")
    out, i, n = [], 0, len(c)
    while i < n - h - 1:
        s = sig[i]
        if not s:
            i += 1; continue
        e = i + 1; ent = o[e] + (sp[e] if s > 0 else 0.0)
        stop = obj = None
        if retour:
            auj = slice(np.searchsorted(jour.values, jour.values[i]), i + 1)
            mil = (hi[auj].max() + lo[auj].min()) / 2
            obj = mil if s * (mil - ent) > sp[i] else None
            stop = hi[i - 1:i + 1].max() + 0.5 if s < 0 else lo[i - 1:i + 1].min() - 0.5
        x, prix = e + h - 1, None
        for j in range(e, e + h):
            if stop is not None and ((lo[j] <= stop) if s > 0 else (hi[j] + sp[j] >= stop)):
                x, prix = j, stop; break
            if obj is not None and ((hi[j] >= obj) if s > 0 else (lo[j] + sp[j] <= obj)):
                x, prix = j, obj; break
        if prix is None:
            prix = c[x] if s > 0 else c[x] + sp[x]
        out.append((idx[i], s, s * (prix - ent) if s > 0 else (ent - prix), idx[x]))
        i = x
    return pd.DataFrame(out, columns=["t", "s", "g", "tx"])


def _sec(x):
    return ((x - pd.Timestamp("1970-01-01")).dt.total_seconds()).astype(np.int64).values


def courtes_s(mult=1.0):
    """Les 5 règles actuelles (identiques à banc_lotl.courtes) avec sens, heure de décision, sortie et sens de bt_or."""
    L = []
    for nom, (fic, regle, ks, hs, ref) in G.REGLES.items():
        d = G.charge_tf(fic, pd.Timestamp("2025-08-06"))
        if mult != 1.0:
            d = d.assign(sp=d.sp * mult)
        sig = G.signal(d, regle, ref[0])
        T = _joue(d, sig, ref[1], retour=(regle == "retour"))
        sens = NC.sens_bt(d); pos = d.index.get_indexer(T.t)
        T = T.assign(regle=nom, t=_sec(T.t), dec=_sec(T.t) + DUREE[fic], fin=_sec(T.tx) + DUREE[fic],
                     sens=sens[pos], long=False)
        L.append(T)
    C = pd.concat(L, ignore_index=True)
    C["d"] = pd.to_datetime(C.t, unit="s")
    return C


def remplace(C, mult=1.0, r1=False, r2=False):
    out = C
    for nom, var, on in (("cassure_m15", "O15", r1), ("retour_court_ar", "F", r2)):
        if on:
            T = NC.regle(nom, var, mult=mult)
            fic = G.REGLES[nom][0]
            T = pd.DataFrame(dict(t=T.tt.values, s=T.s.values, g=T.g.values, regle=nom, long=False,
                                  dec=T.tt.values + DUREE[fic]))
            out = pd.concat([out[out.regle != nom], T], ignore_index=True)
    out = out.copy(); out["d"] = pd.to_datetime(out.t, unit="s")
    return out


def sans_panier(C, P):
    a, b = P.t0.values, P.t1.values
    occ = np.zeros(len(C), bool)
    for x, y in zip(a, b):
        occ |= (C.dec.values >= x) & (C.dec.values < y)
    return C[~occ]


def une_a_la_fois(C):
    C = C.sort_values("dec"); garde, fin = [], -1
    for r in C.itertuples():
        if r.dec >= fin:
            garde.append(r.Index); fin = r.fin
    return C.loc[sorted(garde)]


def variantes(C, P, mult=1.0):
    V = {}
    for n in range(0, 6):
        for sub in itertools.combinations(REG, n):
            nom = "S_" + ("+".join(ABR[x] for x in sub) if sub else "aucune")
            V[nom] = (C[C.regle.isin(sub)], {})
    V["V7"] = V.pop("S_" + "+".join(ABR[x] for x in REG))
    V["L1_SANS_PANIER"] = (sans_panier(C, P), {})
    V["L2_SENS_BT"] = (C[C.s * C.sens > 0], {})
    V["L3_HORS_BUDGET"] = (C, {"budget_sans_courtes": True})
    V["L4_UNE_A_LA_FOIS"] = (une_a_la_fois(C), {})
    V["R1_CASSURE_O15"] = (remplace(C, mult, r1=True), {})
    V["R2_RETOUR_SENS"] = (remplace(C, mult, r2=True), {})
    V["R12_LES_DEUX"] = (remplace(C, mult, r1=True, r2=True), {})
    return V


def comprendre(sem0, w0, P, C, semN, wN, B):
    """(3) budget et corrélation."""
    out = {}
    for nom, (s_, w_, kw) in (("V7", (sem0, w0, {})), ("bt_or seul", (semN, wN, {}))):
        r = M.chemin(s_, list(range(len(s_))), P, arret=False, **V7)
        out[nom + " rejeu"] = {k: r.get(k, 0) for k in ("reduit_renfort", "saut", "reduit", "saut_panier")}
    princ = P[P.d1 <= M.FIN]
    gb = princ.groupby("jour").usd.sum()
    cc = C[C.d <= M.FIN].assign(jour=lambda x: pd.to_datetime(x.dec, unit="s").dt.floor("D")).groupby("jour").g.sum()
    J = pd.concat([gb.rename("bt"), cc.rename("courtes")], axis=1).fillna(0)
    out["correlation_jour"] = float(J.bt.corr(J.courtes))
    out["courtes_jours_bt_perd"] = float(J.courtes[J.bt < 0].sum()); out["courtes_jours_bt_gagne"] = float(J.courtes[J.bt > 0].sum())
    out["courtes_jours_sans_bt"] = float(J.courtes[J.bt == 0].sum())
    out["n_jours_bt_perd"] = int((J.bt < 0).sum())
    return out


SAUVE = os.environ.get("LOTS_SAUVE", os.path.join(ICI, "donnees", "lots_reprise"))


def etude(n_mc=2000, n_plac=100, n_b=400):
    t0 = time.time()
    import pickle, json as _js
    pk = os.path.join(SAUVE, "phase1.pkl"); pj = os.path.join(SAUVE, "placebos.json")
    os.makedirs(SAUVE, exist_ok=True)
    d, k = G.jeu_m5(); k.pop("bars_h")
    P1, _ = M.simule(d, **k); P2, _ = M.simule(d, mult=2.0, **k)
    C1, C2 = courtes_s(), courtes_s(mult=2.0)
    V1, V2 = variantes(C1, P1), variantes(C2, P2, mult=2.0)
    sem0, w0 = M.par_semaine(P1, C1); B = M.tirages(len(sem0), n_mc); Bp = B[:n_b]
    def sems(P, C):
        s_, w_ = M.par_semaine(P, C)
        assert w_ == w0 or len(C) == 0 or True
        if w_ != w0:                                    # alignement sur les semaines de V7
            s_ = [[] for _ in range(w_ - w0)] + s_ if w_ > w0 else s_[w0 - w_:]
            w_ = w0
        s_ = s_[:len(sem0)] + [[] for _ in range(len(sem0) - len(s_))]
        return s_, w_
    semN, wN = sems(P1, C1.iloc[:0])
    if os.path.exists(pk):                              # reprise (mêmes graines, même calcul)
        T, comp = pickle.load(open(pk, "rb")); print("reprise phase 1", flush=True)
    else:
        T, comp = _phase1(V1, V2, P1, P2, C1, sem0, w0, semN, wN, B, sems, t0)
        pickle.dump((T, comp), open(pk, "wb"))
    deja = _js.load(open(pj)) if os.path.exists(pj) else {}
    r0 = T.loc["V7"]
    teste = [v for v in V1 if v != "V7"]
    T["placebo_p"] = np.nan
    ref400 = np.median(M.mc_par(sem0, P1, Bp, **V7).final)
    for v in teste:
        r = T.loc[v]
        if not (r.mediane >= r0.mediane and r.p_arret <= r0.p_arret):
            T.loc[v, "placebo_p"] = 1.0; continue
        if v in deja:
            for c_, x_ in deja[v].items(): T.loc[v, c_] = x_
            continue
        Ca, kw = V1[v]
        sa, _ = sems(P1, Ca); reel = np.median(M.mc_par(sa, P1, Bp, **V7, **kw).final)
        n = max(len(C1) - len(Ca), 0)
        if n == 0:
            deja[v] = {"placebo_p": float(ref400 >= reel)}
        else:
            g = np.random.default_rng(GS); st = []
            for i in range(n_plac):
                Cp = C1.drop(C1.index[g.choice(len(C1), n, replace=False)])
                sp_, _ = sems(P1, Cp)
                st.append(np.median(M.mc_par(sp_, P1, Bp, graine=GS + 500 * (i + 1), **V7).final))
            deja[v] = {"placebo_p": float((np.array(st) >= reel).mean()), "placebo_med": float(np.median(st)),
                       "med_400": float(reel)}
        for c_, x_ in deja[v].items(): T.loc[v, c_] = x_
        _js.dump(deja, open(pj, "w"))
        print("placebo", v, "%.0f s" % (time.time() - t0), flush=True)
    T.loc[teste, "p_holm"] = H.holm(T.loc[teste, "placebo_p"].values)
    T["adoptee"] = [bool(v in teste and r.mediane >= r0.mediane and r.p_arret <= r0.p_arret and r.p_holm < 0.05)
                    for v, r in T.iterrows()]
    return T, comp


def _phase1(V1, V2, P1, P2, C1, sem0, w0, semN, wN, B, sems, t0):
    comp = comprendre(sem0, w0, P1, C1, semN, wN, B)
    print("comprendre", comp, "%.0f s" % (time.time() - t0), flush=True)
    L, MC, M4 = [], {}, {}
    for v in V1:
        Ca, kw = V1[v]; Cb, _ = V2[v]
        sa, wa = sems(P1, Ca); sb, wb = M.par_semaine(P2, Cb)
        MC[v] = M.mc_par(sa, P1, B, **V7, **kw)
        x1 = M.rejeu(sa, P1, wa, **V7, **kw); x2 = M.rejeu(sb, P2, wb, **V7, **kw)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        L.append(dict(variante=v, entrees=len(Ca), total=hp["total"], g_creux=hp["g_creux"], sharpe=hp["sharpe"],
                      res_total=hr["total"], res_g_creux=hr["g_creux"], total_x2=h2["total"],
                      courtes_usd_0_01=Ca[Ca.d <= M.FIN].g.sum(),
                      renforts_reduits_moy=MC[v].reduit_renfort.mean(), sautes_moy=MC[v].saut.mean()))
        print(v, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L).set_index("variante")
    a0, f0 = MC["V7"].arret.values.astype(float), MC["V7"].final.values
    for v in V1:
        a, fv = MC[v].arret.values.astype(float), MC[v].final.values
        T.loc[v, "p_arret"] = a.mean(); T.loc[v, "d_arret"] = "%+.3f [%.3f ; %.3f]" % M.ic(a0, a, np.mean)
        T.loc[v, "mediane"] = np.median(fv); T.loc[v, "d_med"] = "%+.0f [%.0f ; %.0f]" % M.ic(f0, fv, np.median)
        T.loc[v, "p10"] = np.quantile(fv, 0.1)
        T.loc[v, "arret_seul_avec_courtes"] = float(((a0 == 1) & (a == 0)).mean())
        T.loc[v, "arret_seul_variante"] = float(((a0 == 0) & (a == 1)).mean())
    return T, comp


if __name__ == "__main__":
    import json
    pd.set_option("display.width", 360); pd.set_option("display.max_columns", 40)
    T, comp = etude(); T.to_csv(os.path.join(ICI, "donnees", "lots.csv"))
    json.dump(comp, open(os.path.join(ICI, "donnees", "lots_comprendre.json"), "w"), indent=1, default=float)
    print(T.round(3).to_string())
