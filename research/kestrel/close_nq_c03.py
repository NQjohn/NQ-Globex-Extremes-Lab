"""Archive completed C03 audit; no market prices or model fit are read here."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'research/kestrel/nq_c03_20261126'


def main():
    freeze = json.loads((OUT / 'freeze.json').read_text(encoding='utf-8'))
    for name, expected in freeze['sha256'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected, name
    audit = json.loads((OUT / 'independent_audit.json').read_text())
    assert audit['events_independently_checked'] == 127336
    assert audit['known_extreme_windows_checked'] == 3928
    ev = json.loads((OUT / 'evaluation.json').read_text())
    appendix = '\n## Audit final et limites\n\n'
    appendix += ('127336tentatives enregistrées vérifiées indépendamment depuis les barres locales, '
                 '46285références,1126374états/étiquettes d’opportunités et3928fenêtres àvéritéconnue. '
                 'Les empreintes du gel restent identiques. Cela valide la géométrie et les événements '
                 'ENREGISTRÉS ; pas une reconstruction indépendante complète de tous les démarrages/réarmements '
                 'possibles, ni une certification du fournisseur. Le recomptage séparé du pilote retrouve '
                 'les3928présences/premiers événements depuis events.json et les agrégats2024, '
                 'sur les mêmes archives locales.\n\n')
    for side in ('H', 'L'):
        row = ev['extreme_table']['evaluation/' + side]['global_verified_presence']
        appendix += (f"Présence temporelle2024/{side} : {row['numerator']}/{row['denominator']}, "
                     f"IC95%descriptif [{100*row['ci95'][0]:.2f};{100*row['ci95'][1]:.2f}]%.\n\n")
    appendix += ('Les témoins2024 sont appariés et repondérés : H308paires vérifiables, '
                 'présences72,08%contre37,01%;L290paires,73,79%contre30,00%. '
                 'Ce n’est pas une précision de population ni une preuve exante. '
                 'Les larges fenêtres rétrospectives et la fréquence de fond favorisent la présence ; '
                 'la précision de11%des événements empêche de transformer la majorité temporelle en signal fiable.\n\n'
                 'Vérification finale :15tests ciblés PASS (9C03,6N18 synthétiques, aucun fit réelN18). '
                 'check_project : intégritéPASS,60cas de développement retrouvés ; '
                 'banc indépendant --require-exact toujours en échec avec5écarts historiquesR15 '
                 '(2extra,3missing), non corrigés par ce lot. R2 inchangé. '
                 'N18 sauvegardé et suspendu sans calcul réel, STDV utilisateur non clarifiée. '
                 'Aucune lecture2025/2026 dansC03. Prochaine proposition àrelire : '
                 '[C04 snapshot00](NQ_C04_FIXED_MIDNIGHT_LEG_PROJECTION_PROTOCOL.md), '
                 'aucun score lancé. [Verdict des PDF](USER_HOD_LOD_PDF_REVIEW_2026-11-26.md).\n')
    report = ROOT / 'docs/NQ_C03_RESULTS.md'
    with report.open('a', encoding='utf-8', newline='\n') as f:
        f.write(appendix)
    resume = {
        'status': 'C03 descriptive audit completed; not a fixed midnight forecast',
        'sessions': 2065, 'cases': 4130, 'events': 127336,
        'prepare_session': 47406, 'prepare_exit': 0, 'active_workers': [],
        'report': 'docs/NQ_C03_RESULTS.md', 'audit': str(OUT / 'independent_audit.json'),
        'new_level_methods': 0, 'cumulative_level_evaluations': 43,
        'N18': 'paused, six synthetic tests only, no real fit or score',
        'next': 'C04 protocol only awaiting review, no new score',
        'STDV_user': 'seven coefficients pending convention, no calculation',
        'PDF_review': 'docs/USER_HOD_LOD_PDF_REVIEW_2026-11-26.md',
        'push': 'not retried, direct human authorization pending after auto-review refusal',
        'tests': '15 targeted pass; independent R15 exact benchmark fails five existing discrepancies',
        '2025plus_read_in_this_lot': False,
    }
    with (OUT / 'resume.json').open('x', encoding='utf-8', newline='\n') as f:
        json.dump(resume, f, ensure_ascii=False, indent=2)
        f.write('\n')
    rp = ROOT / 'docs/REPRISE.md'
    note = ('## Dernier lot : C03, association descriptive H1/H4\n\n'
            '[Rapport](NQ_C03_RESULTS.md) :2024présence autour du vrai extrême '
            'H153/259,L143/259 ; précision événementielle11,11%/11,51%. '
            'Ce ne sont pas des niveaux prédits àminuit. Audit terminé, aucun workeractif. '
            '[PDF partiellement utiles](USER_HOD_LOD_PDF_REVIEW_2026-11-26.md), '
            '[C04 protocole seulement](NQ_C04_FIXED_MIDNIGHT_LEG_PROJECTION_PROTOCOL.md). '
            'STDV utilisateur en attente ; N18 sans fit ;43évaluations de niveaux inchangées. '
            '15tests ciblés PASS,5écarts historiques du banc R15 persistent. '
            'R2 intact, aucun2025/2026relu, aucun pushretenté.\n\n')
    rp.write_bytes(note.encode('utf-8') + rp.read_bytes())
    sp = ROOT / 'docs/recovery/PROJECT_STATE.json'
    txt = sp.read_bytes().decode('utf-8')
    marker = '"NQ_fixed_extremes_current_handoff": '
    start = txt.index(marker) + len(marker)
    obj, length = json.JSONDecoder().raw_decode(txt[start:])
    obj.update(status=resume['status'], report=resume['report'],
               protocol='docs/NQ_C03_H1_H4_CONFLUENCE_PROTOCOL.md',
               resume='research/kestrel/nq_c03_20261126/resume.json',
               next_family='C04 snapshot00 own leg projection protocol for review only',
               designated_NQ2025_holdout_opened=True,
               holdout_clarification='2025 read for authorized2026 initialization, no2025aggregate score; not read inC03',
               C03=resume,
               next_protocol_only_review={'C04': 'protocol only, no score',
                                         'N18': 'approved implementation paused by later human confluence priority; no fit'})
    replacement = json.dumps(obj, ensure_ascii=False, indent=2).replace('\n', '\n  ')
    sp.write_bytes((txt[:start] + replacement + txt[start+length:]).encode('utf-8'))
    print('C03 frozen hashes verified; closeout written; no new market calculation')


if __name__ == '__main__':
    main()
