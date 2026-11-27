# P-SD01 : prix courant, contexte de trajet et sélection relative

Protocole avant premier calcul de modèle, branche parallèle sélective du27nov2026. Objectif : quelques HOD/LOD fiables avec abstention, un H/un L maximum par Globex. Références fixes : signal±10points, zone±20. Aucun ordre, aucun nouveau delta/footprint inventé. Données2026 déjà réutilisées, mais cette expérience commence par2021–2023 et n'ouvre pas2026 si sa porte échoue.

## Différence précise et antécédents

I05 employait une régression logistique sur neuf variables puis un seuil absolu de probabilité ; I06 apprenait une continuation sur ces mêmes entrées et déclenchait trop tôt. Ici la cible est le **close courant**, pas le record ancien, et le modèle non linéaire représente explicitement la forme récente du trajet. Aucun gain contre I05 n'est attribué à un seul facteur : le contraste principal est TIME contre PATH, mêmes candidats/dimension/fit/règle de décision. Root018/020/N18 sont des antécédents de classification de niveaux candidats ; ce n'est pas une famille universellement nouvelle. Root040/057/060 concernaient des trajectoires pour une carte fixe à minuit ; S01/S02 sont des machines déterministes de rejet/retest. Rien de cela ne valide cette hypothèse.

Une condition est nécessaire pour un signal de prix courant : pour H, si close est à±10 du vrai HOD alors Hobservé−close≤10 puisque close≤Hobservé≤HOD. Symétrie L. Filtrer ce catalogue ne supprime donc aucun positif ponctuel à ce timestamp, contrairement à imposer un rejet H1/H4. Cela ne prouve pas qu'une cadence minute couvre toutes les occasions tick.

## Candidats et information

Cache minute NQ2020–2025 existant en lecture seule ; d'abord lecture filtréeavant2024. Même contrat/calendrier/labelsQ01 que les archivesI05. Toutes les775dates2021–23 gardées, inconnues et absences en échec. Prefix rompu au premier trou/incohérence ; pas de reprise. Candidats à chaque close minute à≤10du record du côté, au moins30minutes contiguës disponibles et publication≤clôture−60min. Centre=close réellement connu, immuable. L'ouverture d'une barre ne suffit pas à connaître sa fin.

14colonnes, normalisation D20 issu de20séances closes, volume historique horaireI05 déjà clos. TIME a les trois premières et11zéros ; PATH les14 :
1–3 fraction de séance active écoulée, sin/cos de l'heure NY ;
4 distance close-record/10 ;5 rangepréfixe/D20 ;6 déplacement side*(close−open séance)/D20 ;7 âge de DERNIÈRE occurrence observée du record/3600 ;
8–9 side*variation des closes5 et30minutes/D20 ;10 RV30=sqrt(sum delta_close²)/D20 ;11 efficacité30=side*sum(delta)/sum(absdelta) ;12 RVpréfixe/D20 ;13 log1p(volume5/somme médianes horaires connues) ;14 disponibilité du normalisateur volume.
Les transitions de pause ne sont jamais ajoutées àRV. Les30minutes doivent être réellement adjacentes. Volume indisponible : colonne13=0 et14=0, ce n'est pas un volume observé nul. Aucune valeur finale courante, première occurrence finale ou total du jour comme entrée.

## Fit et règle sélective uniques

Un HGBClassifier binaire par côté/méthode, paramètres fixes : log_loss,learning_rate.05,max_iter80,max_leaf_nodes7,min_samples_leaf100,l2_regularization10,max_bins64,early_stoppingFalse,seed271127,threads1. Cible=abs(close−HOD/LOD final)≤10. Fenêtre252dernières séances à labels connus closes avant l'open de la première séance du mois, min120 et20journées positives/20négatives. Poids total1par jour/côté, sans rééquilibrer les classes. Aucun fit2026.

Seuil de chaque méthode/côté : quantile pondéré99 % des scores **réellement préquentiels**, issus de modèles alors disponibles, sur252dernières séances closes scorées ; min60journées. Une journée a poids total1dans ce quantile. Il s'agit d'une règle de rareté, PAS de probabilité calibrée ni de confiance99 %. Les scores de jours à cible finale inconnue peuvent fournir ce seuil, puisque leurs entrées sont observables et aucun résultat n'est requis. Le jour à prévoir ne participe jamais au seuil.

Seuil figé au même cutoff mensuel que le modèle, avant l'ouverture de la première séance du mois ; aucun score de ce mois ne modifie ce seuil avant le refit suivant. Premier candidat dont score est STRICTEMENT supérieur au seuil, un par côté. Égalité ou indisponibilité=attendre/abstention, pas fallback au premier candidat. TIME et PATH ont chacun leur banque de scores hors temps, mêmes journées opportunités. Le seuil quantile99 et la capacité sont uniques : pas de grille ou abaissement après scores. Journaliser les jours donneurs, le refit courant, le seuil et les plages de scores : un changement de niveau brut entre modèles/régimes peut affecter cette règle et ne constitue pas une probabilité calibrée.

## Résultats et abandon

2020warmup,2021–23validation réutilisée, aucun choix sur2024/2025/2026. Rapporter précision conditionnelle, corrects/semaine et semaines vides, faux signaux, H/L/union/joint sur775, ±10/±20, erreurs points/ticks/bps/D20, délai/temps restant. Séparer anticipation(first1m>pub), détection dans5minutes, retard, frontière minute et horloge non certifiée. Inconnues restent échecs, erreurs seulement où vérité connue avec n.

Gate avant2026 : PATH au moins25captures ponctuelles, borne basse Wilson95 de sa précision>.50 et amélioration de précision surTIME avec borne basse bootstrap par semaines>0. Cette porte ne promet ni2–3bons événements/semaine ni une validation indépendante ; une fréquence faible est affichée, jamais masquée. Bootstrap2000semaines avec remise, seed271127 ; comparaisons indéfinies faute de signal rapportées, gate échoué si<100réplications définies. Si gate échoue, fermer sans2026 ni nouvelle grille. Si passe, préciser un finalfitavant2026 sur2020–25 avant d'exécuter une seule fois2026 comme développement réutilisé.

Compteur : deux méthodes de niveau, quatre modèles par mois ; pas quatre expériences indépendantes. Outputs individuels/features/modèles dans .private ignoré, seulement scripts/tests/protocole/agrégats dansGit. Parent assure commit/push. Tests causalité/prix/ticks/poison/poolclos et normalisationpoids avantgel. Aucun source propriétaire copié.
