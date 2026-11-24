"""One-time project scaffold; does not overwrite existing research files."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
dirs = ['configs','data/raw','data/processed','data/manifests','docs','research/sources',
        'research/indicators','research/hypotheses','experiments','notebooks','src/visualization',
        'pine','reports/daily','reports/weekly','reports/monthly','results','predictions','models','logs','.github/workflows']
for name in dirs:
    d = ROOT/name
    d.mkdir(parents=True,exist_ok=True)
    if not any(d.iterdir()):
        (d/'.gitkeep').touch()
mission=Path(r'C:\Users\John\.codex\attachments\1922c2d6-8c53-4ccd-b855-b96dfcc09fee\Texte collé.txt')
if not (ROOT/'docs/MISSION_ORIGINAL.md').exists():
    shutil.copyfile(mission,ROOT/'docs/MISSION_ORIGINAL.md')

files={
'README.md': '''# NQ-Globex-Extremes-Lab

Recherche de zones HOD/LOD fixes à 18h et minuit New York. Aucun ordre de trading.
Cible : couverture **conjointe** hors échantillon >=80%, sous contrainte de largeur totale.
Statut : expérimental. Aucun modèle de production, aucune performance garantie.

## Exécuter

```powershell
rtk proxy python -m pytest -q
rtk proxy python -m src.cli audit --bars data/raw/bars.csv --calendar data/raw/calendar.csv --minutes 5 --as-of 2026-11-24T20:00:00Z --output results/audit_unique.json
rtk proxy python -m src.cli backtest --bars data/raw/bars.csv --calendar data/raw/calendar.csv --minutes 5 --as-of 2026-11-24T20:00:00Z --evaluation-start 2019-01-01 --final-test-start 2025-01-01 --output results/run_unique.json
```

Installer avec `rtk proxy python -m pip install -e ".[dev]"` si nécessaire.
Le calendrier doit contenir des segments CME vérifiés : aucun calendrier de semaine générique
n'est accepté dans le pipeline strict. Les données privées restent locales.
Voir docs/METHODOLOGY.md, docs/DATA_ACCESS.md, docs/VALIDATION_PROTOCOL.md,
reports/INITIAL_STATUS.md et le cahier des charges docs/MISSION_ORIGINAL.md.
''',
'ROADMAP.md': '''# Feuille de route

- [x] Accès GitHub : dépôt privé existant NQjohn/NQ-Globex-Extremes-Lab.
- [x] Inspection TradingView via navigateur intégré ; exports officiels 5m et 1h.
- [x] Scaffold, pipeline strict, ATR, caps, baselines, métriques, tests.
- [ ] Audit complet calendrier CME historique, interruptions, jours fériés et données manquantes.
- [ ] Identités originales/version des quatre indicateurs ; ne pas assimiler les reconstructions.
- [ ] ATR de référence final validé sur calendrier audité.
- [ ] Backtests exploratoires sur historique réel local, puis validation stricte indépendante.
- [ ] Quantiles, distributions conjointes, ablations des quatre indicateurs, confluence.
- [ ] RF/boosting/ensembles uniquement si baselines insuffisantes ; sélection train/validation.
- [ ] Pareto largeur/couverture, régimes, événements macro point-in-time, bootstrap apparié.
- [ ] Test final après gel ; >=250 sessions puis validation prospective.
- [ ] Pine fidèle après validation ; ordonnanceur NY avec contrôle de fraîcheur.
''',
'CHANGELOG.md': '''# Historique

## 0.1.0 — 2026-11-24

Initialisation réelle du laboratoire ; cahier des charges sauvegardé, accès vérifiés,
modules testés et protocole enregistré. Historique local découvert, sans réutiliser
les performances de projets antérieurs comme résultats de ce laboratoire.
''',
'docs/METHODOLOGY.md': '''# Méthodologie

HOD/LOD portent sur toute la séance Globex. Les zones utilisent des bornes inclusives.
Les noms SHORT/LONG désignent des niveaux statistiques et aucune exécution.
A : coupure à 18:00 NY ; B : coupure à minuit NY. OHLC d'une barre uniquement après
sa clôture ; l'open isolé exige un événement d'ouverture horodaté. La baseline prudente
emploie la dernière clôture disponible, explicitement distincte du tick d'ouverture.
ATR : moyenne des 14 premiers TR comme graine Wilder, puis récursion (13*ATR+TR)/14 ;
SMA14 et horizons 7/20/30 à comparer. Aucune séance encore ouverte dans l'ATR.
Un changement de contrat brut réinitialise le calcul et son échauffement.

W1=50 ; W2=50*P/27000 ; W3=50*ATR/ATRref ; W4=W3 ;
W5=50*(P/27000)^alpha*((ATR/P)/(ATRref/27000))^beta.
ATRref nul bloque W3/W5. Aucun élargissement après résultat. Arrondi au tick .25,
largeur totale <= cap. Paramètres figés avant publication.

Baselines : ancre +/- .5 ATR ; distances HOD/LOD médianes normalisées par ATR ;
intervalle marginal empirique de masse maximale. L'optimisation conjointe et la
calibration ne sont pas encore implémentées ; aucune probabilité calibrée annoncée.
Le modèle minuit respecte les extrêmes déjà vus. Diagnostic séparé des extrêmes
futurs et du statut déjà formé, sans conditionner la métrique principale sur le succès.
''',
'docs/DATA_DICTIONARY.md': '''# Dictionnaire

| Champ | Définition / disponibilité |
|---|---|
| timestamp | Début de barre ISO avec offset explicite, converti UTC |
| open/high/low/close | Prix de contrat ; OHLC complet disponible en fin de barre |
| volume | Contrats, pas estimation achat/vente |
| contract | Identité réelle de contrat ; NQ1! n'est pas un contrat négociable |
| available_at | Fin de barre ou réception si plus tardive |
| received_at | Réception réelle facultative, ISO UTC |
| session | Date locale de clôture, sauf trade-date spécifique CME documentée |
| start/end | Segment OPEN du calendrier, début inclus, fin exclusive |
| source_url/verified | Preuve documentaire calendrier et validation explicite |
| complete/missing_bars | Couverture exacte du calendrier, sans remplissage |
| atr | ATR14 de séances terminées sur même contrat |
| hod_zone/lod_zone | Deux bornes inclusives sur grille .25 |
| width_cap | Limite prépublication, pas une tolérance ex post |
| reason | Incident ou absence de prédiction, conservé au dénominateur |

Export TradingView : time/open/high/low/close ; volume et contrat réel absents des
deux nouveaux exports. Ne jamais les inventer. Série ajustée enregistrée séparément.
''',
'docs/DATA_ACCESS.md': '''# Accès et licences

GitHub : dépôt privé existant, droits push/admin confirmés via connecteur.
Git natif nécessite accès réseau hors sandbox ; aucun jeton imprimé ou stocké.
TradingView : utiliser exclusivement le navigateur intégré selon demande utilisateur.
Graphique initial https://www.tradingview.com/chart/XnoIZcf0/ ; CME_MINI:NQ1! confirmé.
Compte déjà connecté. Export légal par Manage layouts > Download chart data > ISO time.
Historique exporté = données chargées dans le graphique, pas une garantie de profondeur.

Sources locales découvertes : C:\\Users\\John\\Documents\\NQ.parquet (OHLCV1s Databento),
D:\\Projets\\josh_hod_lod_forcing_it\\data\\nq_5m.parquet (dérivé précédent).
Conserver empreintes, chemin de reproduction et audit. Les licences fournisseurs et
droits de redistribution ne sont pas établis : aucun brut ni source propriétaire poussé.
Une clé fournisseur autorisée pourrait compléter l'historique récent ; aucun achat engagé.
Les projets antérieurs ont déjà exploré l'historique : le test globalement vierge
nécessite des données nouvelles et une période prospective.
''',
'docs/VALIDATION_PROTOCOL.md': '''# Protocole v1, enregistré avant nouveaux scores

Développement <=2018, validation chronologique 2019–2024, réserve finale >=2025.
La commande stricte interdit d'évaluer la réserve ; sa libération sera une étape
séparée après gel écrit du modèle. L'historique a été utilisé par d'autres projets :
la réserve n'est pas prétendue vierge au niveau de toutes les recherches du propriétaire.

Walk-forward expanding ; minimum 60 exemples train, sensibilité rolling 252/504 plus tard.
Même calendrier et mêmes sessions pour A/B et chaque baseline ; warmup et données
invalides ne sont jamais supprimés après le début d'évaluation enregistré.
Jour manquant = échec global ; vérité manquante = non mesurable et score conservateur
séparé, jamais succès. Documenter explicitement les exclusions techniques préannoncées.
HOD, LOD, joint, erreurs, largeurs et incidents ; bootstrap circulaire par blocs de
10 séances, graine 271828 ; sensibilité 5/20 à prévoir. CI95 non fourni si n<20.
Les IC conditionnels ne corrigent pas les essais multiples ni la mauvaise qualité des données.
Couverture 80% observée n'établit pas que la vraie couverture >=80%.

Expérience exploratoire initiale : données locales dérivées, calendrier nominal
18h–17h, jours ouvrés uniquement ; couvertures incomplètes pénalisées.
Ce calendrier est une hypothèse de diagnostic, PAS un calendrier CME vérifié.
Résultats exploratoires interdits dans le classement des modèles validés.
W1/W2 seulement ; aucune optimisation, aucune variation des caps pour chercher 80%.
ATR14 réinitialisé au rollover ; baselines .5ATR, médiane ATR, masse marginale.
Comparaison future minuit séparée, jamais substituée à la cible session complète.
''',
'docs/KNOWN_LIMITATIONS.md': '''# Limites connues

- Calendrier produit CME historique non encore ingéré et vérifié : pipeline strict bloquant.
- Exports continus ajustés sans mapping des contrats ; OHLC1h ne distingue pas les pauses internes.
- Les anciennes données ont des trous, sélection de contrats par volume passé et provenance à auditer.
- Pas de délai de réception réel historique ; bar close est une hypothèse de disponibilité.
- Réinitialisation ATR à chaque rollover coûte des prédictions : pénalité visible.
- Reconstruction Kestrel/Josh != original ; aucune parité universelle ou licence implicite.
- Quatre ablations, macro point-in-time, ML, Pareto et prévisions prospectives restent à faire.
- Aucune validation Pine ni modèle activé. Aucun taux de réussite réel présumé.
''',
'docs/AUTOMATION.md': '''# Architecture de publication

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
''',
'research/RESEARCH_LOG.md': '''# Journal de recherche

2026-11-24 : mission lue et sauvegardée ; dossier vide initialisé ; dépôt privé existant
confirmé. Inspection réelle TradingView, 5m puis 1h exportés par interface officielle.
Quant vwap : paramètres et code accessible consultés, nom complet Session Levels + VWAP Sweeps.
LIT Sniper : recherche intégrée exacte sans résultat. Josh : deux reconstructions personnelles
trouvées ; aucune identification originale certifiée. Kestrel : archives locales retrouvées.
20 tests de propriétés critiques passent. Aucun résultat d'ancien projet importé au classement.
''',
'research/HYPOTHESES.md': '''# Hypothèses préenregistrées

H001 : une distribution des distances normalisées ATR surpasse la projection .5 ATR.
H002 : les six premières heures augmentent la couverture conjointe à cap identique.
H003 : le maximum de masse marginale surpasse la médiane à largeur fixée.
H004 : optimisation conjointe des zones > optimisation marginale ; à tester hors développement.
H005 : Kestrel/Josh/LIT/VWAP ajoutent une information au-delà de prix+ATR ; ablations appariées.
H006 : couverture 80% sous cap étroit peut être inaccessible ; établir Pareto sans gonfler production.
H007 : régimes et quantiles réduisent l'erreur conditionnelle ; calibration temporelle nécessaire.
H008 : ICT/liquidité sont des variables testables, aucune preuve marketing acceptée.

État initial : non testées dans ce laboratoire, sauf résultats explicitement consignés.
''',
'research/FAILED_EXPERIMENTS.md': '''# Échecs et incidents

2026-11-24 : git init refusé dans sandbox sur .git, réussi par autorisation d'exécution.
git ls-remote : DNS bloqué dans sandbox ; réussi hors sandbox, dépôt distant vide.
Premier accès natif TradingView : fenêtre minimisée puis géométrie inutilisable ;
abandonné au profit du navigateur intégré, conformément à la préférence utilisateur.
Source code locator par texte non trouvé : contrôle title inspecté puis source lue par UI.
Export 5m initial : 317 lignes, sans volume/sorties d'indicateurs. Insuffisant pour backtest.
Ces incidents sont des erreurs d'accès ou qualité, pas des échecs prédictifs mesurés.
''',
'research/INDICATOR_ANALYSIS.md': '''# Audit des indicateurs

Voir les quatre fiches dans research/indicators/. L'identification du nom commercial
ne suffit pas. Ne pas remplacer les quatre originaux par des reconstructions silencieusement.
Version, paramètres actifs, hash, sorties et tests live/replay doivent précéder toute ablation.
Le VWAP accessible est un candidat dont l'équivalence au Quant_VWAP demandé reste à confirmer.
''',
'models/MODEL_CARD.md': '''# Model card — baseline-v0.1

Statut : expérimental ; production désactivée. Usage : recherche des extrêmes, aucun ordre.
Trois familles prix+ATR ; A 18h et B minuit ; caps W1/W2 ; min_train=60.
Distances de cibles réelles normalisées par ATR historique ; grille .25.
Pas de calibration probabiliste ni garantie conformale. Données et calendrier doivent être audités.
Évaluation stricte et promotion en attente. Aucun indicateur propriétaire substitué ou redistribué.
Les résultats exploratoires seront explicitement étiquetés et séparés du test final.
''',
'pine/README.md': '''# Intégration Pine différée

Nom futur : NQ Globex Extremes Predictor. Zones HOD rouges et LOD vertes,
publication, ancre, ATR, cap, version et statut. Zones figées sans lookahead.
Aucun Pine prédictif publié avant validation du modèle Python et tests de parité.
Pine ne peut pas appeler arbitrairement un modèle Python via HTTP ; les webhooks
TradingView sont sortants. Une formule native fidèle ou des niveaux saisis explicitement
sont à étudier ; aucune synchronisation Python -> Pine supposée.
''',
'results/LEADERBOARD.csv': 'experiment_id,status,mode,model,width_model,sessions,hod_accuracy,lod_accuracy,joint_accuracy,mean_width,commit,data_manifest\n',
'results/EXPERIMENT_REGISTRY.csv': 'experiment_id,status,config,code_commit,data_manifest,results,limitations\n',
'.github/workflows/ci.yml': '''name: invariants
on: [push, pull_request, workflow_dispatch]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: python -m pip install -e ".[dev]"
      - run: python -m pytest -q
'''
}
for rel, text in files.items():
    p=ROOT/rel
    if not p.exists():
        p.write_text(text,encoding='utf-8')
print(f'Scaffold prepared; {len(files)} document definitions, mission preserved.')
