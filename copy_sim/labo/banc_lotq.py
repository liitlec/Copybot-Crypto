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
