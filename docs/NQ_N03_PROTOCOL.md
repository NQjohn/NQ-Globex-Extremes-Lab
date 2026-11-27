# N03 — centre et amplitude, gel avant scores

2017–2024 est du développement réutilisé. Le test désigné NQ 2025+ reste
fermé. Deux protocoles indépendants à 18h et 00h America/New_York ; mêmes
2065 séances calendaires et cibles complètes que N01. À minuit, les extrêmes
déjà réalisés ne deviennent pas des anticipations. Deux centres de zones
immuables, tick 0,25 ; tolérance 20 points par extrême, largeur 40 inchangée.
Inconnues et abstentions échouent au taux global. Aucun GC, Kestrel ou R2.

## Diagnostic et hypothèse

Identité exacte : max(|Hhat-H|,|Lhat-L|)=|Chat-C|+|Rhat-R|/2,
C=(H+L)/2, R=H-L. Sur les 247 cibles connues de 2024, N02 global à 18h
a des erreurs médianes C=74 et R=90,25 points. Donner le vrai centre
produirait seulement 67 succès de prix ; donner la vraie amplitude, 44.
Ces deux oracles emploient le futur : diagnostic uniquement. L'erreur de
placement et celle d'amplitude comptent donc toutes deux. À minuit N02
global sous-estime l'amplitude dans 226/247 cas, après projection physique.

Registre parallèle lu jusqu'à 055 : 035 modifie la géométrie des partitions
de forêt ; 043/044 leurs objectifs ; 050 les parts de variance par phase ;
051 transporte une sévérité locale avec LOO. N03 est une régression linéaire
régularisée de C et log(R), avec erreurs **préquentielles**, et non un
nouveau réglage de ces familles closes. Les résidus/transport ont des
antécédents (023/034) : pas de revendication de nouveauté ou validation
indépendante. Le laboratoire W1=50 et ses cohortes diffèrent de nos 40 points ;
aucune comparaison brute de taux.

## Trois variantes bornées, deux horaires : six comparaisons supplémentaires

1. `ridge_point` : sept variables N01 inchangées. Cible ((C-anchor)/D,
   log(R/D)), D=médiane des vingt amplitudes complètes connues précédentes.
2. `ridge_residual` : même régression ; banque des 252 dernières erreurs
   appariées de prévisions réellement antérieures. Transport dans C/log(R),
   puis rectangle exact maximisant les captures conjointes de scénarios.
3. `ridge_path_residual` : même méthode avec quatre variables clôturées :
   racine somme des variations de clôtures au carré sur dernière heure et
   fenêtre connue, efficacité directionnelle, déplacement sur quatre heures.
   Hypothèse : distinguer trajet agité et déplacement directionnel, sans
   multiplier les fenêtres ni sélectionner après scores.

Régression sur 252 labels au maximum, minimum 60 ; standardisation ajustée
sur ces labels seulement, intercept non pénalisé, ridge lambda=10 fixé.
Banque résiduelle minimum 60. Chaque résidu provient d'un modèle dont labels
et standardisation précèdent sa publication ; entrée en banque seulement
après clôture de sa cible. Les prévisions des deux horaires sont produites
avant ajout des labels du jour. Aucun LOO ou résidu in-sample. Banque de
résidus ne signifie pas probabilité calibrée.

Rhat=max(0,25,D*exp(clip(logRhat,-10,10))) ; H/L=C±R/2. Scénarios physiques
H>=L, projection à minuit sur les H/L déjà connus, puis ticks et rectangle
exact de N01. Même projection pour les points. Les bornes exponentielles
sont des gardes numériques, jamais des changements de largeur des zones.
Repli diagnostique anchor±D/2 en échauffement, statut abstention. Aucune
probabilité de confiance ni filtre de publication appris dans ce lot.

## Validation et compte rendu

2017–2020 échauffement ; 2021–2023 sélection chronologique entre les trois
variantes, séparément par horaire, sur succès conjoint strict (les deux
premières occurrences après publication), égalité ordre ci-dessus. Geler
le choix avant agrégation 2024. 2024 reste du développement déjà consulté.
Rapporter toutes les variantes, baseline N01/N02 sur les mêmes séances,
conjoint prix/strict, marges, fréquence/abstention, contacts futurs, erreurs
C/R et identité, IC descriptifs bootstrap quatre semaines comme N01.
Tentatives cumulées locales N01=8, N02=4, N03=6 : 18, hors 055 lots parallèles
non additionnables en variantes. Aucune activation production.
