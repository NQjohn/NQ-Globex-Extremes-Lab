# N14 figé — validation de recherche, pas activation

Version décision gelée9214672 ; choix18hQ01/00hmarginal_sum gelébe356ea ;
résultats développement152040a. Bundle exact de sources/paramètres/empreintes
dans candidate_bundle.json. La validation ne change ni modèles, ni banque,
tolérances, départage, contraintes ou objectif. Le meilleur contrôle conjoint
Q01 reste comparateur, pas remplacé silencieusement par le candidat marginal.

## Initialisation après2024, explicitement sans le test

Exporter les252 derniers labels x/y clos Q01 par horaire,252 derniers résidus
préquentiels par horaire (même banque que N14),20 derniers ranges connus Q01,
dates/end/publication/fit_end et SHA source. Labels/qualité Q01 inconnus exclus
des pools/ranges, jamais remplacés par zéro. État privé exporté depuis2017–2024
uniquement. Aucune lecture/initialisation implicite avec2025–août2026.
La période non observée après2024 reste non observée. Au départ les ranges/
pools peuvent donc être anciens : conserver exactement la règle des dernières
observations connues, journaliser dates/âge/gap et inclure les échecs d'entrée,
pas de warmup retiré après coup. Les nouveaux labels sont admis seulement après
clôture ET certification source, et influencent uniquement les prévisions suivantes.
Un résidu ne peut provenir d'une prévision brute calculée/consignée après deadline.

## Contrat d'entrée as-of et source actuelle absente

Adaptateur volontairement NON branché. Le pack reçoit un snapshot admissible
avec11features calculées selon nq_q01_cases, ancreclose, H/L préfixe àminuit,
D20 égal àl'état, identité/date de contrat, horaire/date de séance et fin du
calendrier produit, max_feature_available_at et max_received_at, hashes source
et calendrier. Aucun champ target/first/post/qualité finale courante n'est
accepté par l'interface prédictive. Les preuves d'admissibilité appartiennent
àl'adaptateur source : les flags déclarés ne sont pas une certification indépendante.

Source requise concrètement : bars NQ5m de tous les contrats nécessaires au
choix de volume de la dernière journée OBSERVÉE avant18h (égalité plus petit
instrument_id, règle réelle du code), puis4jours au même contrat pour les
features/ancre ; OHLC/volume, bar_start/end et réception réellement journalisée.
Mêmes11formules, D20 médiane20ranges clos, pas ATR ni TR de raccord. À18h
dernièreclose connue du contrat sélectionné, pas open de bougie future ; àminuit
préfixe réellement clos/reçu, sans bougie00h terminée. Le code historique
suppose available_at=bar_end ; en prospectif ne jamais antidater une réception.
Si la dernière barre n'est pas reçue àla deadline, elle n'est pas admissible.

Calendrier : séances Globex NQ, date cible distincte du dimanche18h civil,
America/New_York avec DST, interruptions/fermetures produit vérifiées, source
et version hashées AVANT inscription. Le calendrier2017–2024 ne certifie pas
le futur. Le pack exige un hash de calendrier prospectif admis ; aucun n'est
inventé ni téléchargé ici. Le flux actuel avec reçus, la certification des
snapshots et le calendrier futur ne sont pas encore établis. Ce sont les
entrées manquantes, pas une demande générale de permission ou d'achat.

## Exécution minimale

Module nq_n14_prospective : init depuis développement autorisé ; predict sur
snapshot admissible ; écriture exclusive par(session,clock,version) avec chaîne
de hashes ; update sur certificat de label CLOS ; evaluate après l'horizon.
Pas de feed, plateforme, ordre ou abonnement. Les tests synthétiques/dev ne
sont jamais la première prévision prospective. État modeprepared/noninscrit
par défaut. Inscription future doit fixer start/calendar/sourcecontract avant
la première prévision, sans utiliser un résultat pour choisir la date de départ.

HGB Q01 paramètres exacts/sklearn version du bundle, pool252/min60, banque252/
min60, transformations et résidus causaux, D20 de l'état. Les deux horaires
prédisent avant admission du résultat du jour. Raw prediction identique pour
Q01 et N14 ; à00h scénario C/logR physique puis somme ordonnée, à18hQ01 joint.
Ticks.25, zones±20, niveaux immuables. Warmup : paire diagnostique possible,
publication nonexploitable en échec ; manque d'entrée =>publicationmanquante.

Horodatages réels de calcul ET écriture enregistrés, jamais remplacés par
publication nominale. Tout calcul/écriture tardif produit publicationmanquante,
avec éventuel diagnostic tardif distinct, pas succès rétroactif. Pas de résidu
"préquentiel" créé àpartir d'une telle prévision tardive. Journal local exclusif
et hashé n'est pas une horodatation externe inviolable : une attestation externe
avant deadline est requise pour certifier indépendamment la chronologie.

## Plan d'évaluation figé avant toute donnée prospective

Premières260 séances éligibles après inscription, les deux horaires conservés,
aucun retrait d'inconnues/absences/warmup. Critère principal00h : différence
appariée du nombre de côtés capturés H+L (0..2) contre Q01. H,L,union et joint
secondaires obligatoires ; premières occurrences futures, reconnaissances/
mixtes et contacts séparés. Erreurs sur cibles connues avec n/manquants.
IC descriptifs par blocs4semaines,2000,seed26011 ; pas d'interprétation confirmatoire
avant horizon préfixé ni réglage sous surveillance. Le joint50% reste un cap,
pas le succès marginal ou union.18hQ01 est un protocole conservé distinct.

## Test rétrospectif désigné toujours fermé

Audit MÉTADONNÉES : brut hashf76cb2…924b0, fin06août2026 ; groupe1317 chevauche
2024/2025, jamais décodé ici ;223 groupes commencent>=2025. Fixtures NQ connues
Nov2026 ne recouvrent pas ce brut, mais interdisent "tout2025+jamaisvu".
Manifestes de cette branche déclarent des clôtures de lecture, pas un journal
exhaustif des accès d'autres chats/projets/utilisateur. L'indépendance globale
n'est PAS établie par footer/SHA/date de copie ou absence de logs. Aucun prix
du test n'est décodé/scoré par ce pack. Un éventuel usage rétrospectif exigerait
protocole final explicite et intégrité établie séparément ; aucun déclenchement
automatique. La voie préparée ici est prospective, encore non démarrée.
