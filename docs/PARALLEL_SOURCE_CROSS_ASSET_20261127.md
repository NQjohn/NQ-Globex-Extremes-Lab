# Branche parallèle — source intermarchés et contraste proposé

Portée : inventaire borné, aucun achat/contact, aucune interface TradingView par cet agent. Les sources Kestrel restent en lecture seule. La mission du 27 novembre prime les anciennes exclusions de 2025+ ; l'absence avant 2025 ne disqualifie plus une source pour un essai 2026.

## État documentaire avant décodage prédictif

Les fichiers PKiller ES/YM/RTY minute sont des exports de continus, sans colonne instrument/échéance. L'exporteur indique des identifiants tels CME_MINI:ES1! et CBOT_MINI:YM1!, via request.security_lower_tf(time,OHLCV). Les timestamps sont des secondes Unix ; ils correspondent au début de minute, pas à une réception historique. Les ajustements et le contrat actif par jour ne sont pas certifiés par ce CSV. Les fichiers minute recensés couvrent fin juin/juillet–12 octobre 2026 ; les 5m remontent à mai2025. Ils ne couvrent pas novembre.

**Correction d'une hypothèse de l'inventaire ancien :** data/build_dataset.py dans lod_hod_final convertit les timestamps UTC vers America/New_York puis supprime le fuseau. Les es_1m/es_5m.parquet de ce projet stockent donc du **NY naïf**, et ne doivent pas être lus comme UTC sans correction documentée. L'ancien inventaire v25 les supposait UTC uniquement pour inventaire. Aucun fichier/score ancien n'est modifié ici.

Il existe une période commune NQ/ES/YM/RTY en juillet–6août, mais pas de preuve suffisante d'identités/ajustements pour promouvoir un test sur les continus bruts. Une comparaison de différences de prix serait invariante à une translation constante sur le préfixe, mais cela ne prouve pas que la transformation fournisseur est effectivement constante ni qu'aucun changement de contrat intervient. Le parent inspecte un export séparé **ESZ2026 novembre** dans le navigateur intégré ; c'est la meilleure source candidate pour être appariée au **NQZ2026 novembre** réellement acquis.

Antécédent EXP033 : facteurs CFD EURUSD/or/GER40 sur 2023–2024 partiels et représentation six heures à minuit. La présente hypothèse est une non-confirmation instantanée entre deux futures US à échéance identifiée ; elle n'est pas une nouvelle découverte universelle du classement ou des divergences.

## Une hypothèse préannoncée, seulement si le gate source passe

Mécanisme : lors d'un rejet proche d'un nouveau record NQ de séance après le début du marché actions US, l'absence d'un nouveau record ES du même côté peut indiquer une poussée moins largement confirmée. Il faut comparer ces événements aux rejets confirmés, pas ne regarder que les vrais HOD/LOD.

Contraste sans fit, deux politiques seulement, sur les 18 séances ordinaires du 2–25novembre déjà définies par le parent ; Thanksgiving26 et27partiel restent hors de ce lot avant scores. Fenêtre de publication **10:00–12:00 NY**, choisie a priori pour éviter les premières trente minutes de l'enchère cash et rester un essai borné, pas à optimiser sur les horaires des extrêmes. Toutes les 18dates et les quatre semaines (dont bornes partielles) restent au dénominateur.

À chaque minute NQ/ES close, avec préfixes complets de même session et contrat :

- H : NQ high de la minute dépasse strictement d'au moins un tick le record NQ antérieur, close<open et high−close≤10points. L symétrique : low au moins un tick sous le record antérieur, close>open, close−low≤10.
- **B**, témoin : premier rejet satisfaisant ces conditions par côté.
- **D**, divergence : même premier rejet, mais le high ES de cette minute est au moins un tick SOUS le record ES antérieur (L : low ES au moins un tick AU-DESSUS). On ne sélectionne jamais un côté réel futur pour conditionner l'autre. Un préfixe ES indisponible fait abstention commune B/D, pour isoler le contenu à couverture commune ; aucune séance retirée.
- Publication nominale fin de minute, centre=close NQ courant au tick0,25, immuable ; disponibilité de fin de barre est une hypothèse de replay, pas une preuve de received_at. Aucun décalage de réception inventé. Maximum un H/unL, deux total.

Signal ±10, zone ±20 séparée ; pas de largeur proportionnelle ajoutée dans ce contraste. Rapporter précision des publications, faux signaux, corrects/semaine, semaines/jours sans signal, H/L/union/joint sur toutes dates, erreurpoints/ticks/bps et unités de range du préfixe connu (pas ATR inventé), anticipation stricte first_minute_start>émission, détection proche jusqu'à5min, confirmation tardive/frontière. Compter aussi toutes les occasions avant cap et leur issue, sans les transformer en une politique oracle.

Réfutation / poursuite bornée : fermer si D n'atteint pas 60% de captures ponctuelles OU produit moins de4captures ponctuelles sur le lot (environ une/semaine) OU ne dépasse pas la précision de B. Si la porte passe, ce ne serait qu'un candidat exploratoire sur un faible effectif, à tester sur une nouvelle période gelée ; jamais une preuve de fiabilité live. Aucun seuil de temps/rejet/divergence, autre actif, décalage ou variante après scores.

Gate source obligatoire avant calcul : contrat ESZ2026 explicite et NQZ2026, epoch/zone correctement interprétés, OHLC physiques/ticks, grille produit 18–17 des jours ordinaires, absence de doublons, bornes disponibles/dernière minute partielle exclue. Aucun mélange d'un continu ajusté avec ces outrights. Les informations non démontrées restent telles, pas de pseudo-delta/footprint.
