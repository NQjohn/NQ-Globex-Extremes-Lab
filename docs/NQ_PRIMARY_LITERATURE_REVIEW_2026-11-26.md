# Prévision conjointe H/L — revue primaire et décision de recherche

Revue effectuée le26 novembre2026 après Q01/N09–N12. Aucun nouveau fit dans cette
revue, aucun prix2025+, aucun achat ; sources primaires seulement. Les résultats
NQ locaux ne proviennent pas des articles.2017–2024 est du développement réutilisé.

## Ce que chaque source établit effectivement

| Source primaire consultée | Objet et méthode vérifiés | Lien avec nos données/cible et limite |
|---|---|---|
| [Chou2005, CARR](https://ir.lib.nycu.edu.tw/bitstream/11536/14403/1/000230133700010.pdf) | Dynamique du range comme mesure de volatilité, comparée àGARCH. | OHLC passés disponibles sous Q01 ; prévoir l'amplitude seule ne donne pas deux prix ni notre succès conjoint. |
| [Cheung2007, An empirical model of daily highs and lows](https://onlinelibrary.wiley.com/doi/abs/10.1002/ijfe.303) | VECM H/L, relation de cointégration et variables OHLC/volume. L'abstract donne40–50% de variation expliquée. | Ce chiffre n'est PAS50% de paires à±20. Lecture de l'abstract éditeur seulement, pas certification du protocole intraday complet. Niveaux bruts entre contrats non raccordés ne doivent pas être introduits dans un VECM naïf. |
| [González-Rivera/Luo/Ruiz2020, Prediction regions for interval-valued time series](https://faculty.ucr.edu/~ggonzale/publications/jae_ggr_luo_ruiz2020.pdf) | VAR bivarié centre/log-range, régions analytiques ou bootstrap transformées, application low/high S&P500. Sections2–3 et conclusion lues. | Vraie prévision jointe de régions ; largeur/forme variables, pas notre rectangle40. Représentation très proche de N03. Le bootstrap du papier n'autorise aucun résidu avec labels futurs chez nous. |
| [Lin/Sun2019, Modeling financial interval time series](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0211709) | Loi jointe U/L/C, SDE et volatilité stochastique, prévision àun pas du maximum/minimum ; évaluation notamment par distance moyenne d'intervalles. | Ce n'est pas seulement une reconstruction. Mais MDE n'est pas la perte jointe40 ; O du jour doit être réellement connu. À18h notre archive ne prouve pas un premier tick disponible ; àminuit l'open de la barre close est connu, sous limites de réception. Brownien/SV ne serait pas une famille sans antécédent après v8-law/N12. |
| [Riedel2019/2020, The Value of the High, Low and Close](https://arxiv.org/abs/1911.05280) | Distribution du trajet conditionnée sur high/low/close, dont des propriétés finales. | Utile pour l'inférence rétrospective ; connaître les extrêmes finaux courants n'est pas une feature àminuit. Ne pas convertir la réduction de variance annoncée en précision prévisionnelle. |
| [Brehmer/Gneiting2021, Scoring Interval Forecasts](https://arxiv.org/pdf/2007.05709) | Intervalles centraux, les plus courts et modaux ; section3.4, théorèmes3.9/3.10 et scores0/1 lus. L'intervalle modal maximise la masse àlongueur fixée. | Fondement de perte pour une réponse univariée, pas théorème empirique H/L NQ. Une région àcouverture nominale et longueur variable ne remplace pas nos deux zones fixes. |
| [Yao/Li2014, Modal Linear Regression](https://faculty.ucr.edu/~weixiny/material/Yao14sjs%20article-modal%20linear%20regression.pdf) | Maximisation d'une moyenne de noyaux de résidus, EM modal ; noyau uniforme = bande fixe contenant le plus d'observations. Équations3–4 et discussion lues. | Méthode de régression univariée, pas démonstration de deux extrema financiers. Le mode ponctuel et le maximum de masse àlargeur40 ne coïncident pas en général. Une extension jointe serait notre hypothèse, pas une réplication démontrée. |
| [Bishop1994, MDN, fiche de l'auteur/université](https://research.aston.ac.uk/en/publications/mixture-density-networks/), [rapport hébergé Microsoft Research](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/bishop-ncrg-94-004.pdf), [Kruse2020, covariance complète](https://arxiv.org/abs/2003.05739) | Apprendre une densité conditionnelle mélange plutôt qu'une moyenne ; paramétrisation de covariance multivariée. Texte PDF Bishop mal extrait, fiche institutionnelle utilisée pour son abstract ; rapport Kruse lu. | Aucune preuve NQ/±20. Labels H/L et11features Q01 disponibles ; àminuit il faut respecter les atomes zéro des extensions et leur dépendance, pas lisser les zéros en pseudo-positifs. |
| [Rothfuss et al., Noise Regularization for CDE](https://arxiv.org/abs/1907.08982) | Risque de surapprentissage de CDE neuronale sous maximum de vraisemblance, régularisation par bruit ; expériences sur plusieurs jeux. | La faible taille d'échantillon ne rend pas toute CDE impossible ; elle impose un modèle/contexte/regularisation bornés. Leurs benchmarks ne sont pas une preuve de gain de couverture fixe NQ. Ajouter du bruit aux labels atomiques changerait leur sémantique. |

Aucune étude citée ne démontre deux niveaux NQ fixes à18h ou après six heures,
±20 chacun,50% conjoint toutes séances. Cette absence dans une revue bornée ne
prouve pas qu'aucune publication ou méthode pertinente n'existe.

## Perte réellement demandée — dérivation pour notre problème

Avec X connu àpublication et Y=(H,L) complet, notre perte est

    loss((a,b),Y)=1−I(|H−a|<=20 ET |L−b|<=20), a>=b, ticks0.25.

L'action optimale pour une loi conditionnelle connue maximise donc

    P(H dans[a−20,a+20], L dans[b−20,b+20] | X).

C'est une conséquence directe de l'espérance de l'indicatrice ; l'adaptation
au rectangle bivarié est NOTRE dérivation, pas une attribution des théorèmes
univariés de Brehmer/Gneiting. Atomes et régions physiques doivent entrer dans
la mesure jointe. Le produit des probabilités marginales n'est pas cette masse.

Le maximum de densité EN UN POINT, la moyenne/ médiane, les deux pinball losses,
le logscore de densité globale ou une région95% élargie ne sont pas cette action.
Apprendre une densité peut être un intermédiaire ; il faut ensuite intégrer le
rectangle40 et comparer la vraie capture, sans annoncer de probabilité calibrée.
Une meilleure vraisemblance seule ne suffit pas. Un lissage de la perte doit
être préfixé et son objectif distingué du vrai score discontinu ; son noyau ne
doit pas élargir après coup les zones. En unités D20, la tolérance propre àchaque
cas est20/D20, pas une constante universelle de volatilité.

## Confrontation précise aux antécédents locaux

- N01/N02 optimisent déjà la masse conjointe de scénarios àlargeur fixe.
  N03/N04 apprennent C/logR puis des résidus préquentiels ; refaire un VAR/bootstrap
  sous un autre nom ne constitue pas une rupture démontrée.
- N07 apprend une loi jointe d'extensions avec zéros exacts, mélange uniforme
  ou feuilles de forêt, noyaux tronqués appariés. La racine018/joint_density_v9
  apprend cellules/autorégression, puis restreint au support de paires historiques.
  Un MDN àcovariance complète serait une paramétrisation DIFFÉRENTE, pas un
  doublon exact ; mais son seul nom ou sa flexibilité ne motive pas sa poursuite.
- Racine043/coverage_policy_v35 apprend les partitions par gain de meilleure
  action jointe, contre L2 sur un menu64 ;044 entraîne des filtres temporels sur
  appartenances aux mêmes actions.025 a déjà des embeddings de couverture.
  « Optimiser directement la couverture » n'est donc pas une idée non testée.
- Une régression modale continue ne serait pas exactement la forêt043 àmenu
  fini. Elle modifierait simultanément classe de fonctions/optimisation/support
  d'actions : l'écart ne pourrait pas être attribué au seul objectif sans contrôle
  apparié dans la même classe. Aucun diagnostic actuel n'établit que ce menu est
  le verrou ; N11 concerne une AUTRE bibliothèque et ne le démontre pas.
- v8-law a Brownien/t4/réflexions ; N12 crée des ponts àétat terminal latent et
  teste sa repondération, négative contre Q01. Passer àune autre formule SDE/SV
  sans mécanisme distinct ne serait pas justifié par cette revue seule.
- Les taux racine ont périodes/caps/contextes différents ; aucune comparaison
  brute avec nos2024/40points/Q01 n'est une amélioration démontrée.

## Décision de cette revue — UNE hypothèse retenue avant scores

Retenir un petit arbre àreprésentants de feuilles modaux CONTINUS, avec contraste
MSE versus gain direct de succès conjoint pour les splits. Pas de MDN/flow/SDE
supplémentaire. Protocole séparé N13 avant tout fit. Les deux arbres utilisent
les mêmes11features Q01, pool252, cadence et capacité ; leurs feuilles maximisent
la couverture de rectangles admissibles àlargeur propre àchaque ligne20/D20_i.
Ainsi le contraste principal isole la perte de split, pas la représentation de
feuille. Aucun résidu transporté, ancien prix candidat ou menu64.

Antécédent038 robust_split_v30 explicitement sans perte directe de couverture.
043 teste déjà gain de meilleure action, MAIS sur64actions prédéfinies : N13
calcule le maximum exact de recouvrement de rectangles continus par feuille.
Ce n’est pas une nouveauté générale du decision tree ou de l’objectif modal,
ni une prétention que tous les objectifs directs auraient échoué. Le registre
ne contient pas ce contraste exact variable-tolérance/continu/split apparié.
Aucune nouvelle information de marché revendiquée. La motivation est aligner
la partition sur notre vraie décision en supprimant ce menu fini, pas augmenter
la complexité : profondeur3, minfeuille40, sans ensemble d’arbres ni grille.

La construction et le contrôle doivent être falsifiables : si le split direct
ne gagne pas contre les mêmes feuilles modales avec split MSE sur toutes les
séances, ce contraste est clos sans plus de profondeur/seuil/capacité. Les
succès d’apprentissage et les masses de feuilles ne seront pas des probabilités
calibrées. La projection tick reste dans le score réellement évalué.

Le candidat de loi neuronale jointe directe n’est pas retenu : ni une structure
de mélange justifiée ni un contraste isolant son mécanisme ne ressortent assez
clairement ici. Ce choix ne prouve pas son impossibilité. Les méthodes de
volatilité seules et les conditionnements sur les extrema finaux ne répondent
pas àla demande. Pas de modèle fictif compté par la seule revue.

Aucune décision humaine de routine requise. Étendre des droits/sources ou
changer la cible exigerait une décision distincte, aucune présumée ici. Test
NQ2025+fermé, R2/largeurs inchangés, aucune production ;50% non démontré.
