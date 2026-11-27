# Disponibilité de l’ouverture18h : preuve insuffisante

Complément documentaire N04, sans changement aux expériences gelées N01–N03.

Dans les [spécifications officielles OHLCV Databento](https://databento.com/docs/schemas/ohlcv),
`ts_event` identifie le début inclusif de la période d’agrégation, construite
à partir des timestamps de réception des transactions. Ce n’est pas l’heure
exacte du premier trade individuel. Une seconde sans transaction ne produit
pas de record. Le constructeur local `rebuild_databento_preholdout.py` prend
le premier open OHLCV1s et le minimum de ts_event comme first_event du bloc
5min : il conserve ainsi un début d’intervalle, pas une preuve de premier tick
reçu par l’utilisateur.

La [documentation officielle des messages système Live](https://databento.com/docs/api-live/basics/system-messages)
explique que END_OF_INTERVAL suit la publication de tous les records d’un
intervalle. Son timestamp désigne la fin exclusive de cet intervalle. Ce
marqueur ne justifie aucune disponibilité rétroactive de la barre entière
à son timestamp initial.

Le parquet local affecte available_at=bar_end à tous les champs 5min. Il
ne conserve pas de disponibilité distincte pour open, ni l’heure de réception
du premier trade par le futur indicateur. L’open est économiquement connu
au premier trade reçu dans un vrai flux, mais cette disponibilité n’est pas
prouvée par cette archive. N04 conserve donc la dernière clôture disponible
du même contrat. Même à bar_end, l’absence de latence mesurée reste une limite.

Un protocole distinct « publication au premier tick18h » nécessitera une
source de transactions et sa sémantique timestamp/réception documentées,
une définition explicite de la première transaction éligible, et le vrai
timestamp de publication. Il n’utilisera aucun H/L/C/volume futur de la barre
d’ouverture. Pas de rétrodation, d’ouverture du test2025+, ou de forçage
des zones autour d’une ancienne clôture en attendant cette preuve.

Pages vérifiées le26novembre2026. Sources et empreintes du constructeur local
déjà consignées dans `nq_n03_20261126/opening_availability_audit.json`.
