> **Pont MT5 revenu (relais, lun. 21/12 21 h 40 UTC)** : muet du mar. 15/12 17 h 17 UTC au lun. 21/12 ≈ 19 h 30 UTC (≈ 99 h 55 en semaine) ; il envoie de nouveau toutes les 5 min, v32 installée = publiée, robot en marche, pas d’erreur. À noter : le pont indique « compte non demo : aucun ordre » (le terminal est connecté à un compte réel, il ne passe donc aucun ordre) et ne liste plus les positions du robot.

# Avis pour Baptiste — 19/12/2026 (Lot AA : couvrir la grille, détecter les grosses tendances)

**Avis franc : rien ne marche. On reste sur bt_or v10 seul, sans grille et sans détecteur.**
- **La couverture proportionnelle ne sauve aucune grille** : 0 variante sur 144 ne bat sa grille de départ de façon fiable, aucune ne bat le hasard, aucune n'approche bt_or seul.
- **On ne sait pas reconnaître une grosse tendance à ses débuts** : le détecteur fait moins bien que le hasard hors apprentissage.
- **Agir selon ce détecteur** ne gagne rien non plus.

Banc `banc_lotaa.py` (contrat figé avant).

**AA1 — couverture proportionnelle** (déclencheur 3 / 5 / 7 niveaux ou −5 / −10 / −15 % ; couverture 0,5 / 1 / 1,5 × les lots de la grille, suiveur bt_or ; grille gardée ou fermée ; 2 000 parcours de 12 mois, grille seule sur 20 000) :

| Grille | Sans couverture : médiane 12 mois / arrêt | Meilleure couverture : médiane / arrêt | Médiane de toutes ses couvertures, grille gardée / fermée |
|---|---|---|---|
| JLK pas 10 $ | 27 300 / 65 % | 22 900 / 61 % (−5 %, ×1) | 2 200 / 900 |
| JLK pas 20 $ | 21 000 / 56 % | 21 700 / 60 % | 16 600 / 9 500 |
| JLK pas 25 $ | 25 700 / 28 % | 25 300 / 28 % (3 niveaux, ×0,5, gardée) | 20 200 / 12 900 |
| Z1 (pas 25 $, lot ×4) | 20 000 / 87 % | — | 10 900 / 1 600 |
| **bt_or v10 seul** | **89 200 / 5,5 %** | | |

- Couvrir une grille en perte, c'est **acheter le mouvement après qu'il a déjà fait mal**. Quand le prix revient, la couverture perd à son tour. Quand il continue, elle ne rattrape qu'une partie.
- **Fermer la grille à la couverture** est pire : on encaisse la perte, puis la couverture se fait souvent sortir par son suiveur.
- **Placebo** (couvertures au même nombre, au hasard) : p de 0,09 à 1, Holm = 1 pour les 144 variantes.

**AA2 — détecter une grosse tendance au début** (candidats : chaque fin d'heure après un mouvement de 0,5 à 1 ATR en 4 h ; 476 candidats en 15 mois) :

| Cible, apprentissage → jugement | Taux de base (hasard) | AUC | Précision des 10 % les plus sûrs | Sens EMA seul |
|---|---|---|---|---|
| ≥ 2 ATR, 08/25-01/26 → 02-11/26 | 6,9 % | **0,36** | 4,0 % | 7,4 % |
| ≥ 2 ATR, 02-11/26 → 08/25-01/26 | 10,2 % | **0,44** | 9,5 % | 11,5 % |
| ≥ 3 ATR | 0 à 1,2 % (3 cas sur 260) | — | 0 % | — |

- **AUC sous 0,5 dans les deux sens** : le modèle se trompe plus souvent qu'une pièce. Les poids appris changent complètement d'une période à l'autre ; par exemple, le volume ne compte presque pas dans un sens et devient la variable la plus forte dans l'autre.
- Le **sens de l'EMA** fait à peine mieux que le hasard. Avec ces variables, rien dans les premières heures ne distingue une tendance qui va faire 2 ATR. bt_or capte les grandes tendances en les suivant, pas en les devinant.

**AA3 — agir selon le détecteur** (bt_or ouvre au signal, base ×1 / ×1,5 / ×2, renforts libres si le panier est sécurisé ; 16 signaux en 15 mois) :

| Variante | Arrêt | Médiane | 10e centile | Rejeu | Placebo (Holm) |
|---|---|---|---|---|---|
| **v10** | 5,5 % | **89 200** | 29 100 | +125 700 | — |
| v10 budget 0,4 | 9,0 % | 93 100 | 24 800 | +125 600 | — |
| ouverture au signal | 6,9 % | 86 700 | 24 800 | +123 400 | 1 (brut 0,67) |
| base ×2 | 7,0 % | 89 500 | 25 000 | +126 700 | 1 (brut 0,50) |
| base ×2 + renforts libres | 8,1 % | 85 000 | 23 100 | +131 400 | 1 (brut 0,31) |

- Les paniers ouverts au signal font +21 R en tout, autant que des ouvertures au hasard au même nombre.
- Le risque monte (arrêt 6,9-8,1 %) sans gain de médiane.
- **Rejeu réel du 25/11 au 14/12** : v10 −7,8 R ; avec le détecteur −7,9 R (1 signal).

**Bilan des lots X → AA sur la grille** : rejouée seule, mélangée, filtrée, couverte, en poche à retraits ou réglée après coup, elle n'a jamais d'espérance positive sur 15 mois d'or sans risque de ruine. bt_or v10 reste la seule stratégie qui tient, et le réel est arrêté.

Fichiers : `donnees/lotaa_aa1.csv` (148 lignes), `lotaa_aa2.csv`, `lotaa_candidats.csv`, `lotaa_aa3.csv`, `lotaa_aa3_reel.csv`.


# Avis pour Baptiste — 17/12/2026 (Lot Z : « comment y arriver », 1 %/jour avec la grille)

**Avis franc : on PEUT régler la grille pour faire ≈ 1 %/jour sur février-septembre 2026, mais c'est du sur-ajustement. Le même réglage perd la moitié du compte sur les 6 mois d'avant, et se ruine dans 87 % des parcours de 12 mois.** Je ne le conseille pas, même en petite poche à côté de bt_or.

Banc `banc_lotz.py` (contrat figé avant ; Z0 plus bas).

**Z1 — le réglage qui atteint la cible sur 02-09/2026** : 4 réglages sur 180 font un jour médian ≥ +1 % avec ≤ 0,5 stop par mois. Tous au pas de 25 $ avec un lot de départ ×4 (0,04 sur 20 000). Le meilleur (×1,3, 8 niveaux) :

| Période | Jour médian | Jours ≥ +1 % | Stops par mois | Résultat | Pire mois |
|---|---|---|---|---|---|
| **Réglage 02-09/2026** | **+1,08 %** | 52 % | 0,5 | **×1,82** | −21 % |
| Hors échantillon 08/2025-01/2026 | +0,66 % | 42 % | **1,0** | **×0,50** | **−39 %** |
| Hors échantillon 10-11/2026 | +0,48 % | 40 % | 0 | ×1,21 | — |
| 2 000 parcours de 12 mois | — | — | 9,5 stops par an | médiane 20 000, 10e centile 6 000 | **arrêt −34 % : 87 %** |

**Z2 — pourquoi 02-09/2026 a marché** : aucun trait du marché ne l'explique clairement.
- Les corrélations des résultats mensuels avec l'ATR, l'amplitude, les jours de tendance, l'efficacité directionnelle, les trous et les annonces vont de −0,23 à +0,27.
- Les mois gagnants et perdants se mélangent dans la période : 03/2026 +51 %, puis 04 et 05 −9 % et −15 %.
- **Règle « marché calme » (efficacité directionnelle des 10 jours sous la médiane)** :
  - réglée sur 2025 puis appliquée à 2026 : ×2,02 contre ×2,04 sans règle, aucun gain (placebo p 0,16) ;
  - réglée sur 2026 puis appliquée à 2025 : ×0,88 contre ×0,50, mais des jours interdits au hasard font autant (placebo p 0,52).
- **Pas de règle « marché favorable » solide.**

**Z3 — bascule grille / bt_or (25 % grille, 75 % bt_or, 2 000 parcours)** :

| Montage | Arrêt −34 % du compte | Compte médian 12 mois | 10e centile | Argent net retiré |
|---|---|---|---|---|
| **bt_or v10 seul** | 5,5 % | **89 200** | 29 100 | — |
| Grille Z1 toujours + bt_or | 10,6 % | 69 700 | 19 800 | 0 |
| Grille en bascule (jours calmes, sans panier bt_or ≥ 2) + bt_or | 6,4 % | 72 000 | 24 400 | 0 |
| Idem + retrait de la poche chaque soir | 3,8 % | 72 000 | 25 200 | +1 600 médian |

**Ce qu'il faut retenir**
- **Le « 1 %/jour » de ton souvenir est atteignable sur ces 8 mois en jouant 4 fois plus gros au pas de 25 $.** C'est exactement le genre de réglage choisi après coup qui ne se répète pas : sur les 6 mois d'avant, il fait −50 %.
- **Aucune règle de marché ne prévient les mauvais mois** (placebos 0,16 et 0,52).
- **La bascule avec bt_or** limite les dégâts (arrêt 3,8-6,4 %), mais coûte 17 000 de médiane pour environ +1 600 retirés.
- **Une grille peut faire 1 %/jour pendant des mois, puis rendre tout en quelques stops.** Tes 3 stops de février-septembre en sont la trace. Sur 15 mois d'or, l'espérance de ces grilles est nulle ou négative ; celle de bt_or est positive.

Fichiers : `donnees/lotz_z1_reglage.csv` (180 réglages), `lotz_z1_retenus.csv`, `lotz_z2_mois.csv`, `lotz_z2_regle.csv`, `lotz_z3.csv`.

# Avis pour Baptiste — 17/12/2026 (Lot Z, Z0 : tes grilles de février à septembre 2026)

**Réponse courte : aucun pas ne reproduit « 3 stops et environ 1 % par jour ». C'est l'un ou l'autre.**
- **Pas de 10 $** : exactement 3 stops (23/03, 29/05, 19/08), mais +0,55 % un jour médian, et 17 % seulement des jours à +1 %.
- **Pas de 5 $** : +1,3 % un jour médian et un jour sur deux à +1 %, mais 23 stops et le compte vidé en juillet.

JLK Gold d'origine (×1,4, 25 niveaux, stop −30 %, lot 0,01), départ 20 000 USC le 01/02/2026, jusqu'au 30/09/2026 (`banc_lotz.py z0`, contrat figé avant).

| Pas | Stops −30 % | Jour médian | Jours ≥ +1 % | Fin au 30/09 | Rendement composé par jour |
|---|---|---|---|---|---|
| 2 $ | 17 (tous en février) | 0 % | 1 % | 876 (vidé en février) | −1,8 % |
| 5 $ | 23 | +1,27 % | 52 % | 962 (vidé en juillet) | −1,75 % |
| **10 $** | **3** | +0,55 % | 17 % | 23 150 (×1,16) | +0,09 % |
| 15 $ | 3 | +0,46 % | 10 % | 17 000 (×0,85) | −0,09 % |
| 20 $ | 0 | +0,26 % | 7 % | **34 100 (×1,71)** | +0,31 % |
| 30 $ | 1 | +0,27 % | 9 % | 24 000 (×1,20) | +0,11 % |

**Mois par mois, pas de 10 $** (celui qui a tes 3 stops) :

| Mois | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 |
|---|---|---|---|---|---|---|---|---|
| Résultat | +24,5 % | **−11,0 %** | +18,3 % | **−21,4 %** | +15,1 % | +11,1 % | **−22,4 %** | +13,3 % |
| Stops | 0 | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| Jour médian | +0,69 % | +1,06 % | +0,56 % | +0,50 % | +0,66 % | +0,32 % | +0,51 % | +0,55 % |
| Jours ≥ +1 % | 37 % | 55 % | 9 % | 5 % | 14 % | 13 % | 0 % | 9 % |

**Ce qu'il faut retenir**
- **Les « bons mois » sont vrais** : +11 à +25 % par mois au pas de 10 $. Mais chacun des 3 stops efface environ un mois et demi de gains (−11 à −22 % du compte).
  - Au pas de 10 $, sur 8 mois : ×1,16, soit environ +0,09 % par jour composé, pas 1 %.
  - Au pas de 20 $ : 0 stop et ×1,71, mais seulement +0,26 % un jour médian.
- **Ce qui rapprocherait de ton souvenir** : un lot de départ plus gros (×2 à ×4) au pas de 10 à 20 $. Les % par jour doublent ou quadruplent, les stops aussi. C'est l'objet de Z1, réglé sur 02-09/2026 et jugé hors échantillon.
- **Si tu as ton historique MT5 de ces grilles, il permettrait de trancher trade par trade** (pas, lot, symbole, compte).

Z1 à Z3 suivent. Fichiers : `donnees/lotz_z0_mois.csv`, `donnees/lotz_z0_total.csv`.


# Avis pour Baptiste — 16/12/2026 soir (Lot Y : rendre la grille utilisable)

**Avis franc : je n'ai pas trouvé de moyen de refaire « 1 % par jour » sans ruine. Les réglages qui ne se ruinent pas ne gagnent presque rien.** Pas de variante démo préparée.

Banc `banc_loty.py` (contrat et règle de choix figés avant), 216 réglages, grille seule sur 20 000 USC, puis avec bt_or v10 ; 2 000 parcours de 12 mois.

| Montage | Jours ≥ +1 % | Jour médian | Stops par mois | Médiane 12 mois | Arrêt −34 % | Rejeu 08/25-08/26 |
|---|---|---|---|---|---|---|
| JLK d'origine, pas 5 $ | 62 % | +1,9 % | 2,5 | 950 (compte vidé) | 99 % | −19 000 |
| JLK d'origine, pas 10 $ | 11 % | +0,5 % | 0,3 | 27 300 | 65 % | +2 800 |
| Le plus de jours ≥ +1 % (pas 2 $, ×1,1, 12 niveaux, −10 %) | 40 % | 0 % | 9,9 | 990 (vidé) | 99 % | −18 900 |
| **Réglage choisi : le plus de jours ≥ +1 % SANS ruine** (pas 20 $, ×1,2, 8 niveaux, −5 %) | **6 %** | +0,2 % | 1,1 | 20 100 (+0,5 %) | 1,8 % | +1 700 |
| Meilleure médiane (pas 10 $, ×1,2, 12 niveaux, −10 %) | 8 % | +0,3 % | 0,5 | 28 100 | 9,8 % | +14 600 (réserve −3 200) |
| + filtres (Asie, hors annonces, ATR calme, veto bt_or, pause) | 2-7 % | ≈ 0 | 0,5-1,1 | 19 700-22 100 | ≤ 2 % | +200 à +4 400 |
| Poche 25 % (retrait chaque soir, sans recharge) + 75 % bt_or | 44 % des jours de la poche | +0,7 % | 6,6 | **compte total 70 700** | 2,4 % | compte +93 800 |
| Poche 10 % + 90 % bt_or | 32 % | −1,5 % | 17,8 | compte total 81 300 | 2,2 % | compte +112 000 |
| **bt_or v10 seul** | — | — | — | **89 200** | 5,5 % | +125 700 |

**Ce qu'il faut retenir**
- **Le « 1 % par jour » et l'absence de ruine s'excluent.** Plus la grille vise de jours à +1 %, plus elle se vide vite. Parmi les 216 réglages, 8 seulement ne se ruinent pas sur 12 mois, et le meilleur d'entre eux fait +1 % un jour sur seize et gagne environ +100 USC par an.
- **Désamorcer la martingale** (×1,0 à ×1,2, 5 à 12 niveaux, stop −2 à −10 %) supprime le gros stop, mais remplace un grand stop par beaucoup de petits : 1 à 18 par mois. Le petit gain de chaque panier (prix moyen + 2 $) ne les paie pas.
- **Aucun filtre ne bat le hasard** : Holm 0,4 à 1. Le veto bt_or est le moins mauvais (p brut 0,08), mais trop faible.
- **La poche à retraits** montre bien des jours à +1 % (32 à 44 % des jours de la poche), mais l'argent net réellement sorti est minuscule :
  - +200 à +540 USC médian par an sans recharge, souvent 0 ;
  - négatif avec recharges (−1 100 à −1 700) ;
  - et elle coûte 8 000 à 18 000 de médiane au compte, car autant de capital ne travaille plus avec bt_or.

**Pourquoi** : sur l'or 2025-2026, chaque petit gain de grille est payé par des mouvements de 20 à 100 $ dans un seul sens. Les stops rendent plus que les jours à +1 % ne rapportent. C'est la même raison qui fait gagner bt_or, qui suit ces mouvements.

Si Baptiste tient à les garder : au plus 10 % du compte, en poche séparée, retraits chaque soir, sans recharge, en sachant que l'espérance est autour de zéro. Rien de cela ne mérite une variante démo.

Fichiers : `donnees/loty_y1.csv` (216 réglages), `loty_y2.csv`, `loty_y3.csv`, `loty_resume.json`.

# Avis pour Baptiste — 16/12/2026 (Lot X : les grilles de ton ami, seules et avec bt_or)

**Avis franc : je ne les mettrais pas sur ton compte, ni seules ni avec bt_or.**
- **Le « au moins 1 % par jour » est réel.** Avec un pas de 2 à 5 $, la grille gagne +2,3 % un jour médian, et deux jours sur trois au moins +1 %.
- **Mais elle touche son stop −30 % une à deux fois par mois.** Sur 15 mois d'or, elle vide son compte dans tous les réglages serrés.
- **Avec bt_or, chaque part donnée à la grille fait baisser le compte médian** et monter le risque.
- **bt_or ne « rattrape » pas** : il gagne le jour du stop une fois sur deux à trois sur quatre, mais bien moins que la perte de la grille.

JLK Gold rejoué d'après sa description publique (`banc_lotx.py`, contrat figé avant). Pas et lot de départ non publiés, donc testés. Lot 0,01 fixe sur 20 000 USC. H3a non rejoué (objectif « dynamique » et table de lots non décrits).

**La grille seule, historique 08/2025 → 11/2026** :

| Pas | Jour médian | Jours ≥ +1 % | Rendement moyen/jour | Stops −30 % par mois | Fin (départ 20 000) |
|---|---|---|---|---|---|
| 2 $ | +2,4 % | 65 % | −3,7 % (pertes des stops) | 1,1 | compte vidé en 57 jours de bourse |
| 5 $ | +2,3 % | 70 % | −0,4 % | 2,1 | compte vidé en 244 jours |
| 10 $ | +0,4 % | 11 % | +0,2 % | 0,25 | 28 900 (plus haut 35 300) |
| 20 $ | +0,6 % | 27 % | −0,1 % | 0,5 | 10 800 |

**2 000 parcours de 12 mois** (mêmes semaines que bt_or), compte total départ 20 000 :

| Montage | Arrêt −34 % | Compte médian 12 mois | 10e centile | Grille vidée |
|---|---|---|---|---|
| **bt_or v10 seul** | 5,5 % | **89 200** | 29 100 | — |
| Grille seule, pas 2 / 5 $ | 99-100 % | 12 600 / 14 500 | ≈ 11 000 | 100 / 69 % |
| Grille seule, pas 10 / 20 $ | 65 / 56 % | 19 400 / 17 300 | ≈ 11 800 | 2 / 1 % |
| 25 % grille (pas 20 $) + 75 % bt_or | 1,4 % | 72 700 | 30 100 | 13 % |
| 50 % grille (pas 20 $) + 50 % bt_or | 5,4 % | 53 500 | 24 300 | 3 % |
| 25 % grille (pas 10 $) + 75 % bt_or | 17,9 % | 69 200 | 16 500 | 56 % |
| 50 % grille (pas 2-5 $) + 50 % bt_or | 72-82 % | 13 600-17 500 | ≈ 13 000 | 88-100 % |

**Grille « active », avec bt_or comme détecteur de tendance (ton idée)** :
- **(a) pas de niveau contre un panier bt_or de 2 positions** et **(b) en plus, fermeture au point mort** : ça change peu.
  - Meilleur cas, (b) pas 20 $ seule : médiane 25 100, arrêt 33 %, 1,4 stop par an.
  - Avec 25 % de grille : médiane 69 600, arrêt 8 %.
- **(c) grille seulement quand bt_or est sans panier depuis plus de 4 h** : plus de stops, mais la grille ne travaille presque plus (bt_or est « libre » 12 % du temps). Elle gagne environ +0,0 % par jour (+1 000 à +1 700 en 12 mois sur 20 000).
  - Avec 25 % de grille : arrêt 0 %, mais médiane 72 000 à 73 500 au lieu de 89 200 pour bt_or seul.

**Ce qu'il faut retenir**
- **Corrélation journalière grille / bt_or ≈ 0 (−0,2 à +0,04)** : les deux sont bien indépendants. Mais la grille a une espérance négative ou nulle à 12 mois, alors que bt_or est positif. Mélanger dilue bt_or sans le protéger.
- **Le seul effet « utile »** : 25 % en grille à pas large (20 $) fait baisser le risque d'arrêt du compte (1,4 % au lieu de 5,5 %). Mais on perd 16 500 de médiane. Mettre 25 % de côté sans trader fait à peu près pareil.
- **Les jours de stop de la grille** (pas 2 / 5 / 10 / 20 $ : 18 / 33 / 4 / 8 stops, −41 000 / −97 000 / −37 000 / −30 000 en tout) : bt_or a gagné +8 000 / +24 000 / +7 500 / +23 000 ces jours-là. Il ne rattrape qu'une partie, et pas les jours suivants.
- **Pourquoi tu as vu « au moins 1 % par jour »** : c'est vrai la plupart des jours. Mais les stops −30 % reviennent environ tous les 15 jours à 1 mois. Ton expérience colle au modèle.
- **Limites** : rejeu d'après une description (pas le code). Bougies M5 (une grille réelle voit chaque tick). Pas et lot de départ supposés. Si Baptiste envoie son historique MT5 réel de ces grilles, je le compare au rejeu.

Fichiers : `donnees/lotx_historique.csv`, `lotx_parcours.csv`, `lotx_stops.csv`, `lotx_actif_historique.csv`, `lotx_actif_parcours.csv`.

> Pont MT5 muet du lun. 14/12 18 h 46 UTC au mar. 15/12 ≈ 16 h 04 UTC (≈ 21 h 20), revenu depuis ; v32, 8 positions, pas d’erreur (relais, 15/12 16 h 40 UTC).

# Avis pour Baptiste — 14/12/2026 (Lot W : les faux départs avec renfort)

**Réponse courte : aucune règle n'est adoptée, on reste en v10, pas de v11.**
- **Diagnostic :** au moment du 1er renfort, un faux départ ressemble trait pour trait à une grande tendance. Âge, progrès, distance à l'EMA, pente : tout est pareil. Rien ne permet de les trier à ce moment-là.
- **La meilleure piste (W2_M15)** améliore tout dans le modèle, mais elle ne bat pas le hasard de façon sûre et casse ta tendance réelle du 4/12.

Banc `banc_lotw.py` (contrat figé avant), base v10, 20 000 USC, 2 000 parcours, placebo 200 tirages, Holm sur 6.

| Règle | Arrêt −34 % | Médiane 12 mois | 10e centile | Rejeu | Réserve | Spread ×2 | Faux départs (R) | Tendances ≥ 3 R | Placebo (Holm) | Tendance réelle du 4/12 |
|---|---|---|---|---|---|---|---|---|---|---|
| **v10** | 5,5 % | 89 200 | 29 100 | +125 700 | +5 200 | +120 000 | 74 (−166) | 31 (+668) | — | +4,43 R |
| W1 : 1er renfort pas avant 1 h | 5,2 % | 93 500 | 33 000 | +125 600 | +5 500 | +119 800 | 64 (−148) | 29 (+648) | 0,84 (brut 0,28) | **intacte** |
| **W2 : 1er renfort à la clôture M15** | **3,5 %** | **97 800** | **41 700** | **+128 900** | +5 300 | +124 000 | 60 (−135) | 31 (+646) | 0,35 (brut 0,07) | cassée (+0,05 R) |
| W2 : 1er renfort à la clôture H1 | 4,2 % | 66 000 | 25 600 | +85 800 | +6 900 | +82 700 | 51 (−121) | 23 (+486) | 1,00 | cassée |
| W3 : renforts à > 0,5 ATR de l'EMA | 8,7 % | 66 600 | 21 500 | +107 400 | −1 800 | +102 700 | 57 (−119) | 28 (+560) | 0,48 | cassée |
| W4 : 2e test au temps (8 h, 0,75 ATR) | 7,0 % | 42 300 | 19 100 | +57 700 | −5 100 | +54 700 | 92 (−119) | 20 (+382) | 0,15 | cassée |
| W5 : point mort dès 2 positions | 11,2 % | 43 500 | 18 000 | +53 900 | −4 900 | +38 900 | 48 (−103) | 21 (+443) | 1,00 | cassée |

**Ce qu'il faut retenir**
- **Médianes au 1er renfort, faux départs (74) contre grandes tendances (31)** :

  | Trait | Faux départs | Grandes tendances |
  |---|---|---|
  | Âge du panier | 1,5 h | 1,8 h |
  | Progrès max | 0,30 ATR | 0,30 ATR |
  | Distance à l'EMA | 0,49 ATR | 0,49 ATR |
  | Pente de l'EMA | 0,01 | 0,01 |
  | Renfort entre 15 h et 17 h serveur | 41 % | 35 % |

  Tes vrais faux départs ont le même profil (0,23 à 0,51 ATR de progrès au 1er renfort).
- **Le vrai coût des faux départs est faible face aux tendances** : −166 R contre +668 R en 15 mois. Toute règle qui les coupe fort coupe aussi des tendances.
  - W4 et W5 éliminent beaucoup de faux départs, mais perdent 10 tendances et la moitié du compte.
  - W3 et W2_H1 font pareil, en moins fort.
- **W2_M15** n'attend que la clôture du quart d'heure pour le 1er renfort :
  - médiane +8 600 (IC +7 500 à +9 800) ;
  - arrêt −2 points ;
  - 10e centile +12 600.

  Mais son placebo (attente au hasard, même nombre de renforts) fait presque aussi bien : p brut 0,07, Holm 0,35. Et sur tes vraies bougies, elle réduit la tendance du 2-4/12 à rien (+0,05 R au lieu de +4,43 R), car le renfort pris un peu plus tard change toute la suite du panier. Non adoptée, mais à surveiller.
- **W1 (1 h)** garde ta tendance intacte et gagne un peu (+4 300 de médiane), sans preuve (placebo brut 0,28).
- **Vente du 10-11/12** : reproduite au rejeu, mais elle y finit au point mort (+0,04 R) dans tous les cas, contre +1,64 R en réel. Les bougies démo diffèrent un peu.

**Sur la question « arrêter ou continuer »** (envoyé en priorité) : un départ à −12,3 % en 3 semaines arrive dans 5 % des parcours du modèle. Ces parcours finissent à une médiane de 69 500 à 12 mois. 17 % finissent sous 20 000 et 9 % touchent l'arrêt. Le modèle suppose que l'avantage historique tient.

Fichiers : `donnees/lotw.csv`, `donnees/lotw_traits_hist.csv`, `donnees/lotw_paniers_reels.csv`, `donnees/lotw_rejeu_reels.csv`, `donnees/lotw_situer.json`, `donnees/lotw_parcours.csv`.

# Note — 11/12/2026 : v10 « reprise propre » préparée (NON publiée)

**Elle traite le vrai problème de ton vendeur du 10-11/12 : au réveil du pont, le robot décidait sur un meilleur prix d'avant la coupure.**

Désormais, au démarrage et après tout trou de plus de 15 min, chaque panier fait ceci, dans l'ordre, avant tout renfort, ouverture ou sortie au temps :
1. il recale son meilleur prix sur les bougies manquées ;
2. il est fermé (« reprise ») si son niveau de sortie a été franchi pendant la coupure ;
3. sinon, il remonte son secours chez le courtier.

Les règles courtes à tenue dépassée sont fermées au premier tour, comme avant. Rien d'autre ne change.

| Essai (section 17) | v9 | v10 |
|---|---|---|
| Coupure de 9 h, or monté pendant la coupure, 3e renfort jugé au réveil (limite 933 USC) | renfort **sauté** (budget sur secours périmé) | renfort **réduit à 0,04**, sur le secours recalé |
| Panier monté à +2 R puis revenu pendant la coupure | jugé sur l'ancien meilleur prix | fermé au réveil, raison « reprise » |
| Bougie suivante sans trou | — | rien ne change |
| Rejeu 25/11 → 11/12 sans coupure (vrai code, vraies bougies) | 382 trades, 17 895 / 19 155 | **identique** |

À publier après vérification par la session principale. Reste à comprendre pourquoi le pont s'est arrêté (9 h 34 le 10/12 au soir).

# Avis pour Baptiste — 11/12/2026 (Lot V : tirer plus des grandes tendances)

**Réponse courte : rien à changer dans la stratégie, on reste en v9, pas de v10.** Les trois idées ne tiennent pas :
- **V1 « argent de la maison »** rapporte plus (+8 900 de médiane), mais l'arrêt passe de 5,5 % à 11,8 % : c'est une mise plus grosse déguisée.
- **V2 « renfort financé par le gain »** ne se déclenche jamais en 15 mois : un renfort refusé par le budget n'est jamais déjà couvert par le gain.
- **V3 « encaisser »** casse le moteur : médiane −53 000 à −62 000, car on coupe justement les grandes tendances qui font l'année.

**Ton vendeur du 10-11/12 a perdu son 3e renfort pour une autre raison : le pont réel était arrêté pendant 9 h 34**, du 10/12 à 16 h 12 jusqu'au 11/12 à 1 h 47, heure de Paris. C'est ce point qu'il faut traiter.

Banc `banc_lotv.py` (contrat figé avant), base v9, 20 000 USC, 2 000 parcours de 12 mois.

| Variante | Arrêt −34 % | Compte médian 12 mois | 10e centile | Rejeu 08/25-08/26 | Réserve | Spread ×2 | Verdict |
|---|---|---|---|---|---|---|---|
| **v9** | 5,5 % | 89 200 | 29 100 | +125 700 | +5 200 | +120 000 | — |
| v9 budget 0,4 | 9,0 % | 93 100 | 24 800 | +125 600 | +5 200 | +120 200 | référence |
| V1 argent de la maison | 11,8 % | 98 100 | 21 600 | +128 500 | +5 200 | +123 200 | non (arrêt) |
| V2 renfort financé (≥ 0 ou ≥ +0,5 R) | 5,5 % | 89 200 | 29 100 | +125 700 | +5 200 | +120 000 | identique à v9 : jamais déclenché |
| V1 + V2 | 11,8 % | 98 100 | 21 600 | +128 500 | +5 200 | +123 200 | non (arrêt) |
| V3 encaisser à +3 / +4 / +6 R | 6,4-17,7 % | 27 400-36 400 | 15 400-18 000 | +14 400 à +30 500 | −2 100 à −4 100 | +11 300 à +22 800 | non (placebo 1,00) |
| V3 encaisser à +5 / +7 % du solde | 9,6 / 7,6 % | 26 800 / 35 400 | 16 900 / 18 600 | +12 300 / +28 000 | ≈ −2 700 | +5 600 / +29 800 | non (placebo 1,00) |

**Ce qu'il faut retenir**
- **V3 « encaisser »** : retirer « tout de suite » à +1 000 USC aurait sécurisé ce panier-là, mais sur 15 mois la règle coupe les rares grands paniers qui portent tout le gain. Le compte médian tombe de 89 000 à environ 30 000, et des fermetures au hasard de paniers gagnants font même mieux (placebo 1,00).
- **V1** fait la même chose que monter le budget : plus de gain, plus de risque (10e centile −7 400). Ta règle « arrêt ≤ v9 » le refuse.
- **Ton panier réel du 10-11/12** (positions et journal réels) :
  - le 3e renfort (0,12 lot) a été décidé à 00 h 46 UTC, au premier tour après la reprise du pont ;
  - à ce moment, le robot mesurait le budget avec un stop de secours à 3 839 $ et un meilleur prix d'avant la coupure (≈ 3 746), alors que l'or était à 3 663 ;
  - recul ouvert 2 105 USC, plus 2 075 pour l'ordre, contre une limite de 1 745 : sauté.

  Avec un secours à jour (≈ 3 756), la v9 aurait pris un renfort réduit de 0,04. V1 l'aurait pris en entier (0,12). V2 non (sous l'équilibre une fois le renfort pris).

  Pendant la même coupure, une position exces_m5 prévue pour 15 min est restée ouverte environ 9 h, et le stop d'une position elan_m15 a été touché sans suivi.
