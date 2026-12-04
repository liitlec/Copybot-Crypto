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
