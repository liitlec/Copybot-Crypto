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
