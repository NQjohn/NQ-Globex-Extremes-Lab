# C05 — projections propres H4/H1closes àminuit

Deux décisions,aucun fit ;49évaluations locales cumulées. Open-close18–22H4et23–00H1,k=−3,5propre,nonSTDVutilisateurconfirmée. Toutes les dates conservées,inconnues/absences en échec,N14repli inchangé. Aucun2025/2026relu.

Validation2021–2023côtés futurs :{'baseline': 269, 'placebo': 268, 'projection': 271} ;choix gelé projection,candidateP=True.

|2024réutilisé,259jours|H|L|Joint|Union|Hfutur|Lfutur|Unionfuture|
|---|---:|---:|---:|---:|---:|---:|---:|
|baseline|72|73|9|136|45|37|78|
|placebo|69|64|12|121|44|33|71|
|projection|72|73|7|138|45|37|80|

baseline:fréquence258/259,inconnues12,sélection0/1/2{'0': 259, '1': 0, '2': 0},changements réels{'0': 259, '1': 0, '2': 0},erreurs{'H': {'n': 247, 'MAE': 87.93522267206478, 'signed_mean': -68.29757085020243}, 'L': {'n': 247, 'MAE': 101.71052631578948, 'signed_mean': 80.37044534412955}}.

placebo:fréquence258/259,inconnues12,sélection0/1/2{'0': 188, '1': 71, '2': 0},changements réels{'0': 188, '1': 71, '2': 0},erreurs{'H': {'n': 247, 'MAE': 89.23684210526316, 'signed_mean': -57.12955465587044}, 'L': {'n': 247, 'MAE': 104.38259109311741, 'signed_mean': 71.24898785425101}}.

projection:fréquence258/259,inconnues12,sélection0/1/2{'0': 212, '1': 47, '2': 0},changements réels{'0': 212, '1': 47, '2': 0},erreurs{'H': {'n': 247, 'MAE': 88.6923076923077, 'signed_mean': -70.20445344129554}, 'L': {'n': 247, 'MAE': 102.05971659919028, 'signed_mean': 81.35728744939271}}.

Support de source et confluence :

{
  "initial": {
    "sessions": 1031,
    "source_legs_available": 982,
    "methods": {
      "projection": {
        "cluster_available": 427,
        "selected_sides": [
          749,
          282,
          0
        ]
      },
      "placebo": {
        "cluster_available": 427,
        "selected_sides": [
          650,
          381,
          0
        ]
      }
    }
  },
  "validation": {
    "sessions": 775,
    "source_legs_available": 774,
    "methods": {
      "projection": {
        "cluster_available": 200,
        "selected_sides": [
          653,
          122,
          0
        ]
      },
      "placebo": {
        "cluster_available": 200,
        "selected_sides": [
          585,
          190,
          0
        ]
      }
    }
  },
  "evaluation": {
    "sessions": 259,
    "source_legs_available": 255,
    "methods": {
      "projection": {
        "cluster_available": 76,
        "selected_sides": [
          212,
          47,
          0
        ]
      },
      "placebo": {
        "cluster_available": 76,
        "selected_sides": [
          188,
          71,
          0
        ]
      }
    }
  }
}

Projection moinsbaseline/joint:-2/259,-0.77pp,IC95%[-1.92;+0.00].

Projection moinsbaseline/future_sum:+0/259,+0.00côtés/100séances,IC95%[-2.66;+3.09].

Projection moinsbaseline/future_union:+2/259,+0.77pp,IC95%[-1.61;+3.85].

Projection moinsplacebo/joint:-5/259,-1.93pp,IC95%[-3.46;-0.39].

Projection moinsplacebo/future_sum:+5/259,+1.93côtés/100séances,IC95%[-2.32;+5.67].

Projection moinsplacebo/future_union:+9/259,+3.47pp,IC95%[+0.00;+6.67].

Scores/ICcomplets,métriquespassé/frontière,contacts séparés dansJSON. Les deux jambes closes ne prouvent aucune indépendance. Le placebo conserve de l’information et peut modifier la participation après contraintes physiques. Pas de retuning ni d’assemblage après2024,pas deprobabilitécalibrée ni de50%joint proclamé.

## Verdict et audit final

UnionfutureP80/259=30,89%contre78/259=30,12%N14 ;écart+0,77pp,IC95%[-1,61;+3,85]pp. Hfuture45etLfuture37inchangés : les mêmes82côtés sont répartis sur davantage de jours, pas davantage de côtés capturés. Joint complet7contre9. Les captures complètesH72/L73restent aussi identiques,union138contre136. Aucun gain robuste de précision démontré ; conserver le choix historiquePde validation271contre269/268, sans promotion ni changement après2024.

Les deux sources sont présentes255/259jours ;confluence76/259,un niveau effectivement remplacé47/259,aucune paire doublement remplacée. Les autres jours copientN14 et restent au dénominateur. Le placebo modifie71jours : ce n’est pas un contraste àparticipation égale. Les distributions d’amplitude,span,durée et disponibilité,ainsi que les erreursH/L/C/Rsignées et absolues avecn,sont dans descriptive_supplement.json.

Audit source local :4061bougies reconstruites,2065snapshots,4130décisions,6195lignes ;contrats,slots attendus,bornes,disponibilité,ticks,choix,retouches futures et captures vérifiés. Aucun fournisseur certifié par cet audit.6testsC05PASS,incluant chemin du driver et poison de qualité/labels courants ;aucun2025/2026lu. Empreintes du gel inchangées. Les5écarts historiquesR15restent antérieurement documentés ;aucune nouvelle recherche de réglages àleur sujet.

baseline:passé-seul58,mixte5,frontière0;contacts futurs niveauH/L174/163,zone199/186. Contacts≠captures.

placebo:passé-seul50,mixte6,frontière0;contacts futurs niveauH/L163/156,zone186/177. Contacts≠captures.

projection:passé-seul58,mixte5,frontière0;contacts futurs niveauH/L175/167,zone203/189. Contacts≠captures.

Clôture :49évaluations locales. Aucune grille complémentaire de coefficients,heures,bougies ou filtres ;aucun retest2026. Les sept projections de John attendent sa conventionSTDV ;les exemples145/65définissent seulement notre hypothèse. R2intact,aucune activation. Push non retenté après refus automatique,réponse directe utilisateur toujours attendue.

Prochaine revue d'information, pas un modèle lancé : [sourceTFF/CFTC,preuves de publication et contratprospectif](NQ_NEXT_INFORMATION_AND_PROSPECTIVE_REVIEW_2026-11-26.md). Une source publique repérée ne devient pas une featurePIT certifiée par son seul accès actuel.
