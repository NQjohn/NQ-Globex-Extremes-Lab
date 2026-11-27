# N01 — rectification NQ, deux niveaux fixes à18h ou minuit

26 novembre2026, départ`3eb98eaccfb96bf81eed7563a89174d9372fbd33`.
Direction confirmée par lecture de la consigne humaine dans le chat pilote
`01a217c6-7d53-7e12-8cfb-c975361112d1` : NQ uniquement, niveaux HOD/LOD
quotidiens immuables, deux protocoles indépendants18h et00h NY, cible50%de
succès conjoint avec erreur<=20points de chaque côté. GC et reconnaissances
tardives arrêtés. Kestrel reste exclu. L’historique des études est conservé.
R2/alertes/production inchangés. Ce lot ne crée pas d’indicateur live validé.

MISSION_ORIGINAL lue dans le laboratoire NQ ; son80%et ses caps W1/W2 restent
historiques distincts. Ici largeur expérimentale constante40points par zone,
tick0,25, sans modifier aucun cap ou fichier de production. Aucun prix brut,
jeu de données ou source propriétaire redistribué.

## Données et calendrier

Seul fichier prix lu :
`D:/Projets/nq_globex_extreme_lab/data/processed/databento_5m_all_contracts_2017_2024.parquet`.
873000barres5m, 2017-01-02T23:00Z à2024-12-30T09:30Z ; source réelle Databento.
Contrôle strict max(timestamp)<2025. available_at=bar_end dans ce fichier,
mais le pipeline emploie explicitement available_at, pas seulement l’ouverture.
Pas de doublon timestamp/instrument_id. Qualité et calendrier audités avant scores.

Calendrier produit versionné du laboratoire :
`configs/cme_nq_calendar_2017_2024_v2.csv`, 2065séances dont70exceptions
à horaires historiques non certifiés. Ses segments traitent la pause NQ
16h15–16h30NY avant28juin2021, sa suppression ensuite, DST et clôtures prévues.
Les70exceptions restent éligibles, avec cible inconnue en métrique conservatrice
et sans entraînement. Pas de retrait des séances difficiles. Les trous de grille
5m hors interruption prévue rendent la cible inconnue, sans imputation.
Les imprimés additionnels à l’intérieur de la fenêtre large sont conservés et
inventoriés ; une absence de transaction n’est pas automatiquement une panne.

Contrat de la séance = volume maximal parmi les outrights de la dernière
fenêtre observée terminée, jamais volume final du jour prédit. Identité choisie
avant de lire les barres de la séance. Ancre = dernière clôture disponible du
même contrat avant publication ; aucun raccord de prix à travers un roll.
D = médiane des ranges de20séances connues clôturées, pas TR traversant un gap.
Une cible incomplète ne décide pas si la prévision pouvait être émise.

## État du test final

Le parquet brut NQ.parquet n’est pas décodé pour ce lot ; ses métadonnées seules
peuvent documenter la clôture du holdout du laboratoire. Le fichier isolé se
termine avant2025. Toutes les années2017–2024 ont déjà été explorées et sont du
développement réutilisé, même avec séparation chronologique interne.

Ne pas certifier « tout2025+intact » : les anciennes fixtures Kestrel ont déjà
exposé des observations NQ en novembre2026. Avant toute consommation d’un vrai
test, il faudra inventorier ses dates effectivement non consultées et geler
le modèle ; aucun emploi du holdout n’est autorisé par ce protocole.

## Publications et étiquettes

18h : aucune bougie18h achevée, pas même son open supposé connu. Dernière
clôture du contrat, normalement17h, avec week-end/jours fériés explicités.
00h : seules les barres available_at<=00h, donc la23h55close mais pas la00h00close.
Une paire H/L par variante/horaire, sans mise à jour. Les deux horaires sont
comparés séparément ; jamais le meilleur horaire par jour.

Cible de localisation entraînée : H/L du segment encore futur depuis l’ancre,
divisés par D. Pour prévoir toute la séance à minuit, chaque scénario futur est
transformé par max(high déjà connu,H futur), min(low déjà connu,L futur).
Les deux niveaux optimisent la couverture du HOD/LOD complet sous40points de
largeur. Un succès de prix attribuable à un extrême passé reste diagnostique,
pas un succès d’anticipation.

