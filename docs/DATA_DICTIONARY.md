# Dictionnaire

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
