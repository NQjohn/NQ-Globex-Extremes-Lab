# Décision avant fit N09 — diagnostic borné des erreurs préquentielles

N08 négatif archivé avant ce diagnostic. Aucun score de modèle N09 n’a
été consulté.2017–2024 a déjà été réutilisé dans la recherche ; ce diagnostic
ne constitue pas une validation indépendante. Aucun prix2025+ ouvert.

Comparer DEUX familles physiques àminuit sur les mêmes prévisions brutes
blank13 N08 (exactement identiques à N04, audit N08), avec erreurs C/D20 et
logR déjà définies. Relations calculées uniquement sur2017–2020initial et
2021–2023validation, sans calcul d’association des erreurs2024. Construire
cependant la disponibilité des features sur toutes les séances sans jamais
utiliser la qualité FINALE du jour pour les rendre disponibles ou non.

1. Semivariances de variations de clôtures adjacentes du préfixe observé :
   [sum(max(delta_close,0)^2),sum(min(delta_close,0)^2)]/D20². Uniquement
   paires de barres5min adjacentes, même contrat/session, clôturées et
   available_at<=publication. Deux coordonnées, aucune inférence de flux
   acheteur/vendeur ou orderflow. Manquant si aucune paire adjacente ou D20
   indisponible ; un préfixe réellement plat produit deux zéros observés.
2. Âges en heures des high/low OBSERVÉS du préfixe : publication moins
   available_at de la DERNIÈRE barre clôturée qui atteint chacun. Pas du
   temps exact de tick ou première occurrence. Les extrema reconstruits
   doivent égaler c[past]. Ne jamais utiliser c[first],c[target],l’état
   réalisé du jour ou strict_joint/both_future comme feature.

Sources : même parquet2017–2024, mêmes contrats et session18h–00h du
protocole de base. Filtrer les barres avant tout calcul : début de session,
contrat sélectionné et available_at<=publication. Les futurs prix, labels
et qualité finale peuvent être empoisonnés sans changer les features.

Antécédents lus : extension_context.path_features du laboratoire v8 possède
path_up/down_rv (racines des sommes carrées) et path_age_high/low (âges
normalisés par durée). Les deux informations ont donc déjà des antécédents,
pas de nouveauté universelle ; chercher un doublon exact local HGB13/blank13
àlargeur40 avant tout fit, pas simplement renommer une famille close.

Règle de priorité fixée avant le diagnostic : quatre corrélations de
Spearman par famille (2coordonnées ×2erreurs SIGNÉES C/logR). Une paire
n’est stable que si le signe est identique entre initial et validation ;
score=min(|rho_initial|,|rho_validation|). Score de famille=maximum de ses
quatre paires stables. Une famille doit atteindre0,10 pour motiver un essai
borné ; sinon aucune des deux n’est retenue par cette règle, et une autre
information disponible devra être auditée explicitement. Maximum des deux
scores, égalité âges en premier. Pas de seuil ajusté après lecture.

Ces associations motivent une hypothèse, pas un gain de modèle. Rapporter
toutes les corrélations/effectifs et des quartiles descriptifs dont les
bornes sont calculées sur initial puis appliquées àvalidation, sans choisir
un sous-groupe de succès. Bins vides conservés. Aucun score2024 dans cette
priorité, aucune masse transformée en confiance.

Après cette décision seulement : protocole N09 d’UNE famille àminuit,
mêmes paramètres N04, paire de colonnes ajoutées aux11et contrôle blank13
N08 réutilisable si matrice/historiques/procédure restent identiques. Ne pas
refaire les fits du blank ou les compter comme confirmation indépendante.
Préannoncer le compte de nouvelles évaluations avant ses propres scores.
