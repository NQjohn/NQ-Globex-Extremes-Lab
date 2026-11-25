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
# Modèles d'extension 011/012 — 25 novembre 2026

- Le meilleur joint W1 atteint 17,09 % à minuit ; 80 % non atteints. L'écart de
  +1,03 point sur le meilleur précédent a un IC95 apparié [-0,52 ; +2,58] points.
- Forte variation annuelle : 48,45 % en 2019, 6,18 % en 2024 pour ce même modèle.
- Les deux extrêmes déjà formés ne représentent que 6 des 1 528 cibles connues ;
  cette classe rare ne permet pas d'établir une calibration conditionnelle fiable.
- La disponibilité des barres à leur clôture est supposée ; latence réelle et
  vintages IV conservent les limites précédentes.
- Niveaux de périodes avec prix de plusieurs contrats non ajustés ou données
  inconnues : manquants. Aucun saut de rollover brut n'est utilisé comme cible.
- La capture Λ_σ(MD) n'apporte pas d'équation opérationnelle ni de preuve du
  taux annoncé ; les variables inspirées ne sont pas une reproduction de son algorithme.
