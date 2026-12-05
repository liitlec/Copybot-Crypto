"""Banc Lot Q (PRIORITES 04/12 20 h 15, Baptiste : « Oui ») : perte LATENTE maximale par panier bt_or_plus plafonnée.
CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL.

CADRE : celui des lots M et P (banc_lotm_astra.py) : or M5 du courtier 06/08/2025 -> 11/11/2026, bt_or_plus v4 (moteur
inchangé), argent : 20 000 USC, base v3 0,05, règles courtes, garde-fou −5 %/jour, arrêt −34 % sur equity flottante
marquée chaque heure, 2 000 parcours de 12 mois en blocs de semaines (mêmes tirages pour tous) ; rejeu historique
principal (-> 31/08/2026) + réserve (01/09 -> 11/11/2026) ; spread réel puis doublé.
RÉFÉRENCE = V7 (robot réel actuel) : budget q = 1/3, renfort refusé réduit au plus gros volume admissible plafonné à
  la base (lot P, B33).
VARIANTES (8) = V7 + plafond : si la perte latente du panier (jambes réellement tenues, prix de sortie bid / ask)
  atteint −X % de l'equity du compte à l'ouverture du panier, tout le panier est fermé ; X = 1 / 1,5 / 2 / 2,5 %.
  Q10, Q15, Q20, Q25 : dès la 1re position ; Q10b, Q15b, Q20b, Q25b : seulement quand le panier tient >= 2 positions.
  Exécution : le plafond est vérifié sur l'extrême défavorable de CHAQUE bougie M5 (bas pour un achat, haut + spread
  pour une vente) ; fermeture au prix où la perte vaut exactement −X % (ordre au marché idéal), ou à l'ouverture de la
  bougie si elle s'ouvre déjà au-delà (trou). Sur une bougie où la sortie v4 est touchée, l'extrême retenu est le
  niveau de sortie v4 (le plus proche du prix touché en premier) ; un renfort de la bougie entre après l'extrême.
  Le panier fermé n'est pas rouvert ; l'entrée suivante suit les heures v4 normales.
MESURES : P(arrêt −34 %), equity médiane, 10e centile (écarts à V7 avec IC 90 %, bootstrap des parcours) ; rejeu
  historique : total, gain÷pire baisse, Sharpe (principal), total et gain÷pire baisse (réserve), total au spread
  doublé ; nombre de paniers coupés (rejeu) et ce que V7 en a fait (gain moyen V7 des mêmes paniers).
PLACEBO (graine 0412, 100 tirages de 400 parcours, mêmes parcours que la variante réelle) : même nombre attendu de
  fermetures, à des moments tirés au hasard : à chaque marque horaire d'un panier admissible (>= 1 ou >= 2 positions
  selon la variante), fermeture totale avec la probabilité p = coupes réelles ÷ marques admissibles (mesurées sur les
  mêmes 400 parcours), au prix de la marque ; statistique = equity médiane ; p = part des placebos >= réel. Holm sur 8.
ADOPTION (règle de Baptiste + placebo) : médiane >= V7 ET P(arrêt) <= V7 ET p Holm < 0,05. Rapporté en plus :
  historique, réserve, spread doublé.
REJEU DU PANIER RÉEL DU 04/12 (descriptif) : achat 0,04 @ 3 707,32 + 0,08 @ 3 739,43 + 0,04 @ 3 766,43, ouvert à
  13:50 UTC (solde 18 634,16 USC) ; pour chaque X : prix de coupure (3 jambes, et avec 1 / 2 jambes), perte gardée, à
  comparer au retour au stop suiveur ≈ 3 697 $ (≈ −658 USC).
Si une variante est adoptée : préparer la v8 réelle SANS la publier ; accord écrit de Baptiste avant publication.
Usage : python3 banc_lotq.py
"""
import os, time, json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_loth as H, banc_lotg as G, banc_lotl as LL
import banc_lotm_astra as M

ICI = os.path.dirname(os.path.abspath(__file__))
V7 = {"q": 1 / 3, "reduc": "base"}
CONF = {"V7": {}}
for x in (1.0, 1.5, 2.0, 2.5):
    CONF["Q%d" % round(x * 10)] = {"plafond": x / 100, "plafond_min": 1}
    CONF["Q%db" % round(x * 10)] = {"plafond": x / 100, "plafond_min": 2}
HUIT = [v for v in CONF if v != "V7"]
GQ = 4122026


