# Reprise Q01 / diagnostics N09 —26 novembre2026

- Sources historiques N01–N08 gelées ; N08 distant1b7281bb675f53eab477d675fb054c4b63448b03.
- Q01 gel avant fits218033b. Avis fournisseur de capture retrouvé dans l'index,
  version exacte du cache reliée par SHA02a710…10353 ; pas de certificat de correction
  dans les métadonnées inspectées. Incertitude conservée, aucune erreur de chaque
  OHLCV affirmée.14 séances intersectent9 dates UTC,13 labels nouvellement inconnus.
- Cas séparés `nq_q01_cases.py`, aucune modification de la géométrie historique.
  Audit indépendant4130 cas : mêmes contrats/ancres/prefix/post,1964 labels connus,
  D20 reconstruit avec séances connues terminées uniquement,230 échelles modifiées.
- Contrôle séparé `nq_q01_control.py prepare` : HGB résiduel N04 inchangé,11variables,
  deux horaires, pools252/min60, banques réellement préquentielles. Deux replays
  de qualité, pas de nouvelles méthodes ; cumul méthodes32. Ne jamais relancer
  un worker encore vivant ni écraser les JSON mode'x'. Après prepare, exécuter
  `research.kestrel.report_nq_q01`, puis `research.kestrel.report_nq_q01_timing`.
- Diagnostics N09 sur ANCIENNE révision seulement : âges.01143, semi.03422,
  volume.00000 vs seuil stable.10 gelé.901/749 erreurs préquentielles initial/val,
  aucune association d'erreurs2024. Trois familles rejetées, aucun fit N09.
  Zéros constants blank13 ne sont pas une preuve indépendante. Ne pas abaisser
  le seuil ni présenter ces diagnostics comme confirmatoires sous Q01.
- Prochaine décision : commencer par les erreurs Q01 et dédupliquer une hypothèse
  distincte justifiée avant tout nouveau modèle. Une absence de corrélation signée
  ne prouve pas l'absence universelle d'information ; ne pas transformer ce filtre
  exploratoire en théorème d'impossibilité. Ne pas sélectionner des sous-groupes
  réussis pour fabriquer50%. Les modèles ultérieurs doivent être comparés à un
  contrôle entraîné sur Q01 également, et garder les inconnues au dénominateur.
- Tous2017–2024 sont du développement adaptatif déjà consulté. Test désigné2025+
  fermé ; intact global non certifié à cause de fixtures2026 préexistantes hors
  bornes du holdout raw. Aucun nouveau prix2025+ lu. R2/Pine/caps inchangés.
- Tests :49 unitaires passent. Check_project PASS intégrité/développement60,
  cinq écarts indépendants préexistants. Trois empreintes Pine protégées identiques.
  Données/ledgers privés ignorés Git. Sauvegarder rapports publics, commit/push et
  vérifier SHA distant avant de déclarer le lot archivé. Rapports dans ce chat ;
  pas d'envoi inter-chat obligatoire, pas de contact fournisseur autorisé.
