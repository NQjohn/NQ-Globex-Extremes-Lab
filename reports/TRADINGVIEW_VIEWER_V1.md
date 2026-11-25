# Afficheur TradingView — 25 novembre 2026

À la demande de l'utilisateur, création et installation effective dans le
layout 🧊 `https://www.tradingview.com/chart/XnoIZcf0/` de **NQ Globex Extremes
Predictor**, libellé court **NQ Zones Lab**. Script personnel sauvegardé,
version TradingView **3**, sans publication communautaire. Le layout indique
« All changes saved » après retour sur NQ1!, 15 minutes, B-ADJ conservé actif.
L'indicateur est superposé au panneau des prix ; les références sont intactes.

Il s'agit d'un afficheur des sorties Python de l'expérience 012, pas d'un
modèle Pine autonome. Import local de 120 lignes / 60 séances par publication,
du 8 octobre au 31 décembre 2024, absences conservées. Les rectangles commencent
à la publication exacte et s'arrêtent à la clôture importée, sans déplacement
avec le prix. Le tableau suit le bord droit de la fenêtre visible.
W1, cap 50 points au total par zone, ticks 0,25 et version des modèles inchangés.

## Contrôles réels dans le navigateur intégré

- Compilation et ajout réussis. Relecture intégrale du code sauvegardé via
  l'éditeur : égalité exacte après normalisation CRLF/LF avec l'export local,
  **21 548 caractères**, empreinte SHA256 dans le manifeste TV_VIEWER_V1.
- Sur **CME_MINI:NQZ2024**, séance du **12 décembre 2024**, contrôle visuel
  des deux sélections et parité avec les journaux Python :

| Publication NY | HOD rouge | LOD verte | Référence | Cap par zone |
|---|---|---|---|---|
| 11 décembre, 18h | 21787,25–21837,25 | 21652,75–21702,75 | 21755,75 | 50 |
| 12 décembre, minuit | 21778,25–21828,25 | 21662,75–21712,75 | 21761,00 | 50 |

Ces valeurs sont des **sorties prévisionnelles dérivées**, pas les extrêmes
réalisés. Aucun score nouveau n'est calculé à partir de cette inspection.

- Le 20 décembre, NQZ2024 ne correspond plus au contrat NQH2025 des prévisions :
  le tableau bloque les niveaux de cette séance. Les anciennes bandes restent
  exclusivement à leurs propres dates et contrats.
- Retour à **NQ1! actuel**, mode **Minuit**, B-ADJ actif : aucune ancienne zone
  n'est reportée sur 2026 ; statut « Aucune prévision pour cette séance ».
- Sauvegarde du script et du layout confirmée ; éditeur fermé.
- Suite Python : **72 tests réussis** dont 11 nouveaux contrôles de l'adaptateur.
  Avertissement local non bloquant de détection du nombre de cœurs physiques.

## Limites conservées

Pas de flux Python→Pine automatique, pas de prévision actuelle calculée,
pas de promotion en production. La case déclarative de raccordement continu
reste désactivée : Pine ne vérifie pas l'état B-ADJ de l'interface. Utiliser
les contrats outright pour l'inspection historique. L'ATR affiché est le proxy
Wilder historique identifié dans les journaux, pas un nouvel ATR strict.

Statistiques affichées : validation 2019–2024, 1551 séances éligibles,
joint W1 11,09% à 18h et 17,09% à minuit, IC temporels existants ; 80% non atteint.
L'import historique est un outil de visualisation de recherche. Une modification
manuelle des paramètres recompile Pine ; l'autorité immuable demeure le journal
Python original. Aucun HOD/LOD réalisé n'est utilisé pour construire les bandes.
Test final fermé et aucun nouveau backtest nécessaire pour cet adaptateur.

Code générique versionné et manifeste ; copie contenant les sorties prévisionnelles
et fichier d'import conservés localement sous `data/processed`, exclus de Git.
Voir `pine/README.md` pour la procédure et les limites d'intégration.
