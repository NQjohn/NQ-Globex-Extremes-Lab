# I07 proposé : trajectoire multihorizon et anticipation stricte

**Statut après clarification de John : candidat conservé, NON RETENU et non exécuté.** H1/H4/volume sont des exemples, pas des ingrédients obligatoires. La comparaison ouverte et le choix suivant sont dans `NQ_I07_MECHANISM_COMPARISON.md` ; aucun résultat n'a guidé un réglage de ce protocole.

**Protocole seulement, aucun fit.** I06 ne gagne rien sur le premier candidat et émet surtout dès18:01. Son label de capture d'un record courant est monotone : attendre le rapproche de l'extrême final, mais peut faire perdre toute occasion proche. I07 change explicitement **la cible d'apprentissage, l'information et la règle d'arrêt**. Seul le contraste entre ses nouvelles branches, toutes identiques sauf colonnes masquées, pourra attribuer un effet à l'information. Aucun gain annoncé contre I06 pour le seul effet des features.

## Cible et catalogue

Mêmes minutes closes proches du record H/L (distance close-centre≤20), mêmes sources/cache2020–2025, calendriers/contrats et cutoffend−60, aucun filtre sweep obligatoire. Centre = record observé courant, ticks0,25, ±20 immuables. Un H/un L maximum, deux signaux TOTAL, abstention possible.

Pour chaque côté, **y=1 si** le centre est à≤20 de l'extrême final COMPLET **et** sa première occurrence minute finale commence STRICTEMENT après émission ; sinon0. Le label n'est connu qu'après clôture. Grille minute entière valide, extrema identiques aux cibles5m et floor5min(first1m)==first5m nécessaires : sinon label d'entraînement inconnu, pas0 inventé. Ces journées ne sont pas retirées des évaluations globales et ne filtrent jamais les décisions courantes. Prix complet/joint sur toutes séances toujours rapporté ; strict5m commun et strict1m certifié séparés. Aucun horizon futur supplémentaire choisi après scores.

## Une hypothèse, trois branches

Mécanisme réfutable : vitesse/décélération avant un nouveau record final, rejet de niveaux antérieurs et effort de volume par déplacement apportent une information d'anticipation au-delà de l'heure. Ce ne sont ni manipulation prouvée ni delta/agresseur.

Même matrice26colonnes, mêmes fits/labels/poids/jours :

| Branche | Colonnes numériques actives |
|---|---|
| T : temps + disponibilité |3temps +10flags/ratios de couverture ; autres colonnes0|
| P : T + trajet |11colonnes de trajet ;2colonnes volume0|
| F : P + volume |toutes26colonnes|

Temps : fraction de séance écoulée, sin/cos minuteNY. Les flags partagés rendent explicite que T contrôle aussi la disponibilité, pas uniquement une sinusoïde pure : couvertures5/15/60, H1/H4 disponibles, open00connu, D20valide, closeprécédent adjacent, normalisation volume courante et fenêtre5connues. Zéro de feature indisponible toujours accompagné du flag ; pas d'imputation d'un prix manquant.

Trajet, orienté s=+1 H/−1 L : déplacements des closes sur5/15/60minutes ACTIVES du préfixe /D20 ; accélération v5−v15 (v_h= déplacement normalisé /nombre réel de transitions, minimum1) ; range60/D20 ; âge dernière occurrence observée du record /durée séance ; distances s×(close−référenceH1/H4)/D20 ; deux indicateurs rejetH1/H4 ; position s×(close−open00)/D20.

Fenêtres tronquées au début de séance avec couverture explicite ; seules barres réellement observées, pas de trajet intrabougie inventé. Références = dernier haut H ou bas L de H1/H4 CLOS, ancrageGlobex18NY/DST, même contrat/préfixe ; tous slots actifs attendus requis. Référence disponible au plus tard au DÉBUT de la minute testée, jamais une bougie qui la contient. Rejet = close précédent adjacent du bon côté de la référence, mèche dépasse≥1tick, close courant réintègre strictement ; confirmé seulement à fin de minute. Open00 absent avant fin de la minute00:00–00:01 ; jamais substitué au dernierclose ou rétrodaté.

Volume : log1p(Vminute/normehoraireclose) et effort5=log1p(moyenne des V/norme de la fenêtre5)/(1+chemin absolu des closes5/D20). Normes horaires minute I05 sur séances closes ; pas5m/5 ni volume signé. Première transition de fenêtre utilise le close précédent disponible, ou l'open de première minute si tout début de séance. Tous calculs même contrat ; aucune soustraction de prix entre contrats.

## Modèle et arrêt bornés

Un HistGradientBoostingClassifier par côté/branche : log_loss, learning_rate.05,max_iter80,max_leaf_nodes7,min_samples_leaf25,l2_regularization10,max_bins64,early_stoppingFalse,seed26026,threads1, API vérifiée avant gel. Poids total1 par jour/côté ; pool252journées closes/min120, minimum20journées positives et20négatives. Fits au premier open de séance de chaque TRIMESTRE. Pas de grille ou nouveau calibrateur, scores non revendiqués comme probabilités live fiables.

Remplacer le seuil absolu0,50 par UNE règle ordinale préfixée : premier score≥quantile0,25 (`method=higher`) des maxima journaliers de scores réellement hors temps des252dernières journées closes avec score, minimum120. Banque propre au côté/branche, seuil figé à l'ouverture courante, actualisation seulement après clôture ; inclure les jours à label inconnu s'ils avaient des scores disponibles. But de fréquence, pas confiance75 % ni garantie d'émission. Aucun maximum de labels gagnants ou du jour courant. Pas de score/seuil prêt = abstention, pas repli caché. Derniers états/seuils avant2026 figés si la famille passe la porte ci-dessous.

## Porte avant2026 et budget

2020warmup, évaluation préquentielle2021–2023 sur775dates, y compris absences/inconnues en échec. **Contraste principal F−T sur union strictement future1m /toutes775dates** ; P−T et F−P sont ablations descriptives, jamais choix du meilleur stage. Succès de la famille seulement si gain≥3points de pourcentage ET borne basse de l'IC95apparié de la fonction `contrast`N03 gelée>0, sans baisse du joint complet>2points. Sinon abandon I07, aucun retuning ni score2026 de cette famille. Ce n'est pas le critère de50 %joint de mission, qui demeure une cible non atteinte.

Trois nouvelles politiques maximum, deux têtes chacune ; aucune variation d'horizon, seuil, arbre ou masque après scores. Si porte passée : geler F comme candidat préannoncé, rapport2024déjàréutilisé sans réglage, compléter2025pourétatfinal ;2026seulement après cette séquence, toujours exploratoire réutilisé. Rapport H/L/joint/union, strict5m/1m, fréquence/précisionconditionnelle, abstentions, délais/distance, contraste et effectifs. Une amélioration marginale utile ne sera pas renommée50 %joint.

Antécédents à citer : N03/N04path fixe00, root023contextehoraire, root040analogues/DTW, root057transitions, N18/root018/020scorecandidat, EXP027texturevolume. Le contenu n'est pas universellement nouveau ; différence testée = information de trajet disponible AU MOMENT d'une décision minute strictement anticipative, contre temps/disponibilité de même capacité. Tests source/poison/close00/H1H4/neuflags et gel avant fit ; pas de nouvelle extraction, live, trade, achat ou publication de données privées.
