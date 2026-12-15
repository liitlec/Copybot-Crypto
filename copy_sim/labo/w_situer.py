"""Lot W, point urgent (PRIORITES 14/12 8 h 20) : situer le parcours réel (−12,3 % en 3 semaines, recul −16,2 % depuis
le plus haut) dans les 2 000 parcours de 12 mois de la v9/v10 (mêmes tirages que les lots T-V : bt_or_plus v4 + sortie
au temps + R12 + budget 1/3 ; la reprise v10 ne change rien sans coupure). Descriptif.
Pour chaque parcours : valeur (equity flottante) à 3 semaines, plus haut et recul max jusque-là ; valeur à 3, 6 et
12 mois (13, 26, 52 semaines ; après un arrêt −34 % la valeur reste celle de l'arrêt) ; arrêt touché ou non.
Groupes : A = valeur à 3 semaines <= −12,3 % ; B = recul max à 3 semaines >= 16,2 % ; A ou B.
Usage : python3 w_situer.py"""
import os, json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import banc_lott as LT, banc_lots as S
M, G, LL = LT.M, LT.G, LT.LL
ICI = os.path.dirname(os.path.abspath(__file__))
SEM = 604800
_J = {}


def _un(i):
    J = []
    r = M.chemin(_J["sem"], _J["B"][i], _J["P"], journal=J, **_J["arg"])
    T = np.array([t for t, _ in J]); E = np.array([e for _, e in J])
    def a(w):
        k = np.searchsorted(T, w * SEM, side="right") - 1
        return float(E[k]) if k >= 0 else M.DEPART
    m3 = T <= 3 * SEM
    haut = max(M.DEPART, float(E[m3].max())) if m3.any() else M.DEPART
    pire = 0.0; h = M.DEPART
    for e in E[m3]:
        h = max(h, e); pire = min(pire, e / h - 1)
    return dict(e3s=a(3), recul3s=pire, e3m=r["final"] if r["arret"] and T[-1] < 13 * SEM else a(13),
                e6m=r["final"] if r["arret"] and T[-1] < 26 * SEM else a(26), e12m=r["final"], arret=bool(r["arret"]),
                arret_avant_3s=bool(r["arret"]) and T[-1] <= 3 * SEM)


def main():
    import multiprocessing as mp_
    d, k = G.jeu_m5(); k.pop("bars_h")
    C1 = LL.courtes([])
    P7 = LT.simule_t(d, **k)
    sem0, w0 = M.par_semaine(P7, C1); B = M.tirages(len(sem0), 2000)
    CS1 = S.courtes_s(); VS1 = S.variantes(CS1, P7)
    Ca = VS1["R12_LES_DEUX"][0]; arg = dict(LT.V7, **VS1["R12_LES_DEUX"][1], q=1 / 3)
    P9 = LT.simule_t(d, tps=(4, 0.25, None), **k)
    sa, wa = M.par_semaine(P9, Ca)
    if wa != w0:
        sa = [[] for _ in range(wa - w0)] + sa if wa > w0 else sa[w0 - wa:]
    sa = sa[:len(sem0)] + [[] for _ in range(len(sem0) - len(sa))]
    _J.update(sem=sa, B=B, P=P9, arg=arg)
    with mp_.get_context("fork").Pool(4) as pool:
        R = pd.DataFrame(pool.map(_un, range(len(B)), chunksize=50))
    R.to_csv(os.path.join(ICI, "donnees", "lotw_parcours.csv"), index=False)
    out = {"tous": R}
    out["A_valeur_-12,3%"] = R[R.e3s <= 0.877 * M.DEPART]
    out["B_recul_16,2%"] = R[R.recul3s <= -0.162]
    out["A_ou_B"] = R[(R.e3s <= 0.877 * M.DEPART) | (R.recul3s <= -0.162)]
    res = {}
    for nom, x in out.items():
        res[nom] = dict(n=len(x), part=len(x) / len(R),
                        **{"%s_mediane" % h: float(x[c].median()) for h, c in (("3m", "e3m"), ("6m", "e6m"), ("12m", "e12m"))},
                        **{"%s_sous_20000" % h: float((x[c] < M.DEPART).mean()) for h, c in (("3m", "e3m"), ("6m", "e6m"), ("12m", "e12m"))},
                        **{"%s_p10" % h: float(x[c].quantile(0.1)) for h, c in (("12m", "e12m"),)},
                        arret_12m=float(x.arret.mean()))
    json.dump(res, open(os.path.join(ICI, "donnees", "lotw_situer.json"), "w"), indent=1)
    print(pd.DataFrame(res).T.round(3).to_string())


if __name__ == "__main__":
    main()
