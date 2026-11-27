# I02 clos : aucun progrès prédictif démontré

Sur les 155 séances du 2 janvier au 6 août 2026 (5 cibles inconnues comptées en échec), le modèle temporel émet 251 signaux immuables, contre 308 pour le témoin autonome de midi. Maximum : un HOD et un LOD par séance, ±20 points chacun.

| Politique | HOD | LOD | Deux extrêmes | Au moins un | Au moins un strictement futur |
|---|---:|---:|---:|---:|---:|
| I02 temporel | 85/155 | 88/155 | 43/155 (27,74 %) | 130/155 | 10/155 (6,45 %) |
| Témoin midi | 98/155 | 111/155 | 62/155 (40,00 %) | 147/155 | 13/155 (8,39 %) |

Le contraste apparié des doubles captures est −12,26 points de pourcentage, IC descriptif 95 % [−19,35 ; −5,66]. Pour l'union strictement future : −1,94 point, IC [−6,25 ; +2,67]. Zéro double anticipation stricte pour les deux politiques. Les captures complètes sont surtout des reconnaissances du passé : distance médiane entre cours à l'émission et niveau de 200,25 points pour I02, 189,125 pour midi. Pour les captures déjà passées, le retard médian est de 370–375 minutes contre 460–465 minutes. Aucun indicateur anticipatif utile n'est démontré par ces taux complets.

Le seuil 0,50 a été sélectionné parmi trois seuils sur 2021–2023 avant le calcul 2026. Tous les coefficients et calibrateurs sont figés avant 2026 ; aucune modification après scores. 2026 reste du développement autorisé réutilisé, pas un test indépendant. De meilleurs scores de calibration de persistance que la fréquence passée ne compensent pas l'échec de la politique de publication.

## Diagnostic de catalogue, utilisant le futur

Avec centre sur la mèche initiale, capture finale ±20 ET cours à confirmation à moins de 20 points du centre : existence oracle H=60, L=26, joint=12, union=74 sur 155. Anticipation stricte oracle : H=21, L=8, joint=2, union=27. Les résultats sont identiques pour le catalogue I02 dédoublonné (3 830 candidats proches) et tous les horizons I01 (4 182). H4 masqué par priorité H1 n'explique donc pas le plafond dans cette fenêtre.

Ce sont des plafonds rétrospectifs du catalogue, jamais des taux réalisables. La proximité ≤20 est un filtre diagnostique de reconnaissance accessible, pas une nouvelle contrainte générale : une projection encore devant le prix peut légitimement être plus distante. L'échec de ce catalogue ne prouve aucune impossibilité générale.

## Vérifications et reprise

Audit local PASS : 2 479 journées sources, 91 512 lignes de features reconstruites, 108 pools mensuels, 11 refits sélectionnés, écart des scores rejoués nul ; 559 émissions vérifiées avec empreintes et cap de deux. L'algorithme de fit est partagé avec les replays : ce n'est ni une implémentation mathématique entièrement indépendante ni une certification du fournisseur ou d'une réception live.

Prochaine étape : comparer, par un diagnostic de support déclaré avant calcul, les nouvelles barres de records du préfixe et l'extrême courant à chaque clôture 5 minutes. Aucun nouveau fit, aucune recherche du meilleur délai de confirmation sur 2026. Séparer reconnaissance rapide d'un record et anticipation d'un futur nouveau record. Les métriques historiques et le cap restent inchangés.

Les résultats, audits et protocoles sont archivés localement ; données, poids de modèles et journaux de prix restent privés. Aucun worker actif, aucune activation, R2 inchangé. Le push n'a pas été retenté après le refus automatique ; l'autorisation directe reste en attente.
