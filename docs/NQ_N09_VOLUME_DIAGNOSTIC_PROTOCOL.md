# Alternative après rejet des deux pistes — volume relatif du préfixe

Le diagnostic gelé a donné score stable0,011pour âges et0,034pour
semivariances, sous0,10sur901cas initiaux/749validation. Aucun modèle de
ces familles n’est donc lancé, aucun seuil modifié. Ces négatifs restent
archivés. N08 est terminé et sauvegardé, aucun candidat proche50%.

Une seule alternative d’INFORMATION est préfixée avant ses associations :
le volume agrégé réel du préfixe18h–00h rapporté à ses20préfixes complets
antérieurs. N04 utilise des descripteurs de prix mais pas ce volume comme
variable de régression. Ce n’est ni un flux acheteur/vendeur, un nombre de
transactions, ni printed_seconds. Aucune donnée externe supplémentaire.

Antécédents consultés jusqu’àEXP057 : log_volume_360 et part de volume de
dernière heure existent dans le laboratoire v8 ;056étudie le nombre de
records OHLCV1s,057des transitions OHLC horaires. Le ratio proposé n’est
ni une ablation du nombre de records056, ni une nouveauté universelle.
Aucun doublon exact de ce ratio normalisé20en ablation HGB13/blank13 sous
notre protocole40retrouvé. Ne pas reprendre les taux W1/W2 comme nos résultats.

Pour chaque publication00h, même contrat/session et source2017–2024 :
filtrer timestamps dans[pub−6h,pub), timestamp>=début de session,
available_at<=pub. Exiger les72slots5min exacts, uniques, barend=t+300,
volumes numériques finis non négatifs et totalV>0. Aucun remplissage ou
zéro inventé ; le total réellement nul est signalé mais log-ratio indisponible.
La qualité du jour FINAL n’entre jamais dans ce contrôle du préfixe.

Avant ajout du préfixe courant, choisir les20derniers préfixes complets
positifs dont publication<pub_courante, indépendamment de la certifiabilité
des HOD/LOD finaux de ces jours. x=log(V_courant/médiane(V_passé20)).
Pas de clipping, autre fenêtre, seuil d’activité ou transformée concurrente.
Disponibilité insuffisante : x=None, pas0. Les contrats peuvent différer
entre dates, mais chaque somme est intra-contrat sélectionné ; aucun prix
inter-contrats ou gap de roll ne participe au volume.

Diagnostic seulement à00h : erreurs brutes préquentielles blank13/N04,
2017–2020initial et2021–2023validation, aucune association d’erreurs2024.
Deux corrélations de Spearman (x versus erreurs SIGNÉES C/D20 et logR),
même règle que précédemment : signe commun, minimum des valeurs absolues,
maximum des deux, seuil0,10inchangé. Bins quartiles définis sur initial et
appliqués àvalidation, effectifs et tous résultats conservés. Cette étape
est adaptative sur développement réutilisé, pas une étude indépendante.

Si cette alternative est justifiée, protocole modèle séparé avant scores :
UNE nouvelle branche à00h avec11variables+[x,0], contrôle blank13 N08
réutilisé exactement sans refaire ses fits. Même HGB/labels/pool/banque et
zones, aucune combinaison avec ages/semivariances/weekday/N05/N07. Le
compte du nouveau modèle devra être fixé avant son exécution. Aucun prix2025+,
confiance live ou activation. Si le diagnostic échoue, le dire sans prétendre
que cette alternative doit fonctionner.