- **Rejeu sur les bougies du 26/11 au 11/12** (bt_or seul, descriptif, `donnees/lotv_reels.csv`) :
  - v9 : 18 900 ;
  - V3_6R : 21 900 (+10,5 R contre −7,4 R) : sur ces deux semaines, encaisser à +6 R aurait aidé, mais pas sur 15 mois ;
  - V1 : 17 000.

  Sur ces bougies démo, l'EMA était pile au croisement le 10/12 à 15 h 45 serveur : le rejeu ouvre un acheteur là où le réel avait ouvert le vendeur.

**À faire (pas une variante, un correctif à décider)** :
1. Savoir pourquoi le pont réel s'est arrêté 9 h 34 le 10/12 au soir, et ajouter une alerte d'arrêt.
2. Au premier tour après une coupure, recaler le meilleur prix et les stops de secours avant toute décision de renfort.

Je peux préparer ce correctif (v10 « reprise propre ») si tu le veux. Il demande ton accord.

Fichiers : `donnees/lotv.csv`, `donnees/lotv_reels.csv`, `donnees/lotv_reels_decisions.csv`, `donnees/lotv_sortie.txt`.

> Pont MT5 muet le 10/12 de 15 h 13 à ≈ 0 h 47 UTC (≈ 9 h 30), revenu depuis ; v32 installée, 10 positions, pas d’erreur (relais, 11/12 1 h 40 UTC).

# Avis pour Baptiste — 05/12/2026 (Lot U : sortie au temps « en positif »)

**Réponse courte : rien n'est adopté, on reste en v9.**
- Attendre que le panier repasse en positif fait bien finir plus de paniers à ≥ 0 : 42 à 63 % au lieu de 39 %.
- Mais les autres perdent plus, et aucune variante ne bat la même attente avec des fermetures au hasard (placebo).

Le seul cas qui gagne un peu sur le papier est « attendre 1 h jusqu'à +0,05 ATR » (U2_1h_s05). Il gagne grâce à l'heure d'attente elle-même, pas grâce au choix du moment « en positif ». Pas de v10. Banc `banc_lotu.py` (contrat figé avant), base v9, 20 000 USC, 2 000 parcours de 12 mois, placebo 200 tirages, Holm sur 15.

| Variante | Arrêt −34 % | Compte médian 12 mois | 10e centile | Rejeu 08/25-08/26 | Réserve | Spread ×2 | Paniers concernés finis ≥ 0 | Perte moy. des autres | Placebo (Holm) |
|---|---|---|---|---|---|---|---|---|---|
| **v9** | 5,5 % | 89 200 | 29 100 | +125 700 | +5 200 | +120 000 | 39 % | −0,24 R | — |
| U1 : fenêtre dès 3 h | 4,8 % | 86 000 | 29 100 | +116 700 | +7 000 | +110 300 | 52 % | −0,29 R | 1,00 |
| U1 : fenêtre dès 3 h 30 | 3,5 % | 86 800 | 33 200 | +118 400 | +6 700 | +113 100 | 45 % | −0,27 R | 1,00 |
| U2 : attente 1 h, 0 net | 7,9-8,0 % | 78 400-79 300 | 23 300 | +115 500 | +6 000 | +110 600 | 50 % | −0,33 R | 1,00 |
| **U2 : attente 1 h, +0,05 ATR (F)** | 3,6 % | 91 400 | 35 400 | +124 400 | +5 000 | +118 900 | 42 % | −0,30 R | 1,00 (brut 0,78) |
| U2 : attente 1 h, +0,05 ATR, gardé si +0,25 ATR (G) | 3,4 % | 91 100 | 35 200 | +124 000 | +5 000 | +118 500 | 42 % | −0,30 R | 0,23 (brut 0,015) |
| U2 : attente 2 h (4 cas) | 5,8-8,6 % | 78 200-81 700 | 22 700-26 300 | +113 500 à +116 800 | +4 700 à +5 100 | +100 700 à +106 000 | 46-54 % | −0,33 à −0,37 R | 1,00 |
| U2 : attente 4 h (4 cas) | 7,4-8,0 % | 79 300-80 700 | 22 500-23 900 | +116 800 à +117 400 | +5 300 à +5 800 | +93 600 à +99 900 | 53-63 % | −0,42 à −0,47 R | 1,00 |
| U3 : fermer à 4 h seulement si ≥ 0 | 7,0 % | 82 600 | 26 000 | +122 800 | +3 900 | +113 800 | 55 % | **−1,32 R** | 0,42 (brut 0,03) |

**Ce qu'il faut retenir**
- **Le positif a un coût : les paniers qui ne remontent pas finissent plus bas.**
  - **U3** est le cas extrême : sans coupe en négatif, ces paniers perdent en moyenne −1,32 R au lieu de −0,24 R.
  - **U2 avec 2 à 4 h d'attente** : −0,33 à −0,47 R. Plus d'arrêts (7-9 %) et une médiane plus basse (−8 000 à −11 000).
- **U2 attente 1 h jusqu'à +0,05 ATR** passe la règle « médiane ≥ v9 et arrêt ≤ v9 » :
  - médiane +2 200 (IC +800 à +3 200) ;
  - arrêt −2 points ;
  - 10e centile +6 300.

  Mais le rejeu, la réserve et le spread doublé sont un peu en dessous de la v9. Surtout, le placebo, qui garde la même heure d'attente avec des fermetures au hasard, fait aussi bien ou mieux : rejeu 126 600 contre 124 400. Le gain vient de « garder 1 h de plus puis fermer », pas d'« attendre le positif ». Ce n'est pas assez solide pour changer le réel.
- **U1 (fermer en positif avant 4 h)** baisse l'arrêt (3,5 % dès 3 h 30) et améliore la réserve, mais la médiane perd 2 400 à 3 200. Non adopté.
- **Tes vrais paniers du 26/11 au 04/12** (descriptif) :
  - v9 : −4,0 R ;
  - U2 : −3,2 à −3,7 R ;
  - U3 : −4,2 R ;
  - U1 : −4,2 à −7,4 R.

  Les écarts sont minuscules sur 9 jours.

Pas de v10. Fichiers : `donnees/lotu.csv`, `donnees/lotu_paniers_reels.csv`, `donnees/lotu_sortie.txt`.

# Avis pour Baptiste — 05/12/2026 (rejeu du compte réel du 25/11 au 04/12 : v7, v8 R12, v8 + sortie au temps)

**Réponse courte : sur tes 9 premiers jours de réel, la v8 R12 aurait fini à +480 USC au-dessus de la v7, et la sortie au temps à +1 400 USC de plus.** Le rejeu fait tourner le **vrai code** du robot, pris dans git, contre un courtier simulé minute par minute, sur les bougies or du courtier (`rejeu_reel.py`, contrat figé avant). Rejoué avec les versions réellement installées (v1 → v7), il retrouve ton compte à 2 USC près sur le solde de vendredi. C'est descriptif : 9 jours, 7 à 13 paniers, aucun verdict statistique.

| Départ 20 000 USC, 25/11 22 h → 04/12 clôture | Solde vendredi | Valeur vendredi | Valeur la plus basse (fin de jour) | Paniers bt_or (USC) | Règles courtes (USC) |
|---|---|---|---|---|---|
| **Réel** (v1 → v7) | 18 747 | 19 660 | 17 755 | 7 : −1 404 | +243 |
| (a) rejeu tel que joué (v1 → v7) | 18 745 | 19 687 | 17 939 | 7 : −1 164 | −90 |
| (a7) v7 du début à la fin | 17 743 | 18 669 | 16 908 | 7 : −2 112 | −145 |
| **(b) v8 R12** (publiée) | 18 269 | 19 229 | 17 312 | 7 : −1 619 | −111 |
| **(c) v8 R12 + sortie au temps** | **19 165** | **20 136** | **18 130** | 13 : −910 | +75 |

La valeur de vendredi compte le panier acheteur encore ouvert (3 706 / 3 740 / 3 766 / 3 789 $), le même dans tous les cas.

**Ce qu'il faut retenir**
- **Le rejeu est fiable sur l'ensemble.** (a) finit à 2 USC du solde réel et 27 USC de la valeur réelle. Le détail diffère un peu :
  - le panier du 30/11 : 1 position et −243 au rejeu, contre 2 positions et −550 en réel ;
  - les règles courtes : −90 au rejeu contre +243 en réel. Bougies et spreads de la démo, environ 0,20 $, contre ceux du réel.

  Les écarts se compensent presque.
