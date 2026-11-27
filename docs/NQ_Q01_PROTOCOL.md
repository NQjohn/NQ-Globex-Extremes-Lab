# Q01 — révision conservatrice de qualité, avant nouveaux fits

N01–N08 et les diagnostics N09 historiques restent gelés. Q01 est une révision
des données expérimentales, pas une nouvelle information prédictive ni une
correction de prix. Aucun nouveau modèle N09 n'a été ajusté.

La notice Databento du 14 septembre 2023, retrouvée dans l'index fournisseur le
26 novembre 2026, signale des captures dégradées sur neuf dates UTC et une capture
du 30 juin 2020 arrêtée vers16:30Z. Le lien direct renvoie aujourd'hui au tableau
général. Cela justifie une incertitude de capture, sans démontrer que chaque
OHLCV NQ local est faux. Le titre sur les stuck orders ne suffit pas à prouver
une erreur de trades. Source primaire :
https://issues.databento.com/b/6vrl98vl/feature-ideas/glbxmdp3-degraded-dates-prior-to-2024-12-09-can-have-stuck-orders

Le manifeste `databento_preholdout_v2.json` relie par SHA256 le parquet source
OHLCV1s et le cache5m exact. Ni ce manifeste ni les métadonnées pandas/Arrow
inspectées ne fournissent de certificat de correction ou d'identifiant de capture
fournisseur. Une grille complète ou une copie récente ne certifie pas la capture.
Aucune correction ou absence d'impact n'est affirmée.

Q01 met en quarantaine les labels des séances dont [début,fin[ intersecte une
date UTC de la liste figée dans `nq_quality_q01.py`. Toutes les séances restent
au dénominateur ; les cibles inconnues échouent au taux global. Les séances
concernées ne fournissent ni labels d'apprentissage, ni ranges au D20. D20
reste la médiane des20 dernières séances connues clôturées, pas un ATR.
Les métadonnées rétrospectives ne deviennent jamais des features live.

Avant toute comparaison de feature : reconstruire séparément les cas Q01 et
refaire le contrôle N04/blank sous Q01, mêmes paramètres et banques causales.
Comparer uniquement contrôle et nouveau modèle sur cette même révision.
Compter séparément les replays de qualité et les nouvelles méthodes ; ne pas
attribuer à une feature une différence due à la quarantaine. Ne modifier aucun
module historique, cap ou production. Aucun prix2025+ lu.

Les diagnostics d'âge/semivariance N09 déjà calculés sont exploratoires sur
l'ancienne version : ils n'autorisent aucun résultat confirmé. Leur seuil figé
.10 reste inchangé ; les deux familles ont été rejetées. L'alternative volume
est préenregistrée séparément, mais aucun fit n'est autorisé par son seul
enregistrement et son contraste devra respecter Q01.
