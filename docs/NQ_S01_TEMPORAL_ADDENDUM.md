# S01 — complément temporel et faux retournements

Posttraitement descriptif versionné, sans changement de signal, largeur ou critère de poursuite. Fichier : `temporal_and_candidate_diagnostics.json`.

Pour le signal ponctuel ±10 : V a une anticipation correcte à résolution minute, avec une avance d'une minute, et une détection correcte trois minutes après la première barre du LOD ; G a deux anticipations correctes (avance médiane une minute) et deux détections proches (retard médian quatre minutes). Aucun succès ponctuel tardif. Ces premières occurrences sont des débuts de bougies, pas des instants de transaction exacts.

Horloge 5m commune : union stricte ponctuelle G1/155, V1/155, joint0 pour les deux. Horloge minute certifiée : G2/155, V1/155, joint0. La différence de G est due à la granularité temporelle, pas à un changement de prévision. En zones fixes ±20 : strict5m G union5/joint1, V union2/joint0 ; strictminute G union7/joint1, V union2/joint0.

Toutes les occasions géométriques observées avant le cap : 366, dont 14 à ±10 (3 strictes). Avec le filtre de volume ≥3 : 51, dont 2 à ±10 (une stricte). **Ces comptes ne sont pas une politique respectant le budget** et ne doivent pas être présentés comme des prévisions réalisables supplémentaires. Ils montrent néanmoins que la faible réussite de V ne vient pas seulement de deux bons événements perdus parce que le budget avait déjà été consommé : le catalogue filtré contient lui-même très peu de prix proches des vrais extrêmes. Cela ne borne que ce catalogue, pas toutes les signatures de volume ni toutes les informations de marché.
