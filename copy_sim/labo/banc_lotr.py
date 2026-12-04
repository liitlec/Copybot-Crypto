"""Banc Lot R (PRIORITES 04/12 22 h et 22 h 15, Baptiste : « regarde si on peut se servir des supports et résistances »,
puis « des entrées qui suivent le marché en continu au lieu des heures fixes »).
CONTRAT FIGÉ ET POUSSÉ AVANT TOUT CALCUL.

CADRE : celui des lots M, P, Q (banc_lotm_astra.py) : or M5 du courtier 06/08/2025 -> 11/11/2026 ; RÉFÉRENCE = V7 (robot
réel : bt_or_plus v4, sens EMA 576, heures fixes, pyramide 1-5, sortie v4, point mort dès 4 positions, budget 1/3 + renfort
réduit plafonné à la base) + les 5 règles courtes ; 20 000 USC, garde-fou −5 %/jour, arrêt −34 % sur equity flottante
horaire ; 2 000 parcours de 12 mois en blocs de semaines (mêmes tirages pour tous) ; rejeu principal (-> 31/08/2026) +
réserve (01/09 -> 11/11/2026) ; spread réel puis doublé.

NIVEAUX (connus à la clôture de la bougie, données passées seulement), table sur la grille M5 :
  fractales 5 bougies (sommet / creux plus haut / plus bas que les 2 bougies de chaque côté, connu 2 bougies après) en
  M15 et en H1 (rééchantillonnées du M5) : les 3 derniers sommets et les 3 derniers creux de chaque unité ;
  plus haut / plus bas de la veille et de la semaine précédente (jour et semaine du serveur) ; VWAP du jour (prix typique
  pondéré par le volume en ticks, depuis 00:00 serveur) ; EMA 576 M5 ; chiffres ronds : multiples de 25 $ (les
  multiples de 50 en font partie) autour du prix. Un niveau sous le prix est un support, au-dessus une résistance.
  ATR = ATR jour 20 j (celui de bt_or) ; pour les règles courtes, celui de leur unité (banc_lotg.atr_jour).
  Unités des règles courtes : niveaux pris à la dernière bougie M5 close avant leur décision (asof).

VARIANTES (23) — une seule chose change à la fois par rapport à V7 :
 A. bt_or, sortie et renforts (moteur simule) :
  A1 SUP   : dès 4 positions, plancher = (support le plus haut situé entre prix moyen + spread et le bid) − 0,1 ATR, jamais
             sous le point mort ; repli sur le point mort s'il n'y a pas de tel support (au-dessus / ask en vente) ; ne
             redescend jamais. Rapportés à côté, sans test : F10 / F15 / F20 (prix moyen + 0,10 / 0,15 / 0,20 ATR).
  A2 SUIV  : niveau de sortie = (support le plus proche sous le meilleur prix) − 0,05 ATR, borné pour que la distance au
             meilleur prix reste entre 0,4 et 1,0 ATR, au lieu du recul 0,6667 ATR et des paliers ; point mort dès 4
             positions gardé ; ne redescend jamais ; secours chez le courtier calculé comme en v7 sur ce niveau.
  A2P SUIVP: idem, mais seulement une fois le panier à +2 R (remplace les paliers ; avant : sortie v4).
  A3S RENS : renfort dont le prix d'entrée est à 0,15 ATR ou moins sous une résistance (au-dessus d'un support en vente)
             : sauté (rang virtuel continu, comme un saut de budget).
  A3R RENR : même condition : renfort réduit à 1 x la base.
 B. Règles courtes (mêmes 5 règles, mêmes tenues ; seule change la condition d'entrée ou l'objectif) :
  B4F FILTRE : aucune entrée des 5 règles si un niveau se trouve contre elle à 0,2 ATR ou moins (résistance au-dessus
               d'un achat, support sous une vente, mesuré depuis la clôture de décision).
  B4R REBOND : retour_court_ar seulement si un support (achat) / une résistance (vente) est à 0,2 ATR ou moins de
               l'autre côté (rebond / rejet) ; les 4 autres règles inchangées.
  B4C CASSURE: cassure_m15 seulement si la bougie de cassure a franchi un niveau (niveau entre la clôture précédente et
               la clôture) ; les 4 autres inchangées.
  B5O OBJ    : objectif de retour_court_ar = prochaine résistance au-dessus de l'entrée (support sous une vente), si
               elle est au-delà du spread ; sinon pas d'objectif (au lieu du milieu de la journée).
 C. bt_or, MOMENT D'OUVERTURE seulement (sens EMA 576, pyramide, sortie v4, budget, un panier par sens comme V7) :
  C6a CAS5 / C6b CAS15 : clôture M5 / M15 au-dessus de la résistance la plus proche qui était au-dessus de la clôture
               précédente (achat, clôture > EMA 576 ; symétrique en vente) ;
  C6c CAS5G / C6d CAS15G : idem + amplitude de la bougie de cassure >= 1 ATR 14 de son unité ;
  C7a X0 / C7b X10 / C7c X25 : la clôture M5 franchit EMA 576 ± 0 / 0,10 / 0,25 ATR (la précédente était de l'autre
               côté) ; sens = celui du franchissement ;
  C8a REP25 / C8b REP50 : M15, sens EMA 576 : recul >= 0,25 / 0,5 ATR depuis le plus haut des 24 dernières M15
               (plus bas en vente), avec un bas (haut) touchant la zone entre EMA 20 et EMA 50 M15 dans les 8 dernières
               M15, puis reprise = clôture M15 au-dessus du plus haut de la M15 précédente (au-dessous du plus bas) ;
  C9 ELAN    : M15 : le signe du rendement sur 12 M15 (règle elan_m15) passe dans le sens de l'EMA 576 ;
  C10a-d MIX : heures fixes v7 OU signal (le premier qui arrive), avec CAS15, X10, REP25, ELAN.
  Un signal pendant qu'un panier du même sens est ouvert est ignoré.

MESURES : P(arrêt), equity médiane, 10e centile (écarts à V7, IC 90 %) ; rejeu : total, gain÷pire baisse, Sharpe
  (principal), total et gain÷pire baisse (réserve), total au spread doublé ; pour A et C : nombre de paniers, part des
  paniers « stoppés au départ » (1 seule position, sortis en perte), paniers V7 >= +5 R finis à moins de la moitié (A).
PLACEBOS (graine 0412, 200 tirages ; statistique = total du rejeu principal en USC, réglage d'argent V7) :
  A et B : mêmes règles, NIVEAUX DÉCALÉS AU HASARD : chaque jour, chaque colonne de niveaux décalée d'un tirage uniforme
           dans [−0,5 ; +0,5] ATR, et la grille des chiffres ronds décalée d'un tirage uniforme dans [0 ; 25 $[ ;
  C      : même nombre d'ouvertures que la variante (rejeu complet), à des bougies M5 tirées au hasard parmi toutes les
           bougies à EMA et ATR valides, sens EMA 576 (pour MIX : heures fixes v7 + le nombre d'ouvertures hors heures).
  p = part des placebos >= réel ; Holm sur les 23.
ADOPTION (même jugement que les lots P / Q) : médiane >= V7 ET P(arrêt) <= V7 ET p Holm < 0,05 ; rapportés : réserve,
  spread doublé.
REJEU DES PANIERS RÉELS DU 27/11 ET DU 04/12 (descriptif) sur les bougies M5 du courtier demandées au pont démo
  (xau_m5_dec) : niveaux présents, plancher SUP, sortie SUIV, renforts RENS ; 04/12 : creux ≈ 3 640 $ vers 14 h Paris,
  achat réel 3 707 $ à 14 h 50 : instant d'ouverture qu'auraient donné les variantes C. Si les bougies n'arrivent pas,
  seuls les niveaux calculables (veille, ronds, prix moyen) sont rapportés.
Si une variante est adoptée : préparer la v8 réelle SANS la publier ; accord écrit de Baptiste avant publication.
Usage : python3 banc_lotr.py
"""