def etude(n_mc=2000, n_plac=100, n_b=400):
    t0 = time.time()
    d, k = G.jeu_m5(); k.pop("bars_h")
    P1, _ = M.simule(d, creux=True, **k); P2, _ = M.simule(d, mult=2.0, creux=True, **k)
    C1, C2 = LL.courtes([]), LL.courtes([], mult=2.0)
    sem, w0 = M.par_semaine(P1, C1); sem2, w02 = M.par_semaine(P2, C2)
    B = M.tirages(len(sem), n_mc)
    print("moteur %.0f s, %d paniers" % (time.time() - t0, len(P1)), flush=True)
    L, MC = [], {}
    for v, kw0 in CONF.items():
        kw = dict(V7, **kw0)
        MC[v] = M.mc_par(sem, P1, B, **kw)
        x1 = M.rejeu(sem, P1, w0, **kw); x2 = M.rejeu(sem2, P2, w02, **kw)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        cp = []; M.chemin(sem, list(range(len(sem))), P1, arret=False, coupes=cp, **kw)
        row = dict(variante=v, total=hp["total"], g_creux=hp["g_creux"], sharpe=hp["sharpe"], res_total=hr["total"],
                   res_g_creux=hr["g_creux"], total_x2=h2["total"], coupes_rejeu=len(cp),
                   coupes_g_v4_R=float(P1.g.iloc[cp].mean()) if cp else np.nan,
                   coupes_v4_gagnants=int((P1.g.iloc[cp] > 0).sum()) if cp else 0,
                   coupes_par_parcours=MC[v].coupes.mean())
        if v in HUIT:
            Bp = B[:n_b]; R4 = M.mc_par(sem, P1, Bp, **kw); reel = np.median(R4.final)
            pr = R4.coupes.sum() / max(R4.marques.sum(), 1)
            st = [np.median(M.mc_par(sem, P1, Bp, graine=GQ + 500 * (i + 1), plafond_hasard=pr, **kw).final)
                  for i in range(n_plac)]
            row.update(placebo_p=float((np.array(st) >= reel).mean()), placebo_med=float(np.median(st)), med_400=reel,
                       p_marque=pr)
        L.append(row); print(v, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L).set_index("variante")
    a0, f0 = MC["V7"].arret.values.astype(float), MC["V7"].final.values
    for v in CONF:
        a, fv = MC[v].arret.values.astype(float), MC[v].final.values
        T.loc[v, "p_arret"] = a.mean(); T.loc[v, "d_arret"] = "%+.3f [%.3f ; %.3f]" % M.ic(a0, a, np.mean)
        T.loc[v, "mediane"] = np.median(fv); T.loc[v, "d_med"] = "%+.0f [%.0f ; %.0f]" % M.ic(f0, fv, np.median)
        T.loc[v, "p10"] = np.quantile(fv, 0.1)
    T.loc[HUIT, "p_holm"] = H.holm(T.loc[HUIT, "placebo_p"].values)
    r0 = T.loc["V7"]
    T["adoptee"] = [bool(v in HUIT and r.mediane >= r0.mediane and r.p_arret <= r0.p_arret and r.p_holm < 0.05)
                    for v, r in T.iterrows()]
    return T


def panier_reel():
    """04/12 : prix de coupure et perte gardée pour chaque X (equity à l'ouverture ≈ solde 18 634,16 USC)."""
    V0, jambes = 18634.16, [(0.04, 3707.32), (0.08, 3739.43), (0.04, 3766.43)]
    suiv = 3697.0
    out = []
    for x in (1.0, 1.5, 2.0, 2.5):
        row = dict(X="%.1f %%" % x, perte_max=round(-x / 100 * V0, 1))
        for n in (1, 2, 3):
            jj = jambes[:n]; Lt = sum(l for l, _ in jj); moy = sum(l * p for l, p in jj) / Lt
            row["coupe_%dj" % n] = round(moy - x / 100 * V0 / (100 * Lt), 2)
        out.append(row)
    perte_suiv = sum(l * 100 * (suiv - p) for l, p in jambes)
    return pd.DataFrame(out), round(perte_suiv, 1)


if __name__ == "__main__":
    pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
    D_, ps = panier_reel(); print(D_.to_string(index=False)); print("retour au suiveur 3 697 $ :", ps, "USC", flush=True)
    T = etude(); T.to_csv(os.path.join(ICI, "donnees", "lotq.csv"))
    print(T.round(3).to_string())
