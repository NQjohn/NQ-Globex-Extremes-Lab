# S02 clos dans Globex : aucune réussite ponctuelle

Premier calcul de la règle préenregistrée retest/horloge volume, exécuté depuis le dépôt **NQ-Globex-Extremes-Lab**, après migration locale. Source privée NQZ2026 TradingView minute lue à son ancien emplacement, sans copie des données brutes ni écriture dans Kestrel. Cinq séances2–6nov de normalisation ; treize séances9–25nov évaluées, toutes conservées, trois semaines dont une partielle. Thanksgiving et27nov en cours n'ont jamais été scorés.

| Horloge | Étapes | Signaux | Corrects ±10 | Corrects ±20 | Jours sans signal | Joint ponctuel |
|---|---:|---:|---:|---:|---:|---:|
| T,14minutes |1248|2|0/2|0/2|11/13|0/13|
| V,volume historique/100 |1372|1|0/1|1/1|12/13|0/13|

La porte de poursuite échoue. Aucune réussite ponctuelle par semaine. La zone V correspond à un seul HOD annoncé avec erreur17points (68ticks,6,11bps,0,0203D5). C'est un **cas frontière** : la première bougie minute contenant le HOD commence exactement à l'émission (delay_minutes=0). Il n'est donc pas strict au sens préfixé first_bar_start>émission, mais cela ne prouve PAS que le vrai tick de l'extrême était déjà passé. L'instant intraminute reste inconnu ; il restait429minutes avant clôture. Le premier texte de clôture avait incorrectement qualifié ce cas «après première occurrence» ; correction descriptive, aucun signal ou score changé. Le1/1zone a un IC Wilson descriptif très large [20,65 ;100] %, et n'est pas un modèle fiable démontré. Il n'est pas utilisé pour remplacer l'objectif ponctuel préfixé. Les deux erreurs T ont une moyenne584,625points ; aucune prétention à conclure sur toutes les règles de retest ou sur l'imprévisibilité du marché.

Le score de ce lot ne compare pas une nouvelle information externe : cadence de volume et géométrie d'étapes changent ensemble, sans trades agresseurs. Les prix publiés sont les vrais closes alors disponibles, jamais l'ancienne ancre. Maximum un H/un L, aucun remplacement. Ni les100unités, ni14minutes, ni5 %D5, ni la bande ne sont ajustés après résultat.

Avant premier gel/score, la condition de repli a été précisée pour sortir réellement de la bande de retest : max(10,25points ;5 %D5). Le brouillon importé au commit8901208 ne contenait pas encore cette garde ; provenance conservée, pas d'antidatage. Quatre tests synthétiques passent après correction, dont un cas où un petit repli restant dans la bande ne doit pas être un retest.

Audit PASS : normalisateurs et dates closes recalculés,2620étapes de clocks contrôlées indépendamment, trois signaux/prix courants/captures et hashes vérifiés. La machine de politique est partagée pour le replay ; source TradingView et convention de grille18–17 ne sont pas une certification indépendante fournisseur ou de réception en direct. Aucun fit, aucune collecte prospective raccordée. Les états/hashes individuels restent privés dans data/databento du laboratoire, ignoré par Git.

Migration séparée : commit89012083ac5faa72f63d6d7ff97d0c1b5492f228 prêt localement ; son push a été rejeté automatiquement pour absence d'autorisation explicite du payload de615fichiers dérivés privés. Aucune route alternative ni nouvelle tentative. S02 représente une poursuite locale autorisée dans Globex, pas une publication réussie. Les changements Fed/v57 préexistants restent hors des commits de cette recherche. Aucun trade, sourcePine, alerte ou capproduction modifié.
