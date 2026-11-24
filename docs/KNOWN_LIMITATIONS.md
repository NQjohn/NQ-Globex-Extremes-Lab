# Limites connues

- Calendrier produit CME historique non encore ingéré et vérifié : pipeline strict bloquant.
- Exports continus ajustés sans mapping des contrats ; OHLC1h ne distingue pas les pauses internes.
- Les anciennes données ont des trous, sélection de contrats par volume passé et provenance à auditer.
- Pas de délai de réception réel historique ; bar close est une hypothèse de disponibilité.
- Réinitialisation ATR à chaque rollover coûte des prédictions : pénalité visible.
- Reconstruction Kestrel/Josh != original ; aucune parité universelle ou licence implicite.
- Quatre ablations, macro point-in-time, ML, Pareto et prévisions prospectives restent à faire.
- Aucune validation Pine ni modèle activé. Aucun taux de réussite réel présumé.
