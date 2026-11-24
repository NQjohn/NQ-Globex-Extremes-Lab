# Limites connues

- Calendrier produit CME historique non encore ingéré et vérifié : pipeline strict bloquant.
- Exports continus ajustés sans mapping des contrats ; OHLC1h ne distingue pas les pauses internes.
- Les anciennes données ont des trous, sélection de contrats par volume passé et provenance à auditer.
- Pas de délai de réception réel historique ; bar close est une hypothèse de disponibilité.
- Réinitialisation ATR à chaque rollover coûte des prédictions : pénalité visible.
- Reconstruction Kestrel/Josh != original ; aucune parité universelle ou licence implicite.
- Quatre ablations, macro point-in-time, ML, Pareto et prévisions prospectives restent à faire.
- Aucune validation Pine ni modèle activé. Aucun taux de réussite réel présumé.
# Limites précisées après les expériences007–010

- Aucun des102essais ne valide80% ; meilleur joint W1 16,05%àminuit et10,51%à18h.
- Apports individuels W1 des facteurs compatibles avec zéro ; essais multiples non corrigés.
- Refiner/LIT manuel : pas de journal d'ancres historiques ; l'autoLIT est une autre méthode.
- Ports Kestrel/Josh/Quant sur contrats non ajustés, pas de parité numérique B-ADJ certifiée.
- Les états natifs sont réinitialisés au roll ; certaines sorties historiques du nouveau
  contrat ne sont pas présentes dans le cache primaire. Comptes d'événements observés seulement.
- VXN/VIX FRED historiques, décalés de deux jours ouvrés ; vintages et publications
  historiques non certifiés. Les valeurs brutes restent locales et sont citées comme CBOE/FRED.
-23cibles incertaines conservées au dénominateur ; test final NQ toujours fermé.

