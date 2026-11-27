# Revue croisée indépendante — remaining_envelope / extreme_false_turn

Revue en lecture seule du noyau, driver, protocole, tests, résultats, couverture et auditeur de la branche parallèle. Aucun fichier de cette autre branche modifié, aucun fit, aucune nouvelle variante ou seuil. Les commandes de contrôle ont employé python -B ; quatre tests synthétiques et la vérification des empreintes code/protocole/sources gelées ont réussi.

## Conclusion

Pas de fuite manifeste ni d'anomalie bloquante détectée dans cette lecture. Les prédictions courantes ne reçoivent ni cible, ni première occurrence finale, ni qualité définitive courante. Le bank ne contient que des donneurs clos avant l'ouverture du jour ; leurs excursions futures sont donc des labels historiques légitimes. sigma utilise les61closes connus adjacents, sans transition de pause. Le suffixe donneur exclut la bougie d'émission. L'identité entre barrière future et capture complète à±10 est valide lorsque le record déjà connu est à≤10du close courant, comme testé.

Les dictionnaires émis sont copiés profondément ; premier franchissement .80 par côté, maxunH/unL, pas de remplacement. Les fonctions de préfixe sont vectorisées sur le tableau complet mais leurs valeurs ài ne dépendent que des lignes≤i. La qualité de préfixe définitive stockée en couverture peut changer après un poison futur ; ce diagnostic ne doit pas être confondu avec une feature ou un filtre de signal courant.

## Pourquoi zéro publication

Recomptage descriptif direct du journal des candidats, sans relancer un calcul marché :

| Champ | Valeur |
|---|---:|
| Séances au dénominateur |155|
| Jours comportant des candidats scorables |154|
| Candidats |22256|
| Donneurs éligibles par candidat min/max |60/60|
| Maximum score T |0,50|
| Maximum score V |0,70|
| Percentile99 T |0,1908333333|
| Percentile99 V |0,30|
| Scores T ouV≥0,80 |0|
| latest_donor_end≥émission |0|

Le zéro provient donc du seuil préannoncé jamais franchi, pas d'une absence de scores, d'un échauffement global ou d'un compteur qui supprimerait les signaux. Cela ne justifie pas d'abaisser le seuil après coup. Les fréquences de donneurs ne deviennent pas des probabilités individuelles calibrées par déclaration.

150cibles connues,146grilles complètes et146horloges minute certifiables ; zéro désaccord entre extrema source complets et cible connue. Les cinq inconnues et les155dates restent dans les métriques opérationnelles. Les scores Brier/logloss sont conditionnels aux labels connus sur les mêmes occasions,265groupesjour/côté, pas310groupes complets par défaut. Brier V0,102843 contre T0,103131 ; logloss V0,500751 contre T0,487908. Cette faible différence Brier et la logloss moins bonne ne démontrent pas un indicateur utile.

## Portée de l'audit existant

L'audit publié présente22256requêtes avec causalité/tailles/listes de donneurs contrôlées et163requêtes de sources recalculées indépendamment (une ligne sur137, sans sélection d'issue). Il vérifie sigma, prix, proximité, excursion future historique et score. Il confirme toutes les politiques sans signal. La génération exhaustive des candidats n'est pas réénumérée indépendamment ; l'identité des60DERNIERSdonneurs du sélecteur n'est pas reconstruite indépendamment à partir de toutes les journées, même si les donneurs enregistrés sont bien clos/connus et les scores échantillonnés concordent. Le résumé partage le code de calcul. Aucune certification fournisseur/received_at n'est établie.

Ce sont des limites d'audit à annoncer, pas une anomalie empirique trouvée. Aucun avantage anticipatif, fréquence exploitable ou impossibilité universelle ne peut être déduit de ces zéro émissions. La branche demeure négative selon son protocole figé.
