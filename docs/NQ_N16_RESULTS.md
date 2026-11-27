# N16 : séparation des extrêmes à l’intérieur des bougies

Deux nouvelles évaluations àminuit,43cumulées. S représente signe/durée/range/ambiguïté combinés ; contraste principal order13−quality13, même dimension et disponibilité. Pas l’effet pur du seul ordre. Source5s existante pré2025,71parents18:00–23:50,lag65s,contrat Q01 inchangé. Aucun prix2026lu ou nouveau seuil choisi.

Sélection2021–2023 : reference11=269côtésfuturs, quality13=269côtésfuturs, order13=273côtésfuturs ; choix gelé **order13**.

|2024réutilisé|H|L|Joint|Union|Unionfuture|
|---|---:|---:|---:|---:|---:|
|reference11|72/259|73/259|9/259|136/259|78/259|
|quality13|72/259|73/259|9/259|136/259|78/259|
|order13|77/259|67/259|10/259|134/259|78/259|

- order13 moinsquality13/H :+5/259,+1.93,IC[-0.77;+4.91].
- order13 moinsquality13/L :-6/259,-2.32,IC[-5.12;+0.00].
- order13 moinsquality13/joint :+1/259,+0.39,IC[-1.89;+2.67].
- order13 moinsquality13/union :-2/259,-0.77,IC[-4.25;+2.31].
- order13 moinsquality13/future_sum :+2/259,+0.77,IC[-3.53;+5.02].
- order13 moinsquality13/future_union :+0/259,+0.00,IC[-3.54;+3.08].
- order13 moinsquality13/strict_joint :+2/259,+0.77,IC[-1.15;+2.70].
- order13 moinsreference11/H :+5/259,+1.93,IC[-0.77;+4.91].
- order13 moinsreference11/L :-6/259,-2.32,IC[-5.12;+0.00].
- order13 moinsreference11/joint :+1/259,+0.39,IC[-1.89;+2.67].
- order13 moinsreference11/union :-2/259,-0.77,IC[-4.25;+2.31].
- order13 moinsreference11/future_sum :+2/259,+0.77,IC[-3.53;+5.02].
- order13 moinsreference11/future_union :+0/259,+0.00,IC[-3.54;+3.08].
- order13 moinsreference11/strict_joint :+2/259,+0.77,IC[-1.15;+2.70].

Pour future_sum,l’unité est côtés/100séances, pas probabilité ; autres contrastes en points de pourcentage. Inconnues/absences en échec sur toutes les dates ; aucune retouche assimilée à capture. Même projection physique/ticks. Source partiellement certifiable, temps5s et lag nominal ne sont pas ts_recv. Pas de performance indépendante ou activation.

Audit :2055profils réagrégés indépendamment,source5s relue sur21journées prédéterminées/1491parents,3828décisions vérifiées par comptage matriciel indépendant,6refits,banques causales et captures/temps vérifiés. Audit d’implémentation, pas validation externe.

## Décision scientifique

bounded N16 contrast completed; no robust future-side gain established. Choix de validation conservé :order13. Aucun réglage après ces scores, aucun nouveau test2026.

Source,initial :1022/1031contextes disponibles ; raisons{'no_matching_native_contract': 1, 'available': 1022, 'parent_grid': 8}. Aucune séance retirée.

Source,validation :775/775contextes disponibles ; raisons{'available': 775}. Aucune séance retirée.

Source,evaluation :258/259contextes disponibles ; raisons{'available': 258, 'no_matching_native_contract': 1}. Aucune séance retirée.

validation : quality13 reproduit les niveaux de reference11 sur775/775jours et son statut sur775/775. Une identité est une duplication, pas une confirmation indépendante.

evaluation : quality13 reproduit les niveaux de reference11 sur259/259jours et son statut sur259/259. Une identité est une duplication, pas une confirmation indépendante.

reference11 : publications258/259,inconnues12,passé-seul58,mixte5,frontière0. MAE H87.94,L101.71,biais H-68.30,L+80.37,C_MAE82.09,R_MAE151.78,n=247. Contacts futurs niveau H/L174/163,zone199/186,distincts des captures.

quality13 : publications258/259,inconnues12,passé-seul58,mixte5,frontière0. MAE H87.94,L101.71,biais H-68.30,L+80.37,C_MAE82.09,R_MAE151.78,n=247. Contacts futurs niveau H/L174/163,zone199/186,distincts des captures.

order13 : publications258/259,inconnues12,passé-seul56,mixte4,frontière0. MAE H88.56,L100.87,biais H-67.37,L+76.44,C_MAE82.39,R_MAE147.97,n=247. Contacts futurs niveau H/L172/163,zone203/181,distincts des captures.

L’information existe dans le cache et passe les tests de construction, ce qui ne suffit pas à démontrer un progrès prédictif. Aucun plafond universel ou formule cachée n’est déduit des échecs. Ne pas retuner signe/durée/range/lag/fenêtre/résolution après ce lot. Les données2017–2024sont réutilisées ;2026est déjà consommé parN14 et n’a pas été lu ici. Un autre candidat nécessiterait un nouveau protocole et une validation honnête distincte.

Contrôles finaux :4tests source N16 et11tests ciblés du checkpoint passent ; intégrité projet PASS,60références de développement. Banc historique R15 `--require-exact` : échec attendu avec5écarts anciens inchangés. Ses fixtures NQnovembre2026 déjàexposées sont hors des données d’apprentissage/évaluation N16 ; aucun retest du parquet2026désigné. Sources R2/alertes/MTF identiques. Aucun push tenté après le refus automatique et la demande d’autorisation directe toujours en attente. Suite limitée : N17source d’options non identifiée,archivé non exécuté ; N18revue de texte uniquement, classement candidat déjàtestéEXP018/020, éventuel contraste limité de cible temporelle.
