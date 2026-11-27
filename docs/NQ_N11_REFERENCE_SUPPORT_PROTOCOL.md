# N11 — diagnostic de support de niveaux structurels, avant scores

Rupture étudiée : publier directement des anciens hauts/bas comme prix des deux
niveaux plutôt que déplacer une loi de résidus C/logR. Hypothèse économique
modeste : des limites de prix déjà négociées peuvent rester des repères des
extrêmes suivants. Ce n'est pas une affirmation de liquidité, d'ordres reposants
ou de retour garanti. Avant de construire un sélecteur, vérifier si le support
figé contient assez souvent une paire correcte pour rendre50% possible.

Antécédents : EXP011/012 liquidity emploie hauts/bas/milieux jour/semaine/mois
comme variables des distributions ; EXP029 Powell emploie FVG/OB observés comme
contexte ; EXP041 ajoute Quant/Kestrel, exclus ici. N03/path,N07,N10 transportent
ou pondèrent des scénarios ; N11 évalue une contrainte de support de PRIX réels
disponibles, sans ces modèles. Aucune nouveauté générale revendiquée ; aucune
grille des périodes/offsets, aucun nouvel achat/dataset/cross-asset.

Support fixé avant scores : pour le contrat sélectionné courant, dernières
1/5/20 séances terminées CONNUES Q01 de ce même contrat sélectionné lors de ces
séances ; maximum des highs et minimum des lows de chaque fenêtre. Pas de prix
soustraits entre contrats, ni retour à un autre contrat pour compléter une fenêtre.
Fenêtre indisponible => pas de repère correspondant, pas de prix inventé.
Seulement sources dont end<publication. Àminuit, ajouter H/L du préfixe connu
available_at<=publication, jamais le target ou first final courant. À18h aucun
extrême du jour courant. H candidats=H1,H5,H20[,Hprefix] et L candidats=L1,L5,
L20[,Lprefix]. Dédupliquer, ticks.25 inchangés, paire admissible H>=L.

Diagnostic uniquement, aucune méthode publiée/sélection d'un côté réel : en
utilisant explicitement la vérité FUTURE, compter s'il existe AU MOINS une paire
admissible dans cette liste telle que les deux erreurs soient<=20. C'est un
oracle de support, plafond pour CETTE bibliothèque exacte seulement, jamais un
indicateur accessible ni plafond du marché. Reporter marges, compte des repères,
indisponibilités et toutes séances par année/cohorte/heure, inconnues en échec.
Si même ce diagnostic reste sous50% sur validation2017–2023 réutilisée, fermer
cette bibliothèque sans entraîner un sélecteur ni ajouter des offsets après coup.
2024 ne sert pas à décider : ne pas calculer ses captures dans ce lot.

Pas de nouveaux modèles de niveaux : cumul34 inchangé, diagnostic distinct.
Empreintes Q01 vérifiées, support enregistré à publication avant lecture du label
courant, poison target/first courant et labels futurs requis. Aucun prix2025+.
Si le support est insuffisant, préciser l'information absente : prix des extrêmes
nouveaux hors des anciens repères ; ne pas attribuer cet échec à un mauvais
sélecteur, ne pas promettre qu'un nouvel indicateur puisse combler ce manque.
