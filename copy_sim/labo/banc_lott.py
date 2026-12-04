"""Banc Lot T (PRIORITES 05/12 0 h 30, Baptiste : « teste tout »). CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL
(écrit pendant que le lot S tournait, sans en connaître les résultats).

CADRE : celui des lots M à S (banc_lotm_astra.py) : or M5 06/08/2025 -> 11/11/2026 ; RÉFÉRENCE = V7 (bt_or_plus v4,
budget 1/3 + renfort réduit plafonné à la base, 5 règles courtes) ; 20 000 USC, garde-fou −5 %/jour, arrêt −34 % sur
equity flottante horaire, 2 000 parcours de 12 mois (mêmes tirages), rejeu principal (-> 31/08/2026) + réserve
(01/09 -> 11/11/2026), spread réel puis doublé. 2022-24 : or H1 du courtier 08/2022 -> 11/2026 (moteur identique,
EMA 48 H1 = 2 jours, heures H1 de bt_or, marque horaire), bt_or_plus seul (pas de règles courtes avant 2025), argent
v7 ; rejeu séparé 08/2022 -> 31/12/2024 et 01/01/2025 -> 11/11/2026, et 2 000 parcours tirés des semaines 2022-24.

PISTES ET VARIANTES
 T1 SORTIE AU TEMPS : à la première bougie où le panier a N h (N = 4 / 8 / 12 / 24), s'il n'a pas progressé de
    x ATR (meilleur prix depuis la 1re entrée − 1re entrée < x ATR jour, x = 0,25 / 0,5 / 0,75), tout le panier est
    fermé à la clôture (bid / ask). TxNy = tous les paniers ; TxNyP = seulement s'il tient 1-2 positions à ce moment.
    24 variantes. + T1R : 1er renfort à 0,5 ATR au lieu de 0,25 (les suivants tous les 0,25 ATR ensuite).
 T2 F10 : plancher prix moyen + 0,10 ATR dès 4 positions (lot Q) : rapporté pour comparaison, pas testé.
 T3 ASYMÉTRIE DU SENS (acheteurs inchangés) : paniers vendeurs à base x 0,5 (A50) / x 0,25 (A25, au moins 0,01) /
    aucun (A0) ; AM : vendeurs seulement si clôture < EMA 576 ET clôture < moyenne des 50 dernières clôtures
    journalières (connues la veille). Résultats OBLIGATOIRES séparés 2022-24 et 2025-26 (H1, bt_or_plus seul).
 T4 MEILLEUR JEU DU LOT S, règle fixée d'avance : la variante S adoptée ; sinon, parmi les 38, celle à la plus haute
    médiane parmi celles dont P(arrêt) <= V7 ; s'il n'y en a pas, la plus basse P(arrêt) parmi celles dont la
    médiane >= V7 ; sinon V7. Nommée « S* ».
 T5 BUDGET RENDU À bt_or : {S*, sans exces_m1 ni retour_court_ar (E+C+X5)} x q = 1/3, 0,4, 1/2 (6 variantes).
    Objectif annoncé : arrêt <= 20 % ET médiane > V7.
 T6 VENDREDI ET ANNONCES :
    W3  : le vendredi à 22 h Paris (23:00 serveur), fermer les paniers de 1-3 positions ; WT : tous ; (aucun = V7).
    N3  : 30 min avant chaque annonce (emploi US et inflation US 08:30 New York = 15:30 serveur ; Fed 14:00 New York
          = 21:00 serveur), fermer les paniers de 1-3 positions ;
    NB  : de 30 min avant à 30 min après l'annonce, ni ouverture ni renfort (un renfort dont le niveau passe pendant
          la fenêtre est sauté, rang virtuel continu).
    Dates (calendrier officiel BLS, dates réelles après le report de l'automne 2025 ; Fed) :
      emploi : 2025-09-05, 2025-11-20, 2025-12-16, 2026-01-09, 2026-02-11, 2026-03-06, 2026-04-03, 2026-05-08,
               2026-06-05, 2026-07-02, 2026-08-07, 2026-09-04, 2026-10-02, 2026-11-06 ;
      inflation : 2025-08-12, 2025-09-11, 2025-10-24, 2025-12-18, 2026-01-13, 2026-02-13, 2026-03-11, 2026-04-10,
               2026-05-12, 2026-06-10, 2026-07-14, 2026-08-12, 2026-09-11, 2026-10-14, 2026-11-10 ;
      Fed : 2025-09-17, 2025-10-29, 2025-12-10, 2026-01-28, 2026-03-18, 2026-04-29, 2026-06-17, 2026-07-29,
            2026-09-16, 2026-10-28.
 T7 RETRAITS (règle d'argent, descriptive : la décision revient à Baptiste) : chaque fin de semaine (RS) ou de mois
    (RM), si l'equity est à un nouveau plus haut au-dessus de la valeur laissée au dernier retrait, retirer X = 25 /
    50 % de l'écart ; le plus haut (arrêt −34 % et budget) est remis à la valeur après retrait. Mesures : argent retiré
    cumulé à 12 mois (médiane, 10e centile), compte restant (médiane), retiré + compte (médiane), P(arrêt).
 T8 COMBINAISON : les variantes adoptées de T1, T3, T5, T6 (la meilleure médiane de chaque piste), ensemble.
MESURES : P(arrêt), médiane, 10e centile (écarts à V7, IC 90 %) ; rejeu : total, gain÷pire baisse, Sharpe (principal),
  total et gain÷pire baisse (réserve), total au spread doublé ; paniers fermés par la règle (T1, T6).
PLACEBOS (graine 0512, 200 tirages, statistique = total du rejeu principal en USC, argent V7) :
  T1 (temps) : au même âge N, fermer au hasard autant de paniers éligibles (vivants à N h ; 1-2 positions pour P) que
     la règle en ferme ;
  T3 : appliquer la même réduction (x 0,5 / x 0,25 / 0) à autant de paniers tirés au hasard, tous sens confondus ;
  T6 : W3 / WT / N3 : fermer autant de paniers éligibles (même taille) à des heures tirées au hasard ; NB : bloquer
     des fenêtres d'1 h tirées au hasard en même nombre.
  p = part des placebos >= réel ; Holm sur les 32 variantes à placebo (T1 x 24, T3 x 4, T6 x 4).
  Variantes de RÉGLAGE (T1R, T5) : pas de placebo ; à la place, réserve >= V7 ET spread doublé >= V7 exigés.
ADOPTION : médiane >= V7 ET P(arrêt) <= V7 ET (p Holm < 0,05, ou pour un réglage réserve et spread doublé >= V7) ;
  pour T3 en plus : rejeu 2022-24 (H1) total ET gain÷pire baisse >= V7 et P(arrêt) H1 2022-24 <= V7.
REJEU RÉEL 26/11 -> 04/12 (descriptif) : paniers V7 et des variantes T1 / T3 / T6 sur les bougies M5 du courtier
  (xau_m5_dec).
Si une variante est adoptée : préparer la v8 réelle SANS la publier ; accord écrit de Baptiste avant publication.
Usage : python3 banc_lott.py
"""
