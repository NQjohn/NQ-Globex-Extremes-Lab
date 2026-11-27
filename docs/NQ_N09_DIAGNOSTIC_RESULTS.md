# N09 — diagnostics bornés, aucune nouvelle méthode promue

N08 terminé : le weekday retenu à18h obtient4/259 succès de prix complets,
contre9/259 au contrôle ; àminuit le contrôle retenu reste11/259. Blank13
reproduit exactement le contrôle11 ; aucune confirmation indépendante.
SHA N08 distant vérifié :1b7281bb675f53eab477d675fb054c4b63448b03.

Les diagnostics suivants utilisent seulement les erreurs brutes PRÉQUENTIELLES
N04/blank13, sur901 cas initiaux et749 cas de validation connus àminuit.
2017–2023 est du développement réutilisé ; aucune association avec les erreurs
2024 n'a été calculée pour choisir ces familles. Les audits d'existence de
features recensent2024 sans calculer de performances prédictives.

Règle gelée : corrélation Spearman de même signe dans les deux cohortes ; score
égal au minimum des deux valeurs absolues, maximum sur les coordonnées et les
erreurs signées C/D20 et logR. Seuil de poursuite .10, non abaissé après lecture.
Ce filtre exploratoire ne prouve ni utilité prédictive ni absence universelle
d'interactions non linéaires. Les essais de diagnostic ne sont pas des fits de
nouveaux modèles. Le cumul des évaluations de méthodes reste32.

| Famille | Score stable maximal | Décision préfixée |
|---|---:|---|
| Âges des derniers contacts du high/low du préfixe | .01143 | rejetée |
| Semivariances des variations positives/négatives des closes connues | .03422 | rejetée |
| Log du volume18h–00h / médiane des20 préfixes complets antérieurs | .00000 | rejetée, deux signes inversés |

Les âges sont mesurés depuis available_at de la dernière bougie clôturée
atteignant l'extrême du PRÉFIXE, jamais depuis c.first (extrême FINAL).
Les semivariances sont des sommes de variations de prix au carré, pas un
orderflow. Le volume est une activité observée non directionnelle, pas un flux
acheteur/vendeur. Sources existantes seulement, même contrat par préfixe.
Les antécédents market_math/v8/path et EXP056/057 sont documentés dans les
protocoles ; aucune nouveauté universelle ou indépendance revendiquée.

Pour le volume, rho initial/validation : C=.00757/−.01033,
logR=.09131/−.05414. Disponibilité initiale1002/1031, validation775/775,
2024=258/259 ; huit cas initiaux avec base disponible mais volume indisponible.
Aucun zéro inventé pour un préfixe incomplet ou une normalisation sans20 sources.
Les tests couvrent le poison des barres futures, des contrats étrangers et des
labels/horaires finaux courants ; une qualité finale inconnue ne supprime pas
rétroactivement l'information observable du préfixe.

La découverte de l'écart de qualité fournisseur impose Q01 avant toute nouvelle
comparaison de méthodes. Ces diagnostics restent sur l'ancienne révision et ne
doivent pas être présentés comme confirmatoires sur Q01. Aucun fit N09 n'est
justifié par le filtre annoncé ; ne pas inventer un candidat, une probabilité
calibrée ou un progrès vers50%. La priorité est le replay de contrôle Q01 avec
les13 labels retirés de l'apprentissage et du D20, toutes2065 séances conservées.
Un futur contraste d'information devra avoir une justification indépendante et
un protocole écrit avant scores, ou exposer explicitement que le filtre actuel
ne la justifie pas. Le test2025+ reste fermé ; R2 et production inchangés.
