"""Banc « Ajout au lot Q » (PRIORITES 04/12 21 h 50, Baptiste : « je ne veux pas fermer à 0 dans ces cas-là ») :
plancher au-dessus du point mort, seul puis combiné au meilleur plafond du lot Q.
CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL DE CES VARIANTES (écrit avant d'avoir lu le tableau du lot Q).

CADRE : celui des lots M, P et Q (banc_lotm_astra.py, banc_lotq.py) : or M5 06/08/2025 -> 11/11/2026, 20 000 USC, base
v3 0,05, règles courtes, garde-fou −5 %/jour, arrêt −34 % (equity flottante horaire), 2 000 parcours de 12 mois
(mêmes tirages), rejeu principal (-> 31/08/2026) + réserve, spread réel puis doublé.
RÉFÉRENCE = V7 (robot réel) : budget 1/3 + renfort réduit plafonné à la base (B33), point mort dès 4 positions.
VARIANTES (6) :
  F10, F15, F20 : dès 4 positions (pyramide virtuelle), plancher = prix moyen + spread + 0,10 / 0,15 / 0,20 ATR
                  (au-dessous en vente) au lieu de prix moyen + spread (le plus protecteur avec la sortie v4 s'applique ;
                  moteur du lot M, plancher=("F", k)) ;
  F10Q, F15Q, F20Q : la même chose + le MEILLEUR plafond du lot Q, choisi ainsi (règle fixée avant lecture) : parmi
                  les 8 plafonds du lot Q, celui à la plus haute equity médiane parmi ceux dont P(arrêt) <= V7 ; s'il n'y
                  en a aucun, celui à la plus haute médiane. Mécanique de banc_lotq (extrême de chaque bougie M5).
MESURES : P(arrêt), médiane, 10e centile (écarts à V7, IC 90 %) ; rejeu : total, gain÷pire baisse, Sharpe (principal),
  total et gain÷pire baisse (réserve), total au spread doublé ; GRANDS PANIERS COUPÉS TROP TÔT = paniers V7 >= +5 R
  (moteur, principal) que la variante finit à moins de la moitié (coupés par le plafond comptés comme coupés trop tôt) ;
  paniers V7 de >= 4 positions finis entre −0,25 et +0,25 R (« sortis à 0 ») et ce que la variante en fait.
PLACEBOS (Holm sur les 6) :
  F : signes des différences appariées de gain (R, paniers de même ouverture, principal) tirés au hasard, 2 000 tirages
      (comme le lot M plancher) ; p = part des sommes >= réelle.
  FQ : celui du lot Q sur le moteur F correspondant (fermetures totales à des marques horaires tirées au hasard, même
      fréquence que les coupes réelles, 100 tirages de 400 parcours, statistique = equity médiane, graine 0412).
ADOPTION (même jugement que le lot Q) : médiane >= V7 ET P(arrêt) <= V7 ET p Holm < 0,05.
PANIERS RÉELS (descriptif) : 27/11 (0,02 @ 3 563,54 / 0,04 @ 3 598,58 / 0,06 @ 3 648,08 / 0,08 @ 3 677,30, ATR 110,19)
  et 04/12 (0,04 @ 3 707,32 / 0,08 @ 3 739,43 / 0,04 @ 3 766,43 / 0,04 @ 3 788,90, ATR 109,62 = 73,08 / 0,6667,
  spread 0,41) : niveau du plancher pour chaque k et gain gardé si le prix y redescend (prix moyen réel des jambes).
Si une variante est adoptée : préparer la v8 réelle SANS la publier ; accord écrit de Baptiste avant publication.
Usage : python3 banc_lotq2.py
"""
