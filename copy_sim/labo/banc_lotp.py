"""Banc Lot P (PRIORITES 03/12 12 h 15, Baptiste : « teste-la ») : renfort RÉDUIT au lieu de sauté par le budget.
CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL.

CADRE : celui du lot M (banc_lotm_astra.py) : or M5 du courtier 06/08/2025 -> 11/11/2026, bt_or_plus v4 (moteur
inchangé : la pyramide virtuelle — rangs, point mort, paliers — ne dépend pas des volumes), argent : 20 000 USC, base
v3 0,05, règles courtes, garde-fou −5 %/jour, arrêt −34 % sur equity flottante marquée chaque heure, 2 000 parcours
de 12 mois en blocs de semaines (mêmes tirages pour tous) ; rejeu historique principal (-> 31/08/2026) + réserve
(01/09 -> 11/11/2026) ; spread réel puis doublé.
RÉFÉRENCE = V6 : budget q = 1/3, renfort refusé = sauté (robot réel actuel). Rapporté aussi : V5 (q = 1/2, sauté).
VARIANTES (4) — seule change la décision quand le budget refuse le renfort n x base :
  A33, A50 : prendre le plus gros volume admissible au pas de 0,01, au moins 0,01 (sinon sauté) ; q = 1/3 / 1/2 ;
  B33, B50 : idem, mais au plus 1 x la base du panier.
  (L'entrée garde la règle actuelle : base descendue au pas, sinon panier sauté.)
MESURES : P(arrêt −34 %), equity médiane, 10e centile (écarts à V6 avec IC 90 %, bootstrap des parcours) ; rejeu
  historique : total, gain÷pire baisse, Sharpe (principal), total et gain÷pire baisse (réserve), total au spread
  doublé ; renforts réduits / sautés et volume moyen pris.
PLACEBO (graine 0312, 100 tirages de 400 parcours, mêmes parcours que la variante réelle) : aux mêmes refus, volume
  tiré au hasard sur la grille 0,01 … volume admissible (plafonné comme la variante) au lieu du plus gros ;
  statistique = equity médiane ; p = part des placebos >= réel. Holm sur les 4.
ADOPTION (règle de Baptiste + placebo) : médiane >= V6 ET P(arrêt) <= V6 + 3 points ET p Holm < 0,05. Rapporté en
  plus : historique, réserve, spread doublé.
REJEU DU PANIER RÉEL DU 03/12 (descriptif, journal du robot réel) : achat base 0,04, renforts 0,12 / 0,16 / 0,20
  refusés à 06:45, 10:05, 10:55 UTC (valeur, plus haut, D, reculs notés par le robot) : volumes qu'auraient pris A/B
  et gain latent en plus au dernier prix publié par le pont.
Si une variante est adoptée : préparer la v7 réelle SANS la publier ; accord écrit de Baptiste avant publication.
Usage : python3 banc_lotp.py
"""
import os, time, json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_loth as H, banc_lotg as G, banc_lotl as LL
import banc_lotm_astra as M

ICI = os.path.dirname(os.path.abspath(__file__))
CONF = {"V6": {"q": 1 / 3}, "V5": {"q": 0.5}, "A33": {"q": 1 / 3, "reduc": "max"}, "B33": {"q": 1 / 3, "reduc": "base"},
        "A50": {"q": 0.5, "reduc": "max"}, "B50": {"q": 0.5, "reduc": "base"}}
QUATRE = ["A33", "B33", "A50", "B50"]