Deux prix diagnostiques chaque fois qu’une ancre/D sont connus. Si<60labels
clos, fallback ancre±D/2, statut abstention. Données réellement absentes :
niveaux indisponibles et échec global, aucun prix inventé. Après warmup, statut
prévision de recherche, confiance non vérifiée ; pas de sélection discrétionnaire
pour améliorer le taux. Masse d’entraînement enregistrée mais pas présentée
comme probabilité live calibrée. Aucune activation exploitable en production.

## Famille1 : quatre variantes bornées

Historique glissant252labels clos, minimum60 ; D20. À chaque horaire :
1. `median` : médianes marginales, baseline ;
2. `joint_global` : rectangle40x40 de masse empirique maximale, recherche exacte
   parmi tous les centres pertinents sur tick, pas uniquement medoid observé ;
3. `joint_context` : même optimisation sur75voisins de contexte ;
4. `joint_kernel` : mêmes75voisins mais poids gaussiens selon distance de
   contexte, échelle=distance médiane positive de ces voisins, sans réglage.

La méthode2 teste l’optimisation réellement conjointe ; la3 l’information du
préfixe/contexte ; la4 l’ablation de pondération. Pas de produit des probabilités
marginales ni de choix du meilleur signal après coup. L’optimiseur de rectangle
utilise un balayage et arbre de segments ; test contre recherche brute.

Variables7, toutes disponibles à publication, standardisation sur seul pool
d’entraînement : déplacement depuis ouverture de la fenêtre connue/D ; range
connu/D ; distance clôture–low connu/D ; rendement de la dernière heure de
cotation close/D ; log(D/ancre) ; distances aux high et low de la dernière
séance clôturée du même contrat/D. À18h fenêtre connue=dernière séance terminée,
à00h=préfixe de la séance en cours. Une séance/contrat manquant empêche les
features, pas une substitution avec des prix futurs. Pas de signal Kestrel.

## Séparation et métriques

Initial2017–2020 ; marche avant validation2021–2023 ; contrôle historique2024
déjà réutilisé, pas test intact. Le modèle gagnant de chaque horaire est choisi
sur taux joint **anticipé** en validation ; départage baseline puis ordre des
variantes ci-dessus. Gel selection.json et commit avant métriques2024. Tous
résultats négatifs et toutes variantes publiés ;8comparaisons primaires annoncées.

Sur toutes séances éligibles : captures marginales H/L et conjointes des prix
complets, captures conjointes strictement anticipées, fréquence, précision
conditionnelle, abstentions/cibles inconnues, erreurs et effectifs. Extrême
strictement futur si première bougie source commence>publication ; bougie
frontière séparée et jamais ordonnée favorablement. À18h, ceci est une borne
conservatrice pour les extrêmes dans les premières5min. À00h, les occurrences
passées ne comptent jamais comme anticipées. Cible segment futur distincte.

Retouches futures des niveaux et contacts des zones±20 après publication,
séparés des captures de l’extrême final. OHLC5m ne certifie pas un print exact
au tick ni l’ordre intrabougie : exclure la bougie frontière des retouches.
SemainesISO avec>=1séance prévue, frontières partielles conservées ; comptes
hebdomadaires et séries sèches. IC descriptifs bootstrap blocs circulaires
4semaines,2000tirages,graine26011. Effets de sélection multiple et historique
réutilisé signalés ; pas de preuve confirmatoire ni garantie50%.

## Reproduction

`python -X utf8 -B -m unittest research.kestrel.test_nq_n01`
`python -u -X utf8 -B -m research.kestrel.nq_n01 --prepare`
`python -u -X utf8 -B -m research.kestrel.nq_n01 --select`
Gel/commit, puis `--evaluate`. Journaux et modèles chiffrés privés sous
data/databento ; agrégats/manifestes sous research/kestrel/nq_n01_20261126.
Famille2 éventuelle : distributions conjointes lissées, protocole motivé et
gelé après diagnostic de la famille1, jamais une grille pour fabriquer50%.
