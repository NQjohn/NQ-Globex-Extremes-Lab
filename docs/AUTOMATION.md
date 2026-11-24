# Architecture de publication

Pas de tâche planifiée de production activée sans modèle validé et flux autorisé.
Préparer un worker sur machine persistante : tick/reception horodatés, calendrier CME,
déclenchement par America/New_York à 18:00 et 00:00, verrou par date/session/mode/version,
contrôle du délai maximum, calcul déterministe, JSON et Markdown exclusifs, empreinte,
commit/push avec vérification SHA et journal d'incident si échec. Après clôture, écrire
un outcome distinct puis actualiser les métriques, sans réécrire la prévision.
GitHub Actions cron UTC ne garantit pas l'heure exacte et change d'offset avec le DST.
Il convient au contrôle après clôture et à la CI ; un heartbeat détectera les absences.
Ne pas produire de niveaux si flux absent, périmé ou ATR/calendrier incomplet.
Toute promotion de modèle exige validation formelle, jamais une seule mauvaise journée.