- **La v7 seule aurait fait pire que ce que tu as eu.** −1 000 USC sur le solde, car le budget 1/3 et le renfort réduit gardent plus de mise dans le mauvais panier du 30/11 (3 positions, −1 183).
- **v8 R12 :**
  - **Retour court** : 17 trades au lieu de 68 (seulement dans le sens de bt_or), −19 contre −211.
  - **Cassure** : 9 trades au lieu de 18 (tenue jusqu'à 12 h), +9 contre +124.
  - **30/11** : le panier perd moins (−801 contre −1 183).
  - **04/12** : le grand panier gagne plus (+1 017 contre +945).
  - **Au total** : +526 sur le solde par rapport à la v7.
- **Sortie au temps :** elle ferme à 4 h huit petits paniers qui ne partaient pas. Ils font −8 à +71 chacun, −259 au total, au lieu de les laisser finir en pertes de 1 à 3 R.
  - **Mauvais jours** : les pires (30/11, 01/12) passent de −800 / −623 à de petites coupes, et la valeur la plus basse remonte de 17 312 à 18 130.
  - **En sens inverse** : le panier vendeur du 02/12, rouvert plus tôt, prend 3 positions et perd −701 au lieu de −250.
  - **Grand panier du 04/12** : il est intact, et même un peu plus gros (5 positions, +1 091).
  - **Écart** : +896 sur le solde par rapport à la v8 R12, et +1 422 par rapport à la v7.
- C'est cohérent avec le lot T, mais 9 jours ne prouvent rien : la démo v32 (`bt_or_plus_temps_opt`) est là pour ça.

Fichiers : `donnees/rejeu_reel.json` (jours, paniers, règles courtes), `donnees/rejeu_reel_<scénario>_trades.csv` (chaque trade), `donnees/rejeu_reel_sortie.txt`.

# Avis pour Baptiste — 05/12/2026 (Lot T : « teste tout »)

**Réponse courte : deux pistes sont adoptées.**
- **La sortie au temps (T1)** ferme le panier à 4 h s'il n'a pas fait +0,25 ATR.
- **Le jeu de règles courtes R12 du lot S**, à budget 1/3 ou 0,4.

Ensemble (T8), elles font nettement mieux que tout ce qu'on a testé jusqu'ici. La v8 est **préparée, NON publiée** : R12 + sortie au temps, budget 1/3. Il y a cependant **deux réserves sérieuses sur la sortie au temps**, détaillées sous le tableau. Banc `banc_lott.py` + `banc_lott_suite.py` (contrats figés avant), 20 000 USC, 2 000 parcours de 12 mois, placebo (200 tirages) et correction de Holm sur 32.

| Variante | Arrêt −34 % | Compte médian 12 mois | 10e centile | Rejeu 08/25-08/26 | Réserve 09-11/26 | Spread ×2 | Verdict |
|---|---|---|---|---|---|---|---|
| **v7** | 20,0 % | 59 900 | 16 400 | +95 000 | +600 | +84 400 | — |
| **T1 : sortie à 4 h si < +0,25 ATR** | **11,8 %** | **79 400** | **20 400** | **+108 400** | **+2 400** | **+102 200** | **adoptée (Holm 0,00)** |
| T1 : 12 h / 0,25 ATR | 11,0 % | 67 800 | 19 900 | +97 200 | +2 500 | +85 900 | non (Holm 1, brut 0,07) |
| T1 : 8 h / 0,25 ATR | 22,8 % | 57 200 | 15 800 | +93 700 | +2 900 | +87 100 | non |
| T1 : 4 h / 0,5 ATR | 15,0 % | 34 900 | 16 700 | +33 300 | −700 | +27 400 | non |
| T1R : 1er renfort à 0,5 ATR | 19,8 % | 58 100 | 15 900 | +83 000 | −4 300 | +71 600 | non |
| T3 : vendeurs à moitié (A50) | 13,4 % | 63 000 | 16 800 | +85 100 | −4 200 | +82 400 | non (réserve, Holm 1) |
| T3 : vendeurs seulement si double tendance baissière (AM) | 18,4 % | 60 400 | 16 000 | +87 400 | −900 | +83 400 | non (Holm 1) |
| T3 : pas de vendeurs (A0) | 20,0 % | 52 000 | 15 200 | +80 000 | −7 000 | +76 300 | non |
| T6 : fermer le vendredi soir (≤ 3 positions) | 15,0 % | 56 000 | 18 500 | +58 200 | +1 900 | +55 900 | non (Holm 1) |
| T6 : fermer avant emploi / inflation / Fed (≤ 3 positions) | 18,2 % | 58 700 | 16 700 | +87 600 | +700 | +83 500 | non (Holm 1) |
| T6 : pas d'ouverture 1 h avant une annonce | 21,4 % | 57 600 | 16 300 | +84 600 | +600 | +80 700 | non |
| T7 : retirer 25 % du gain chaque mois (compte + retiré) | 18,0 % | 59 100 | — | — | — | — | descriptif |
| T5 : R12, budget 1/3 (= lot S) | 11,4 % | 69 800 | 19 600 | +105 900 | +2 700 | +103 300 | adoptée |
| T5 : R12, budget 0,4 | 17,9 % | 71 800 | 17 600 | +111 000 | +2 800 | +107 700 | adoptée |
| T5 : R12, budget 1/2 | 26,9 % | 73 500 | 16 200 | +110 000 | +2 800 | +106 900 | non (arrêt) |
| **T8 : T1 + R12 + budget 0,4** | **9,0 %** | **93 100** | **24 800** | **+125 600** | **+5 200** | **+120 200** | **adoptée** |
| **T8 avec budget 1/3 (= v8 préparée)** | **5,5 %** | **89 200** | **29 100** | **+125 700** | **+5 200** | **+120 000** | adoptée (info) |

**Ce qu'il faut retenir**
- **La sortie au temps (T1, 4 h, 0,25 ATR) est la plus forte piste testée depuis des semaines.**
  - Elle est seule à passer le placebo : aucune des 200 fermetures au hasard, au même âge et en même nombre, ne fait aussi bien (Holm 0,00).
  - Elle coupe tôt les paniers qui ne partent pas, soit environ 37 % des paniers, ceux qui sont « stoppés au départ » selon le lot R. Elle libère ainsi la place et le budget pour le panier suivant.
  - Elle ferme 451 paniers sur l'historique principal.
- **Réserve 1, le réglage est fragile.** 4 h marche, 12 h un peu, 8 h pas du tout (22,8 % d'arrêt), et 0,5 ATR est mauvais partout. Une vraie règle donnerait une surface plus régulière. Ce trou à 8 h me gêne.
- **Réserve 2, les bougies H1 ne confirment pas.** J'ai rejoué bt_or seul, sans les règles courtes, sur H1 depuis 08/2022 (descriptif) :
  - 2022-24 : −6 400 avec T1 contre −5 200 en v7 ;
  - 2025-26 : +66 600 contre +72 600 ;
  - la pire baisse 2025-26 passe de −22,5 % à −29,3 %.

  Le H1 est grossier (vérification une fois par heure, entrées décalées). Ça ne réfute pas le résultat M5, mais ça ne le confirme pas non plus.
- **Budget 0,4 ou 1/3 ?** Avec la sortie au temps, 0,4 gagne +3 900 de médiane, mais l'arrêt passe de 5,5 % à 9,0 % et le 10e centile perd 4 300. Je conseille 1/3.
- **Vendeurs (T3).** Couper ou réduire les vendeurs aide en 2022-24 sur H1 (A0 : +2 500 contre −5 200). Mais sur 2025-26 M5, la réserve devient négative et le placebo ne passe pas : rien d'adopté. AM fait le meilleur 2025-26 H1 (+78 500), à garder en tête.
- **Vendredi, annonces, retraits (T6, T7)** : rien n'aide. Retirer une part du gain réduit simplement le compte d'autant.

**Tes vrais paniers du 26/11 au 04/12** (bougies du courtier, descriptif) :
- v7 : −9,0 R sur 7 paniers ;
- avec la sortie au temps : −4,0 R sur 13 paniers. Les paniers achat du 27/11 à 15 h et du 04/12 à 7 h sont coupés tôt et re-ouverts plus loin ;
- sans les vendeurs (T3) : −1,7 R ;
- vendredi et annonces : identique à la v7.

**v8 préparée, NON publiée** (`mt5_reel/robot`, VERSION = 8 dans le code ; `robot/VERSION` reste à 7) :
- R12 du lot S ;
- sortie au temps de bt_or_plus : à la 1re bougie M5 fermée où le panier a 4 h, panier entier fermé si (meilleur prix − 1re entrée) < 0,25 ATR jour ;
- un panier passé de plus de 15 min l'heure de vérification (installation, coupure) n'est pas jugé ;
- `SORTIE_TEMPS = None` coupe la sortie au temps et redonne « v8 = R12 seule » ;
- budget 1/3 ;
- essais : sections 15 et 16, ESSAIS OK.

**Mon avis** :
- Publier **R12** sans hésiter, c'est la partie la plus solide.
- Pour la **sortie au temps**, deux choix :
  - la publier avec R12, en connaissant les deux réserves : c'est le chiffre le plus fort, et elle est suivie en direct ;
  - ou d'abord la faire tourner une à deux semaines en démo, dans une variante à créer, puis l'ajouter.

Pour publier, il faut ton accord écrit, en nommant la version : « v8 = R12 + sortie au temps » ou « v8 = R12 seule ».

# Avis pour Baptiste — 05/12/2026 (Lot S : alléger les règles courtes)

**Réponse courte : une variante est adoptée, R12. Elle garde les 5 règles courtes et change deux d'entre elles.**
- La cassure M15 sort à +1,5 ATR jour (objectif) ou à −1 ATR jour (stop), et tient au plus 12 h.
- Le retour court n'entre que dans le sens de bt_or.

Ce sont les deux variantes déjà suivies en démo depuis le 29/11. La v8 est **préparée sans être publiée** (essais OK). Banc `banc_lots.py`, contrat figé avant calcul : 38 variantes, 20 000 USC, 2 000 parcours de 12 mois, spread réel, placebo (même nombre d'entrées courtes retirées au hasard) et correction de Holm sur 38.

| Variante | Arrêt −34 % | Compte médian 12 mois | 10e centile | Gain rejoué 08/25-08/26 | Réserve 09-11/26 | Spread ×2 | Placebo (Holm) |
|---|---|---|---|---|---|---|---|
| **v7 (5 règles)** | 20,0 % | 59 900 | 16 400 | +95 000 | +600 | +84 400 | — |
| **R12 : cassure O15 + retour dans le sens** | **11,4 %** | **69 800** | **19 600** | **+105 900** | **+2 700** | **+103 300** | **0,00 → adoptée** |
| R1 : cassure O15 seule | 13,6 % | 67 100 | 18 300 | +102 200 | +1 800 | +97 800 | 0,00 → adoptée |
| R2 : retour dans le sens seul | 16,7 % | 63 500 | 17 700 | +99 500 | +1 200 | +89 000 | 1,00 (brut 0,24) |
| Aucune règle courte (bt_or_plus seul) | **0,0 %** | 63 000 | 19 400 | +86 200 | +1 600 | +86 100 | 1,00 |
| Seulement exces_m5 | 2,8 % | 63 100 | 19 400 | +87 500 | +1 600 | +86 400 | 1,00 (brut 0,55) |
| Courtes seulement sans panier bt_or ouvert | 5,8 % | 64 100 | 19 400 | +89 500 | +2 300 | +88 400 | 1,00 (brut 0,23) |
| Une courte à la fois | 9,6 % | 63 900 | 19 100 | +89 700 | +2 200 | +89 600 | 1,00 (brut 0,27) |
| Seulement elan_m15 | 10,0 % | 64 300 | 19 500 | +96 000 | +2 400 | +88 300 | 1,00 (brut 0,28) |
| Courtes seulement dans le sens de bt_or | 18,0 % | 62 800 | 17 300 | +97 700 | 0 | +95 600 | 1,00 (brut 0,39) |
| Courtes hors budget de bt_or | 22,8 % | 61 100 | 16 300 | +90 700 | +500 | +85 800 | 1,00 |
| v7 sans une règle (la meilleure : sans retour_court_ar) | 17,0 % | 62 500 | 17 300 | +92 600 | +1 200 | +88 700 | 1,00 (brut 0,44) |

**Ce qu'il faut retenir**
- **Couper des règles réduit le risque, mais rien ne bat le hasard.** Avec moins de courtes, l'arrêt baisse et la médiane monte un peu : de 0 % d'arrêt sans aucune courte jusqu'à environ 17-20 % avec 4 règles. Mais retirer le même nombre d'entrées au hasard fait aussi bien : aucune des 35 variantes « couper ou alléger » ne passe le placebo (p brut de 0,14 à 1). Aucune règle en particulier n'est donc à jeter. C'est la quantité de courtes qui pèse.
- **R12 gagne sur toutes les mesures** :
  - arrêt −8,6 points (IC 90 % −9,7 à −7,6) ;
  - médiane +9 960 USC (IC +8 840 à +11 310) ;
  - 10e centile +3 200 ;
  - réserve +2 700 contre +600 ;
  - gain avec spread doublé +103 300 contre +84 400.
- **Limite honnête** : le placebo retire des entrées au hasard. R1 change surtout la **sortie** de la cassure, donc le placebo ne teste pas directement cette sortie. Il montre seulement qu'aucun retrait au hasard de même taille ne fait aussi bien. Dans R12, la part « retour dans le sens » (R2) ne passe pas seule (p brut 0,24). L'essentiel du gain vient de la cassure O15. R1 seule est l'option la plus prudente, à 13,6 % d'arrêt et 67 100 de médiane.
- **Pourquoi les courtes pèsent** :
  - Elles prennent peu de marge à bt_or : 23 renforts réduits en v7 contre 25 pour bt_or seul, aucun sauté.
  - Elles sont peu liées à bt_or : corrélation journalière 0,16.
  - Elles gagnent surtout les jours où bt_or gagne : +1 693 $ à 0,01 lot, contre +168 $ les jours où il perd.
  - Elles perdent les jours sans panier bt_or fermé : −585 $.
  - Elles n'amortissent donc pas les mauvais jours. Elles ajoutent du risque dans les parcours tirés.
- **Démo (descriptif, échantillon minuscule)** : depuis le 29/11, la cassure O15 a fait 7 trades pour +69 $, et la cassure actuelle à 3 h 14 trades pour +97 $. Le retour dans le sens n'a pas encore de sortie notée. Le retour actuel a fait 61 trades pour −18 $.

**v8 préparée, NON publiée** (`mt5_reel/robot/robot.py`, VERSION = 8 dans le code ; le fichier `robot/VERSION` reste à 7) :
- cassure_m15 : objectif +1,5 ATR jour, stop 1 ATR jour (jamais plus près que le stop minimal), tenue au plus 12 h, reprise après redémarrage avec la même tenue ;
- retour_court_ar : pas d'entrée si la clôture M5 est du mauvais côté de l'EMA 576 (ou si le sens est inconnu) ;
- tout le reste de la v7 est inchangé, pause au calme comprise ;
- essais : `essais_robot.py`, section 15 et section 4 adaptée, ESSAIS OK.

Pour publier, il faut ton accord écrit, en nommant la v8 (ou une « v8 = R1 seule » si tu préfères la version prudente).

# Avis pour Baptiste — 05/12/2026 (Lot R : supports et résistances, moments d'ouverture)

**Réponse courte : aucune des 23 variantes n'est adoptée, on reste en v7.** Les supports et résistances ne donnent rien de solide ici. Les niveaux sont si serrés sur l'or (fractales M15/H1, veille, semaine, chiffres ronds, VWAP, EMA) qu'il y en a presque toujours un à moins de 0,15-0,2 ATR. S'en servir revient à couper ou à filtrer presque au hasard. Le placebo le confirme : avec des niveaux décalés au hasard, on obtient à peu près les mêmes résultats. Remplacer les heures fixes par des signaux en continu ne fait pas mieux non plus. Banc `banc_lotr.py` (contrat figé avant), 20 000 USC, 2 000 parcours de 12 mois, spread réel.

| Variante | Arrêt −34 % | Compte médian 12 mois | Gain rejoué 08/25-08/26 | Réserve | Spread ×2 | Placebo (Holm) |
|---|---|---|---|---|---|---|
| **v7** | **20,0 %** | **59 900** | **+95 000** | +600 | +84 400 | — |
| 1. Plancher 0,1 ATR sous le support (dès 4 positions) | 22,0 % | 34 700 | +37 300 | +1 360 | +32 000 | 1,00 |
| 2. Suiveur derrière le support (0,4-1 ATR) | 66,8 % | 17 300 | −3 500 | −360 | −4 600 | 1,00 |
| 2. Idem, seulement après +2 R | 29,2 % | 37 800 | +55 500 | −1 040 | +50 900 | 0,55 |
| 3. Renfort sauté près d'une résistance | 4,5 % | 47 900 | +41 100 | +1 320 | +40 000 | 1,00 |
| 3. Renfort réduit à la base près d'une résistance | 11,9 % | 55 100 | +60 100 | +610 | +57 900 | 1,00 |
| 4. Courtes : pas d'entrée à < 0,2 ATR d'un niveau | 4,8 % | 66 400 | +95 400 | +1 380 | +94 600 | 1,00 (brut 0,11) |
| 4. Courtes : retour seulement sur rebond | 18,6 % | 60 900 | +96 000 | +930 | +85 100 | 0,35 (brut 0,015) |
| 4. Courtes : cassure confirmée par un niveau | 19,0 % | 60 000 | +94 900 | +990 | +91 600 | 1,00 |
| 5. Objectif du retour = prochaine résistance | 28,8 % | 52 100 | +83 700 | −1 400 | +76 200 | 1,00 |
| 6. Ouverture sur cassure de niveau M5 (meilleure des 4) | 18,2 % | 63 600 | +92 400 | −2 770 | +77 400 | 1,00 |
| 7. Ouverture au croisement EMA 576 (+0 / 0,1 / 0,25 ATR) | 13,6-35,4 % | 31 600-40 100 | +26 500 à +70 400 | −4 800 à +4 600 | — | 1,00 |
| 8. Repli vers l'EMA 20-50 M15 puis reprise (0,25 / 0,5 ATR) | 35,2 / 17,0 % | 38 800 / 37 500 | +77 400 / +40 800 | ≈ −4 000 | — | 1,00 |
| 9. Élan M15 | 26,4 % | 45 500 | +79 300 | −6 660 | +65 900 | 1,00 |
| 10. Heures fixes OU croisement EMA + 0,1 ATR (meilleur mixte) | 23,6 % | 60 200 | +105 800 | +3 510 | +101 000 | 1,00 (brut 0,09) |

**Ce qu'il faut retenir**
- **Le filtre des règles courtes (ligne 4, premier cas)** respecte ta règle : l'arrêt baisse à 4,8 % et la médiane monte de +6 500. Mais il supprime 92 % des entrées courtes, et les placebos, qui en suppriment autant au hasard, font presque aussi bien (médiane du rejeu 89 700 contre 95 400). Le gain vient donc d'avoir **beaucoup moins de règles courtes**, pas des niveaux. C'est une piste à tester proprement à part : réduire ou couper les règles courtes. Elle n'est pas adoptée ici.
- **Sauter les renforts près d'une résistance** fait tomber l'arrêt à 4,5 %, mais la médiane perd 12 000. Ça agit comme une mise plus petite, pas comme un bon choix d'emplacement (placebo 1,00).
- **Ouvrir sur signal plutôt qu'aux heures fixes** ne gagne nulle part : la réserve est négative presque partout. Des ouvertures tirées au hasard, en même nombre, font souvent mieux que les signaux. La part de paniers « stoppés au départ » reste de 33 à 38 %, comme la v7 (37 %).
- **Le mixte « heures fixes OU croisement de l'EMA + 0,1 ATR »** fait mieux sur l'historique (+105 800, réserve +3 500), mais l'arrêt monte à 23,6 % et le placebo ne passe pas.

**Tes journées réelles** (rejouées sur les bougies du courtier) :
- **04/12** : aucune variante n'achète au creux de 3 640 $ vers 14 h. L'EMA 576 était encore vendeuse, et l'élan M15 aurait même vendu à 3 633 $ à 14 h 10. L'achat réel de 14 h 50 (3 707 $) est bien celui des heures fixes.
- **27/11** : le plancher sur support aurait fermé le grand panier à 3 664 $ (+3,1 R) au lieu de 3 641 $ (≈ 0 R). C'est le cas que tu voulais éviter. Mais sur 15 mois, ce même plancher coupe trop tôt 21 des 32 grands paniers.

# Avis pour Baptiste — 05/12/2026 (ajout au lot Q : ne plus sortir à 0)

**Réponse courte : non adopté, on reste en v7.** Un plancher plus haut que le point mort transforme bien les paniers « sortis à 0 » en gains : sur les 44 paniers de 4 positions et plus finis vers 0 R, on passe de +0,04 R à +1,7 / +2,6 / +3,2 R en moyenne. Mais le même plancher coupe trop tôt les grands paniers qui font l'année : 8, 15 ou 23 sur 32. Au total, le compte médian baisse dans tous les cas. Banc `banc_lotq2.py` (contrat figé avant), 20 000 USC, 2 000 parcours.

| Sortie dès 4 positions | Arrêt −34 % | Compte médian 12 mois | Gain rejoué 08/25-08/26 | Réserve | Spread ×2 | Grands paniers coupés trop tôt | Placebo (Holm) |
|---|---|---|---|---|---|---|---|
| **Point mort (v7)** | 20,0 % | **59 900** | **+95 000** | +600 | **+84 400** | 0/32 | — |
| Prix moyen + 0,10 ATR | 19,2 % | 53 600 | +71 200 | +1 820 | +57 900 | 8/32 | 1,00 |
| Prix moyen + 0,15 ATR | 20,8 % | 35 700 | +45 700 | −3 710 | +42 800 | 15/32 | 1,00 |
| Prix moyen + 0,20 ATR | 22,9 % | 30 300 | +33 300 | −3 570 | +40 700 | 23/32 | 1,00 |
| + 0,10 ATR et plafond −2,5 % | 19,9 % | 44 100 | +88 600 | +1 590 | +61 400 | 8/32 | 0,00 |
| + 0,15 ATR et plafond −2,5 % | 20,9 % | 30 100 | +38 000 | −3 370 | +35 400 | 16/32 | 1,00 |
| + 0,20 ATR et plafond −2,5 % | 24,4 % | 25 200 | +25 300 | −3 360 | +25 200 | 23/32 | 1,00 |

Le plafond utilisé dans les combinaisons est le meilleur du lot Q (−2,5 %), choisi selon une règle écrite avant d'avoir vu les résultats.

**Lecture**
- **+0,10 ATR** est le moins mauvais : l'arrêt baisse un peu (19,2 % contre 20,0 %) et la réserve est meilleure. Mais la médiane perd 6 300 USC et l'historique perd 24 000 USC, et le placebo ne passe pas.
- **Avec le plafond −2,5 %**, le placebo passe (0,00), mais la médiane perd 15 800 USC. Ta règle demande une médiane au moins égale à la v7.

**Tes paniers réels** (gain gardé si le prix redescend jusqu'au plancher) :

| Panier | Point mort | +0,10 ATR | +0,15 ATR | +0,20 ATR |
|---|---|---|---|---|
| 27/11 | +4 USC | +224 USC | +335 USC | +445 USC |
| 04/12 | +8 USC | +227 USC | +337 USC | +447 USC |

C'est un vrai gain sur ce type de panier. Mais sur 15 mois, les grands paniers coupés trop tôt coûtent plus qu'il ne rapporte.

# Avis pour Baptiste — 04/12/2026 (Lot Q : perte maximale par panier plafonnée)

**Réponse courte : aucun plafond n'est adopté, on reste en v7.** Fermer le panier dès que sa perte latente atteint −X % du compte ne protège pas. Le risque d'arrêt **monte** dans tous les cas (+2 à +16 points) et le compte médian à 12 mois **baisse** dans tous les cas (−13 000 à −37 000 USC).

La raison : une coupe rend la perte définitive. Souvent, le panier serait revenu, et le robot rouvre ensuite un nouveau panier qui peut être coupé à son tour. Ces pertes s'additionnent pendant les phases hachées. Banc `banc_lotq.py` (contrat figé avant), 20 000 USC, 2 000 parcours de 12 mois, plafond vérifié sur chaque bougie M5.

| Plafond | Arrêt −34 % | Compte médian 12 mois | Gain rejoué 08/25-08/26 | Réserve | Spread ×2 | Paniers coupés (rejeu) | Placebo (Holm) |
|---|---|---|---|---|---|---|---|
| **v7 sans plafond** | **20,0 %** | **59 900** | +95 000 | **+600** | +84 400 | — | — |
| −1 % | 36,1 % | 22 400 | +28 100 | −4 700 | +18 600 | 141 | 1,00 |
| −1,5 % | 28,9 % | 32 200 | +94 400 | +460 | +86 500 | 27 | 1,00 |
| −2 % | 24,1 % | 43 300 | +99 000 | +370 | +86 100 | 14 | 0,24 |
| −2,5 % | 21,8 % | 47 100 | +98 300 | +430 | +92 000 | 5 | 1,00 |
| −2 % à partir de 2 positions | 23,1 % | 43 900 | +99 000 | +370 | +86 100 | 14 | 0,00 |
| −2,5 % à partir de 2 positions | 22,0 % | 46 900 | +98 300 | +430 | +92 000 | 5 | 0,14 |

**Lecture des colonnes**
- Le gain rejoué 08/25-08/26 reste proche de la v7 (+94 000 à +99 000) à partir de −1,5 %. En effet, le compte de l'historique a vite grossi, et la base est plafonnée à 0,05 : les paniers ne pèsent alors presque plus rien en % du compte et le plafond coupe rarement.
- Les 2 000 parcours, eux, repartent de 20 000 USC. Le plafond y coupe 20 à 110 fois par an, et c'est là qu'il fait perdre.
- Le placebo (−2 % dès 2 positions, Holm 0,00) dit seulement que couper à ce seuil vaut mieux que fermer au hasard aussi souvent. Ça ne veut pas dire mieux que la v7.

**Ton panier de ce soir** (3 positions, ouvert avec un solde de 18 634 USC). Un retour au stop suiveur vers 3 697 $ coûterait environ −658 USC.

| Plafond | Le panier serait coupé à | Perte gardée |
|---|---|---|
| −1 % | 3 726,5 $ | −186 USC |
| −1,5 % | 3 720,7 $ | −280 USC |
| −2 % | 3 714,9 $ | −373 USC |
| −2,5 % | 3 709,0 $ | −466 USC |

C'est moins de perte sur ce panier-là, mais sur l'année, ça coûte plus que ça ne sauve.

# Avis pour Baptiste — 03/12/2026 (Lot P : renfort réduit au lieu de sauté)

**Réponse courte : aucune variante adoptée, on reste en v6.** Réduire le renfort au lieu de le sauter fait monter le compte médian à 12 mois (+10 000 à +12 000 USC), mais le risque d'arrêt monte aussi. Avec la variante la plus prudente (B33), le risque passe de 16,6 % à 20,0 % : c'est +3,4 points, au-delà de ta limite de +3. Le placebo n'est pas passé non plus : prendre le plus gros volume admissible ne fait pas mieux qu'un volume tiré au hasard (Holm 0,27 à 0,63). La réserve (sept.-nov. 2026) est moins bonne pour toutes les variantes. Banc `banc_lotp.py` (contrat figé avant), 20 000 USC, règles courtes, 2 000 parcours de 12 mois.

| Variante | Arrêt −34 % | Écart d'arrêt vs v6 (IC 90 %) | Compte médian 12 mois | 10e centile | Gain rejoué 08/25-08/26 | Réserve | Spread ×2 | Renforts réduits / sautés | Placebo (Holm) |
|---|---|---|---|---|---|---|---|---|---|
| **V6** (1/3, sauté) | **16,6 %** | — | **49 600** | 16 700 | +80 300 | **+1 070** | +76 200 | 0 / 30 | — |
| V5 (1/2, sauté) | 31,6 % | +14,9 | 53 900 | 15 500 | +95 400 | +690 | +90 500 | 0 / 3 | — |
| A33 (1/3, plus gros admissible) | 23,2 % | +6,6 [5,4 ; 7,8] | 61 300 | 16 100 | +96 000 | +650 | +89 700 | 25 / 0 | 0,27 |
| **B33** (1/3, plafonné à la base) | 20,0 % | **+3,3 [2,3 ; 4,5]** | 59 900 | 16 400 | +95 000 | +600 | +84 400 | 23 / 0 | 0,32 |
| A50 (1/2, plus gros admissible) | 40,3 % | +23,7 | 56 400 | 15 100 | +98 800 | +270 | +93 500 | 2 / 0 | 0,04 |
| B50 (1/2, plafonné à la base) | 35,1 % | +18,4 | 60 300 | 15 300 | +97 300 | +550 | +92 200 | 2 / 0 | 0,63 |

**Ton panier réel du 03/12** (achat de base 0,04, 3 renforts refusés : 0,12, 0,16 et 0,20). Le gain latent en plus est compté au prix de 3 743,64 $ ; c'est une approximation sur la grille de 0,25 ATR.

| Variante | Renforts pris | Gain latent en plus |
|---|---|---|
| A33 | 0,09 / 0,03 / 0 | +690 USC |
| B33 | 0,04 / 0,04 / 0,04 | +440 USC |
| A50 | 0,12 / 0,12 / 0 | +1 210 USC |

**Lecture.**
- Le gain vient surtout de reprendre les renforts, quel que soit le volume repris. Sur 15 mois, la v6 en a sauté 30 et B33 en a réduit 23, à environ 22 % du volume prévu.
- Mais chaque renfort repris ajoute du recul quand le prix se retourne. C'est ce qui pousse le risque d'arrêt au-delà de ta limite.
- B33 est le plus proche de la règle : +10 300 USC de médiane pour +3,3 points d'arrêt. L'intervalle de confiance de cet écart va de +2,3 à +4,5 points. Le résultat est donc limite, mais le placebo seul suffit à le refuser.
- Si tu veux quand même B33, c'est ta décision. Je préparerais alors la v7, sans la publier.

# Avis pour Baptiste — 28/11/2026 (Lot O : couper à +X % par jour et rouvrir)

**Réponse courte : non. Les 16 façons de couper puis rouvrir font toutes moins bien que la v5 sans coupure : le gain rejoué tombe de +95 000 à +4 000 / +61 000 USC, la réserve devient négative (sauf 2 cas), et le compte médian à 12 mois baisse dans tous les cas. Le risque d'arrêt baisse parfois, mais seulement parce qu'on gagne moins.** Banc `banc_loto.py` (contrat figé avant), référence = v5 (v4 + budget 1/2), 20 000 USC, règles courtes, 2 000 parcours de 12 mois.

| Coupure | Coupures en 15 mois | Gain rejoué 08/25-08/26 | Gain÷creux | Réserve | Arrêt −34 % | Compte médian 12 mois | Placebo |
|---|---|---|---|---|---|---|---|
| **v5 sans coupure** | — | **+95 400** | **5,7** | +690 | 32 % | **53 900** | — |
| compte +1 %, 1 fois/jour | 162 | +46 300 | 4,1 | −1 700 | 21 % | 41 500 | 0,41 |
| compte +2 %, 1 fois/jour | 126 | +27 500 | 2,9 | −1 620 | 26 % | 38 400 | 0,80 |
| compte +5 %, 1 fois/jour | 69 | +49 400 | 5,4 | −4 370 | 32 % | 34 200 | 0,32 |
| panier +1 %, 1 fois/jour | 197 | +32 600 | 2,3 | +3 660 | 21 % | 40 400 | 0,83 |
| panier +2 %, 1 fois/jour | 124 | +48 300 | 4,9 | −1 890 | 23 % | 43 700 | 0,40 |
| panier +5 %, à chaque palier | 71 | +61 500 | 6,9 | −180 | 31 % | 42 100 | 0,11 |
| les 10 autres (paliers, 3 %) | 84-353 | +4 000 à +26 000 | 0,5-2,6 | négatives | 22-38 % | 22 800-38 000 | ≥ 0,8 |

Pourquoi : couper encaisse bien (environ +300 à +2 700 USC par coupure), mais le panier rouvert repart avec un stop proche et une pyramide vide ; dans les grandes tendances, il reprend moins de terrain que le panier coupé n'en aurait fait, et dans les allers-retours il se fait sortir. Même des coupures à des heures tirées au hasard dégradent le résultat (gain÷creux médian des placebos ≈ 4 contre 5,7). Le seul cas un peu meilleur sur l'historique (panier +5 % par palier : gain÷creux 6,9) gagne moins, a une réserve négative et un compte médian plus bas.

Sur ton panier du 25-27/11 (0,20 lot, prix moyen 3 641,4 $, compte ≈ 20 000 USC), une fois les 4 positions en place : +1 % du compte = 200 USC de latent vers 3 651 $, +2 % vers 3 661 $, +3 % vers 3 671 $, +5 % jamais atteint (maximum 3 685 $). Une coupure à 2-3 % aurait encaissé 400-600 USC au lieu de +4,72 ; mais sur 15 mois, ces coupures coûtent bien plus qu'elles ne rapportent (approximation : le détail heure par heure de la semaine n'est pas rejoué, faute de bougies du courtier après le 11/11).

**Conseil : garder la v5 telle quelle.** Pour protéger un panier comme celui du 27/11, le seul compromis vu au banc reste le point mort + 0,10 ATR (lot M, −6 % de gain, non prouvé).

# Avis pour Baptiste — 27/11/2026, fin d'après-midi (Lot N : d'autres stratégies + améliorer les règles courtes)

**Réponse courte : aucune nouvelle stratégie ne tient. Deux améliorations des règles courtes sont « presque » (gagnent partout, mais pas assez nettes après correction pour 40 essais) : `cassure_m15` avec un objectif à +1,5 ATR au lieu de la tenue fixe, et `retour_court_ar` seulement dans le sens de bt_or. Rien en démo sans ton feu vert.** Bancs `banc_lotn.py` (contrat d822294) et `banc_lotn_courtes.py` (contrat figé avant), or M5 du courtier, principal 08/2025-08/2026, réserve 09-11/2026, spread réel puis doublé, placebo, Holm ; arrêt = risque −34 % en 12 mois du compte réel simulé (v4 base 0,05 : 68 %).

**1. Nouvelles stratégies (0,01 lot, $ sur le principal)**

| Candidat | Trades | Gain | Réserve | Spread ×2 | Placebo (Holm) | Corrél. hebdo bt_or | Effet sur l'arrêt | Verdict |
|---|---|---|---|---|---|---|---|---|
| Jumeau, sortie EMA 20 M15 | 267 | −106 | −44 | −176 | 0,48 (1) | +0,09 | +0,4 pt | non |
| Jumeau, bougie de rejet M15 | 267 | +117 | −193 | +33 | 0,27 (1) | 0,00 | +0,1 | non |
| Jumeau, ralentissement M15 | 267 | −263 | −338 | −261 | 0,54 (1) | −0,11 | +0,8 | non |
| Jumeau, objectif +1 ATR | 267 | +664 | −580 | +630 | 0,07 (0,67) | +0,51 | +0,1 | non |
| Momentum de fin de Comex | 273 | −112 | +59 | −165 | 0,73 (1) | +0,51 | +0,2 | non |
| Ouverture de Shanghai | 275 | −61 | +4 | −115 | 0,57 (1) | +0,56 | +0,2 | non |
| Trou du week-end (contre) | 24 | −631 | +23 | −635 | 1,00 (1) | +0,02 | +0,5 | non |
| Retour en séance asiatique | 445 | −653 | −39 | −735 | 0,96 (1) | −0,36 | +0,4 | non |
| Cassure ouverture Comex | 264 | −685 | −58 | −724 | 0,91 (1) | −0,06 | +0,7 | non |
| **Cassure Asie à Londres** | 168 | **+681** | **+147** | +648 | 0,11 (0,96) | +0,37 | **−0,7** | non (pas prouvé) |

Aucun jumeau ne fait mieux que « miser plus sur bt_or » (gain÷creux 5,39 au mieux contre 5,33). Les pistes de la littérature (fin de Comex, Shanghai) ne marchent pas sur l'or de ce courtier ; le trou du week-end se prolonge plus souvent qu'il ne se referme (−26 $ par trade, t −2,7 : piste inverse non testée, 24 trades seulement).

**2. Règles courtes : sorties, filtre du sens, taille (40 variantes)**

| Règle | Variante | Gain principal (actuel) | Réserve (actuel) | Spread ×2 (actuel) | Placebo (Holm) | Arrêt | Verdict |
|---|---|---|---|---|---|---|---|
| **cassure_m15** | **objectif +1,5 ATR** | **+2 519 (+447)** | **+201 (−60)** | +2 460 (+319) | **0,010** (0,38) | **−1,6 pt** | **presque** |
| cassure_m15 | stop suiveur 0,5 ATR | +2 118 (+447) | +142 (−60) | +2 028 (+319) | 0,036 (1) | −1,1 pt | presque |
| cassure_m15 | objectif +0,5 / +1 ATR | +2 705 / +2 113 | +216 / +276 | +2 653 / +2 056 | 0,09 / 0,07 | −1,4 / −1,3 | non |
| **retour_court_ar** | **sens de bt_or seulement** | **+411 (−886)** | **+21 (−139)** | +271 (−1 310) | **0,022** (0,88) | −1,0 pt | **presque** |
| retour_court_ar | stop suiveur 0,5 ATR | +797 (−886) | −180 (−139) | +494 | 0,10 | −1,5 | non |
| elan_m15 | toutes | −330 à +2 561 (+1 296) | souvent pire | — | ≥ 0,07 | ≈ 0 à +1,6 | non |
| exces_m5 | toutes | +58 à +856 (+376) | toutes pires | — | ≥ 0,09 | ≈ 0 | non |
| exces_m1 | toutes | non jugeable : données M1 seulement depuis le 12/08/2026 | | | | | — |

Ce qui ressort : pour `cassure_m15`, **laisser courir** (tenue jusqu'à 4 × 3 h avec objectif ou stop suiveur) au lieu de sortir après 3 h multiplie le gain par 4 à 6 sur toutes les variantes de sortie, réserve comprise, et baisse un peu le risque d'arrêt. Le point mort et la taille selon la force du signal n'apportent rien.

**Ce que je te propose (tu choisis)** : mettre `cassure_m15_o15_opt` et `retour_court_ar_sens_opt` en démo `_opt` hors totaux pour les vérifier en direct ; rien en réel sans ton accord écrit.

# Avis pour Baptiste — 27/11/2026, après-midi (Lot M : les 3 règles d'Astra + ton plancher)

**Réponse courte : aucune règle ne passe l'adoption, on reste en v4, pas de v5.** La seule vraie trouvaille est le **budget de risque à 1/2** (B50) : il divise par deux le risque d'arrêt en gardant presque tout le gain historique, et il fait nettement mieux que « baisser la mise à 0,03 ». Il échoue seulement parce qu'il est un peu moins bon que v4 sur l'historique (gain÷creux, Sharpe, spread doublé). C'est **à toi de décider** si tu veux qu'on le prépare quand même (en démo d'abord).
Bancs `banc_lotm_astra.py` (contrat 4affbbf) et `banc_lotm_plancher.py` (contrat e2115bc), figés avant les résultats.

**En argent** (20 000 USC, mise v3 0,05, règles courtes, garde-fou −5 %/jour, arrêt −34 % sur l'equity flottante, 2 000 parcours de 12 mois). Attention : ce risque d'arrêt est plus élevé qu'aux lots I-L (43 %), parce qu'on compte maintenant le flottant heure par heure.

| Règle | Arrêt −34 % en 12 mois | Equity médiane | Historique 08/25-08/26 | Gain÷creux histo. | Réserve | Placebo (Holm) | Adoptée |
|---|---|---|---|---|---|---|---|
| **v4 actuelle (base 0,05)** | **68 %** | 22 500 | **+101 500** | **6,0** | +480 | — | — |
| v4 base 0,03 (référence) | 35 % | 53 800 | +60 600 | 6,0 | +450 | — | — |
| Zone 0,15 ATR | 65 % | 23 600 | +106 400 | 6,3 | +300 | 0,02 (0,08) | non |
| Zone 0,25 ATR | 68 % | 22 400 | +102 900 | 6,0 | +430 | 0,59 (1) | non |
| Rejet 2 clôtures | 60 % | 25 600 | +80 700 | 6,1 | −640 | 0,71 (1) | non |
| Rejet 3 clôtures | 58 % | 26 900 | +83 800 | 6,5 | −180 | 0,59 (1) | non |
| Budget q = 1/3 | **17 %** | 49 600 | +80 300 | 5,4 | +1 070 | 0,00 (0) | non |
| **Budget q = 1/2** | **32 %** | **53 900** | **+95 400** | 5,7 | +690 | 0,00 (0) | non |

1. **Zone (Astra n° 1)** : meilleure sur le principal en R (gain÷creux 13,3 contre 12,8, Sharpe 3,59 contre 3,45, spread doublé 400 contre 387 R), 3 points d'arrêt en moins. Mais elle ne change que 6 entrées sur 15 mois, aucune dans la réserve (réserve égale, pas meilleure), et le placebo corrigé tombe à 0,08. Pas prouvée. *Correction : le premier placebo de la zone était faux (il ne sautait rien, p = 0) ; relancé après correction : p = 0,02.*
2. **Rejet (Astra n° 2)** : il récupère bien les paniers qui retombent (44 paniers proches de zéro : +1,6 R → +42 R), mais coupe les 5 plus grands gagnants (221 → 182 R) ; historique −17 à −20 %, réserve négative, placebo 0,6-0,7. Non.
3. **Budget de risque (Astra n° 3)** : le placebo est net (des réductions au hasard de même fréquence laissent 48-55 % d'arrêts contre 17-32 %). B50 n'a refusé que 3 renforts sur l'historique ; il agit surtout sur les mauvais parcours. B33 refuse 13 cinquièmes positions, dont celles de 5 des plus grands paniers (−228 R). Échoue sur : gain÷creux 5,7 contre 6,0, Sharpe 1,91 contre 1,99, spread doublé 90 500 contre 96 700.

**Ton plancher (« au moins récupérer un peu de gain »)** : plus il est haut, plus il protège un panier qui retombe, mais il coupe les grandes tendances. Aucun ne passe (placebos 0,82 à 0,99).

| Plancher dès 4 positions | Arrêt | Historique | Réserve | Paniers qui retombent (44) : gain moyen | Grands paniers coupés | Ton panier du 27/11 s'il retombe |
|---|---|---|---|---|---|---|
| **v4 (prix moyen)** | **68 %** | **+101 500** | +480 | +0,04 R | 0/32 | +0,04 $ |
| + 0,10 ATR | 54 % | +95 000 | +1 590 | +1,7 R | 8/32 | +2,24 $ |
| + 0,20 ATR | 70 % | +46 900 | −3 930 | +3,2 R | 23/32 | +4,45 $ |
| + 0,30 ATR | 44 % | +36 800 | +2 260 | +4,5 R | 26/32 | +6,65 $ |
| garder 20 % du max (≥ 3 R) | 61 % | +88 600 | +310 | +1,2 R | 6/32 | +1,74 $ |
| garder 30 % du max | 55 % | +95 700 | −2 790 | +1,8 R | 9/32 | +2,60 $ |
| + rejet (5 combinaisons) | 44-70 % | +36 800 à +74 800 | — | — | 4-26/32 | jusqu'à +5,10 $ |

+0,10 ATR est le seul compromis raisonnable (−14 points d'arrêt, −6 % de gain historique), mais ce n'est pas prouvé (placebo 0,82). Le budget à 1/2 fait mieux sur l'arrêt (−36 points) pour un coût comparable (−6 %).

**Ce que je te propose (tu choisis)** : (a) rester en v4 ; (b) préparer une v5 « budget de risque q = 1/2 » en démo `_opt` d'abord, puis en réel seulement sur ton accord écrit ; (c) le plancher +0,10 ATR si tu préfères garder un petit gain sur chaque panier.

# Avis pour Baptiste — 27/11/2026, matin (Lot M : point mort avec un petit bénéfice garanti)

**Réponse courte : remonter le point mort d'un petit cran (prix moyen + 0,05 à 0,10 ATR) garantit 1 à 2 $ de plus sur un panier comme celui d'aujourd'hui, mais sur 15 mois cela coûte du gain total (−6 % à −16 %), et sur la grande tendance 2024-26 on perd la moitié du rapport gain/risque. Rien ne passe le test ; on reste en v4, sauf si tu préfères la sécurité.** Banc `banc_lotm.py`, contrat figé avant (4778206).

| Point mort dès 4 positions | Total 2025-26 (R) | Gain÷pire baisse | Réserve | Or H1 2024-26 | Placebo | Gain garanti sur ton panier du 27/11 |
|---|---|---|---|---|---|---|
| **Prix moyen (v4 actuelle)** | **388** | 12,8 | +8,5 | **10,8** | — | +0,08 $ |
| + 0,05 ATR (≈ 5,5 $ au-dessus) | 365 | 13,9 | +5,9 | 7,5 | 0,41 | +1,18 $ |
| + 0,10 ATR (≈ 11 $) | 326 | 13,8 | +13,5 | 4,9 | 0,72 | +2,28 $ |
| + 0,15 ATR | 204 | 8,6 | −18,7 | 4,2 | 0,69 | +3,39 $ |
| + 0,25 ATR | 85 | 4,4 | −22,7 | 7,8 | 0,98 | +5,59 $ |

Pourquoi : dans une tendance, le prix revient souvent toucher la zone du prix moyen avant de repartir. Plus on monte le plancher, plus on se fait sortir juste avant la reprise.

# Avis pour Baptiste — 27/11/2026 (Lot L : tirer plus des tendances sans plus de risque, pistes nouvelles)

**Réponse courte : aucune des 4 pistes nouvelles ne gagne à la fois sur 2025-26 et sur la réserve à risque égal. La meilleure, la réentrée juste après une sortie gagnante si le prix repasse au-dessus du prix de sortie dans l'heure, bat le hasard (p 0,02 avant correction) et fait mieux sur 2025-26, mais perd sur la réserve. Pas de v5. Recommandation franche : ne rien changer au robot réel. Le gain des tendances vient déjà de la pyramide et de la sortie v4 ; tout ce qui rajoute de l'exposition augmente surtout le risque.** Banc `banc_lotl.py`, contrat figé et poussé avant les résultats (86acb6a). Fait sur Opus (la session Fable n'avait plus de crédits).

Mesure : robot complet (bt_or_plus v4 + 5 règles courtes), en USC, base 0,05, à risque égal (même écart-type journalier que le robot actuel). Principal = 08/2025-08/2026, réserve = 09-11/2026.

| Piste | Principal : gain÷pire baisse / Sharpe | Réserve (USC, risque égal) | P(arrêt −34 %) 12 mois | Positions max | Placebo (Holm) | Verdict |
|---|---|---|---|---|---|---|
| **Robot actuel (v4)** | **5,57 / 1,85** | **+406** | 47 % | 6 | — | référence |
| P1a : 2e panier quand le 1er gagne ≥ 2 R | 6,14 / 1,91 | **−1 554** | 45 % | **10** | 0,45 (1,00) | non |
| P1b : 2e panier à ≥ 4 R | 6,29 / 1,64 | +1 399 | 34 % | **10** | 0,33 (1,00) | non (Sharpe plus bas, ne bat pas le hasard) |
| P2a : réentrée immédiate après sortie ≥ +2 R | 5,63 / 1,82 | +321 | 50 % | 6 | 0,33 (1,00) | non |
| **P2b : réentrée si le prix repasse la sortie dans l'heure** | **5,97 / 1,93** | −234 | 49 % | 6 | **0,02** (0,16) | non (perd sur la réserve) |
| P3a / P3b : renforts sur replis (moyenne 20 / 50 M5) | 1,80 / 2,15 | −10 269 / −13 903 | 85 % / 84 % | 5 | 0,89 / 0,75 | non (bien pire) |
| P4a : elan/cassure seulement dans le sens d'un panier plein | 5,40 / 1,85 | +353 | 46 % | 6 | 0,23 (1,00) | non |
| P4b : tenue d'elan/cassure doublée quand le panier est plein | 5,48 / 1,85 | +331 | 48 % | 6 | 0,74 (1,00) | non |

1. **Pyramide de paniers (P1)** : un 2e panier rapporte beaucoup en R brut (+540 R contre +397 sur 15 mois), mais c'est surtout plus d'exposition : à risque égal, presque rien. Il remplit les **10 positions** du plafond du pont, et la réserve diverge (−1 554 ou +1 399 selon le seuil).
2. **Réentrée (P2b)** : la seule idée qui bat le hasard avant correction (p 0,02). +4 % sur 2025-26 à risque égal, mais −234 USC sur la réserve, et pas mieux sur l'or H1 2024-26 (9,8 contre 10,8). À garder en observation, pas à installer.
3. **Renforts sur replis (P3)** : nettement pires. Acheter les replis dans un panier en gain, c'est renforcer quand la tendance faiblit, et le point mort v4 coupe ensuite.
4. **Règles courtes avec le panier (P4)** : le lien avec le panier ne change rien (comme au lot G). Les règles courtes comptent très peu dans le total.
5. **Ton panier du 27/11** n'est pas rejouable pour ces pistes : il manque les bougies après le 11/11 et l'or à terme s'arrête le 26/11. Pour ce panier précis : P1a aurait ouvert un 2e panier vers +2 R (≈ 3 710 $), P2 ne joue qu'après sa sortie.

**Recommandation franche** : rester en v4. Après 12 lots (A à L), l'avantage du robot reste le même : être en place sur les tendances, renforcer, sortir au recul. Chaque ajout testé depuis (régimes, sorties, tailles, réentrées, 2e panier) gagne parfois sur une période et perd sur l'autre. Pour gagner plus dans une tendance sans plus de risque, aucun levier mesuré ne tient. Le seul levier réel est la mise, et elle se paie en risque d'arrêt (lot I).

# Avis pour Baptiste — 27/11/2026 (Lot K : taille des renforts par coefficient)

**Réponse courte : aucun coefficient ne bat la pyramide actuelle (1-2-3-4-5) sur 2025-26 ET sur la réserve de façon sûre. Les deux réglages adaptatifs les plus prometteurs (renfort plus gros quand la tendance des 4 dernières heures est nette, ou quand le panier gagne déjà) font un peu mieux, mais sans battre le hasard (p 0,29 et 0,38 avant correction), et ils dépasseraient ton plafond de 0,25 lot par position. Pas de v5.** Banc `banc_lotk.py`, contrat figé et poussé avant les résultats (cca54b3). Sortie v4 incluse partout ; comparaison à risque égal (même écart-type journalier que la pyramide actuelle).

**Or M5 du courtier ; principal = 08/2025-08/2026, réserve = 09-11/2026**

| Taille des renforts | Principal : gain÷pire baisse / Sharpe | Réserve : total R / gain÷pire baisse | P(arrêt −34 %) 12 mois à 0,05 | Plus grosse position à base 0,05 | Placebo (avant correction) |
|---|---|---|---|---|---|
| **Actuelle 1-2-3-4-5** | **12,8 / 3,45** | **+8,5 / 0,24** | 43 % | 0,25 | — |
| Géométrique ×1,2 / ×1,4 / ×1,6 | 8,6 / 11,9 / 13,4 | −3,9 / +3,1 / +3,5 | 68 / 57 / 50 % | 0,20 / 0,26 / 0,33 | 1,00 / 1,00 / 0,50 |
| Géométrique ×2 (1-2-4-8-16) | 12,0 / 2,90 | **+25,5 / 1,37** | 34 % | 0,46 | 0,77 |
| ×1,4 sur 6 positions | 13,1 / 3,35 | +4,0 / 0,12 | 43 % | 0,29 | 0,70 |
| Décroissant ×0,8 | 7,0 / 3,26 | −19,4 / −0,35 | 67 % | 0,16 | 0,55 |
| Efficacité 4 h (c = 1 + ER) / 12 h | 9,5 / 7,9 | +6,5 / +4,8 | 68 / 64 % | 0,46 / 0,31 | 0,99 / 0,96 |
| **Efficacité 4 h × 2 (c = 1 + 2 ER, borné à 2)** | **15,0 / 3,47** | **+13,3 / 0,45** | 38 % | 0,60 | 0,29 |
| **Gain acquis / 2 (c = 1 + gain en R / 2)** | **15,9 / 3,35** | +8,5 / 0,28 | 36 % | 0,72 | 0,38 |
| Gain acquis / 4 | 12,1 / 3,13 | +4,2 / 0,11 | 59 % | 0,62 | 0,62 |
| Volatilité basse → plus gros / haute → plus gros | 11,3 / 7,8 | +3,3 / −4,4 | 53 / 75 % | 0,36 / 1,69 | 0,73 / 0,43 |

1. **Rien ne passe le contrat** : après correction pour 13 essais, aucune variante ne bat le hasard (p = 1,00).
2. **Les deux adaptatifs à surveiller** :
   - « Efficacité 4 h × 2 » (renforts plus gros quand le prix monte en ligne droite) : meilleure partout sur 2025-26 et sur la réserve, moins d'arrêts (38 % contre 43 %). Mais plus mauvaise en 2024-26 sur l'or H1 (7,7 contre 10,8), et non significative.
   - « Gain acquis / 2 » : un peu mieux sur 2025-26, égale sur la réserve.
3. **Géométrique ×2 (1-2-4-8-16)** : excellent sur la réserve, mais moins bon sur la période principale et en 2024-26 (4,8 contre 10,8).
4. **Taille et plafond** : à risque égal, les variantes qui grossissent vite mettent une position au-dessus de 0,25 lot à base 0,05 (jusqu'à 0,60-0,72 pour les adaptatifs). Avec ton plafond, ces renforts seraient refusés ou il faudrait baisser la base. La marge reste petite partout (au plus 33 $ au levier 500).
5. **Paniers démo depuis le 18/11** (rejeu approximatif sur GC=F) : avec la sortie v4, le gros panier du 24-25/11 (+12,6 R en réel) sort au point mort dans le rejeu (≈ 0 R) pour toutes les tailles, sauf le décroissant (+11,9 R, car le prix moyen y reste plus bas). Les 3 petits paniers d'une position ne changent qu'à proportion du facteur de taille.

**Ajout : cliquet PARTIEL** (ta demande de 9 h 45 : encaisser une partie quand le panier rend trop, laisser courir le reste ; contrat 7830881)

| Cliquet partiel (une fois par panier) | Principal : gain÷pire baisse / Sharpe | Réserve : total R | H1 2024-26 : gain÷pire baisse | P(arrêt) 12 mois à 0,05 | Placebo |
|---|---|---|---|---|---|
| **Sans (v4)** | **12,8 / 3,45** | **+8,5** | **10,8** | 43 % | — |
| Moitié de chaque position, après 30 / 40 / 50 % rendus (gain max ≥ 2 R) | 13,5 / 13,1 / 13,1 (Sharpe 3,0-3,1) | +8,8 / +6,5 / **+11,5** | 4,5 à 4,8 | 45-47 % | 0,74-0,78 |
| Idem, gain max ≥ 3 R | 10,7 à 12,0 | −0,7 à +2,2 | 6,4 à 6,8 | 54-62 % | 0,59-0,82 |
| Renforts les plus récents (= les plus gros), toutes variantes | 8,1 à 11,0 | −26 à −12 | 5,1 à 7,6 | 56-67 % | 0,20-0,49 |

1. **Rien ne tient** (Holm 1,00). Encaisser la moitié après 50 % rendus est le moins mauvais : meilleur sur la réserve (+11,5 contre +8,5), à peu près égal sur 2025-26. Mais sur l'or H1 2024-26, la grande tendance, il ne garde que **la moitié** du gain/risque (4,8 contre 10,8).
2. Fermer les renforts récents est nettement pire : ce sont les plus gros, et ce sont eux qui font les grands gains.

**Ton panier du 27/11** (meilleur 3 664 $)

| Règle | Encaissé au déclenchement | Si l'or revient ensuite au stop v4 (3 590,5) | Si l'or monte à 3 700 |
|---|---|---|---|
| v4 sans cliquet | — | **−3,23 $** | **+9,90 $** |
| Moitié à 30 % rendus (3 650,05) | +1,95 $ | +0,34 $ | +6,90 $ |
| Moitié à 50 % rendus (3 640,74) | +1,40 $ | −0,22 $ | +6,35 $ |

On échange environ 3,5 $ de protection contre environ 3 $ de gain en moins si la tendance repart. Sur 15 mois, ces deux effets s'annulent à peu près, et sur 4 ans le cliquet coûte.

**Conclusion** : on garde 1-2-3-4-5, pas de v5. Si tu veux un coefficient quand même, le seul qui a une logique et des chiffres corrects est « efficacité 4 h × 2 ». À essayer d'abord en démo (bt_or_plus_opt) pour voir s'il tient en direct, et avec une base plus petite pour rester sous 0,25 lot.

# Avis pour Baptiste — 27/11/2026 (Lot J : protéger les gains du panier bt_or_plus, jugé sur 2025-26)

**Réponse courte : aucune façon de protéger le gain ne bat la sortie actuelle sur 08/2025-08/2026 ET sur la réserve 09-11/2026. Pas de v4. Les paliers +3/+6 R sont nettement meilleurs sur la période principale (le seul résultat qui bat le hasard), mais ils perdent sur la réserve. Les stops au point mort et le cliquet protègent les petits paniers, mais coupent les grands.** Banc `banc_lotj.py`, contrat figé et poussé avant les résultats (a93cb88).

**Or M5 du courtier, bt_or_plus (R de la position de base) ; principal = 08/2025-08/2026, réserve = 09-11/2026**

| Variante | Principal : total R / gain÷pire baisse / Sharpe | Grands paniers coupés | Réserve : total R | P(arrêt −34 %) 12 mois à 0,02 / 0,05 | Placebo (Holm) |
|---|---|---|---|---|---|
| **Actuelle** | **390 / 7,7 / 3,3** | 0 sur 33 | **+25** | 12 % / 64 % | — |
| Paliers +3/+6 R | **469 / 9,2 / 3,7** | 0 sur 32 | −13 | 11 % / 60 % | **< 0,001** |
| Paliers +2/+4 R ; +1,5/+3 R | 433 / 9,1 ; 429 / 8,6 | 4 ; 6 | −5 ; −11 | 13 % ; 10 % | 1,00 |
| Point mort après le 2e renfort | 205 / 7,2 / 2,2 | 17 sur 29 | −36 | 6 % / 69 % | 1,00 |
| Point mort après le 3e renfort | 342 / 11,2 / 3,3 | 9 sur 32 | −4 | 5 % / 56 % | 1,00 |
| Point mort (3e) + paliers +3/+6 ; + paliers +2/+4 | 391 / 12,9 ; 388 / 12,8 | 8 ; 10 | −3 ; +8 | 5 % ; 3 % | 1,00 |
| Cliquet (rendre au plus 30 / 40 / 50 % du gain max) | 54 à 187 / 2,5 à 7,8 | 22 à 32 sur 33 | −17 à 0 | 0 à 0,4 % | ≥ 0,97 |
| Stop calé sur le prix moyen (dès 3 positions) | 383 / 8,8 / 3,3 | 1 sur 33 | −7 | 18 % / 65 % | 1,00 |

1. **Les paliers +3/+6 R** (recul resserré à 0,5 puis 0,35 ATR une fois le panier bien gagnant) : +79 R et meilleur rapport gain/risque sur la période principale, sans couper de grand panier, et c'est le seul résultat qui bat le hasard. **Mais sur la réserve : −13 R contre +25 R**, et sur l'or H1 2022-24, moins bien (−0,39 contre −0,27). Pas retenu selon le contrat. C'est la piste à garder en observation.
2. **Le point mort après le 3e renfort**, seul ou avec les paliers, a le meilleur rapport gain/risque (11 à 13 contre 7,7) et divise par 2-3 le risque d'arrêt à 0,02. Mais il coupe 8 à 10 grands paniers sur 32 : le gain total ne monte pas, il perd sur la réserve, et il bat moins bien le hasard.
3. **Le cliquet** (ne jamais rendre plus de 30-50 % du gain maximal) protège presque parfaitement contre l'arrêt (≈ 0 %), mais il **coupe presque tous les grands paniers** (22 à 32 sur 33) : le gain tombe de 390 à 54-187 R.

**Paniers démo depuis le 18/11** (rejoués sur l'or à terme GC=F 5 min, décalé : approximation, le panier du 24-25/11 fait +6,3 R au rejeu contre +12,6 R réels)

| Panier | Réel | Actuelle (rejeu) | Point mort 2e / 3e renfort | Paliers +3/+6 ; +2/+4 ; +1,5/+3 | Cliquet 30-50 % | Prix moyen |
|---|---|---|---|---|---|---|
| 23/11 vente, 1 position | −0,73 R | −0,65 | −0,65 | −0,65 | −0,65 | −0,65 |
| 23/11 achat, 1 position | +0,06 | +0,06 | +0,06 | +0,06 | +0,06 | +0,06 |
| 24/11 achat, 1 position | −0,66 | −0,74 | −0,74 | −0,74 | −0,74 | −0,74 |
| 24-25/11 vente, 5 positions | **+12,63** | +6,29 | **+0,03** | +6,29 ; **+10,04** ; −2,62 | +1,1 à +2,2 | +6,29 |

**Ton panier réel du 27/11** (0,02 @3563,54 + 0,04 @3598,58 + 0,06 @3648,08 ; meilleur prix 3 664, latent +5,58 $)

| Sortie | Niveau de sortie | Résultat si touché |
|---|---|---|
| Actuelle, paliers, point mort après le 3e renfort, prix moyen | 3 590,54 | **−3,23 $** |
| Point mort après le 2e renfort | 3 617,69 | +0,02 $ |
| Cliquet 30 % / 40 % / 50 % | 3 650,05 / 3 645,40 / 3 640,74 | **+3,91 / +3,35 / +2,79 $** |

Sur ce panier précis, le cliquet aurait gardé 3 à 4 $ au lieu de perdre 3 $. Mais sur 15 mois, la même règle aurait coupé presque tous les grands paniers, comme celui du 24-25/11 (+12,6 R en réel, environ +1 à +2 R avec le cliquet). On ne peut pas avoir les deux avec une règle simple.

**Conclusion** : on reste en v3, aucune v4 préparée. Si tu veux quand même protéger ces cas, le compromis le moins coûteux mesuré est « point mort après le 3e renfort + paliers +2/+4 ». Il est seul positif sur la réserve parmi les protections (+8 R contre +25), et il divise le risque d'arrêt par 4 à base 0,02 (3 % contre 12 %), au prix de 10 grands paniers coupés sur 31. C'est ton choix ; je ne le publie pas sans ton feu vert.

# Avis pour Baptiste — 26/11/2026, nuit (Lot I : risque par base, renfort au retour du panier au point mort)

**Réponse courte : (1) seule la base de 0,02 garde le risque d'arrêt −34 % rare. (2) Renforcer quand le panier revient au point mort gagne bien plus que des renforts placés au hasard : le moment est donc bon. Mais cela revient surtout à miser plus gros. À risque égal, ce n'est pas mieux partout, et le risque d'arrêt grimpe. Rien n'est retenu ; on reste en v3.** Banc `banc_loti.py`, contrat du point 2 figé et poussé avant ses résultats (7ee1f05).

**1. Risque par base** (20 000 USC, 12 mois, Monte-Carlo de 2 000 parcours, mise v3 qui baisse avec le solde)

| Base | H1 4 ans : P(arrêt −34 %) mesuré / prudent | Pire baisse médiane | Valeur médiane | M5 15 mois + règles courtes : P(arrêt) mesuré / prudent | Valeur médiane |
|---|---|---|---|---|---|
| **0,02** | **0,4 % / 3 %** | −14 % | 25 700 | **16 % / 56 %** | 50 000 |
| 0,03 | 12 % / 33 % | −21 % | 29 900 | 41 % / 78 % | 57 700 |
| 0,04 | 28 % / 59 % | −27 % | 32 100 | 53 % / 86 % | 38 200 |
| 0,05 | 43 % / 74 % | −31 % | 30 800 | 63 % / 91 % | 30 900 |

Rejeux réels de 12 mois (pire baisse) : départ 08/2022 : −13 % (0,02), −25 % (0,03), −34 % (0,04, de justesse), arrêt touché (0,05). Départ 10/2024 : −16 à −27 %, et le compte fait ×1,6 à ×2,6.

**2. Renfort quand le panier revient au point mort** (renforts en plus de la grille habituelle)

| Variante | Renforts « point mort » (H1) | Gain de ces renforts : réel / au hasard (médiane) | H1 2022-24 : gain÷pire baisse | H1 2024-26 : gain÷pire baisse | M5 : gain÷pire baisse / Sharpe | P(arrêt) à 0,02 : H1 / M5 |
|---|---|---|---|---|---|---|
| **Actuelle** | — | — | −0,27 | **9,2** | **7,4 / 2,9** | **0,4 % / 12 %** |
| Point mort, 5 positions | 390 | +292 R / +123 R (p < 0,001) | 0,00 | 7,4 | 5,3 / 2,6 | 7 % / 37 % |
| Point mort + 0,10 ATR, 5 pos. | 259 | +320 / +255 (p 0,09) | 0,22 | 8,2 | 5,4 / 2,6 | 3 % / 29 % |
| Point mort + 0,25 ATR, 5 pos. | 124 | +140 / +184 (p 0,90) | 0,05 | 7,9 | 6,0 / 2,9 | 2 % / 20 % |
| Point mort, 6 positions | 446 | +440 / +241 (p < 0,001) | 0,23 | 7,5 | 4,8 / 2,6 | 13 % / 53 % |
| Grille depuis le prix moyen, 5 / 6 pos. | — | (signes au hasard : p 0,03 / 0,01) | −0,17 / −0,18 | 10,7 / 9,7 | 6,8 / 7,1 | 8-15 % / 29-41 % |

1. **Ton intuition est juste sur le moment** : renforcer juste quand le panier repasse au point mort rapporte 2,4 fois plus que les mêmes renforts placés au hasard dans le panier (+292 R contre +123 R sur 4 ans, p < 0,001).
2. **Mais ça charge le panier.** Le compte gagne plus en R (+617 contre +455), mais la pire baisse grandit plus vite que le gain (−206 contre −173 R ; sur M5, −93 contre −56 R). À risque égal, c'est **moins bien sur M5 et en 2024-26**. Seule la période plate 2022-24 en profite.
3. **En argent, le risque d'arrêt monte** : à 0,02, de 0,4 % à 7 % (H1) et de 12 % à 37 % (M5). Si tu veux cette règle, il faudrait baisser la base pour garder le même risque.
4. La grille comptée depuis le prix moyen renforce plus tôt. Elle gagne plus en 2024-26, mais sa pire baisse augmente (−260 à −351 R) et elle perd en 2022-24.

**Conclusion** : rien n'est retenu selon le contrat, donc pas de nouvelle version. La variante la plus intéressante à surveiller est « point mort + 0,10 ATR, 5 positions » : meilleure sur 4 ans en gain÷pire baisse (3,8 contre 2,6), positive en 2022-24, mais moins bonne en 2024-26 et sur M5, et son placebo n'est qu'à 0,09.

# Avis pour Baptiste — 26/11/2026, soir (Lot H : mise proportionnelle au solde, pyramide, retraits, adaptation en direct)

**Réponse courte : la v3 (mise proportionnelle au solde) est publiée, mais aucun des tests B ne fait gagner plus à risque égal. Les intérêts composés, une autre forme de pyramide et l'adaptation automatique aux trades passés font tous moins bien, ou pas mieux, que bt_or_plus tel quel. Le chiffre important est ailleurs : avec la base actuelle de 0,05 lot sur 200 $, le compte a environ une chance sur deux d'atteindre l'arrêt −34 % dans l'année.** Banc `banc_loth.py`, contrat figé et poussé avant les résultats (5782128).

**⚠ Risque de la mise actuelle (calcul hors contrat, même Monte-Carlo, bt_or_plus tel quel, 20 000 USC)**

| Base fixe | P(arrêt −34 %) en 12 mois, H1 4 ans : mesuré / prudent | Idem, M5 15 mois | Rejeu réel 2022-24 (H1) |
|---|---|---|---|
| 0,01 | 0 % / 1 % | 2 % / 17 % | pire −14 %, pas d'arrêt |
| 0,02 | 6 % / 24 % | 22 % / 62 % | pire −28 %, pas d'arrêt |
| 0,03 | 21 % / 49 % | 37 % / 78 % | **arrêt −34 %** |
| **0,05 (aujourd'hui)** | **45 % / 75 %** | **64 % / 92 %** | **arrêt −34 %** |

1. Un panier bt_or_plus plein fait 1 + 2 + 3 + 4 + 5 = 15 fois la base. Le pire panier des 4 ans coûte −638 $ par lot, soit **−16 % du compte en une fois** à 0,05.
2. Il faudrait **0,02 au plus** pour que l'arrêt −34 % reste rare (6 à 22 % en mesuré). À toi de décider.

**B1. Intérêts composés** (H1 4 ans, Monte-Carlo, 12 mois, mesuré / prudent)

| Mise | Valeur médiane | 10e centile | P(arrêt −34 %) | P(×2) |
|---|---|---|---|---|
| Fixe 0,05 | 28 564 / 17 961 | 13 226 / 13 065 | 48 % / 74 % | 36 % / 19 % |
| Proportionnelle, plafond 0,25 (v3 aujourd'hui) | 29 675 / 19 023 | 13 552 / 13 137 | 43 % / 74 % | 38 % / 18 % |
| Proportionnelle, plafond 0,50 | 24 836 / 18 561 | 13 669 / 13 143 | 62 % / 86 % | 32 % / 14 % |

Avec ton plafond de 0,25, la v3 se comporte comme la mise fixe, mais elle baisse la mise après les pertes : un peu moins d'arrêts (43 % contre 48 %). Laisser la mise monter (plafond 0,50) donne **plus** d'arrêts et moins de croissance. Composer ne paie pas tant que la mise de départ est trop grosse. Rejeu réel 2024-26 : ×6,5 en mise fixe, mais seulement ×1,9 avec le plafond 0,50 (arrêt −34 % touché en route).

**B2. Forme de la pyramide** (une chose changée à la fois)

| Variante | M5 : gain÷pire baisse / Sharpe | H1 2022-24 : total R | H1 2024-26 : gain÷pire baisse | Placebo M5 | Verdict |
|---|---|---|---|---|---|
| **Actuelle (5 positions, 0,25 ATR, 1-2-3-4-5)** | 7,4 / 2,9 | −47 | 9,2 | — | référence |
| 6 positions | 8,8 / 3,0 | −52 | 8,8 | 0,008 | mieux sur M5 seulement |
| 7 positions | 8,3 / 2,7 | −18 | 8,1 | 0,08 | non |
| Renforts tous les 0,20 ATR | 7,4 / 3,0 | −69 | 9,8 | 0,09 | non |
| Renforts tous les 0,35 ATR | 8,4 / 2,9 | −19 | 5,5 | 0,95 | non |
| Tailles 1-1-2-2-3 / 1-1,5-2-2,5-3 / constantes | 7,0 / 7,1 / 6,3 | −21 / −27 / −7 | 9,0 / 9,2 / 8,7 | ≥ 0,99 | non |

Reality check : p = 0,19 (M5) et 0,72 (H1). Aucune forme ne gagne partout ; la pyramide actuelle reste un bon compromis. Les formes plus douces (tailles constantes) baissent la pire baisse, mais aussi le gain dans les mêmes proportions.

**B3. Retraits** (proportionnelle plafond 0,50, H1, 24 mois, mesuré)

| Règle | Retiré (médiane) | Total retiré + restant | P(arrêt −34 %) |
|---|---|---|---|
| Sans retrait | 0 | 26 455 | 72 % |
| 20 000 au premier doublement | 0 (rarement atteint) | 26 361 | 82 % |
| 25 % des gains chaque semaine | 13 436 | **33 725** | 62 % |
| 50 % des gains chaque semaine | 20 434 | 32 854 | 64 % |
| Tout au-dessus de 40 000 | 0 | 24 705 | 91 % |

Retirer une part des gains chaque semaine met de l'argent à l'abri avant les grosses pertes : c'est le seul cas où le total monte (+27 %). Mais le risque d'arrêt reste énorme à cette mise. **Attention :** le pont réel compte un retrait comme une baisse de la valeur. Retirer la moitié du compte déclencherait l'arrêt −34 %. Après un retrait, il faut supprimer `sommet_reel.json` (ou je corrige le pont si tu veux).

**B4. Adaptation en direct aux trades passés** (réglage re-choisi chaque lundi sur 4, 13 ou 26 semaines ; 27 réglages)

| Règle d'adaptation | M5 : adapté / fixe (R) | H1 2022-24 | H1 2024-26 | Placebo (H1) | Verdict |
|---|---|---|---|---|---|
| 4 semaines, meilleur total | −30 / +127 | +17 / +17 | +243 / +512 | 0,71 | non |
| 4 semaines, meilleur gain÷baisse | +23 / +127 | +72 / +17 | +245 / +512 | 0,56 | non |
| 13 semaines (les deux critères) | +80 et +22 / +127 | −16 et −15 / +17 | +231 et +265 / +512 | 0,85 / 0,79 | non |
| 26 semaines, meilleur total | +178 / +127 | −51 / +17 | +599 / +512 | 0,07 | non (perd en 2022-24) |
| 26 semaines, meilleur gain÷baisse | +153 / +127 | +14 / +17 | +263 / +512 | 0,70 | non |
| Règles courtes, poids 0/1 sur 4 semaines | +710 / +414 $ (1re moitié +1 427, 2e −717) | | | 0,42 | non |
| Règles courtes, autres variantes (13-26 sem., proportionnel) | de −291 à +617 / +414 $ | | | 0,35-0,87 | non |

1. **L'adaptation automatique ne tient pas**, comme les lots B et G : le réglage gagnant des dernières semaines ne prédit pas celui de la semaine suivante. Elle rate surtout les grandes tendances (2024-26 : +243 à +265 R au lieu de +512).
2. La seule qui bat le fixe sur M5 et en 2024-26 (26 semaines, total) perd en 2022-24, et son placebo est à 0,07.
3. Pour les règles courtes, suivre ce qui a gagné sur 4 semaines a bien marché la première moitié (+1 427 $), puis perdu la seconde (−717 $). Placebo p 0,42.

**Conclusion** : on reste en **v3**, sans nouvelle version. La seule « adaptation » qui a un sens est celle de la v3 : la mise suit le solde. Elle ne protège qu'à condition que la base de départ soit petite. **Ma recommandation : base 0,02 lot pour 200 $** (risque d'arrêt −34 % ≈ 6 % mesuré en 12 mois au lieu de ≈ 45-64 %). C'est ta décision ; je ne change rien sans ton accord.

# Avis pour Baptiste — 25/11/2026, soir (Robot v28 et Lot G : sorties serrées de bt_or_plus, règles courtes optimisées)

**Réponse courte : v28 publiée (bt_or_plus en moteur ; indices et variantes inutiles retirés). Lot G : aucune sortie serrée ne fait mieux que la sortie actuelle de bt_or_plus sur les deux périodes, et aucune optimisation des règles courtes ne tient hors échantillon. Le meilleur ensemble mesuré est bt_or_plus seul ; ajouter les règles courtes baisse le résultat à risque égal. Pas de variante v29.** Banc `banc_lotg.py`, contrat figé et poussé avant les résultats.

**1. Sorties de bt_or_plus** (positions 1-2-3-4-5, gain en R de la position de base ; M5 08/2025-11/2026, H1 08/2022-11/2026)

| Variante | M5 : total R / gain÷pire baisse / Sharpe | H1 : gain÷pire baisse 2022-24 / 2024-26 | Gain rendu par panier (M5) | Grands paniers coupés (M5) | Placebo p (M5) |
|---|---|---|---|---|---|
| **Actuelle** | **+415 / 7,4 / 2,9** | **−0,27 / 9,2** | 5,4 R | — | — |
| Paliers +3 / +6 R (0,5 puis 0,35 ATR) | +456 / 8,2 / 3,1 | −0,39 / 10,1 | 5,0 | 0 sur 37 | 0,04 |
| Paliers +2 / +4 R | +429 / 8,1 / 3,0 | −0,21 / 9,1 | 4,6 | 4 sur 37 | 0,54 |
| Témoin `bt_or_serre` (+3 R → 0,5 R) | +457 / 8,1 / 3,2 | −0,41 / 9,6 | 4,7 | 1 sur 37 | 0,37 |
| 2 derniers renforts à 0,35 ATR | +305 / 8,4 / 3,0 | −0,42 / 7,8 | 3,9 | 8 sur 38 | 0,94 |
| Renforts encaissés à +1 ATR | +356 / 6,8 / 3,1 | −0,47 / 9,3 | 3,9 | 1 sur 38 | 0,79 |
| Renforts encaissés à +0,5 ATR | +177 / 4,5 / 2,3 | −0,52 / 7,0 | 3,0 | 12 sur 38 | 1,00 |
| Point mort après le 3e renfort | +336 / 8,8 / 2,8 | −0,44 / 10,5 | 4,4 | 11 sur 36 | 0,94 |
| Sortie sous la moyenne 4 h / 8 h | +19 / +108 | −0,03 / −0,87 (4 h) | 0,4 / 0,6 | 36 / 34 sur 38 | 1,00 |
| **Reality check, 10 variantes** | p = 0,77 (M5) ; 0,94 (H1) | | | | |

1. **Serrer rend moins de gain, mais en gagne aussi moins.** Le « gain rendu » baisse partout (5,4 R → 3 à 5 R par panier), mais le total baisse aussi : on coupe des paniers qui seraient allés plus loin.
2. **Les paliers (+3 / +6 R) et le témoin `serre`** sont les seuls meilleurs sur M5 et en 2024-26 (+41 R), mais **moins bons en 2022-24** et non significatifs (reality check p 0,77 / 0,94). Choisie mois par mois (walk-forward), la meilleure sortie fait +32 R contre +141 R pour la sortie actuelle sur M5, et +395 contre +568 R sur H1.
3. La sortie « moyenne 4-8 h » détruit tout : elle coupe 34 à 36 grands paniers sur 38.

**2. Règles courtes** (walk-forward 6 → 1 mois sur 72 réglages par règle : seuil, tenue, stop 0,5 ATR, heures, lien avec bt_or ; $ pour 0,01 lot ; 9 mois de test, 2 pour exces_m1)

| Règle | Telle quelle | Optimisée (walk-forward) | Placebo p | Contrôle H1 2022-24 / 2024-26 | Verdict |
|---|---|---|---|---|---|
| elan_m15 | +551 $ | −88 $ | 0,64 | −544 / +1 036 $ | ne tient pas |
| cassure_m15 | +42 $ | −412 $ | 0,96 | +210 / −152 $ | ne tient pas |
| exces_m5 | +47 $ | −401 $ | 0,95 | — | ne tient pas |
| exces_m1 (3 mois seulement) | −225 $ | −57 $ | 0,30 | — | ne tient pas |
| retour_court_ar | −822 $ | −1 200 $ | 1,00 | −107 / +139 $ | ne tient pas |

1. **Optimiser fait pire que ne rien toucher** pour 4 règles sur 5 : le réglage gagnant change tous les mois (le plus choisi ne l'est que 22 à 50 % du temps). C'est du bruit.
2. **Tranches 9 h, 15-16 h, 21 h (Paris)** : sur l'historique, elles ne perdent que pour elan (−97 $) et cassure (−126 $) ; pour exces_m1, exces_m5 et retour_court_ar elles **gagnent** (+81, +24, +322 $). Les couper sur la seule foi du direct serait une erreur.
3. **Lien avec bt_or** : il aide cassure_m15 (+223 $ dans le sens du panier, −182 $ à contre-sens). Mais il ne passe pas le placebo, et il nuit aux autres. Pour retour_court_ar, jouer à l'opposé du panier fait −617 $ sur l'historique (le +73 $ en direct ne se confirme pas).
4. retour_court_ar perd sur tout l'historique de 15 mois (−822 $ en 2 189 trades) malgré son bon départ en direct.

**3. Ensemble sur les 9 mois de test** (0,01 lot de base ; à risque égal = même écart-type journalier)

| Montage | Total | À risque égal | 1re / 2e moitié | Pire baisse | Semaines perdantes |
|---|---|---|---|---|---|
| **bt_or_plus seul** | +10 954 $ | **+11 495 $** | +10 325 / +1 170 | −4 122 $ | 59 % |
| bt_or_plus + règles telles quelles | +10 548 $ | +10 548 $ | +10 121 / +427 | −4 851 $ | 59 % |
| bt_or_plus + règles optimisées | +8 795 $ | +8 953 $ | +8 805 / +149 | −5 526 $ | 59 % |

**Conclusion** : bt_or_plus tel quel reste le meilleur. Les règles courtes n'ajoutent rien à risque égal et augmentent la pire baisse. Il n'y a rien à mettre en v29. Si l'on veut simplifier encore le robot, la piste chiffrée est de garder bt_or_plus seul, avec les règles courtes à 0,01 lot pour les données seulement. Ce choix revient à Baptiste.

# Avis pour Baptiste — 23/11/2026, soir (Lot E : vérification de l'étude d'Astra « type de séance sur l'or », PRIORITES 23/11 12 h)

**Réponse courte : les chiffres d'Astra sont exacts, mais aucun de ses signaux ne rapporte quand on les branche sur nos robots. Chaque gain est dans la marge d'une coupure tirée au hasard (meilleur p 0,22, 1,00 après correction). Sur 12,7 ans de H4, le type de journée se devine un tout petit peu mieux que le hasard (AUC 0,55), mais ça ne se transforme pas en argent. Pas de variante `_opt`, robot inchangé.** Banc `banc_lote.py`, contrat figé et poussé avant les résultats (efcbbf1).

**1. Reproduction et heures**

| Contrôle | Résultat |
|---|---|
| Ses scripts, sans modification | Mêmes chiffres : calme 71/229, 28/89, 29/94, 7/19 ; FOMC 0 sur 76 après 13 h, amplitude ×1,62 ; cassure 590 / 242 / 251 / 48 occasions |
| Fuseau de sa source H4 | Heure **serveur STARTRADER − 3 h**, été comme hiver (écart médian 0,2 pb, contre 7 pb ou plus avec un autre décalage) |
| Son « 9 h » | = 12 h serveur = **11 h à Paris** (pas 9 h) |
| Sa 2e source (H1 en UTC) | Décalée d'1 h en hiver par rapport à la première (petit défaut, sans effet sur ses conclusions) |
| « 20 ans » de H4 | Non : vraies bougies 4 h seulement **depuis 06/2013** (avant, une bougie par jour) → 12,7 ans |

**2-3. Ses drapeaux sur nos robots** (or H1 du courtier 08/2022 → 11/2026, 1 106 jours, décision à 11 h Paris ; spread réel + 50 % de glissement ; unités à risque égal ; positions ouvertes avant 11 h gardées)

Drapeaux : FOMC 34 jours, calme 210, cassure 501, indéterminé 464. Bases : `bt_or` seul −5 / +95 u, retour seul −12 / −52, 50/50 −9 / +22 (2022-24 / 2024-26).

| Règle | Jours | Gain 2022-24 / 2024-26 | Coupure au hasard (médiane) | p hasard | Pire baisse (base) | Spread ×3 |
|---|---|---|---|---|---|---|
| `bt_or` seul, coupé les jours FOMC | 34 | +1,8 / −0,7 | −0,5 | 0,38 | −24,8 (−26,1) | +1,2 |
| `bt_or` seul, coupé les jours calmes | 210 | +12,4 / −8,8 | −4,8 | 0,22 | −21,3 (−26,1) | +4,8 |
| `bt_or` seul, coupé les jours de cassure | 501 | −0,6 / −42,7 | −24,2 | 0,89 | −22,1 | −41,4 |
| Retour seul, coupé les jours FOMC | 34 | +1,7 / +2,7 | +2,7 | 0,37 | −66,7 (−73,6) | +5,2 |
| Retour seul, coupé les jours calmes | 210 | −2,3 / +11,6 | +5,7 | 0,37 | −63,8 | +12,8 |
| Retour seul, coupé les jours de cassure | 501 | +10,8 / +20,1 | +22,3 | 0,30 | −45,9 | +39,4 |
| 50/50, retour coupé les jours de cassure | 501 | +5,4 / +10,0 | +11,1 | 0,29 | −15,3 (−13,9) | +19,7 |
| 50/50, les 5 autres règles | 34-501 | toutes < ±7 | — | 0,23-0,89 | — | — |

1. **FOMC** : il a raison, ces jours bougent plus. Mais sur nos robots, ça ne change rien (34 jours, ±2 u).
2. **Calme** : couper `bt_or` les jours calmes aide en 2022-24 (+12) et coûte en 2024-26 (−9), avec p 0,22.
3. **Cassure** : couper la famille retour semble rapporter (+31 u), mais une coupure au hasard du même nombre de jours rapporte presque autant (+22). Ce n'est pas le signal qui aide : la famille retour perd presque tout le temps. Couper `bt_or` ces jours-là coûte −43 u.
4. Semaines perdantes, espérance par semaine et IC : quasi identiques à la base pour les 12 règles (détails dans `donnees/lote_robots.csv`). Après correction de Holm, p = 1,00 partout.

**4. Le test « jour » du lot D refait sur 12,7 ans de H4** (06/2013 → 02/2026, ≈ 3 000 jours prévus hors échantillon ; décisions à 7 h, 11 h et 15 h Paris, les heures du quadrillage H4)

| Décision | Modèle | AUC (IC 95 %) | Gain/risque par an (toujours 1 : 0,33) | Gain 2014-19 / 2020-26 | Placebo p |
|---|---|---|---|---|---|
| 7 h | logistique | **0,56 (0,54-0,58)** | 0,23 | +66 / −100 R | 0,24 |
| 7 h | arbre | 0,53 (0,51-0,55) | 0,45 | +28 / +14 | 0,26 |
| 11 h | logistique | **0,56 (0,54-0,58)** | 0,10 | −13 / −67 | 0,37 |
| 11 h | arbre | 0,55 (0,53-0,57) | 0,37 | +9 / +8 | 0,17 |
| 15 h | logistique | 0,55 (0,53-0,57) | 0,36 | +15 / −1 | 0,04 |
| 15 h | arbre | 0,53 (0,51-0,55) | 0,33 | 0 / +2 | 0,58 |
| **SPA, 6 règles** | | | | | **p = 0,61** |

1. **Avec 3 000 jours, on voit enfin quelque chose** : le type du reste de la journée se devine un peu mieux que pile ou face (AUC 0,55-0,56, borne basse au-dessus de 0,5). Sur 4 ans (lot D), c'était invisible (AUC 0,47-0,52).
2. **Mais c'est trop faible pour payer.** Une seule règle bat son placebo, et sur une seule période (15 h logistique, p 0,04, +15 puis −1 R). Le test SPA dit p 0,61. Il faudrait environ 56 % de bons jours, et une AUC de 0,55 n'y suffit pas.
3. Le `bt_or` rejoué en H4 suit bien le vrai (corrélation 0,88), mais il gagne +19 R en 2022-24 quand le vrai perd −5 R. Le contrat le déclare donc non validé : la colonne argent est indicative.
4. **Le type de journée se retourne un peu, il ne se prolonge pas** : corrélation avec la veille −0,06 (seuil 0,035). Une journée de tendance est plutôt suivie d'une journée moins tendue, pas d'une autre tendance.

**Conclusion** : l'étude d'Astra est propre et reproductible. Mais ce qu'elle détecte (FOMC agités, matins calmes un peu mieux repérés, AUC 0,55) est réel sans être exploitable par nos robots à risque égal. Il n'y a rien à mettre en démo.

# Avis pour Baptiste — 23/11/2026, soir (Lot D, points 6-8 : deviner la JOURNÉE de tendance à 9 h, 11 h, 14 h)

**Réponse courte : non. À 9 h, 11 h ou 14 h, rien de ce qu'on connaît ne dit si la suite de la journée sera en tendance ou en aller-retour (AUC 0,47 à 0,52, alors que 0,50 = pile ou face). Aucune des 6 règles ne bat « toujours 1 » sur les deux périodes. Pas de variante démo.** Banc `banc_lotd_jour.py`, contrat figé et poussé avant les résultats.

**Limite importante** : l'historique intrajour long (Dukascopy, HistData) est **bloqué par le réseau de l'environnement cloud** (connexions refusées). Il faudrait ajouter `datafeed.dukascopy.com` aux domaines autorisés de l'environnement. Le test est donc fait sur l'or H1 du courtier, 08/2022 → 11/2026 (1 106 jours, dont 825 prévus hors échantillon à partir de 09/2023). Pas sur 15-20 ans.

**Ce qu'on connaît à l'heure de décider** : amplitude, sens et efficacité de la séance depuis minuit (Asie et début d'Europe), écart d'ouverture, type des 1 et 5 jours d'avant, compression d'hier, jour de la semaine, annonces (emploi, inflation, Fed), position dans le mois, VIX et GVZ. Deux modèles simples (logistique, arbre à 2 niveaux), recalculés chaque mois. Mise 0/1/2 sur les paniers `bt_or` ouverts après l'heure de décision.

| Décision | Modèle | AUC (IC 95 %) | Gain/risque par an (toujours 1 : 1,58) | Gain contre « toujours 1 » 2023-24 / 2024-26 | Placebo p |
|---|---|---|---|---|---|
| 9 h | logistique | 0,51 (0,47-0,54) | 1,06 | −16 / −44 R | 0,95 |
| 9 h | arbre | 0,52 (0,48-0,56) | 1,49 | −2 / −8 R | 0,54 |
| 11 h | logistique | 0,47 (0,42-0,51) | 1,62 | −4 / +9 R | 0,28 |
| 11 h | arbre | 0,48 (0,44-0,52) | 1,65 | +14 / −6 R | 0,20 |
| 14 h | logistique | 0,52 (0,48-0,56) | 1,52 | −20 / +13 R | 0,75 |
| 14 h | arbre | 0,52 (0,48-0,56) | 1,54 | +4 / −9 R | 0,66 |
| **SPA, 6 règles** | | | | | **p = 0,83** |

**Ce que vaudrait une bonne prévision** (9 h ; mise 2 si « bon jour » annoncé, 0 sinon ; 263 jours avec un panier après 9 h ; « toujours 1 » = +184 R)

| Précision | 50 % | 52 % | 55 % | 60 % | 65 % | 70 % |
|---|---|---|---|---|---|---|
| Gain contre « toujours 1 » | −34 R | −24 R | −1 R | +27 R | +56 R | +86 R |

1. **Il faut au moins 56 % de jours bien devinés pour gagner quelque chose.** Nos modèles font 40 à 55 % sur les jours où ils osent miser 0 ou 2 : c'est pile ou face, voire moins.
2. **Le type de journée ne se prolonge pas.** Corrélation de l'efficacité du jour avec celle de la veille : −0,08 ; avec la moyenne des 5 jours d'avant : −0,06. « Aujourd'hui ressemble à jeudi dernier » n'apporte donc rien. Exemples : 05/11 efficacité 0,27 (aller-retour), 06/11 0,22, 10/11 0,79 (tendance), 11/11 0,50. Les jours que tu cites (19, 20 et 23/11) sont après la fin de nos bougies H1 (11/11).
3. Les étiquettes H1 et M5 sont identiques sur 2025-26, mais c'est la même source chez le courtier : ce contrôle ne prouve rien de plus.

**Point 8, bilan des deux échelles**

| Échelle | Données | Meilleur résultat | Verdict |
|---|---|---|---|
| Heure (Lot B, Astra) | 15 mois M5, 4 ans H1 | « prolongement » +89 R, p 0,13 | rien |
| **Jour (ce lot)** | 4 ans H1 | AUC 0,52, SPA p 0,83 | rien |
| **Mois (ce lot)** | 22 ans journalier | 19 règles sous « toujours 1 », SPA p 1,00 | rien |

**Conclusion franche** : à aucune échelle on ne devine à l'avance si l'or va tendre. Ce qui marche, c'est d'être **toujours en place** avec une règle de tendance qui coupe vite ses pertes et laisse courir ses gains (c'est ce que fait `bt_or`). Le « détecteur » est en fait déjà dans la sortie au recul. Seule piste qui reste : refaire le test du jour sur 15-20 ans d'or M5. Il faut pour ça autoriser `datafeed.dukascopy.com` dans les réglages réseau de l'environnement cloud. Vu les chiffres de 4 ans (AUC 0,5 partout), je n'en attends pas grand-chose.

# Avis pour Baptiste — 23/11/2026, soir (Lot D : détecter le marché à l'échelle du mois, PRIORITES 23/11 11 h 15)

**Réponse courte : non, pas de détecteur. Le mime journalier de `bt_or` ne passe pas la validation (corrélation 0,48 pour un seuil de 0,6, et il gagne en 2022-24 quand le vrai perd). Le reste est donc seulement indicatif. Mais là aussi, aucun des 18 filtres lents ne bat « toujours 1 » sur 20 ans (SPA p = 1,00). Pas de variante `bt_or_filtre_opt`, robot inchangé.** Banc `banc_lotd.py`, contrat figé et poussé avant les résultats (commit 066e561).

Données : GLD journalier 11/2004 → 11/2026 (vrais haut/bas). GC=F ne sert qu'en contrôle : 45 % de bougies plates avant 2008. FRED : GVZ, taux réel 10 ans, dollar. Jugement sur 01/2007 → 11/2026 (239 mois), à risque égal.

**1. Mime journalier contre vrai `bt_or` H1 (08/2022 → 11/2026, R par mois)**

| Mesure | Mime GLD | Vrai `bt_or` | Seuil |
|---|---|---|---|
| Corrélation mensuelle | 0,48 | — | ≥ 0,6 → **raté** |
| 2022-2024 (B1) | +37 R | −1 R | même signe → **raté** |
| 2024-2026 (B2) | +87 R | +154 R | même signe → ok |
| Paniers par mois | 11 | 18 | — |
| Contrôle GC=F | corr. 0,54 avec le vrai, 0,53 avec le mime GLD | | |

Avec une seule bougie par jour, on ne retrouve pas `bt_or`. Son résultat dépend de ce qui se passe à l'intérieur de la journée (5 entrées par jour, stop de 0,67 ATR). Le mime change même beaucoup selon la source (GLD ou GC=F).

**2-3. Filtres lents (indicatif)** — décidés en fin de mois, mise 0/1/2 par tercile du passé. Référence « toujours 1 » : +563 R. Gains et pertes donnés à risque égal contre la référence.

| Filtre | 2007-2016 | 2017-2026 | Placebo p | Vrai `bt_or` 2022-24 / 2024-26 |
|---|---|---|---|---|
| \|momentum\| 12 mois (le meilleur sur 2022-26) | −14 R | −26 R | 0,08 | **+20 / +34 R** |
| \|momentum\| 3 mois | −10 | −27 | 0,24 | −25 / +15 |
| Kaufman 60 j | −28 | −15 | 0,20 | −41 / 0 |
| Momentum 12 mois (avec le sens) | −114 | +39 | 0,15 | −2 / +23 |
| Dollar sur 3 mois | −86 | +5 | 0,07 | −24 / −38 |
| GVZ (niveau / variation) | −119 / 0 | −182 / −253 | 0,93 / 1,00 | — |
| Taux réel sur 3 mois | −228 | −55 | 1,00 | −26 / −1 |
| Résultat récent de `bt_or` (1 mois, 3 mois, courbe) | −206 / −51 / −161 | −57 / −271 / −177 | 0,76-0,92 | toujours négatif |
| Choix en walk-forward | −117 | −103 | 0,79 | −18 / +10 |
| **Test SPA, 19 règles** | | | **p = 1,00** (White 1,00) | |

Les 19 règles font toutes moins bien que « toujours 1 » sur 20 ans, et aussi avec le coût doublé. Le seul filtre qui aidait `bt_or` sur 2022-26 (|momentum| 12 mois) perd dans les deux décennies : c'est le piège d'un historique court.

**4. Échelle de temps**

| Historique | Mois | Régimes de 3 mois ou plus | Écart détectable (rapport gain/risque annuel) |
|---|---|---|---|
| 2007-2026 | 239 | 27 | 0,45 |
| 2022-2026 (4 ans) | 52 | 6 | 0,96 |
| 15 derniers mois | 15 | 2 | 1,79 |

1. **4 ans ne pouvaient rien prouver.** Il y a seulement 6 régimes, et l'écart détectable (0,96) dépasse tout l'avantage de la stratégie (0,71 par an). 15 mois de M5, c'est 2 régimes.
2. **Le mois d'avant ne dit rien du mois suivant.** Sur 20 ans, l'autocorrélation des résultats mensuels est de −0,05, −0,03 et −0,09 (retards 1 à 3), sous le seuil de 0,13. C'est pour ça que tous les filtres « suivre ce qui marche » échouent, à l'heure, au jour et au mois.
3. **Meilleure piste restante** (hors contrat, sur un mime non validé) : sur 20 ans, la tendance de l'or sans filtre gagne dans les deux décennies (+248 / +316 R). Elle perd 5 années sur 20, et seulement 3 % des fenêtres de 2 ans sont négatives. Une période plate comme 2022-24 fait donc partie du jeu normal. Elle ne se prévoit pas, elle se tient : petite mise (1 % par panier au plus, Lot C) et patience. Pour aller plus loin, il faudrait des bougies intrajour longues (or M5/H1 sur 10 ans ou plus), qu'aucune source publique gratuite n'a fournies ici.

# Avis pour Baptiste — 23/11/2026, après-midi (Lot C : « encaisser plus qu'on ne dépose », PRIORITES 23/11 11 h)

**Réponse courte : oui, on peut finir positif en argent encaissé, mais seulement avec une règle qui gagne déjà (la cassure calme d'Astra ou les rebonds d'indices). Les retraits et la martingale ne créent aucun gain : sur un jeu sans avantage, tout finit à zéro ou en perte. Ils changent seulement la forme : plus de chances d'avoir déjà sorti de l'argent, mais plus de ruines. Robot v26 publié : poche virtuelle `encaisse_calme_opt` (aucun ordre).**

Critère : argent net encaissé = retraits − dépôts (recharges comprises), en fois le dépôt (1 = 500 €). Prudent = avantage ÷ 2. B1 = 08/2022-09/2024, B2 = 10/2024-11/2026. Banc `banc_lotc.py`, contrat figé avant les résultats.

**1. Cassure après séance très calme (Astra), rejeu réel, sans retrait**

| Bloc | 1 % par panier | 12 % (chiffre d'Astra) | ×2 après perte, 1 % | ×2 après perte, 12 % |
|---|---|---|---|---|
| 2022-2024 | +0,25 %/sem., pire baisse −25 % | ×0,71, pire baisse −98 % | −0,34 %/sem., −88 % | ruine |
| 2024-2026 | +0,41 %/sem., −12 % | ruine | +0,67 %/sem., −58 % | ruine |

Les +0,64 et +0,81 %/sem. d'Astra à 12 % ne se retrouvent pas : à 12 %, le compte est ruiné.

**2. `bt_or` en % du compte (rejeu réel)** — Astra, pyramide or à 1 % : +0,39 %/sem.

| Risque par panier | 0,5 % | 1 % | 2 % | 3 % |
|---|---|---|---|---|
| 2022-2024 | −0,03 %/sem. (−18 %) | −0,09 % (−34 %) | −0,34 % (−59 %) | −0,73 % (−75 %) |
| 2024-2026 | +0,66 %/sem. (−9 %) | +1,26 % (−17 %) | +2,29 % (−32 %) | +3,11 % (−45 %) |

**3. Martingale + retraits, 24 mois** (Monte-Carlo par semaines, 2 000 parcours ; net en dépôts)

| Montage | Prudent B1 / B2 : net moyen | P(net > 0) | 1 fois sur 10, pire que | Ruines moyennes | Sans avantage : net moyen |
|---|---|---|---|---|---|
| **Calme, 6 %, ×1,5 après perte, retrait au-dessus de 1,5 dépôt, 2 recharges (retenu)** | +1,6 / +1,5 | 59 / 64 % | −2,4 / −2,1 | 2,5 / 2,0 | +0,2 |
| Calme, même chose à mise fixe 6 % (témoin) | +0,2 / +0,4 | 44 / 52 % | −1,8 / −1,4 | 0,5 / 0,2 | −0,7 |
| Calme, mise fixe 12 % | +1,2 / +1,3 | 58 / 63 % | −2,4 / −1,9 | 2,1 / 1,4 | −0,2 |
| Rebonds d'indices, mise fixe 12 %, même retrait (le plus sûr) | +0,3 / +3,2 | 56 / 87 % | −1,0 / −0,2 | 0 / 0,2 | −0,6 |
| `bt_or`, 1 %, même retrait | −0,9 / −0,5 | 0 / 19 % | −1,0 | 0 | −0,9 |
| `bt_or`, 3 %, ×2 après perte | +0,3 / +2,4 | 44 / 64 % | −2,5 / −2,2 | 3,0 | 0,0 |

1. **Les retraits ne changent pas l'espérance.** Sans avantage, le résultat reste nul ou négatif pour toutes les règles. Quand la règle gagne, ils baissent même le total : `bt_or` à 3 % vaut 6,0 dépôts sans retrait, contre 1,2 à 3,7 avec. Ce qu'ils changent, c'est la part déjà en poche si le compte saute.
2. **La martingale n'exploite rien.** Après une perte, le panier suivant n'est pas meilleur (écarts sous 1 écart-type, de signe changeant). Elle joue juste plus gros : le montage retenu fait comme une mise fixe de 12 %.
3. **`bt_or` échoue** : il n'a rien gagné en 2022-2024, et aucune règle de retrait ne rattrape ça.
4. **Point 4 rempli** : 44 combinaisons sont positives en prudent sur les deux blocs, toutes sur la cassure calme ou les rebonds. Mais même la retenue perd de l'argent 4 fois sur 10 en 2 ans, et 1 fois sur 10 elle perd les 3 dépôts (≈ −1 200 €). Sur 6 mois, elle n'est positive que 1 fois sur 3.
5. **Robot v26** : `encaisse_calme_opt` est une poche virtuelle de 500 € qui rejoue chaque panier fermé de `gpt_pyramide_opt` avec ces règles (mise, retraits, recharges) et note l'argent net encaissé. Aucun ordre en plus, hors totaux, arrêt après 3 ruines ou 24 mois. Aucun argent réel sans ton accord sur ton PC.

# Avis pour Baptiste — 23/11/2026, fin de matinée (réponse d'Astra sur la détection de régime, PRIORITES 23/11 10 h 20)

**Réponse courte : aucune des 3 règles d'Astra ne bat le mélange fixe 50/50 selon le contrat. On arrête la recherche du détecteur de régime sur cet historique. Pas de variante `_opt`, robot inchangé (v25).** Le contrat a été figé et poussé avant tout calcul (commit 11f55ce, docstring de `banc_astra.py`).

Or du courtier M5/M15, 08/2025 → 11/2026 (328 jours), spread réel. Familles du labo : tendance (`elan_m15` + `cassure_m15`) et retour (`fcassure_m5` + `contre_exces_m5`), sans la pause au calme. 1 R = budget de risque d'une entrée. 50/50 = moitié du budget à chaque famille. Témoins : 50/50 **−175 R** ; tendance seule **−5 R** ; retour seul −345 R.

| Essai | Ce qui se passe | Gain contre le 50/50 (spread réel / doublé) | Par décision changée | Placebo | Verdict |
|---|---|---|---|---|---|
| 1. Oracle horaire (meilleur choix connu après coup) | Borne haute +4 632 R (+0,71 R par heure) ; les 10 meilleures heures = 4 % | — | — | Heures mélangées au hasard : +4 622 R (même chose) | la borne ne mesure que le bruit |
| 2. Veto de coût (A/c < 4) | Ne se déclenche jamais : l'heure d'or fait en médiane 51 fois le coût (10 % des heures : 32 fois) | 0 / 0 | — | — | ne tient pas (sans objet sur l'or) |
| 3. Prolongement après retournement | Tendance 1 055 h, retour 892 h ; 1er signal vers 12 h (Paris), 13 % des séances après 18 h | **+89 R** / +92 R | +0,054 R (seuil 0,05) | p 0,13 | **indéterminé** (IC 95 % corrigé : borne basse −0,15 R/jour) |
| 4. Tenue du prix après annonce (CPI, emploi) | 24 annonces : 14 « tendance », 0 « retour », 10 sans signal | −9 R | −0,66 R | 34 faux événements : p 0,51 | ne tient pas |
| Test SPA de Hansen (3 règles contre 50/50) | | | | | p = 0,53 |

1. **Oracle horaire** : choisir après coup, chaque heure, la bonne famille rapporterait +4 632 R sur 15 mois. Mais en mélangeant les heures au hasard, on trouve exactement la même chose (+4 622 R). Cette borne ne dit donc rien d'une structure exploitable. Ce contrôle a été ajouté après le premier lancement ; le seuil du contrat (+0,05 R par heure) était trop facile à dépasser. Contrôle sur 4 ans d'or H1 : même tableau (+2 345 R de borne haute, dont +507 en 2022-24 et +1 838 en 2024-26).
2. **Veto de coût** : sur l'or, une heure parcourt toujours bien plus que le coût d'un aller-retour (médiane ×51 ; jamais sous ×4, ni en M5 sur 15 mois, ni en H1 sur 4 ans). Le filtre ne suspend aucune heure ; il serait utile seulement sur un marché beaucoup plus cher à trader.
3. **Prolongement** : c'est le seul qui gagne (+89 R contre le 50/50, +92 R avec un spread doublé, pire baisse −137 R contre −189). Mais il ne bat pas son placebo (p 0,13), l'intervalle de confiance contient 0, et surtout **« tendance seule » fait mieux sans aucun détecteur** (+170 R contre le 50/50). Son gain vient surtout de couper souvent la famille retour, qui perd. Retard en argent : 441 alertes ; +64 R déjà passés au moment de l'alerte contre +58 R encore accessibles. Il arrive donc en moyenne à mi-parcours.
4. **Annonces** : 14 signaux « le prix tient → tendance » ; le trade direct de 15 h 45 à 16 h 30 fait en moyenne −0,005 ATR (7 gagnants sur 14), pas mieux que de faux événements (−0,016 ATR, p 0,51). Il n'y a jamais eu de signal « retour ». Essai exploratoire : trop peu d'événements.
5. **Décision** (règle d'Astra appliquée) : aucun mécanisme ne bat le mélange fixe selon le contrat, donc on arrête la recherche du détecteur sur cet historique. Le résultat utile est ailleurs : sur ces 15 mois, la famille retour (sans la pause au calme) perd −345 R, et c'est elle qu'il faudrait revoir, pas l'aiguillage.

# Avis pour Baptiste — 23/11/2026 (réponse de GPT Astra, tour 2 : ses 6 points testés)

**Réponse courte : GPT a raison sur la taille (1 % par panier au plus, pas 12 %), et le compte cent est faisable. Mais aucune de ses 3 améliorations ne tient : le filtre « séance calme » n'est pas assez net, la diversification n'aide pas, l'interrupteur de pyramide non plus. Robot inchangé (v25).**

**1. Risque par panier — chance de passer à −30 % sous le sommet en 24 mois** (mesuré / prudent / nul ; Monte-Carlo par semaines entières, risque compté avec les 2 renforts, le glissement et les swaps)

| Risque par panier | Or, 4 ans | Or, M15 | Or + Nasdaq + S&P + EUR/USD |
|---|---|---|---|
| 0,5 % | 0 / 0 / 0 % | 0 / 0 / 0 % | 0,4 / 6 / 27 % |
| **1 %** | 0,1 / **2** / 12 % | 0 / **0,7** / 9 % | 24 / 60 / 87 % |
| 2 % | 13 / 41 / 72 % | 4 / 27 / 65 % | 93 / 99 / 100 % |
| 3 % | 49 / 81 / 95 % | 25 / 67 / 92 % | 100 % |
| 12 % (version GPT) | 100 % ; ruine 18 / 50 / 80 % | 100 % ; ruine 6 / 37 / 77 % | ruine 92 / 98 / 100 % |

**2. Compte cent** (rejeu historique, or 4 ans ; signal ignoré si le lot minimum dépasse le budget)

| Départ | 0,5 % | 1 % | 2 % | 3 % |
|---|---|---|---|---|
| 100 € | 12 % ignorés, ×1,29, pire baisse −12 % | 1,4 % ignorés, ×1,65, −24 % | 0 ignoré, ×2,90, −44 % | 0, ×4,59, −59 % |
| 500 € | 0 ignoré | 0 | 0 | 0 |

**3. Filtre placebo « séance calme / inside day »** (1 000 tirages au hasard, même nombre de séances par mois, même sens, même volatilité)

| Jeu | R total réel | Placebo (médiane) | p | Vaut ? |
|---|---|---|---|---|
| Or 4 ans | +82,5 | +25,4 | 0,042 | oui |
| Or M15 | +48,5 | +20,7 | 0,119 | non |
| Chaque moitié de 2 ans | +33 / +49 | +3 / +22 | 0,10 / 0,12 | non |

**4. Diversification à risque global constant** (période commune 08/2025-11/2026 ; jours où au moins 2 marchés perdent ensemble)

| Mécanique | Portefeuille | Total | Temps sous le sommet | Perte des jours communs (or seul ces jours-là) | Aide ? |
|---|---|---|---|---|---|
| Règle GPT | or seul | +29,5 R | 73 % | — | — |
| Règle GPT | + S&P + EUR/USD | +24,8 R | 79 % | −11,7 (−8,3) | non |
| `bt_or` | or seul | +122 R | 88 % | — | — |
| `bt_or` | + Nasdaq + EUR/USD | +42 R | 89 % | −81 (−46) | non |

**5. Interrupteur de pyramide** (renforts coupés si les 20 derniers paniers montrent qu'ils ont coûté)

| Jeu | Renforts − sans renforts | Toujours sans | Toujours avec | Interrupteur |
|---|---|---|---|---|
| Règle GPT, or 2022-2024 | −1,7 R | +34,8 | +33,1 | **+42,4** |
| Règle GPT, or 2024-2026 | +11,8 R | +37,6 | **+49,4** | +48,0 |
| Règle GPT, or M15 | +12,3 R | +36,3 | **+48,5** | +41,6 |
| `bt_or`, or 2024-2026 | +107,6 R | +46,6 | **+154,2** | +122,2 |

**6. Sens tiré au sort pour `bt_or`** (2 000 tirages, 3 positions) : 4 ans moyenne +108 R (5 % des tirages sous +63, 5 % au-dessus de +151) ; `bt_or` réel +153 R (mieux que 96 % des tirages) mais −1 R en 2022-2024 (mieux que 12 % seulement) ; « toujours acheteur » +244 R, mieux que tous les tirages.

1. Taille : à 12 % par panier, la baisse de −30 % est certaine et la ruine en 2 ans va de 18 à 50 % ; **1 % par panier** est le maximum qui garde moins de 10 % de chances de −30 % en 2 ans (prudent), et seulement 0,5 % par marché si on joue 4 marchés en même temps.
2. Compte cent : 500 € suffisent toujours ; avec 100 €, à 1 % par panier, 1,4 % des signaux sont ignorés (lot minimum trop gros) et le résultat passe de ×1,83 à ×1,65 sur 4 ans.
3. Le filtre « séance calme » fait 3 fois mieux qu'un tirage au hasard en moyenne, mais il ne bat clairement le hasard que sur 4 ans (p 0,04), pas sur 2 ans ni en M15 : pas assez net pour être sûr.
4. Diversifier ne protège pas les jours où tout perd ensemble : avec les autres marchés, ces jours-là coûtent plus que l'or seul, et `bt_or` perd les deux tiers de sa croissance.
5. L'interrupteur de pyramide aide seulement quand l'or fait du surplace (2022-2024) ; pendant la hausse il coûte, donc « toujours renforcer » reste meilleur. Conseil : règle de GPT à 1 % par panier au plus si un jour elle passe en réel, or seul, renforts toujours actifs.

# Avis pour Baptiste — 23/11/2026 (Lot B : deviner le type de marché en direct, 7 pistes, PRIORITES 23/11)

**Réponse courte : aucune des 7 pistes ne devine le type de marché mieux que « tout laisser en marche ». Pas de variante `_regime_opt`, robot inchangé (v25, celle du Lot A).** Trois pistes (3, 5, 6) semblaient passer, mais seulement en grossissant les familles d'indices souvent sans position ; à risque égal, l'écart disparaît (meilleur p corrigé 0,26 ; Holm entre les 7 pistes inutile, aucune sous 0,05).

Socle commun `regime_socle.py` : 6 familles qui tournent depuis 08/2022 (`bt_or` en H1, cassure et retour de fourchette or H1, `repli_ind`, `rebond_nas`, tendance 50/200 S&P). Chaque jour, un poids de 0 à 2 par famille, décidé avec ce qui est connu avant le jour ; walk-forward 6 mois / 1 mois ; spread réel puis doublé ; reality check de White sur toute la grille. Unité u = 1 écart-type journalier d'une famille. **Correction en cours de route** : comparer « à exposition égale » (somme des poids) grossissait à tort les familles souvent sans position (un témoin fixe « indices seuls » passait le critère avec +761 u). Chaque piste est donc aussi jugée **à risque égal** (volatilité mesurée sur les 6 mois d'avant), et doit passer les deux mesures.

Hors échantillon, spread réel. Références : tout en marche **+87 u (2022-24) / +324 u (2024-26)** ; suivre ce qui marche sur 5 jours −96 / +34 (exposition égale), −53 / +121 (risque égal).

| Piste | Banc (réglages) | Exposition égale : 2022-24 / 2024-26 (tout : 87 / 324) | Risque égal : 2022-24 / 2024-26 (tout : 87 / 324) | p corrigé contre « tout » : expo / risque | Spread doublé, 2024-26 risque égal (tout 296) | Verdict |
|---|---|---|---|---|---|---|
| 1. Modèle de régime caché (HMM 2-3 états, hystérésis) | `banc_regime_p1.py` (36) | 128 / 348 | 77 / 250 | 0,091 / 0,887 | 227 | ne tient pas |
| 2. Mesures tendance/bruit (Kaufman, Hurst, ratio de variance, ADX, VWAP…) | `banc_regime_p2.py` (30) | 37 / 271 | 51 / 253 | 0,985 / 0,999 | 229 | ne tient pas |
| 3. Méta-étiquetage (prendre ou non chaque signal, purge + embargo) | `banc_regime_p3.py` (16) | 167 / 549 | 93 / 348 | 0,004 / **0,261** | 336 | ne tient pas (faux positif à exposition égale) |
| 4. Bandit (Hedge, Exp3, Thompson, plancher) | `banc_regime_p4.py` (28) | 90 / 316 | 75 / 297 | 0,085 / 0,808 | 275 | ne tient pas |
| 5. Régime commun or / indices / dollar / taux (VIX, taux réel, pente, ACP glissante) | `banc_regime_p5.py` (26) | 100 / 448 | **30** / 376 | 0,038 / **0,540** | 368 | ne tient pas (faux positif à exposition égale) |
| 6. Infos de début de journée (VIX, volatilité implicite de l'or, annonces, écart d'ouverture, COT) | `banc_regime_p6.py` (21) | 72 / 464 | 69 / 329 | 0,012 / **0,625** | 315 | ne tient pas (perd en 2022-24) |
| 7. Sortie qui s'adapte (stop resserré quand l'efficacité chute…) | `banc_regime_p7.py` (24) | 126 / 298 | — (perd déjà en 2024-26) | 0,476 / — | 252 (expo) | ne tient pas |

Piste 6 (informations de début de journée) :
1. Règles à seuil ou poids appris par case : VIX au-dessus de 20 ou en forte hausse, volatilité implicite de l'or (GVZ) contre sa médiane, jour d'annonce (emploi, inflation, Fed), grand écart d'ouverture la veille, COT extrême.
2. Le réglage le plus choisi est « VIX > 20 → indices en rachat ×2, tendance S&P coupée » ; il perd déjà en 2022-24 (+72 u contre +87).
3. À risque égal : +69 / +329 u contre +87 / +324 ; t −0,32 ; p corrigé 0,63.
4. Annonces, GVZ, écart d'ouverture et COT ne donnent aucun réglage stable ; le grand écart d'ouverture n'arrive que 3 % des jours.
5. Limite : le socle décide le poids à minuit, donc l'écart d'ouverture du jour même n'est pas testé (seulement celui de la veille).

Piste 5 (régime commun des marchés) :
1. L'état commun connu le matin (S&P en hausse et VIX bas ou non, tendance de l'or 20/60 jours, dollar et taux réel, volatilité, ACP glissante sur 16 grandeurs) donne les poids, fixés à la main ou appris par état sur le passé.
2. À exposition égale, il semblait passer (+100 / +448 u contre +87 / +324, p 0,038), mais pour la même raison que la piste 3 : les règles « 2 ou 0 » grossissent des familles souvent sans position.
3. À risque égal, il fait +30 u contre +87 en 2022-24 et +376 contre +324 en 2024-26 ; p corrigé 0,54 : pas de différence réelle.
4. Le réglage choisi change presque chaque trimestre : l'état des marchés ne dit pas de façon stable quelle famille gagnera le mois suivant.
5. Contrôle : retarder toutes les données d'un ou quatre jours de plus ne change rien (pas de fuite) ; le dollar FRED, publié chaque semaine, est pris avec 10 jours de retard.

Piste 3 (méta-étiquetage) — la seule qui passait d'abord :
1. Un classifieur par famille, réentraîné chaque mois sur le passé purgé, dit chaque jour s'il faut prendre les signaux (volatilité de l'or, efficacité, VIX, S&P, gain récent de la famille).
2. À exposition égale, il semblait gagner beaucoup (+167 / +549 u contre +87 / +324, p 0,004) ; mais il coupe surtout l'or (`bt_or` presque toujours à 0) et garde `repli_ind` et `rebond_nas`, qui sont souvent sans position et donc grossis par la mise à exposition égale.
3. À risque égal, il reste à peine devant : +93 / +348 u contre +87 / +324, t 0,27, p corrigé 0,26 ; son rapport gain/risque est même un peu moins bon (1,40 contre 1,47 par an).
4. À l'intérieur d'une famille, le tri ne sert presque à rien : les signaux pris gagnent aussi souvent que ceux écartés (cassure or 50 % contre 48 %).
5. Il coupe `bt_or` parce que l'étiquette « trade gagnant » punit une stratégie qui gagne rarement mais gros ; c'est le piège connu du méta-étiquetage.

Piste 1 (modèle de régime caché) :
1. Un modèle à 2 ou 3 états, réestimé chaque mois sur le passé, met les familles de tendance de l'or ×2 en régime « agité », et les familles de retour ×2 au calme.
2. À exposition égale, il battait « tout en marche » sur les deux périodes (+128 / +348 u contre +87 / +324), mais avec p 0,091.
3. À risque égal, il perd : +77 / +250 u ; p corrigé 0,89.
4. Il sépare surtout les journées agitées des calmes, pas la tendance du va-et-vient, et le sens de l'effet s'est inversé pendant presque un an (06/2023-04/2024).
5. Verdict : ne tient pas.

Piste 7 (sortie qui s'adapte toute seule) :
1. On change la sortie de `bt_or` et de la cassure or : stop resserré de moitié quand l'efficacité de Kaufman passe sous 0,25, sortie après 12 h sans progrès, moitié encaissée à +1 ATR.
2. En 2022-24 (or heurté), le stop resserré aide (+126 u contre +87), mais en 2024-26 (forte tendance) il fait moins bien (+298 contre +324 ; +87 contre +99 sur la période réservée).
3. La sortie au temps et l'objectif partiel coupent les grands paniers gagnants, qui font l'essentiel du gain de `bt_or`.
4. Contrôle sur l'or M5 (06/2025-11/2026) : `bt_or` d'origine +114 R ; avec stop resserré +43 R (2,6 fois plus de paniers) ; les 12 variantes font toutes moins bien.
5. p corrigé 0,476 ; au spread doublé, elle perd aussi en 2024-26 (+252 contre +296 u).

Piste 2 (mesures tendance / bruit) :
1. Six mesures sur l'or H1 et quatre sur les indices, lissées et combinées, donnent les poids.
2. Hors échantillon, c'est nettement moins bien que tout laisser en marche, dans les deux mesures (risque égal : +51 / +253 u contre +87 / +324).
3. Les mesures ne s'accordent pas entre elles, et le « régime » d'hier ne se prolonge pas assez le lendemain ; le réglage choisi change presque chaque trimestre.
4. Au spread doublé, même écart ; p corrigé 0,985 à 0,999.
5. Ne tient pas.

Piste 4 (bandit) :
1. Le réglage choisi est presque toujours Exp3 lent, avec des poids proches de « tout en marche » : +90 / +316 u à exposition égale, +75 / +297 à risque égal.
2. Les versions qui réagissent vite retombent dans le défaut de « suivre 5 jours ».
3. p corrigé 0,085 (exposition égale) et 0,81 (risque égal) contre « tout en marche ».
4. Au spread doublé, même constat.
5. Sur ces familles, le gain récent ne prédit pas le gain suivant.

# Avis pour Baptiste — 23/11/2026 (Lot A : la pyramide sur nos autres stratégies)

**Réponse courte : ajouter des renforts n'améliore aucune de nos autres stratégies. Une seule chose tient, déjà connue : l'or « toujours acheteur » avec la pyramide de `bt_or`. Il est sur la démo en `achat_or_pyr_opt` (robot v25, hors totaux, essais OK).**

Total à risque égal (en points de base), sans renforts / renforts « gagnants » de GPT / pyramide `bt_or` :

| Stratégie | 2022-2024 | 2024-2026 | Hors échantillon : choix contre sans renforts | Verdict |
|---|---|---|---|---|
| repli_ind (indices) | 1 024 / 1 024 / 811 | 6 093 / 6 093 / 4 303 | 7 726 contre 7 784 | non |
| rebond_nas, rebond_sp | identiques (trade d'un jour) | identiques | identique | non |
| fomc_dax | 1 258 / 1 258 / 798 | 25 / 25 / 5 | 528 contre 539 | non |
| elan_m15 | 1 459 / 1 382 / 716 | 50 / 81 / −339 | 411 contre 2 417 | non |
| cassure_m15 | 13 / −122 / 169 | 1 430 / 1 051 / −86 | 1 239 contre 1 848 | non |
| exces_m5 | 805 / 754 / 746 | 658 / 686 / 692 | 1 287 contre 1 256 | non |
| retour_court_ar | −3 852 / −4 011 / −3 949 | −2 361 / −2 509 / −2 481 | −6 616 contre −5 575 | non |
| **or toujours acheteur** | 3 032 / 2 157 / **3 701** | 3 702 / 4 206 / **9 349** | **10 940 contre 5 840** | **tient (pyramide)** |

1. Sur les indices (repli, rebonds, FOMC), les renforts ne servent à rien ou coûtent : ces trades sont courts et leur gain vient du rebond lui-même, pas d'une tendance qui s'étire.
2. Sur les règles courtes de l'or (elan, cassure, excès, retour), les renforts n'aident pas non plus ; elan_m15 perd même beaucoup hors échantillon (411 contre 2 417).
3. Seul l'or « toujours acheteur » gagne vraiment à la pyramide (choisie 13 fois sur 14 en hors échantillon, test de White p 0,001), mais c'est la même mécanique que `bt_or` avec le sens toujours à l'achat : un pari sur la hausse de l'or.
4. Sur la démo : `achat_or_pyr_opt` = `bt_or` en achat seulement, 0,01 lot, 3 positions, mêmes heures et même stop suiveur ; règle d'arrêt de `bt_or` (−20 R ou moyenne < −0,3 R après 40 paniers), écrite avant.
5. Limites : rebond_nas / rebond_sp ne tiennent qu'une bougie journalière (aucun renfort possible), fomc_dax et la tendance 50/200 du S&P ont trop peu de trades (37 et 3) pour juger.

# Avis pour Baptiste — 23/11/2026 (règle « renforts gagnants » de GPT Astra, sur l'or et sur les autres marchés)

**Réponse courte : la règle de GPT gagne un peu sur l'or, mais moins que `bt_or` sur les 2 dernières années, et ses +3,21 %/semaine ne se retrouvent pas avec les vrais prix du courtier (−3,25 %/semaine sur la même fenêtre). À 12 % de risque par panier, elle ruine le compte une fois sur deux à trois. Elle tourne sur la démo pour les données : `gpt_pyramide_opt`, robot v24 (hors totaux, 0,02 lot, arrêt à −15 R).**

| Test (version A : laisser courir) | Paniers | R par panier | Total | Contre `bt_or` au même risque | Ce qu'il faut retenir |
|---|---|---|---|---|---|
| Or 2022-2024 (H1) | 122 | +0,28 | +34 R | **+49 contre +1 R** | meilleure que `bt_or` quand l'or ne monte pas franchement |
| Or 2024-2026 (H1) | 97 | +0,51 | +49 R | +68 contre **+154 R** | nettement moins bien pendant la hausse |
| Or M15 10/2024-11/2026 | 97 | +0,50 | +49 R | +72 contre **+148 R** | même chose ; 2026 T3 et T4 négatifs |
| Fenêtre de GPT 08/06-25/09/2026 | 9 (2 gagnants) | — | −3,9 R | GPT : 7 paniers, +3,21 %/sem. | **−3,25 %/semaine**, pire baisse −46 % à 12 % de risque |
| Ruine 24 mois, 100 €, 12 % par panier (4 ans) | | | | | mesuré 43 % ; prudent 70 % |
| Ruine 24 mois, 100 €, 3 % / 2 % par panier (4 ans) | | | | | prudent 2 % / 0 % ; compte médian ×1,3 / ×1,25 |
| Autres marchés (12 essayés) | 59-135 par marché | | | corrélation mensuelle avec `bt_or` : −0,3 à +0,3 | Nasdaq, S&P, EUR/USD, pétrole « ajoutent » mais sur trop peu de paniers (p 0,33) |
| Portefeuille multi-marchés (parité de risque) | | | | bat `bt_or` dans 1 cas sur 4 | **ne tient pas** |

1. Sur l'or, la règle de GPT est positive dans les deux périodes (+0,28 et +0,51 R par panier, test de White p 0,03), et sans lien avec `bt_or` (corrélation mensuelle 0,04) : c'est une vraie pièce différente, pas une copie.
2. Mais elle fait 2 fois moins que `bt_or` sur 2024-2026 à risque égal, et la fenêtre que GPT montrait (+3,21 %/semaine) donne −3,25 %/semaine avec les vrais prix : 9 paniers et non 7, dont 2 gagnants.
3. À 12 % du compte par panier, c'est un pari : pire baisse de −83 à −99 %, ruine en 2 ans 43 % si l'avantage est vrai, 70 % s'il est moitié moindre. À 2-3 % par panier la ruine disparaît presque, pour un compte médian ×1,3 en 2 ans (prudent).
4. Ailleurs que sur l'or, la mécanique `bt_or` perd presque partout (S&P, Dow, EUR/USD, ETH, DAX, pétrole) ; la règle de GPT est positive sur 4 marchés peu liés à l'or, mais sur 60 paniers environ chacun et sans preuve (p 0,33). Le portefeuille multi-marchés ne bat pas `bt_or` seul.
5. Mon avis : la garder en données sur la démo (v24) à côté de `bt_or`, car elle gagne quand l'or fait du surplace ; ne jamais la jouer à 12 % ; la regarder à nouveau après 30 paniers réels (règle d'arrêt : −15 R ou moyenne < −0,3 R).

# Avis pour Baptiste — 22/11/2026, soir (« bt_or doit mieux entrer en position », PRIORITES 22/11)

**Pont revenu lundi 23/11 vers 7 h (Paris) ; robot v23 (`pari_tendance_opt`) installé à 7 h 01**, positions reprises, aucune fermée ; une erreur isolée à 7 h 02 (Windows refuse l'accès à un fichier, déjà vue), sans suite.

**Réponse courte : aucune des 5 pistes ne fait mieux entrer `bt_or`. Pas de `bt_or_entree_opt`, robot inchangé (v23).** Toutes trient des périodes ou multiplient les paniers ; aucune ne rend l'entrée plus juste, et aucune ne bat hors échantillon la référence « toujours acheteur + pyramide ».

Hors échantillon (walk-forward), à risque égal, sur les mêmes mois :

| Piste | Banc (essais) | 4 ans H1 : choisi / `bt_or` / toujours acheteur + pyramide | 17 mois M5 : choisi / `bt_or` / toujours acheteur | Écart défavorable médian (`bt_or` 0,51 R) | Bat le hasard en 2022-2024 ? | Verdict |
|---|---|---|---|---|---|---|
| 1-2. Repli dans la tendance, cassure | `banc_entree_moment.py` (20) | +246 / +179 / **+320** R | +43 / **+63** / +30 R | 0,42-0,50 | non (sauf 1 réglage) | ne tient pas |
| 3-4. Fond journalier, volatilité, heure | `banc_entree_filtres.py` (17) | +242 / +179 / **+320** R | **+91** / +63 / +30 R | 0,49-0,52 | seulement les versions « acheteur » | ne tient pas |
| 5. Stop initial plus serré (même risque en $) | `banc_entree_stop.py` (29) | **+339** / +179 / +320 R | +28 / **+63** / +30 R | 0,51-0,56 | non | ne tient pas |

1. Attendre un repli de 0,25 ATR donne de meilleurs paniers (+0,29 R par panier au lieu de +0,16) mais 2 fois moins nombreux ; l'écart défavorable médian ne baisse presque pas (0,47 contre 0,51 R) et un panier sur deux touche toujours son stop de départ.
2. Les filtres de fond, de volatilité et d'heure choisissent des moments, pas de meilleures entrées ; le meilleur sur 4 ans est « acheter seulement quand l'or est au-dessus de sa moyenne 50 jours » (+452 R à risque égal contre +425 pour l'achat permanent), une différence trop petite pour compter.
3. Un stop plus serré ne fait pas monter le gain par R : le spread pèse 2 à 2,5 fois plus et le stop est touché 6 fois plus souvent ; le beau chiffre sur 4 ans (+339 R) vient en partie des grandes bougies d'une heure et ne se retrouve pas en M5 (+28 R contre +63 pour `bt_or`).
4. Sur 2022-2024, quand l'or ne montait pas franchement, aucune entrée qui garde le sens « prix contre moyenne de 2 jours » ne fait mieux qu'un sens tiré au sort : le problème de `bt_or` n'est pas le moment d'entrée mais le sens, qui ne vaut que dans une forte tendance.
5. Seule idée qui reste debout : sur 4 ans, l'achat permanent avec pyramide fait mieux que `bt_or` (+320 contre +179 R hors échantillon), mais il perd sur les 17 derniers mois (+30 contre +63 R) et c'est un pari pur sur la hausse de l'or ; je ne le mets pas sur la démo sans ta décision.

# Avis pour Baptiste — 22/11/2026 (contre-expertise externe : 3 travaux, PRIORITES 22/11)

**Réponse courte : l'expert a raison sur l'essentiel.** Le plan −30 % fait environ +1,6 % par mois en prudent (pas +0,3 %), mais seulement grâce au levier ; `bt_or` gagne surtout par la pyramide et la hausse de l'or, pas par un vrai signal de sens ; le momentum de fin de séance ne tient pas. **Robot inchangé (v23), aucune nouvelle variante.**

| Travail | Banc | Résultat principal | Verdict |
|---|---|---|---|
| 1. Réconcilier le plan −30 % | `banc_reconcilie.py` | Mêmes réglages dans les deux bancs (levier 7,5). Prudent : mois typique +0,3 %, moyenne des mois +2,7 %, **rythme du compte sur 12 mois +1,6 %** (compte médian ×1,21) ; 27 % de chances d'une année en perte ; 48 % de mois négatifs | écart = définition, pas erreur |
| 2. Décomposer `bt_or` | `banc_decompose_bt.py` | 4 ans (H1) : `bt_or` +153 R ; sans renforcements +58 R ; sens au hasard +108 R ; **toujours acheteur +244 R** (pire baisse −25 contre −40). 2022-2024 : `bt_or` −1 R | gain = ~½ pyramide + hausse de l'or ; le signal ne bat pas l'achat simple |
| 3. Fin de séance S&P / Nasdaq / Dow | `banc_fin_seance.py` | 12 derniers mois réservés : S&P −4,0 bp par jour, Nasdaq −3,7, Dow −6,1 ; 4 mois positifs sur 13 ; −236 bp pendant les 6 mois négatifs de `bt_or` (repli d'indices : +609 bp) | **ne tient pas** (White p 0,81) |

1. Plan −30 % : la bonne mesure pour décider est le rythme du compte sur 12 mois (+1,6 % par mois en prudent, +4,3 % si l'avantage mesuré est vrai), toujours avec ses deux risques : 27 % d'années en perte et la moitié des mois négatifs. Le « +0,3 % » est le mois typique, pas ce que rapporte l'année.
2. Sans levier, la note de l'expert se retrouve à peu près : +0,4 à +0,7 % par mois selon la taille donnée à `bt_or` (+0,50 % par mois et −7,5 % de pire baisse dans la version la plus proche, contre +0,40 % et −5,4 % chez lui).
3. `bt_or` : environ la moitié du gain vient des renforcements ; le signal « prix contre moyenne de 2 jours » bat un sens tiré au sort (p 0,04 sur 4 ans), mais fait 90 R de moins que d'acheter tout le temps et rien du tout en 2022-2024, quand l'or ne montait pas franchement.
4. Conséquence pratique : `bt_or` est surtout un pari sur la hausse de l'or avec une pyramide ; si l'or fait du surplace ou baisse longtemps, il faut s'attendre à ce qu'il ne gagne plus.
5. Fin de séance : la règle publiée ne marche ni sur l'apprentissage (−0,7 bp) ni sur les 12 mois réservés ; elle perd pendant les mauvais mois de `bt_or`, alors que le repli d'indices les compense. Rien à mettre sur la démo.

# Avis pour Baptiste — 21/11/2026, fin d'après-midi (poche pari tendance, PRIORITES 21/11 15 h 20)

**Réponse courte : le meilleur montage est `bt_or` avec une petite mise (3 % du compte par R) et un objectif ×5. Il est sur la démo en variante `pari_tendance_opt` (v23, compte virtuel séparé, hors totaux).** Viser gros en misant gros ne marche pas : plus de mise donne surtout plus de ruine.

Poche de 100 € (compte cent), 24 mois, Monte-Carlo sur les vrais paniers (`banc_pari_tendance.py`). « Prudent » = avantage divisé par 2 ; c'est la colonne à regarder.

| Montage | ×objectif atteint : mesuré 18 mois / mesuré 4 ans / prudent 4 ans / sans avantage | Ruine (sous 20 €) : mesuré 4 ans / prudent / sans avantage | Durée médiane (prudent) | Semaine 16-20/11 |
|---|---|---|---|---|
| **`bt_or`, 3 %, ×5 (choisi)** | 94 % / 49 % / **23 %** / 8 % | 2 % / **11 %** / 36 % | 15 mois (66 % n'ont rien atteint en 24 mois) | 100 € → 140 € |
| `bt_or`, 3 %, ×3 | 98 % / 67 % / 39 % / 19 % | 2 % / 11 % / 35 % | 12 mois | 140 € |
| `bt_or`, 5 %, ×3 | 95 % / 70 % / 44 % / 24 % | 18 % / 45 % / 71 % | 8 mois | 166 € |
| `bt_or`, 10 %, ×3 | 69 % / 49 % / 34 % / 24 % | 51 % / 66 % / 76 % | 3 mois | 232 € |
| `bt_or_plus` (ajouts 1-2-3), 3 %, ×3 | 89 % / 61 % / 38 % / 23 % | 38 % / 61 % / 77 % | 4 mois | 219 € |
| `bt_or_plus`, 7,5 %, ×5 | 41 % / 27 % / 18 % / 12 % | 72 % / 82 % / 88 % | 1 mois | 397 € |
| Référence `pari_opt` (repli S&P + Russell), ×3 | prudent : 56 % en 5 ans | prudent : 39 % | ~17 mois | — |

1. Avec 3 % du compte par R, la poche a environ 1 chance sur 4 de faire ×5 en 2 ans si l'avantage n'est que la moitié de ce qu'on a mesuré, et 1 chance sur 9 d'être vidée ; le plus souvent (2 fois sur 3), elle n'a encore rien atteint au bout de 2 ans.
2. Monter la mise ne fait pas plus de ×3 ou ×5 : à 10 % par R, la ruine passe à 66 % (prudent) pour à peine 34 % de ×3.
3. `bt_or_plus` (ajouts 1-2-3) fait de très belles semaines (la semaine du 16/11 : 100 € → 397 € à 7,5 %), mais ses gros paniers perdants (jusqu'à −6,6 R) le ruinent une fois sur deux ou plus.
4. Sur la démo : `pari_tendance_opt` joue les paniers `bt_or` sur un compte virtuel de 11 600 $ (= 100 € en compte cent × 100), 3 % par R, encaisse et s'arrête à ×5 (58 000 $) ; s'arrête aussi si la poche passe sous 20 % ou si le cumul est négatif après 40 paniers (règle écrite avant).
5. Limites : le choix tombe sur la plus petite mise testée (3 %), une mise plus petite n'a pas été testée ; et c'est un pari, pas un placement. **Robot v23 : VERSION publiée, essais OK.**

# Avis pour Baptiste — 21/11/2026, soir (piste 2 : grilles et martingales sécurisées — LOT TERMINÉ, points 1 à 4)

**Réponse courte : rien ne tient. Pas de `grille_opt` sur la démo, robot inchangé (v22).** Les 10-20 % par mois des grilles viennent de mois positifs nombreux payés par des « sauts » rares qui effacent des mois, voire des années.

| Famille (or, sécurités : stop global, filtre de tendance, pause) | Réglages | Hors échantillon (walk-forward) M5 / H1 | Comparé à bt_or au même risque | p corrigé M5 / H1 | Verdict |
|---|---|---|---|---|---|
| 1. Grille contre le prix (×1 à ×2, cloche BlockFIFO) | 105 | −11,7 % / −14,7 % | bt_or +0,9 % / +3,4 % | 0,94 / 1,00 | **ne tient pas** |
| 2. Pyramide dans le sens du prix (×0,8 à ×2, cloche) | 105 | −43,5 % / +84,7 % | bt_or +149 % / +390 % | 0,10 / 0,29 | **ne tient pas** |
| 4a. Annonces US à fort levier | 72 × 4 | +24 % / −89 % | bt_or +341 % / +373 % | 0,10 / 0,07 | **ne tient pas** |
| 4b. Financement crypto | 34 | +3 % par an (≈ taux sans risque) | — | 0,46 | **pas d'avantage** |
| BlockFIFO réel (référence) | — | −6 269 $ en 5 jours (59 % de gagnants ; le 02/10 seul : −10 684 $) | — | — | — |

1. Pyramide : 29 réglages sur 105 font un peu mieux que bt_or sur tout l'historique (surtout ×1,2-1,3 ou ×0,8), mais rien ne se confirme hors échantillon ; ×2 est injouable sous 1 000 à 3 000 € (lot minimum).
2. Sauts (point 3) : la grille contre le prix en fait un tous les 1 à 5 mois sur 4 ans (−10 à −13 % chacun) ; la pyramide presque jamais, mais elle a de nombreuses grosses pertes « presque au maximum » (bt_or : 45 en 4 ans).
3. Mois positifs : jusqu'à 90-94 % avec la martingale ×2, qui perd pourtant 26 % en 4 ans ; bt_or n'a que 50-56 % de mois positifs mais gagne.
4. Ruine sur 24 mois, compte cent de 500 € : grille contre le prix 100 % (BlockFIFO rejoué) ; pyramide ×1,0 avec sécurités 3,4 %, bt_or 4,8 %, ×0,8 9,1 % (tout cela si la pire perte d'un panier vaut 5 % du compte ; à 3 % la ruine de bt_or tombe à 0,2 %).
5. Conseil : garder bt_or tel quel, avec une pire perte de panier d'environ 3 % du compte sur le compte cent, et ne pas relancer BlockFIFO ni de martingale, même « sécurisée ».


## Détail point 1

**Point 1 (grille / martingale contre le prix sur l'or, coefficient 1,0 à 2,0 et cloche BlockFIFO, avec stop global, filtre de tendance et pause) : ne tient pas.** (`banc_grille_coef.py`, 105 réglages, M5 17 mois, H1 4 ans, contrôle M1)

| Réglage | Gain par mois (médiane) M5 / H1 | Mois positifs M5 / H1 | Pire baisse M5 / H1 | « Sauts » (stop global) sur 4 ans | Ruine 24 mois, 500 € |
|---|---|---|---|---|---|
| BlockFIFO v25 rejoué (contrôle) | −17 % / −4 % | 18 % / 42 % | −94 % / −98 % | 47, un par mois environ, −12 % chacun | 100 % |
| BlockFIFO avec filtre et pause | −13 % / −1 % | 12 % / 46 % | −87 % / −86 % | 37 | 100 % |
| Pas 0,2 ATR, ×1,5, 10 paliers, stop −10 % (le moins mauvais) | +1,7 % / +1,8 % | 82 % / 79 % | −14 % / −36 % | 11 (un tous les 4,7 mois ; chacun efface 5,7 mois de gain) | 0 %, mais 64 % finissent sous la mise ; minimum 195 € pour poser le lot |
| Martingale ×2, 10 paliers, stop −10 % | +0,5 % / +0,5 % | 94 % / 90 % | −10 % / −32 % | 5 (un tous les 10 mois ; chacun efface 22 mois) ; total 4 ans −26 % | impossible sous 1 276 € (lot minimum) |

1. C'est exactement le piège : 90 % de mois positifs et pourtant −26 % sur 4 ans avec la martingale ×2, car un seul « saut » efface près de 2 ans de petits gains.
2. Le résultat d'une grille dépend surtout de l'ordre des prix à l'intérieur d'une bougie : en supposant le cas flatteur, la médiane des réglages fait +32 % (M5) ; avec l'ordre que confirment les bougies M1 et le réel, elle fait −33 % (M5) et −94 % (H1). Seuls 2 réglages sur 107 gagnent sur 4 ans.
3. Le simulateur retrouve le vrai stop de BlockFIFO : le 02/10/2026 à 18 h 53, 64 positions d'achat coupées pour −12 651 $ (réel : 18 h 57, 60 positions, −12 500 $ ; total réel −6 269 $, simulé −7 169 $).
4. Tests : walk-forward hors échantillon −11,7 % (M5) et −14,7 % (H1) contre +0,9 % et +3,4 % pour bt_or au même risque ; p corrigé 0,94 et 1,00 (105 essais).
5. Sur un compte cent de 100 €, presque aucune martingale n'est même posable (lot minimum trop gros pour le risque voulu). **Pas de `grille_opt` sur la démo pour la grille contre le prix.**



## Détail point 4

**Point 4 (annonces US à fort levier ; arbitrage du financement crypto) : rien ne tient.**

| Piste | Banc | Meilleur résultat honnête | Mois positifs | Pire baisse | Verdict |
|---|---|---|---|---|---|
| Annonces US, or, risque 10 % par annonce | `banc_annonces_levier.py` (72 réglages × 4 jeux) | walk-forward or M5 : +24 % sur 12 mois (bt_or au même risque : +341 %) ; or H1 4 ans : −89 % | 42 % (M5) | −33 % à −84 % | **ne tient pas** |
| Financement crypto (comptant acheté, perpétuel vendu) | `banc_financement.py` (34 réglages, BTC et ETH 2022-2026) | +3,0 % **par an** (+1,3 % de plus que les bons du Trésor) | 35 % (les autres mois : à plat) | −0,3 % | **pas d'avantage** (p corrigé 0,46) |

1. Annonces : aucun des 288 essais ne fait 10 % par mois en médiane ; le meilleur sur l'or fait +1,5 % par mois, avec un « saut » de −10 % du compte tous les 1,6 mois.
2. Sur 4 ans (H1), la même règle perd 89 % et ruine un compte cent sur 24 mois une fois sur trois (31 %).
3. Les fichiers du courtier ne montrent pas l'élargissement du spread aux annonces : les vrais coûts seraient encore pires.
4. Financement crypto : le taux payé est de +6,6 % par an sur BTC (+5,9 % sur ETH), mais après frais il reste environ 3 à 4,5 % par an, soit à peu près le taux sans risque, plus le risque d'une faillite de plateforme.
5. Ce montage est de toute façon impossible sur la démo MT5 (pas de vrai comptant ni de perpétuel) ; robot inchangé pour ce point.

# Avis pour Baptiste — 21/11/2026 (viser au moins +10 % par mois, PRIORITES 21/11)

**Réponse courte : +10 % par mois n'est pas atteignable de façon honnête avec ce qu'on a.** Rien de nouveau ne tient ; le seul bouton qui reste est la taille de la mise, et elle achète du rendement avec du risque d'arrêt.

1. **Plus de paniers `bt_or` : ne tient pas** (`banc_freq.py`, 22 réglages, M5 18 mois et H1 4 ans). Deux ou trois paniers par côté, une entrée toutes les heures, la reprise immédiate : c'est la même exposition en plus gros (corrélation 0,92 à 0,99 avec `bt_or`). À risque égal le gain ne bouge presque pas ; p corrigée 0,83 (M5) et 0,27 (H1) ; choisi en walk-forward, c'est moins bien que `bt_or` sur les deux jeux.
2. **Tendance sur d'autres actifs, en journalier, 14 marchés depuis 1970 à 2021 selon l'actif : ne tient pas** (`banc_tend_actifs.py`, 24 réglages). Aucun actif ne tient seul. Le portefeuille de tous fait +3,4 % par an pour une pire baisse de −30 % (0,3 % par mois), avec 51 % de mois négatifs. Le coût de portage (2 à 3 R par an) mange presque tout. Bitcoin et ether gagnent, mais pas plus que de simplement les acheter.
3. **Les montages (`banc_dix.py`, 5 000 tirages, 12 et 24 mois)** : pour faire 10 % par mois en rythme médian il faut 2,5 fois la mise du plan actuel (montage B), et ça ne marche que si l'avantage mesuré est entièrement vrai. Si l'avantage est moitié moindre : +2,7 % par mois, pire baisse de −60 % une fois sur dix, arrêt automatique 1 fois sur 3 en 24 mois.
4. **Le levier « pour 10 % » ne se retrouve pas d'une période à l'autre** : calculé sur 10/2024-11/2026 puis rejoué sur 08/2022-09/2024, il donne environ +2,3 % par mois. Les +13,8 % par mois du rejeu complet viennent de la hausse de l'or de 2024-2026 (`bt_or` : +1 R sur la première moitié, +154 R sur la seconde).
5. **Mon conseil** : rester au plan −30 % pour démarrer (A). Si tu acceptes plus de risque, le plan −50 % (C) est le meilleur compromis : +7,7 % par mois si tout est vrai, +2,4 % en prudent, arrêt 5 % sur 12 mois. La poche pari et `bt_or` seul coûtent beaucoup d'arrêts pour peu de gain. **Robot inchangé (v22), aucune nouvelle variante** : rien n'a passé la preuve. Attente réaliste : 2 à 3 % par mois.

**Montages, compte cent de 100 ou 500 €, 12 mois** (mesuré / prudent = avantage ÷ 2 / sans avantage ; arrêt automatique compris)

| Montage | Rythme médian par mois | Chance qu'un mois fasse ≥ +10 % | Chance de ≥ 10 % par mois en moyenne sur 12 mois | Mois négatifs | Pire baisse (1 cas sur 10) | Arrêt automatique, 12 mois | Arrêt, 24 mois |
|---|---|---|---|---|---|---|---|
| **A. Plan −30 % actuel** (mélange, arrêt à −34 %) | +4,4 % / +1,6 % / −1,4 % | 20 % / 14 % / 9 % | 9 % / 3 % / 1 % | 32 % / 48 % / 58 % | −19 % / −30 % / −35 % | 0 % / 4 % / 40 % | 0,2 % / 16 % / 79 % |
| B. Même mélange, mise × 2,5 (arrêt à −60 %) | **+10,0 %** / +2,7 % / −5,0 % | 42 % / 28 % / 16 % | 50 % / 19 % / 5 % | 33 % / 49 % / 53 % | −43 % / −60 % / −63 % | 0,2 % / 12 % / 60 % | 1 % / 34 % / 91 % |
| **C. Plan −50 %** (mise × 1,9, arrêt à −54 %) | +7,7 % / +2,4 % / −3,2 % | 36 % / 24 % / 15 % | 35 % / 12 % / 4 % | 33 % / 49 % / 57 % | −33 % / −49 % / −56 % | 0,1 % / 5 % / 45 % | 0,2 % / 20 % / 83 % |
| D. 90 % plan −30 % + 10 % poche pari | +8,2 % / +2,4 % / −2,0 % | 37 % / 29 % / 22 % | 40 % / 13 % / 4 % | 50 % / 59 % / 61 % | −48 % / −60 % / −62 % | 1 % / 12 % / 34 % | 5 % / 35 % / 72 % |
| E. 80 % + 20 % poche pari | +6,7 % / −1,9 % / −5,0 % | 31 % / 22 % / 16 % | 40 % / 15 % / 6 % | 48 % / 47 % / 44 % | −64 % / −65 % / −66 % | 39 % / 67 % / 81 % | 70 % / 92 % / 98 % |
| F. `bt_or` seul, mise maximale utile | +3,3 % / −2,2 % / −4,5 % | 33 % / 23 % / 16 % | 29 % / 13 % / 4 % | 38 % / 37 % / 34 % | −62 % / −62 % / −62 % | 49 % / 72 % / 88 % | 78 % / 94 % / 99 % |

- « Rythme médian » = ce que fait le compte sur 12 mois dans le cas médian, ramené à un mois. Le mois typique pris seul est plus bas (plan A : +2,8 % mesuré, +0,3 % prudent, comme le 18/11).
- Ruine (compte sous 20 % de la mise) : 0 % partout avec l'arrêt automatique, qui coupe avant. Finir sous la mise à 12 mois en prudent : 26 % (A), 33 % (B), 30 % (C), 52 % (E).
- Rejeu sur l'historique réel 08/2022-11/2026 (une seule trajectoire) : A fait une médiane de +1,9 % par mois (11 mois sur 52 à ≥ 10 %, 17 négatifs, pire baisse −17 %) ; B +4,1 % (pire baisse −41 %) ; C +3,2 % (−31 %) ; E et F touchent leur arrêt en 2023.
- Marge et lot : aucun montage ne dépasse 24 fois le capital hors poche ; le lot minimum cent passe à 100 € (écart d'arrondi 10 à 19 %) et à 500 € (moins de 10 %).

## Avis précédent — 18/11/2026, après-midi (règle de retrait avec intérêts composés, PRIORITES 18/11 14 h 15)

## VERDICT du test de la semaine 16-20/11 (DÉFINITIF, fenêtre close vendredi 23 h ; chiffres du samedi 0 h 10)

**Réponse courte : pas encore « un truc ».** La semaine finit positive (+384 $ en trades fermés), mais presque tout vient d'un seul panier `bt_or` (+760 $ vendredi). Le chemin a été très mauvais (−287 $ jeudi soir sur le compte simulé), et la sélection ne bat pas le témoin de façon significative. 1 critère tenu sur 4.

| Critère (fixé le 15/11) | Trades fermés seulement (base de la décision) | Avec le non encaissé (−71 $) | Tenu ? |
|---|---|---|---|
| 1. Total positif sur la semaine | +383,94 $ | +312,90 $ | **oui** |
| 2a. Jours agités positifs au total | +487,66 $ (4 jours) | — | oui |
| 2b. Jours calmes à moins de 10 $ de perte | mardi (seul jour calme) −103,72 $ | — | **non** |
| 2c. Information : part du meilleur jour | vendredi = 201 % du total (sans lui : −387 $) | — | — |
| 3. Bat le témoin de plus de 2 écarts types par trade | sélection +0,95 $ ± 1,99 (406 trades) contre témoin −0,08 $ ± 0,12 (1 259) : écart +1,02 $ pour 2 ET = 3,99 $ | — | **non** |
| 4. Plus bas du compte simulé de 100 $ au-dessus de 70 $ | plus bas −287,10 $ (jeudi soir) | fin de semaine 412,90 $ | **non** |

Compte simulé de 100 $, jour par jour (trades fermés) : lundi 69,01 $ (−30,99) · mardi −34,71 $ (−103,72) · mercredi 9,82 $ (+44,53) · jeudi −287,10 $ (−296,92) · vendredi 483,94 $ (+771,04).

**Pourquoi ça a lâché** : les règles de tendance M15 (`elan_m15`, `cassure_m15`) et `repli_ind` ont perdu gros lundi-jeudi (journées d'aller-retour) ; `bt_or` a tout rattrapé vendredi en un seul panier. Les variantes calme (+110 $) et les jumeaux de `bt_or` (`bt_or_plus_opt` +2 313 $, `bt_or_serre_opt` +516 $, hors test) confirment surtout que le gain de la semaine, c'est la mécanique `bt_or` sur une tendance de l'or. À confirmer sur 2 à 3 semaines de plus avant toute taille réelle, comme prévu ; pas de signal sérieux au sens des 4 critères.


1. **Règle simple conseillée : quand le compte a doublé, retire ta mise de départ, puis laisse tourner** (règle b). Avec 100 € : retirer 100 € quand le compte atteint 200 € ; avec 500 € : retirer 500 € à 1 000 €.
2. **Ce que ça coûte** (`banc_retrait.py`, plan à −30 %, 5 000 tirages) : rien si l'avantage est moitié moindre que mesuré (total à 24 mois : 1,58 fois la mise, contre 1,57 sans retrait). Si l'avantage est celui mesuré, on laisse 13 % du total (2,62 fois la mise contre 3,00).
3. **Ce que ça apporte** : une fois la mise retirée, tu ne peux plus perdre ton argent. Chance d'y arriver en 24 mois : 82 % (mesuré), 39 % (prudent), 14 % si l'avantage est nul. En 12 mois : 34 %, 17 %, 7 %.
4. **Aucune règle de retrait ne protège vraiment** : la chance de finir sous la mise (retraits comptés) reste la même pour toutes les règles, 16 % à 24 mois en prudent et 59 à 64 % si l'avantage est nul. Seule la taille de la mise et le seuil d'arrêt (−34 %) protègent.
5. **Les autres règles** : retirer en plus 25 ou 50 % des nouveaux gains ne change presque rien (2,60 et 2,59 contre 2,62). Tout retirer au-dessus de la mise chaque mois donne un revenu régulier mais tue les intérêts composés (2,21 contre 3,00). Le robot ne retire jamais d'argent : c'est toi qui le fais.

**Règles de retrait, plan à −30 %, après 24 mois** (en fois la mise de départ : ×100 € ou ×500 € ; médianes ; mesuré / prudent)

| Règle | Argent retiré | Mise récupérée | Reste sur le compte | Total (retiré + compte) | Finir sous la mise |
|---|---|---|---|---|---|
| (a) Aucun retrait | 0 / 0 | 0 % / 0 % | 3,00 / 1,57 | 3,00 / 1,57 | 0 % / 16 % |
| **(b) Retirer la mise quand le compte double (conseillée)** | **1,00 / 0** | **82 % / 39 %** | **1,78 / 1,29** | **2,62 / 1,58** | **0 % / 16 %** |
| (c) Comme (b), puis 25 % des nouveaux gains chaque mois | 1,11 / 0 | 82 % / 39 % | 1,67 / 1,28 | 2,60 / 1,58 | 0 % / 16 % |
| (c) Comme (b), puis 50 % des nouveaux gains | 1,21 / 0 | 82 % / 39 % | 1,54 / 1,25 | 2,59 / 1,58 | 0 % / 16 % |
| (d) Chaque mois, tout ce qui dépasse 1 fois la mise | 1,23 / 0,59 | 65 % / 28 % | 1,00 / 0,93 | 2,21 / 1,51 | 0 % / 15 % |
| (d) Tout ce qui dépasse 1,5 fois la mise | 1,17 / 0,22 | 58 % / 22 % | 1,50 / 1,32 | 2,64 / 1,59 | 0 % / 16 % |
| (d) Tout ce qui dépasse 2 fois la mise | 0,92 / 0 | 47 % / 15 % | 1,98 / 1,53 | 2,87 / 1,57 | 0 % / 16 % |

- À 12 mois, toutes les règles donnent le même total médian (1,66 mesuré, 1,20 prudent) ; finir sous la mise : 2 % mesuré, 27 % prudent.
- Si l'avantage est nul : total médian 0,81 à 0,87 fois la mise à 24 mois quelle que soit la règle, et 12 à 14 % de chances de finir sous la moitié.
- Mêmes limites que le plan de mise : 4 ans de données, période favorable, marge et frais de nuit du compte cent non vérifiés. Avec 100 €, les lots sont arrondis grossièrement.

## Avis précédent — 18/11/2026, après-midi (plan de mise du compte cent, et bt_or qui ajoute plus fort, PRIORITES 18/11 13 h 30)

1. **Plan de mise calculé (`banc_plan_cent.py`, 08/2022 à 11/2026, mise recalculée chaque semaine) : voir le tableau.** Le chiffre réaliste est la colonne « prudent » (avantage divisé par 2) : +0,2 à +0,3 % par mois en médiane, presque un mois sur deux négatif, une année sur quatre en perte.
2. **Avec 100 €, le plan à −15 % n'est pas faisable** : le plus petit lot (0,01 lot cent sur l'or) est 2,4 fois trop gros. Il faut 500 €, ou accepter le plan à −30 %.
3. **Si l'avantage est nul** (c'est le vrai risque : 4 ans de données, dont la grande hausse de l'or de 2024-2026), le plan à −30 % finit l'année en perte 65 % du temps, et le plan à −50 % perd la moitié du compte 38 % du temps. Je déconseille le plan à −50 %.
4. **`bt_or` qui ajoute plus fort (`banc_bt_plus.py`, 36 réglages, à risque égal) : ne tient pas.** Sur 18 mois, 1-2-3 jusqu'à 7 positions fait 8,62 $ gagnés par $ de pire baisse contre 6,34 ; mais sur 4 ans c'est l'inverse (2,52 contre 3,66), et le hasard l'explique (p = 0,42 à 0,95). Pas de `bt_or_plus_opt`.
5. **Rappel** : le labo ne calcule que sur la démo et ne passe aucun ordre réel ; ce tableau est une aide, pas une promesse. Robot inchangé (v20), test de la semaine non touché.

**Plan de mise, mélange `bt_or` + rebonds d'indices** (entre parenthèses : `bt_or` seul)

| Pire baisse visée | Risque par R sur l'or | Lot cent or, 100 € | Lot cent or, 500 € | Gain par mois, mesuré (médiane) | Gain par mois, prudent (médiane) | Mois négatif | Perdre la moitié en 12 mois | Année en perte | Arrêt automatique conseillé |
|---|---|---|---|---|---|---|---|---|---|
| −15 % | 0,22 % (0,34 %) | 0,01, trop gros (il faudrait 0,004) | 0,02 (0,03) | +1,3 % (+0,6 %) | +0,2 % (+0,1 %) | 48 % | 0 % | 25 % (31 %) | à −17 % du plus haut |
| −30 % | 0,47 % (0,72 %) | 0,01 | 0,05 (0,07) | +2,8 % (+1,2 %) | +0,3 % (0,0 %) | 48 % | 0 % | 27 % (33 %) | à −34 % |
| −50 % | 0,88 % (1,37 %) | 0,02 (0,03) | 0,08 (0,13) | +4,9 % (+1,9 %) | +0,3 % (−0,2 %) | 49 % | 5 % | 30 % (37 %) | à −55 % |

- « Pire baisse visée » : 9 trajectoires sur 10 restent au-dessus sur 12 mois, en scénario prudent. Les trois dernières colonnes de chances sont aussi en scénario prudent.
- Rejoué sur l'autre moitié des données, la pire baisse réelle est restée sous la cible pour le mélange (−7 à −33 %) ; `bt_or` seul a fait zéro sur 2022-2024 avec −16 à −54 %.
- Le mélange suppose des positions sur indices d'environ 7,5 fois le compte au plan −30 % (14 fois à −50 %) : marge et frais de nuit du compte cent non vérifiés. Lots indices pour 100 € à −30 % : Nasdaq 0,32, S&P 1,21, Dow 0,18, US2000 3,29 (lots cent).

## Avis précédent — 18/11/2026, après-midi (portefeuille bt_or + compléments, PRIORITES 18/11 12 h 30)

1. **Le calcul de mélange est fait (`banc_mix.py`, 08/2022 à 11/2026, 3 méthodes, poids fixés sur le passé et rejugés chaque semestre) : presque, pas prouvé.** À risque égal, hors échantillon (40 mois), le mélange « parité de risque » fait +26 % par an contre +18 % pour `bt_or` seul, avec 20 % de mois négatifs contre 35 %, et la même pire baisse (−7,6 % contre −7,4 %).
2. **Mais l'écart avec `bt_or` seul peut être du hasard** (p = 0,57 après correction), et une méthode sur trois fait moins bien que `bt_or` seul (moyenne-variance : pire baisse −11,7 % contre −5,9 %). Le mélange bat nettement les compléments seuls (p = 0,03) : c'est `bt_or` qui apporte le plus.
3. **Les compléments ne « compensent » pas `bt_or`, ils sont juste indépendants** : corrélation de −0,06 à +0,14. Pendant les 23 mois où `bt_or` perd, ils restent positifs (repli des indices +10 %, rebond Nasdaq +6 %, achat après pic du VIX +14 %), mais pas plus que les autres mois. En 2023 (`bt_or` −2,3 %), ils ajoutent +2 à +9 %.
4. **Rendement / risque** : au demi-Kelly, le mélange donnerait +108 % par an pour une pire baisse de −24 % (`bt_or` seul : environ +20 %, −12 à −16 %), mais avec des leviers de 13 à 35 fois, non jouables. Kelly entier : pire baisse de −45 à −76 %.
5. **Décision** : pas de variante `_mix_opt` (non prouvé, et le calcul met 44 à 75 % du poids sur Fed-DAX, la pièce la plus fragile). Les pièces tournent déjà séparément sur la démo (v20) : le direct dira si elles sont vraiment indépendantes. Test de la semaine non touché.

## Avis précédent — 18/11/2026, après-midi (un jumeau de bt_or qui encaisse petit à petit, PRIORITES 18/11 12 h 15)

1. **Testé avec ta correction (jumeau ajouté par-dessus `bt_or`, à la moitié, à la même et au double de sa mise ; 10 façons d'encaisser, 30 ensembles, `banc_jumeau.py`) : aucun jumeau n'est à garder.** Miser simplement plus sur `bt_or` fait aussi bien ou mieux.
2. **Sur 18 mois (M5)**, `bt_or` seul : +5 100 $, pire baisse −1 289 $, soit 6,34 $ gagnés par $ de pire baisse, 7 mois négatifs sur 18. Le meilleur ensemble fait 6,33 et garde les 7 mois négatifs : aucun des 30 ne fait mieux.
3. **Sur 4 ans (H1)**, petit mieux : 3,79 contre 3,66 pour le meilleur (un tiers à +1 R, un tiers à +3 R, stop remonté à l'entrée), mais 23 mois négatifs sur 52 comme `bt_or`. Hors échantillon, ça s'inverse : 4,43 contre 7,67 pour `bt_or` seul (M5 : 3,30 contre 3,51). Après correction, p = 0,87 : du bruit.
4. **Pourquoi** : encaisser tôt coupe les gros paniers, qui font tout le gain de `bt_or` (le jumeau n'en garde que 74 à 97 %), et les baisses évitées ne compensent pas. Le jumeau ajoute du risque au même prix que `bt_or`, avec un peu moins de gain.
5. **Décision** : pas de `bt_or_jumeau_opt`, robot inchangé (v20), test non touché. Si tu veux plus de gain, le calcul dit : augmenter la mise de `bt_or` (gain et pire baisse doublent ensemble). Suite : le portefeuille `bt_or` + compléments (12 h 30).

## Avis précédent — 18/11/2026, après-midi (allocation par régime connu en direct, PRIORITES 18/11 11 h 40)

1. **Le calcul d'allocation est fait (`banc_alloc.py`, 17 mois d'or, 18 réglages, walk-forward, spread réel) : il ne tient pas.** Hors échantillon, 12 mois : +104 $ (t = 0,1), 6 mois gagnants sur 12 ; face à la sélection actuelle à mise égale : +72 $ (t = 0,1, p = 0,29 après correction).
2. **Le « +109 $ au calme » ne se retrouve pas dans l'historique** : les mêmes règles jouées seulement au calme perdent 1 829 $ sur 17 mois (−5 $ par jour). Un gain de 109 $ ou plus en 3 jours arrive dans 7 % des fenêtres (5 % quand la sélection perd) : c'est de la chance, pas un avantage.
3. **Par régime, une seule chose gagne** : le panier `bt_or` (+16 à +18 $ par panier, calme ou agité, +13,75 $ par jour). La cassure M15 gagne un peu en agité (+1,56 $ par trade, t = 1,3) et perd au calme. Les règles de retour perdent partout, surtout la nuit (fausse cassure M5 en Asie : −1 673 $, t jusqu'à −3,8).
4. **Pourquoi le calcul échoue** : en trichant (poids connus d'avance) il ferait +14 668 $, mais les bonnes cases changent d'un mois à l'autre. Il garde 8 cases sur 90 et mise 5 fois moins : il évite des pertes (+1 839 $ face à « tout en marche », t = 1,1), il ne crée pas de gain. Des étiquettes décalées au hasard font mieux 1 fois sur 4.
5. **Décision** : pas de variante `_alloc_opt`, robot inchangé (v20), test de la semaine non touché. Résultat fragile en plus : décaler 11 étiquettes sur 10 000 le fait passer de +104 $ à −465 $.

## Avis précédent — 18/11/2026, matin (bt_or comme thermomètre de la tendance, PRIORITES 18/11 8 h 30)

1. **Ton idée testée sur 15 mois d'or (`banc_thermometre.py`, 24 réglages, walk-forward, spread réel) : elle ne tient pas.** Hors échantillon : +115 $ sur 10 mois (t = 0,1), 4 mois gagnants sur 10 ; face aux mêmes règles à mise égale sans thermomètre : −272 $ ; p = 0,38 après correction.
2. **Pourquoi** : les règles de retour perdent dans tous les états du panier, presque autant : −0,31 bp par trade sans panier, −0,75 bp panier perdant, −0,91 bp panier gagnant (plus de 1 R). L'écart va dans ton sens mais il est trop petit et change de signe d'une moitié à l'autre.
3. **Le hasard fait aussi bien** : en mettant les mêmes règles en pause au hasard, aussi souvent, on fait mieux que le thermomètre 2 fois sur 3. Et « suivre ce qui marche » sur 5 jours reste devant (+2 192 $ d'écart).
4. **Un indice sur 4 ans (or en H1)** : quand le panier gagne, la règle de retour perd 0,93 $ de plus par trade, de 2023 à 2026. C'est le bon sens, mais pas prouvé (t = 1,2) et pas retrouvé en M5.
5. **Décision** : pas de variante `_opt` (rien à mettre sur la démo), robot inchangé (v20), test de la semaine non touché. La leçon reste la même : ce sont les règles de retour elles-mêmes qui perdent sur 15 mois, pas leur calendrier.

## Avis précédent — 17/11/2026, nuit (pari court, de 1 jour à 1 mois, PRIORITES 17/11 20 h 10)

1. **Une seule piste bat un vrai pile-ou-face : le repli des 4 indices américains, joué à 100 fois la poche.** Sur un mois, avec 100 € : 17 % de chances de tripler (contre 13 % sans avantage), 29 % de doubler, 2 % de ×10. **Mais deux fois sur trois, la poche est perdue** (66 %).
2. **Les autres pistes ne battent pas la référence sans avantage** : cassures avec ajouts sur gain (BTC, ETH, Nasdaq, or), ordres des deux côtés aux annonces (un petit avantage, mais trop fragile), week-end crypto, et `bt_or` à forte mise (ruiné en un mois 88 % du temps). Le contre-pied Nasdaq + S&P en est proche, mais l'écart avec la référence n'est pas assez net.
3. Sur 1 jour ou 1 semaine, la chance de ×3 reste petite (6 à 7 %), parce qu'il n'y a pas assez de trades dans une si courte fenêtre. Avec 500 €, le plafond de 0,50 lot par position limite la mise, et la chance de tripler en un mois tombe à 5 %.
4. **Robot v20 publié** : `pari_court_opt` tourne sur la démo avec son propre compte virtuel de 100 €, séparé de `pari_opt` et hors totaux du test. Il s'arrête à ×3 (300 €), sous 20 €, ou 30 jours après son premier trade ; une nouvelle poche ne repart que si tu le décides.
5. Ces chances supposent un avantage réel moitié moindre que celui mesuré. Les chiffres viennent des vraies séquences du marché (1988-2026), pas d'un tirage au hasard.

**Pari court, 100 € au départ** (avantage ÷ 2 ; entre parenthèses, la même mise sans aucun avantage)

| Montage | Horizon | ×2 | ×3 | ×5 | ×10 | Tout perdre | Bat la référence ? |
|---|---|---|---|---|---|---|---|
| **Repli 4 indices US, 100 fois la poche (choisi)** | 1 jour | 16 % (12) | 6 % (4) | 0,6 % (0,5) | 0,1 % | 34 % (35) | non |
| même montage | 1 semaine | 20 % (14) | 7 % (5) | 1 % (1) | 0,3 % | 41 % (42) | oui |
| même montage | **1 mois** | **29 % (22)** | **17 % (13)** | **8 % (5)** | **2 % (1)** | **66 % (68)** | **oui** |
| même montage, 500 €, 50 fois, mise fixe | 1 mois | 18 % (12) | 5 % (2) | 0,1 % | 0 % | 36 % (39) | oui |
| Contre-pied Nasdaq + S&P, 100 fois | 1 mois | 29 % (23) | 17 % (13) | 8 % (6) | 1 % (1) | 65 % (71) | non (écart pas assez net) |
| `bt_or`, 25 fois | 1 mois | 24 % (21) | 17 % (14) | 10 % (9) | 4 % (4) | 88 % (92) | non |
| Annonces, ordres des deux côtés, 50 fois | 1 mois | — | 46 % (43) | — | — | 46 % (50) | non |
| Cassures avec ajouts / compression | 1 mois | — | ≈ la référence | — | — | — | non |
| Week-end crypto, 25 fois | 1 mois | 32 % | 16 % | 8 % | 2 % | 63 % | non (comme la référence) |

Repère : sur un jeu sans avantage, tripler avant de perdre 80 % arrive environ 1 fois sur 3 sans horizon. Sur un mois, c'est moins, parce que la plupart des poches n'ont encore rien atteint au bout de 30 jours.

# Avis pour Baptiste — 17/11/2026, soir (« trouver mieux que +10 % », PRIORITES 17/11 17 h)

1. **Deux nouvelles règles tiennent**. Le contre-pied d'une grande journée marche aussi sur le **S&P 500** (+16 bp par trade, 801 trades depuis 2008), mais il double en partie celui du Nasdaq. On peut aussi **acheter le DAX deux jours avant une annonce de la Fed** et revendre avant l'annonce (+31 bp, 176 trades), mais c'est faible depuis 2024. Tout le reste ne tient pas : 9 autres marchés, les excès en cours de séance, le tournant du mois, la nuit contre le jour.
2. **Le portefeuille de ce qui tient fait environ +19 % par an depuis 2008, mais avec une pire baisse de −41 %** (à 0,1 Kelly, environ 4,6 fois le capital). Honnêtement, une bonne part vient des années 2008-2009 de la règle Fed ; sans elle, c'est **+10 % par an pour −29 %**. Pour comparer, le S&P acheté et gardé fait +9 % par an, avec −53 %.
3. **À 0,5 et 1 Kelly, c'est la ruine** sur les données jamais vues : le Kelly calculé demande 20 à 35 fois le capital, et les krachs de 2011 et 2018 l'effacent.
4. **+10 % par mois n'est pas atteignable sans risquer la ruine.** Il faudrait 23 à 37 fois le capital : sur 12 mois, 26 à 36 % de chances d'y arriver, 4 à 22 % de tout perdre dans l'année, et la ruine presque sûre sur la durée (−98 à −100 % dans l'historique).
5. **Robot v19 publié** : `rebond_sp_opt` et `fomc_dax_opt` tournent à la taille minimale, hors totaux du test, avec leurs règles d'arrêt écrites d'avance. Le premier achat Fed est prévu lundi 7/12 à 17 h 29. Le test de la semaine n'est pas touché.

**Portefeuille : rendement par an et pire baisse** (walk-forward : les poids sont fixés sur le passé et refaits chaque année ; « depuis 2008 » = toutes les règles disponibles)

| Portefeuille | Mise | Levier moyen | Par an 1995-2026 | Par an depuis 2008 | Pire baisse |
|---|---|---|---|---|---|
| A. ce qui tient (repli 4 indices, contre-pied Nasdaq + S&P, Fed-DAX) | **1 Kelly** | 41 fois | ruine | ruine | −100 % |
| A | **0,5 Kelly** | 23 fois | ruine (dès 1995-2007) | +72 % mais en passant par −98 % | −98 à −100 % |
| A | 0,15 Kelly | 6,9 fois | +26 % | +28 % | −56 % |
| A | 0,1 Kelly | 4,6 fois | +18 % | +19 % | −41 % |
| A sans la règle Fed-DAX | 0,1 Kelly | — | — | +10 % | −29 % |
| B. A + les « presque » (non prouvé) | 0,1 Kelly | 7,7 fois | +25 % | +27 % | −42 % |
| Référence : S&P 500 acheté-gardé | — | 1 fois | +9 % | +9 % | −57 % |

**Viser +10 % par mois avec A** (Monte-Carlo sur 12 mois, blocs de 20 jours tirés dans 2008-2026) : à 23 fois le capital, 26 % de chances d'y arriver et 4 % de ruine dans l'année, mais −98 % de pire baisse dans l'historique ; à 37 fois, 36 % et 22 % ; au-delà, c'est pire.

**Ajouts au tableau « tout ce qui a été testé »** :
- **Tient** : contre-pied S&P (t 3,4) ; Fed-DAX (t 3,6, p = 0,003).
- **Presque** : Russell en contre-pied, veilles de férié, Fed sur les indices US.
- **Ne tient pas** : contre-pied sur Dow, DAX, Nikkei, BTC, ETH, pétrole, argent, or et euro ; excès en cours de séance (552 réglages) ; tournant du mois ; nuit contre jour.

# Avis pour Baptiste — 17/11/2026, soir (poche pari « triple ou rien », PRIORITES 17/11 17 h 20)

1. **Ta poche de 100 € joue maintenant « triple ou rien »** (robot v18) : dès qu'elle vaut 300 € (gains en cours compris), le robot ferme tout et s'arrête ; sous 20 €, il s'arrête aussi.
2. **Meilleure chance de tripler : le repli S&P + Russell à 14 fois la poche** (déjà en place) : **56 % de tripler, 39 % de tout perdre**, 5 % de n'avoir rien atteint en 5 ans ; il faut environ 1 an et demi en médiane. Pour comparer, un jeu sans avantage donne 29 %.
3. Le contre-pied du Nasdaq, l'or (`bt_or`) ou les deux règles ensemble font moins bien à 100 € (23 à 27 % de tripler) : leur plus petite taille est déjà trop grosse pour la poche.
4. **Avec 500 € au lieu de 100**, les deux règles ensemble à 1 Kelly montent à 68 % de tripler pour 24 % de ruine.
5. Ces chiffres supposent un avantage réel moitié moindre que celui mesuré (hypothèse prudente). Le test de la semaine n'est pas touché ; le lot « mieux que +10 % par an » est en cours.

| Montage (avantage ÷ 2) | Mise | Départ | Triple (×3) | Ruine | Rien en 5 ans | Durée médiane |
|---|---|---|---|---|---|---|
| **repli S&P + Russell (choisi, `pari_opt`)** | 2 Kelly | 100 € | **56 %** | 39 % | 5 % | ≈ 1,4 an |
| même montage, objectif ×5 | 2 Kelly | 100 € | 42 % | 45 % | 13 % | ≈ 2 ans |
| repli S&P + Russell | 1 Kelly | 100 € | 50 % | 11 % | 39 % | ≈ 4 ans |
| contre-pied Nasdaq | toutes | 100 € | 23-24 % | 76-77 % | 0 % | ≈ 2 mois |
| les deux | toutes | 100 € | 24-26 % | 74-76 % | 0 % | ≈ 2 mois |
| `bt_or` (or) | toutes | 100 € | 26-27 % | 73 % | 0 % | ≈ 1 semaine |
| les deux | 1 Kelly | 500 € | 68 % | 24 % | 7 % | ≈ 1,8 an |
| contre-pied Nasdaq | 2 Kelly | 500 € | 53 % | 33 % | 14 % | ≈ 2 ans |

# Avis pour Baptiste — 17/11/2026, après-midi (poche pari, PRIORITES 17/11 12 h 45)

1. **Poche pari de 100 $ : le vrai problème, c'est la taille minimale du courtier.** Un seul lot minimum, c'est déjà 42 % de la poche risqués par position sur l'or, et 23 à 52 fois la poche sur le Nasdaq ou le Dow. Avec ces tailles, 72 à 90 % des parcours finissent ruinés en un an si l'avantage réel n'est que la moitié de celui du banc (hypothèse prudente).
2. **Un seul montage passe ma règle** (fixée avant de regarder) : le repli d'indices (règle prouvée) sur les deux plus petits contrats, S&P et Russell 2000, à 14 fois la poche. Sur 12 mois, avantage divisé par 2 : **1 chance sur 7 de tout perdre, 1 sur 4 de finir sous 50 $, médiane ≈ 100 $, 1 sur 4 de doubler, 1 sur 16 de ×5, 1 sur 100 de ×10.** Il est lent : environ 18 trades par an.
3. `bt_or` en pari, c'est une loterie : 8 à 14 % de chances de ×10, mais 84 à 90 % de ruine (et il ne gagne que pendant la hausse de l'or depuis 2024).
4. **Robot v16 publié** : `pari_opt` tourne sur la démo avec un compte virtuel de 100 $, hors totaux du test. Il s'arrête de lui-même si la poche tombe sous 20 $, ou si la moyenne est négative après 40 trades. Le test de la semaine n'est pas touché, et le filtre retiré de la v15 reste retiré.
5. Si tu veux un vrai pari : une poche de 300 $ au lieu de 100 $ fait tomber la ruine du repli 4 indices à ≈ 33 % (et à ≈ 3 % avec 1 000 $). Passer en réel reste ta décision, sur ton PC.

| Montage (poche 100 $, 12 mois, avantage ÷ 2) | Tout perdre | Sous 50 $ | Médiane | ×2 | ×5 | ×10 |
|---|---|---|---|---|---|---|
| **`pari_opt` : repli S&P + Russell, 14 fois la poche (choisi)** | 15 % | 25 % | 102 $ | 26 % | 6 % | 1 % |
| même montage, sur 3 mois | 3 % | 11 % | 106 $ | 6 % | 0 % | 0 % |
| repli 4 indices US, lot minimum | 72 % | 73 % | 18 $ | 24 % | 10 % | 0 % |
| contre-pied du Nasdaq, lot minimum | 77 % | 77 % | 14 $ | 18 % | 7 % | 2 % |
| contre-pied + repli | 83 % | 84 % | 14 $ | 16 % | 11 % | 3 % |
| `bt_or` (or, 4 ans de données), lot minimum | 90 % | 90 % | 0 $ | 10 % | 10 % | 8 % |
| les trois ensemble | 89 % | 89 % | 1 $ | 11 % | 10 % | 9 % |

Avec l'avantage complet du banc (moins prudent), le choisi fait : ruine 61 %, ×5 11 % à 2 Kelly ; sur la 2de moitié seule : ruine 0 %, ×2 48 %, ×5 3 %. Détails : `banc_pari.py`, `donnees/pari_montecarlo.csv`, JOURNAL du 17/11 après-midi.

**Ajouts au tableau « tout ce qui a été testé »** : poche pari à 100 $ sur bt_or, contre-pied Nasdaq, repli 4 indices, mélanges → **ne tient pas** (ruine 72-90 % à cause du lot minimum) ; poche pari repli S&P + Russell à 14 fois la poche → **presque** (ruine 15 %, ×5 6 %, preuve mince : 107 trades) → en démo (`pari_opt`).

# Avis pour Baptiste — 17/11/2026 (Fable, recherche large, PRIORITES 17/11 11 h 20)

**Ajout du 17/11 au soir — « savoir en direct quel moment arrive » (PRIORITES 17/11 12 h 15), 4 pistes testées, aucune ne tient :**
- **Modèle à plusieurs indices** (71 indices) : 48 à 55 % de bonnes réponses hors échantillon, autant qu'en répondant toujours « calme » ; en $, pas mieux que la sélection actuelle.
- **Les autres marchés annoncent l'or** : seulement 5 minutes d'avance, pour 0,1 bp attendu contre 0,46 bp de spread. **Bascule rapide** : +374 $ (t = 0,4), le hasard fait aussi bien 1 fois sur 4, et 73 % des bascules sont ratées.
- **IA qui juge à l'aveugle** (180 moments anonymes, 2 modèles) : 48 à 52 % contre 46 % pour « toujours calme », mais 51 % pour la règle bête « les 4 heures d'avant se répètent ». Elle ne reconnaît pas l'aller-retour (5 à 7 sur 36).
- **Ce que ça veut dire** : la seule chose prévisible est « calme ou agité » (déjà dans le robot depuis la v11). Le sens et le type d'une journée agitée ne se devinent pas d'avance avec ces données ; même en trichant, le choix de famille ne rapporterait que +338 à +1 132 $ sur 9 mois.
- **Robot v15 bien installé sur le PC** ; `rebond_nas_opt` n'a pas encore eu de signal.

1. **Recherche large finie : 12 pistes, 14 bancs, tous en walk-forward avec spread réel et correction pour essais multiples.** Une seule vraie découverte : **le contre-pied d'une grande journée sur le Nasdaq** (+28 bp par trade sur 385 trades du courtier depuis 2018, t = 2,9, toutes les années positives).
2. **Robot v15 publié** (essais OK) : il ajoute `rebond_nas_opt` (Nasdaq, taille minimale, hors totaux du test ; arrêt écrit d'avance : somme < −1 000 bp, ou moyenne négative après 60 trades). Le filtre de tendance du relais, qui ne tenait pas, est retiré. La sélection du test n'est pas touchée.
3. **Le repli d'indices tient toujours, mais reste petit** : +2 % par an à 20 % du compte par trade (pire baisse −13 %), sur les 4 indices américains seulement ; aucune variante ne le bat.
4. **Alerte sur `bt_or`** : sur 4 ans, la mécanique fait −6 R puis +160 R : elle ne gagne que pendant la hausse de l'or de 2024-2026, et ne marche sur aucun autre marché. À garder petit.
5. **Presque** : suivre les spéculateurs sur l'euro (COT, t = 1,7), acheter le S&P quand le VIX bondit. **Ne tient pas** : pause annonces, Silver Bullet, COT sur l'or, coupe-circuit, paire or/argent, or contre dollar et taux, saisonnalités, momentum croisé, `bt_or` diversifié.

## Tout ce qui a été testé : tient / presque / ne tient pas

Règle du verdict, fixée avant : « tient » = gagne hors échantillon (walk-forward, spread réel) et résiste à la correction pour essais multiples ; « presque » = gagne hors échantillon mais preuve trop mince ; sinon « ne tient pas ».

| Piste | Verdict | Chiffres clés | Suite |
|---|---|---|---|
| Astra 23/11 : détecteur de régime horaire (oracle, veto de coût A/c < 4, prolongement après retournement, tenue du prix après CPI/emploi ; contrat figé avant, `banc_astra.py`) | ne tient pas | Oracle = bruit (mélangé +4 622 R contre +4 632) ; veto jamais actif (A/c médian 51) ; prolongement +89 R contre le 50/50 mais placebo p 0,13, et « tendance seule » fait +170 R ; annonces −9 R (p 0,51) ; SPA p 0,53 | recherche du détecteur arrêtée |
| Lot B : deviner le type de marché en direct (7 pistes : HMM, mesures tendance/bruit, méta-étiquetage, bandit, régime commun or/indices/dollar/taux, VIX/annonces/COT du matin, sortie adaptative ; 181 réglages, `regime_socle.py`, `banc_regime_p1..p7.py`) | ne tient pas | À risque égal, aucune ne bat « tout en marche » (+87 / +324 u en 2022-24 / 2024-26) ; meilleur p corrigé 0,26 ; 3 faux positifs à exposition égale (pistes 3, 5, 6) | — |
| Panier acheté seulement, risque égal (comptant) | **tient** (placement) | +7,6 % par an, pire baisse −12 %, 2016-2026 | registre papier |
| Repli d'indices américains (RSI 2 j < 10) | **tient** (petit) | +20 bp par trade, t = 2,3 ; +1,6 % par an à 20 % du compte | en direct (`repli_ind`) |
| `bt_or` (mécanique BlockTrend sur l'or) | presque | +102 R au banc, mais 8 mois négatifs sur 16 | en direct |
| Suivre ce qui marche (5 jours) | presque | +1 648 $ hors éch., p = 0,06 ; +633 $ seulement face à la tendance seule (t = 0,4) | sur le papier |
| Le marché choisit / les deux à la fois / filtre de tendance | ne tient pas | t = 0,9 / 1,0 / −0,2 | filtre retiré de la v15 |
| Retirer `elan_m15` | ne tient pas | −708 $ sur 15 mois | — |
| ORB 15 h 30 (Nasdaq, S&P, Dow), FVG, chasse aux stops d'Asie | ne tient pas | positif 1re moitié, négatif 2de | — |
| Sorties plus rapides aux retournements (7 sorties) | ne tient pas | toutes moins bien sur la 2de moitié | — |
| Mise selon la volatilité (×2 / ×0,5) | ne tient pas | médiane −78 $ en walk-forward sur 36 réglages | — |
| Détecteur d'aller-retour, règles de retour à stop court | ne tient pas | 38-50 % hors échantillon ; −0,13 R par trade | — |
| Compression puis cassure (or, Nasdaq, argent, EURUSD, BTC) | ne tient pas | pas mieux qu'une cassure normale | — |
| BlockTrend sur BTC et ETH | ne tient pas | nul quelle que soit la sortie | données seulement |
| Or/argent en paire (écart qui revient) | ne tient pas | M5 15 mois : +854 bp hors éch., t = 0,5, p = 0,78 (le spread de l'argent, 5 bp, mange tout) ; journalier 24 ans : −11 581 bp | — |
| « Silver Bullet » (fausse sortie de la fourchette 9-10 h New York, or et 3 indices) | ne tient pas | 96 réglages, 15-17 mois : somme des 4 marchés −193 bp hors éch. (t = −0,3), p = 0,61 ; la version inverse perd aussi | — |
| Repli d'indices élargi (12 marchés, sorties, stops, seuils) | **tient** sur les 4 indices américains seulement ; aucune variante ne bat la règle de base | 2000-2026 : Nasdaq +42 bp par trade (t = 3,0), S&P +27, Dow +21, Russell +33 ; p = 0,003 contre ne rien faire, p = 0,54 contre la base. Attendre +2 % par an (pire baisse −13 %) à 20 % du compte par trade, +4 % (−32 %) à 50 %. Europe, Japon, métaux : rien | garder la règle actuelle |
| `bt_or` rendu plus régulier (autres marchés, risque égal, mise selon l'ATR) | ne tient pas | Seul l'or gagne (+102 R, t = 2,2) ; Dow −64 R, S&P −37, euro −30. Portefeuille de 6 marchés : +12 R contre +103, autant de mois négatifs (6 sur 15). Alerte : sur 4 ans (H1), l'or fait −6 R puis +160 R : la mécanique ne gagne que pendant la hausse de 2024-2026. Mise selon l'ATR : +103 contre +82 R, un peu mieux mais non prouvé (t 0,6) | `bt_or` reste « presque » |
| Momentum croisé entre actifs (acheter les plus forts, 36 réglages, 2004-2026) | ne tient pas | +3,6 % par an contre +6,3 % pour le panier acheté seulement, à risque égal (différence t = −2,2) ; p = 0,91 | — |
| COT à contre-courant sur l'or (positions des spéculateurs, 72 réglages, 2003-2026) | ne tient pas | −2 030 bp hors éch. (t = −0,4), alors qu'acheter et garder l'or fait +12 230 bp à exposition égale | — |
| COT sur 7 autres marchés (576 réglages) | presque, sur l'euro seulement, et dans le sens inverse : **suivre** les spéculateurs | Euro : +6 349 bp hors éch. sur 2006-2026 (t = 1,7), positif sur les deux moitiés, p = 0,009 parmi ses 72 réglages mais p = 0,10 sur les 576 ; 57 trades seulement, portage de nuit non compté. Argent, S&P, Nasdaq, Dow, yen, bitcoin : rien de sûr | à suivre sur le papier (un signal par semaine) |
| Pause autour des annonces US fortes (emploi, inflation, Fed ; 24 réglages) | ne tient pas | 4 règles : +672 $ hors éch. (t = 1,2, p = 0,21), mais seulement +8 $ viennent vraiment des jours d'annonce : le reste est un effet de décalage des trades. Le calendrier Helious n'a pas d'historique : dates reconstruites à la main | — |
| Coupe-circuit journalier, pause après pertes, refus si spread trop cher (10 réglages) | ne tient pas | Meilleur (pause 24 h après 3 pertes) : +446 $ hors éch., t = 0,5, p = 0,39 ; un tirage au hasard fait aussi bien 1 fois sur 9 | — |
| Or contre dollar et taux réels US (14 réglages, 2006-2026) | ne tient pas | −13 856 bp hors éch. (t = −1,7) ; le lien existe le jour même mais n'annonce rien pour le lendemain | — |
| **Contre-pied d'une grande journée sur le Nasdaq** (amplitude > 1,5 fois la médiane de 20 jours → position inverse le lendemain, une journée) | **tient** (nouveau) | 1993-2026 : +10,8 bp par trade hors éch., t = 2,3, p < 0,001 sur 18 réglages. Revérifié sur les bougies du courtier 2018-2026 : 385 trades, +28 bp par trade, t = 2,9, toutes les années positives ; surtout les achats (+39 bp, t = 3,0), ventes faibles (+15 bp, t = 1,0). Sur l'or c'est l'inverse (−13 bp) | **sur la démo dans la v15 : `rebond_nas_opt`**, hors test |
| Acheter le S&P quand le VIX bondit (> moyenne 20 j + 2 écarts), 5 jours | tient de justesse | +97 bp par trade hors éch., t = 2,0, p = 0,007 ; mais 184 trades en 34 ans, et c'est un cousin du repli d'indices | sur le papier (le robot ne voit pas le VIX) |
| Mise inverse à la volatilité (or, indices) | ne tient pas | rendement/creux 3,1 contre 4,0 pour la mise fixe | — |
| Saisonnalités : jour de la semaine, début/fin de mois, heures de Londres et New York, nuit contre jour (264 réglages) | ne tient pas | rien ne bat « être acheteur le même temps » ; le lundi sur Nasdaq/S&P est « presque » (+12,6 bp, t = 1,6 à 2,2, p = 0,19 après correction) | — |
| Bascule rapide entre tendance et retour en cours de journée (36 réglages, 18 mois) | ne tient pas | +374 $ hors éch. (t = 0,4, p = 0,84) ; une alternance au hasard fait aussi bien 1 fois sur 4 ; 73 % des bascules sont ratées et coûtent −2 689 $ ; le spread mange 54 % du gain brut | — |
| Les autres marchés annoncent l'or (Nasdaq, S&P, Dow, argent, euro, bitcoin ; décalages de 5 min à 2 h) | ne tient pas | Une avance existe à 5 minutes seulement (corrélation +0,02, soit 0,1 bp attendu contre 0,46 bp de spread) et disparaît dès 15 min. Règle d'entrée : +230 bp hors éch., t = 0,4, p = 0,96. Filtre « les autres confirment » sur la tendance : −865 bp par rapport à sans filtre | — |
| Modèle à plusieurs indices (71 indices : or, indices US, argent, euro, heure, jour, annonces ; 30 réglages) pour prédire tendance / calme / aller-retour à 9 h, 12 h, 15 h 30 | ne tient pas | Bonnes réponses hors éch. : 51 %, 55 %, 48 % contre 54 %, 53 %, 44 % en répondant toujours « calme ». En $ : +232 / +150 / +68 contre +247 / +195 / −303 pour la sélection actuelle (p = 0,53) ; la tendance seule fait mieux à 9 h et 12 h. Même en trichant (type connu d'avance), le gain n'est que de +338 à +1 132 $ | — |
| Une IA qui juge en direct (180 moments anonymes, sans date ni prix réels, 2 modèles de langage à petit coût, à l'aveugle) | ne tient pas | 52 % et 48 % de bonnes réponses (54 % en vote à deux) contre 46 % en répondant toujours « calme »… mais la règle bête « les 4 heures d'avant se répètent » fait 51 % sur les mêmes moments. Aller-retour reconnu 5 à 7 fois sur 36. L'IA ne voit que la persistance du calme, que le robot utilise déjà | pas de journal en direct |
| `bt_or` comme thermomètre : pause des règles de retour quand le panier gagne, mise ×1 ou ×2 sinon (24 réglages, 15 mois) | ne tient pas | +115 $ hors éch. (t = 0,1) ; −272 $ face aux mêmes règles à mise égale ; p = 0,38 ; le hasard fait mieux 2 fois sur 3. Sur 4 ans en H1, signe favorable mais t = 1,2 | — |
| Allocation par régime connu en direct : poids par règle selon calme/agité × heure × état du panier `bt_or` (18 réglages, rétrécissement, 17 mois, `banc_alloc.py`) | ne tient pas | +104 $ hors éch. sur 12 mois (t 0,1) ; +72 $ contre la sélection à mise égale (p 0,29) ; variantes « calme » −1 829 $ sur l'historique ; triche +14 668 $ |
| Jumeau de `bt_or` qui encaisse petit à petit, ajouté par-dessus (10 sorties × mise 0,5 / 1 / 2, M5 18 mois et H1 4 ans, `banc_jumeau.py`) | ne tient pas | Gain / pire baisse : 6,33 au mieux contre 6,34 (M5), 3,79 contre 3,66 (H1) mais inversé hors éch. (4,43 contre 7,67) ; p 0,87 ; miser plus sur `bt_or` fait aussi bien |
| Portefeuille `bt_or` + compléments (repli 4 indices, rebonds Nasdaq et S&P, Fed-DAX, VIX, achat seul) : parité de risque, moyenne-variance rétrécie, Kelly ; walk-forward par semestre, 08/2022-11/2026 (`banc_mix.py`) | presque | À risque égal hors éch. : +26 %/an contre +18 % pour `bt_or` seul, 20 % de mois négatifs contre 35 %, mais p 0,57 ; corrélations −0,06 à +0,14 ; 1 méthode sur 3 fait moins bien |
| `bt_or` qui ajoute plus fort (tailles 1-2-3 ou 1-1,5-2, 3 / 5 / 7 positions, ajout seulement si gain > 1 R ou ATR en hausse ; 36 réglages à risque égal, `banc_bt_plus.py`) | ne tient pas | M5 18 mois : 8,62 contre 6,34 de gain / pire baisse ; H1 4 ans : 2,52 contre 3,66 ; p corrigée 0,42 à 0,95 ; hors éch. bon en M5, mauvais en H1 |
| Plus de paniers `bt_or` : toutes les heures / 2 h / 4 h, reprise immédiate, 2 ou 3 paniers par côté, échelles rapide et lente (22 réglages, M5 18 mois et H1 4 ans, `banc_freq.py`) | ne tient pas | Corrélation 0,92 à 0,99 avec `bt_or` : même exposition en plus gros. Gain / pire baisse à risque égal : 6,88 au mieux contre 6,34 (M5), 3,56 contre 3,66 (H1) pour 2 paniers ; p corrigée 0,83 / 0,27 ; hors éch. 1,17 contre 3,51 (M5), 5,62 contre 7,67 (H1) | — |
| Mécanique de panier de tendance en JOURNALIER sur 14 marchés (EMA 50 / 100 / 200 j, pyramide 1 ou 3, stop 2 ou 3 ATR ; 24 réglages, portage compris, `banc_tend_actifs.py`) | ne tient pas (aucun actif seul) ; portefeuille : trop petit | Portefeuille : +3,0 R par an contre +1,9 pour acheter-et-garder (t 1,4), moins bien que lui depuis 2016 ; +3,4 % par an à pire baisse −30 % ; 51 % de mois négatifs ; corrélation −0,03 avec `bt_or`. BTC +0,58 R par panier (t 2,7) mais pas mieux qu'acheter. Le portage coûte 2 à 3 R par an | — |
| Viser +10 % par mois par la taille de mise (6 montages, 5 000 tirages, `banc_dix.py`) | pas atteignable honnêtement | Mise × 2,5 : médiane +10,0 % par mois en mesuré, +2,7 % en prudent, arrêt 34 % à 24 mois ; levier appris sur une moitié et rejoué sur l'autre : ≈ +2,3 % par mois. Meilleur compromis : plan −50 % (+7,7 % / +2,4 %, arrêt 5 % à 12 mois) | plan −30 % gardé ; robot v22 inchangé |
<!-- fin tableau recherche large -->

## Avis précédent (17/11, 13 h)

0. **Test (relais, vendredi 20 h 10)** : trades fermés de la sélection : total **+390,90 $** (vendredi +778,00 $ sur 98 trades) ; non encaissé +5,70 $. Critères à cette heure : 1 tenu, 2a tenu (+495 $), 2b non (mardi calme −104 $), 3 non (+0,99 $ ± 2,04 par trade), 4 non (compte simulé à −287 $ jeudi). Verdict définitif après 23 h.
0 ter. **v22 installée à 15 h 50 (aucune erreur, aucune position fermée par la mise à jour) : `bt_or_serre_opt`** : `bt_or` dont le stop suiveur se resserre à 0,5 R une fois +3 R gagnés (seul réglage du banc X qui gardait le même total en protégeant mieux). Pour les données, hors test, arrêt à −20 R.
0 bis. **v21 installée à 14 h 03, toutes les positions reprises (dont le panier `bt_or` de 3 positions) : `bt_or_plus_opt`** (mêmes entrées et même suiveur que `bt_or`, ajouts de 1, 2, 3, 4, 5 × 0,01 lot), pour les données, hors test, arrêt à −20 R. Au banc : meilleur sur 18 mois, moins bon sur 4 ans.
1. **« La bonne famille au bon moment », version rigoureuse** (`banc_famille_wf.py` : 48 réglages, 10 mois de test glissants, réglage choisi sur les 6 mois d'avant). Une seule piste passe : **suivre ce qui marche sur 5 jours** (famille à double mise si elle a gagné sur 5 jours, coupée sinon) : +1 648 $ hors échantillon contre −71 $ pour la sélection actuelle, 7 mois gagnés sur 10, p = 0,06 après correction pour 48 essais.
2. **Mais la preuve est mince** : l'essentiel du gain vient de deux choses simples — couper les règles de retour, qui perdent sur 15 mois (−1 594 $), et miser double. Face à la tendance seule à mise égale, l'avantage tombe à +633 $ (t = 0,4) : pas prouvé. Je la garde donc **sur le papier** (`suivi_tendance.py`, sur les vrais trades), pas en position réelle `_opt`.
3. **Les trois autres ne tiennent pas** : le marché choisit (+627 $, t = 0,9), les deux à la fois (+439 $, t = 1,0), filtre de tendance (−152 $).
4. **Retirer `elan_m15` n'aide pas** : −708 $ sur 15 mois par rapport à la sélection actuelle (5 mois gagnés sur 10). Sa perte de cette semaine ressemble à de la malchance, pas à un défaut.
5. **Dépôts GitHub : analyse finie** (`SKILLS_TRADING.md` : 7 dépôts, un tableau chacun ; `APIS.md` ; `ECC.md`). ORB, FVG et chasse aux stops d'Asie : déjà testés, rien. Un des dépôts a lui-même rejoué 27 566 trades de ce style : −0,18 R par trade après coûts. 8 sources gratuites sans clé répondent (calendrier Helious, positions COT sur l'or depuis 1986, taux US…). À tester ensuite, dans l'ordre : pause autour des annonces US fortes, « Silver Bullet » 17-18 h, COT à contre-courant sur l'or, coupe-circuit journalier.
6. **Robot v15 (écrite par le relais, filtre de tendance en `_opt`) : je conseille de ne pas la publier telle quelle** — ce filtre est la piste 4, qui ne tient pas en walk-forward (−152 $). Le test de la semaine n'est pas touché.

## Avis du relais (17/11, 11 h, passage 46)

1. **« La bonne famille au bon moment », 4 pistes testées sur 15 mois d'or : une seule a un signe constant.** *Suivre ce qui marche* : quand les règles de tendance ont gagné sur les 3 derniers jours, elles gagnent ensuite +9 à +14 $ par jour ; quand elles ont perdu, −2 $. Vrai sur les deux moitiés, mais pas assez net pour être une preuve (t ≈ 1).
2. **Les trois autres ne tiennent pas** : basculer en « retour » après une fausse cassure (−455 $ contre +1 315 $ sans bascule), mélanger tendance et retour (le retour perd sur 15 mois, donc il tire le total vers le bas), filtrer par la tendance de fond (bon sur la 1re moitié, mauvais sur la 2de).
3. **Sur 15 mois, ce sont les règles de retour qui perdent**, pas celles de tendance : lundi et mardi sont deux jours d'aller-retour, pas la règle générale. Sans `elan_m15` : moitié moins de gain, mais trois fois moins de creux (−416 $ contre −1 401 $).
4. Cette piste est suivie « sur le papier » à partir des vrais trades de la démo (pas de position en double) : elle n'aurait **pas** évité la perte de mardi (les 3 jours d'avant étaient encore positifs grâce au 12/11) ; elle met la tendance en pause mercredi. Le test de la semaine n'est pas touché.
5. Dépôts GitHub (public-apis, ECC, skills de trading) : lecture en cours par deux sous-agents, résultats au prochain point.

**Ajouts de 11 h 40 :**
- **Moins de mois négatifs : une piste tient.** Ajouter le repli d'indices américains à côté de l'or : les 8 mois négatifs de l'or sont tous des mois positifs du repli (corrélation −0,11). À 20 000 $ de marché par trade : 8 → 2 mois négatifs sur 16 et un total plus haut. Prudence : ces 15 mois ont été exceptionnels pour les indices (+78 bp par trade contre +30 d'habitude) ; avec un repli « normal » on passe plutôt de 8 à 5 mois négatifs.
- Premier trade du repli d'indices en direct : achat du Dow (0,1 lot) cette nuit à 0 h, ouvert.
- **Cassure de l'ouverture de Wall Street (ORB, 15 h 30)** : testée sur le Nasdaq 15 mois (18 réglages) : un peu positive sur la 1re moitié, négative sur la 2de. Non retenue ; S&P et Dow à confirmer quand le pont enverra leurs bougies M5.

**Ajout de 12 h — réagir plus vite aux retournements :** 7 sorties testées sur les deux règles de tendance (sortie sur l'extrême de la dernière heure, sur inversion de l'élan, stop ramené à l'entrée, stop suiveur, retournement). Toutes embellissent la 1re moitié des 15 mois et font moins bien que la sortie simple sur la 2de : rien ne tient. Les ventes prises à contre-pied lundi sont le coût normal d'une règle de tendance un jour d'aller-retour, pas un défaut de sortie. Pas de variante `_opt` ajoutée.

**Test de la semaine, mardi 12 h 15 (trades fermés)** : lundi −30,99 $ (47 trades), mardi −48,04 $ (38 trades) ; total **−79,03 $**. `elan_m15` fait −57,98 $ sur 8 trades, `cassure_m15` −15,58 $ sur 1 ; les règles de retour sont à zéro près (`fcassure_m1` −7,10 $ sur 61). **Le critère 4 est déjà perdu** : le compte simulé de 100 $ est à ≈ 21 $, sous le plancher de 70 $. En cours : panier `bt_or` (vente 3 851,07) à −10 $, Dow à −35 $.

## Avis du relais (17/11, 6 h 15)

0. **Bonne famille au bon moment, 1re étape** : sur 15 mois, enlever `elan_m15` améliore la sélection (+6 078 $ contre +5 680 $). Filtrer les règles de tendance par la tendance de fond (20 h) les fait passer de −1 289 $ à +453 $ hors échantillon : prometteur, pas prouvé. Variantes `_opt` prêtes (v15, non publiée) ; Fable reprend ce point.
0. **Dépôts GitHub, 1re étape** : la cassure d'ouverture (ORB) de `day-trader-skill`, testée sur NAS100+, SP500+ et DJ30+ (15 mois, 4 réglages), ne gagne rien (≈ 0 R par trade, seconde moitié négative 10 fois sur 12). Leur outil le dit lui-même. Le détail est dans `labo/SKILLS_TRADING.md` ; prochain dépôt au passage suivant.
0. **Test, mardi 6 h 10** : sélection lundi −30,99 $ (47 trades), mardi déjà −20,88 $ (25 trades), dont `elan_m15` −23,75 $ sur 2 ; total −51,87 $. Témoin −12,41 $ mardi. Une erreur isolée à 2 h 39 (accès refusé à un fichier sous Windows) ; le robot a continué. Panier `bt_or` ouvert, pont à l'heure.

1. **Robot v14 en marche depuis 15 h 23** : désormais, toutes les positions survivent aux mises à jour. C'est vérifié au passage v13 → v14 : le témoin, `fcassure_m1` et le panier `bt_or` ont été repris ; une seule position, ouverte pendant la minute de bascule, a été fermée (+0,47 $).
2. **Nouveau sur la démo, hors totaux du test** : `bt_crypto` (BTC et ETH, taille minimale) et les deux règles d'aller-retour `retour_court_ar` et `retour_strict_ar`. Leurs règles d'arrêt sont écrites d'avance. Le banc ne les soutient pas (BTC/ETH nuls, retour −0,13 R) : c'est pour avoir des données en direct, comme tu l'as demandé.
3. **Sorties de BlockTrend** : garde le stop suiveur large ; encaisser plus tôt coûte (or : +102 R contre +64 R pour une prise partielle à +1 R).
4. **Détecteur d'aller-retour à 75 %** : introuvable hors échantillon (38-50 %). Fable reprendra mercredi la piste « perdre moins ces jours-là ».

0. **Mise selon la volatilité et mois négatifs (banc Z)** : en walk-forward, la mise ×2/×0,5 n'est **pas prouvée**. Sur 36 réglages, ceux qu'on aurait choisis sur la 1re moitié perdent 1 200 à 1 500 $ sur la 2de, et la médiane fait −78 $. Ton réglage (5 j) y fait +518 $, mais c'est un bon tirage parmi d'autres : je ne le mets pas sur la démo. Les mois négatifs viennent surtout de `bt_or` (4 sur 6). Aucun frein n'atteint ton objectif : le meilleur (mise ÷2 après une perte sur 20 jours) passe à 5 mois négatifs mais coûte 23 % du total. Reste à essayer : des pièces décorrélées (Fable, mercredi).

| mois | 25-08 | 09 | 10 | 11 | 12 | 26-01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | total | mois<0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v11, mise fixe | −125 | +808 | +1068 | −57 | +287 | +2625 | +192 | +1841 | −638 | −176 | +958 | −592 | +1597 | −1062 | −71 | −19 | +6635 | 8 |
| mise vol ×2/×0,5 | −50 | +812 | +1702 | −91 | +128 | +3434 | +307 | +3217 | −845 | +173 | +571 | −195 | +1966 | −1033 | −164 | +140 | +10070 | 6 |
| vol + frein 20 j | −50 | +615 | +1702 | +37 | +84 | +2992 | +307 | +2130 | −810 | +19 | +174 | −144 | +1658 | −960 | −82 | +108 | +7779 | 5 |

## Avis précédent

0. **Pont revenu à 6 h 57, v11 installée et en marche** ; marché calme ce matin, donc la sélection du test est en pause et seul le témoin trade. Le test compte les trades fermés depuis lundi 0 h.
0. **Aller-retour, étape (a)** : sur 15 mois, 14 % des journées de l'or sont des allers-retours. On ne les reconnaît sûrement qu'en fin de journée (après 17 h Paris : 1 fois sur 2). Avant, le détecteur se trompe 3 fois sur 4, et 4 signaux sur 10 tombent un jour de tendance. Étape (b) ensuite : une règle de retour assez prudente pour survivre à ces erreurs.
0 bis. **Détecteur d'aller-retour à 75 % : introuvable.** Les réglages qui atteignaient 75 % sur la première moitié tombent à 38-50 % sur la seconde, sur 4 à 8 jours seulement. Une règle de retour à stop court perd aussi : −0,13 R par trade, et +0,06 R même les vrais jours d'aller-retour. Piste suivante : y perdre moins (couper les règles de tendance quand le signal de fin de journée s'allume) plutôt que d'y gagner.
0 a. **v12 installée à 11 h 24, panier `bt_or` survivant** (repris par le robot, vente 3 851,07 toujours ouverte) ; les 2 petites positions du moment ont été fermées à la mise à jour (+0,58 $ au total).
0 a bis. `bt_crypto` et les sorties : au prochain passage. Rappel honnête : au banc (passage 24), la mécanique BlockTrend ne gagnait rien sur BTC et ETH ; sur la démo, ce sera donc pour les données, hors test.
0 a ter. **v13 prête** : toutes les positions survivront aux mises à jour (le nom de chaque position voyage dans les centimes de son stop). Je la publie quand les 2 petites positions ouvertes à 11 h 30 seront sorties, pour ne pas les couper.
0 a quater. **Sorties de BlockTrend testées (banc X, or/BTC/ETH, 12 réglages)** : rien ne bat le stop suiveur actuel. Prendre la moitié à +1 R fait passer l'or de +102 R à +64 R, un objectif à +2 R à +77 R. Le gain vient de quelques très gros paniers, et toute sortie précoce les coupe. Sur BTC et ETH, la mécanique est nulle quelle que soit la sortie.
0 a quinquies. **Réglage conseillé pour TON BlockTrend (tu décides)** : garde le stop suiveur large, sans prise partielle ni objectif. Si tu veux sécuriser les +5 686 $, le seul réglage gratuit au banc est de **resserrer le suiveur à 0,5 R seulement au-delà de +3 R** (même total, pas mieux). `bt_crypto` est prêt dans la v13 (données seulement) ; publication automatique dès que les positions du test en cours sont sorties.
0 b. **10 h 15** : panier `bt_or` toujours ouvert, v12 toujours en attente. Ta demande « réagir plus vite aux retournements » est notée : une idée à la fois au banc, puis en variantes `_opt` sur la démo, publiées avec la v12.
0 c. **Test, lundi à 11 h 10** : sélection fermée = 6 trades, −11,25 $ (`elan_m15` −11,95, `fcassure_m1` +0,34 sur 4, `exces_m1` +0,36) ; témoin −31,01 $ sur 51. Panier `bt_or` toujours ouvert (v12 en attente). Pont à l'heure.
0 bis. **public-apis (`labo/APIS.md`)** : Helious donne gratuitement, sans clé, le calendrier des annonces (heure, importance, prévu/publié) → on pourra tester « couper le robot autour des annonces fortes ». Goldprice.dev répond aussi ; TradingCalendars demande une clé (inutile pour l'instant).
0 ter. **Anti-secrets** : `labo/verif_secrets.py` vérifie chaque commit (clés, jetons, mots de passe, numéro de compte) ; idée tirée d'ECC, détails dans `labo/ECC.md`.
1. **Robot v11 publié** (pause des petites règles quand l'or est calme) : essais OK, aucun panier ouvert ; ton PC l'installera au rallumage lundi.
2. Le test de la semaine 16-20/11 démarre lundi 0 h avec les critères fixés le 15/11 ; bilan vendredi soir en tête de ce fichier.
3. Jusqu'à mercredi 16 h, passages courts : suivi du test et une petite étape à la fois sur public-apis, ECC et les dépôts de trading.

## Avis précédent (passage 43)

1. **Comment le robot reconnaît le calme** : il mesure de combien l'or bouge en moyenne d'une heure à l'autre sur les 24 dernières heures, et compare à sa valeur habituelle des 60 derniers jours ; en dessous de la médiane = calme. Recalculé chaque heure : il faut quelques heures de mouvement pour repasser en « agité ».
2. **Le calme avant le mouvement (compression puis cassure) : testé, non.** La cassure d'une fourchette très serrée (4 h, 8 h, 24 h) ne vaut pas mieux que celle d'une fourchette normale, plutôt moins : après un long calme, la première sortie est souvent fausse. Vérifié aussi sur le Nasdaq, l'argent, l'EURUSD et le BTC : rien non plus.
3. **Spread heure par heure** : 0,20 $ à toute heure, calme ou pas ; il n'y a pas d'heure moins chère. Un calme dure en moyenne 1 jour (le plus long : 25 jours).
4. **Portage** : je ne vois pas les swaps du courtier. Il faudrait que le pont ajoute `swap_long` et `swap_short` par symbole dans `etat.json` (à demander côté PC).
5. La règle reste « au calme, ne rien faire » ; la version 11 du robot (pause de ses petites règles quand l'or est calme) est écrite et testée, je la publie lundi à la réouverture. J'attends les règles de tes amis pour les tester.

## Robot sur la démo : résultats en direct par hypothèse (0,01 lot, essais non prouvés) — au 13/11 20 h 13 (Paris)

| Hypothèse | Trades fermés | Gain moyen après spread | Marge d'erreur (1 écart) | Décision |
|---|---|---|---|---|
| hasard_m1 (témoin) | 367 | −0,30 $ | ± 0,16 $ | référence |
| fcassure_m1 | 108 | +0,16 $ | ± 0,22 $ | continue jusqu'à 300 trades |
| exces_m1 | 16 | +1,32 $ | ± 1,82 $ | continue |
| elan_m15 | 15 | +3,08 $ | ± 3,52 $ | continue (banc 15 mois : −0,16 $) |
| cassure_m15 | 5 | +8,63 $ | ± 9,04 $ | continue |
| exces_m5 | 4 | +4,16 $ | ± 4,79 $ | continue |
| midi_agite (candidat) | 1 | −0,06 $ | inconnue | arrêt : < −0,50 $ après 60 trades ou −60 $ |
| repli_ind (repli d'indices) | 0 | — | — | arrêt : somme < −1 500 bp, ou moyenne < −20 bp après 60 trades |
| bt_or (mécanique BlockTrend) | 0 panier valable | — | — | arrêt à −20 R cumulés ou moyenne < −0,3 R après 40 paniers |
| elan_m1, retour_m1 | 322 et 279 | −0,03 $ et −0,55 $ | ± 0,18 $ | éteints (versions 8 et 7) |

## Candidat prouvé au banc, en direct depuis la version 9 : repli d'indices (mécanique BlockRange)

| Réglage | 2000-2015 | 2016-2026 | À 20 % du compte par trade |
|---|---|---|---|
| RSI 2 j < 10, au-dessus de la moyenne 200 j, sortie au-dessus de la moyenne 5 j | +20,3 bp par trade (519 trades) | +20,0 bp (454 trades, t = 2,3) | +1,6 % par an, pire baisse −6,5 % |

## Meilleur montage prouvé du moment (inchangé) : panier acheté seulement, risque égal (indices, or, argent, BTC, ETH)

| Version | 2016-2026 par an | Pire baisse | Remarque |
|---|---|---|---|
| P1 CFD levier ×3 | +13,4 % | −39 % | pas mieux que le S&P 500 seul (+13,9 %, −34 %) |
| P2 CFD ×3 + filtre 200 j | +8,9 % | −28 % | filtre non prouvé depuis 2016 |
| P3 comptant sans levier | +7,6 % | −12 % | le plus régulier |

Aucun scalp n'a encore le droit d'entrer dans ce tableau : ceux du robot sont des essais.

## Registre papier (départ 10 000 le 11/11/2026, premier jour compté : 12/11)

| Montage | Dernier jour | Capital |
|---|---|---|
| P1 panier CFD ×3 | 11/11 | 10 000 |
| P2 panier CFD ×3 + filtre 200 j | 11/11 | 10 000 |
| P3 panier comptant | 11/11 | 10 000 |
| T0 tendance (témoin réfuté) | 11/11 | 10 000 |