def etude(n_mc=2000, n_plac=100, n_b=400):
    t0 = time.time()
    d, k = G.jeu_m5(); k.pop("bars_h")
    P1, _ = M.simule(d, **k); P2, _ = M.simule(d, mult=2.0, **k)
    C1, C2 = LL.courtes([]), LL.courtes([], mult=2.0)
    sem, w0 = M.par_semaine(P1, C1); sem2, w02 = M.par_semaine(P2, C2)
    B = M.tirages(len(sem), n_mc)
    L, MC = [], {}
    for v, kw in CONF.items():
        MC[v] = M.mc_par(sem, P1, B, **kw)
        x1 = M.rejeu(sem, P1, w0, **kw); x2 = M.rejeu(sem2, P2, w02, **kw)
        hp, hr, h2 = M.mes_eq(x1[:M.FIN]), M.mes_eq(x1[M.R0 - pd.Timedelta(days=1):]), M.mes_eq(x2[:M.FIN])
        cpt = []; M.chemin(sem, list(range(len(sem))), P1, arret=False, compte=cpt, **kw)
        D = pd.DataFrame(cpt, columns=["rang", "heure", "type", "base", "bb", "k"])
        red = D[D.type == "reduit_renfort"]
        row = dict(variante=v, total=hp["total"], g_creux=hp["g_creux"], sharpe=hp["sharpe"], res_total=hr["total"],
                   res_g_creux=hr["g_creux"], total_x2=h2["total"], renforts_sautes=int(((D.type == "saut") & (D.rang > 1)).sum()),
                   renforts_reduits=len(red), part_prise=float((red.bb / red.base).mean()) if len(red) else np.nan)
        if v in QUATRE:
            Bp = B[:n_b]; reel = np.median(M.mc_par(sem, P1, Bp, **kw).final)
            st = [np.median(M.mc_par(sem, P1, Bp, graine=M.GRAINE + 500 * (i + 1), reduc_hasard=True, **kw).final)
                  for i in range(n_plac)]
            row["placebo_p"] = float((np.array(st) >= reel).mean()); row["placebo_med"] = float(np.median(st))
            row["med_400"] = reel
        L.append(row); print(v, "%.0f s" % (time.time() - t0), flush=True)
    T = pd.DataFrame(L).set_index("variante")
    a0, f0 = MC["V6"].arret.values.astype(float), MC["V6"].final.values
    for v in CONF:
        a, fv = MC[v].arret.values.astype(float), MC[v].final.values
        T.loc[v, "p_arret"] = a.mean(); T.loc[v, "d_arret"] = "%+.3f [%.3f ; %.3f]" % M.ic(a0, a, np.mean)
        T.loc[v, "mediane"] = np.median(fv); T.loc[v, "d_med"] = "%+.0f [%.0f ; %.0f]" % M.ic(f0, fv, np.median)
        T.loc[v, "p10"] = np.quantile(fv, 0.1)
    T.loc[QUATRE, "p_holm"] = H.holm(T.loc[QUATRE, "placebo_p"].values)
    r0 = T.loc["V6"]
    T["adoptee"] = [bool(v in QUATRE and r.mediane >= r0.mediane and r.p_arret <= r0.p_arret + 0.03 and r.p_holm < 0.05)
                    for v, r in T.iterrows()]
    return T


def panier_reel():
    """03/12 : refus notés par le robot réel ; volumes A / B et gain latent en plus au dernier prix publié."""
    ev = [json.loads(l) for l in open(os.path.join(ICI, "mt5_reel", "robot_journal.jsonl"), encoding="utf-8")
          if '"2026-12-03' in l and '"budget"' in l]
    e = json.load(open(os.path.join(ICI, "mt5_reel", "etat.json"), encoding="utf-8"))
    px = list(e["symboles"].values())[0]["bid"]
    out = []
    for nom, q_, cap in (("A33", 1 / 3, None), ("B33", 1 / 3, 0.04), ("A50", 0.5, None), ("B50", 0.5, 0.04)):
        ajout = 0.0; gain = 0.0; lots = []
        for x in ev:
            unit = x["recul_ordre"] / x["lots"]                     # USC par lot jusqu'au secours
            entree = x["valeur"] and None
            D = x["D"]; lim = q_ * D
            libre = lim - (x["recul_ouvert"] + ajout)
            l = np.floor(max(libre, 0) / unit / 0.01 + 1e-9) * 0.01
            if cap:
                l = min(l, cap)
            l = min(l, x["lots"])
            lots.append(round(l, 2))
            dist = unit / 100.0                                      # $ entre le prix d'entrée et le secours
            ajout += l * unit                                       # le renfort pris s'ajoute au recul ouvert
            # prix d'entrée du renfort : grille 3 625,08 + n x 27,29 $ (0,25 ATR), comme le robot
            pe = 3625.08 + (x["niveau"] - 1) * 27.29
            gain += l * 100.0 * (px - pe)
        out.append(dict(variante=nom, lots_pris=lots, gain_latent_en_plus=round(gain, 1), prix=px))
    return pd.DataFrame(out)


if __name__ == "__main__":
    pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
    print(panier_reel().to_string(index=False))
    T = etude(); T.to_csv(os.path.join(ICI, "donnees", "lotp.csv"))
    print(T.round(3).to_string())
