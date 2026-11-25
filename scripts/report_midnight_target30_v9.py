"""Render the frozen midnight target-30 study only after all four verified runs.

This script performs retrospective reporting. Neither its best-model selection
nor the explicitly labelled expert oracle is an input to any evaluated forecast.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np

from src.evaluation.metrics import block_ci, evaluate


ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = tuple(f'EXP-20261125-{i:03d}' for i in range(15, 19))
SUPPORTED_EXPERIMENTS = tuple(f'EXP-20261125-{i:03d}' for i in range(15, 21))
TARGET = .30
SESSIONS = 1551
FROZEN_COMMIT = '3e4c80a'
REFERENCES = {
    'W1': ('EXP-20261125-013', 'leaf_forest__deviations', .17988394584139264),
    'W2': ('EXP-20261124-009', '007_base', .05157962604771115),
}
STATE_NAMES = {
    '0': 'Deux extrêmes déjà formés',
    '1': 'H s’étend, L déjà formé',
    '2': 'H déjà formé, L s’étend',
    '3': 'Les deux s’étendent',
    'unknown': 'État non certifiable',
}


def read(relative):
    return json.loads((ROOT / relative).read_text(encoding='utf-8'))


def digest(relative):
    with (ROOT / relative).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def pct(value):
    return '—' if value is None else f'{100*value:.2f} %'


def interval(ci, percentage=True):
    if ci is None:
        return 'non estimé'
    factor = 100 if percentage else 1
    return f'[{factor*ci[0]:.2f} ; {factor*ci[1]:.2f}]'


def hits(rows):
    return np.asarray([
        r.get('hod_zone') is not None and r.get('lod_zone') is not None
        and r.get('hod') is not None and r.get('lod') is not None
        and r['hod_zone'][0] <= r['hod'] <= r['hod_zone'][1]
        and r['lod_zone'][0] <= r['lod'] <= r['lod_zone'][1]
        for r in rows
    ], dtype=float)


def journal_path(experiment, model, width_model):
    return f'data/processed/{experiment}_midnight_{model}_{width_model}_journal.json'


def discover_config(experiment):
    matches = []
    for path in sorted((ROOT/'configs').glob('midnight*.json')):
        config = json.loads(path.read_text(encoding='utf-8'))
        if config.get('experiment_id') == experiment:
            matches.append((str(path.relative_to(ROOT)), config))
    if len(matches) != 1:
        raise ValueError(f'Expected one frozen config for {experiment}, found {len(matches)}')
    return matches[0]


def config_result_count(config):
    count = 0
    for mode, methods in config['methods_by_mode'].items():
        if mode != 'midnight':
            raise ValueError('Only frozen midnight comparisons belong in this report')
        sets = config.get('feature_sets_by_mode', {}).get(mode, config['feature_sets'])
        for method in methods:
            selected = config.get('features_for_method', {}).get(method, list(sets))
            count += sum(name in selected for name in sets)*len(config['width_models'])
    return count


def require_verification(paths, experiments):
    """Accept conventional per-run audits or explicitly supplied aggregate audits."""
    if not paths:
        paths = [f'results/{exp}_VERIFICATION.json' for exp in experiments]
    audits = []
    for path in paths:
        data = read(path)  # Missing audits must stop before writing any report.
        audits.append(dict(file=str(path), sha256=digest(path), data=data))
    encoded = json.dumps([a['data'] for a in audits], sort_keys=True)
    for exp in experiments:
        if exp not in encoded:
            raise ValueError(f'Verification does not identify completed run {exp}')

    final_markers = []
    def inspect(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if isinstance(value, str) and value.lower() in {'failed', 'fail', 'error', 'rejected'}:
                    raise ValueError(f'Verification reports failed status: {key}={value}')
                if key == 'holdout_price_rows_read':
                    final_markers.append(value)
                    if value != 0:
                        raise ValueError('Verification reports final-reserve price access')
                if key.endswith('_violations') and isinstance(value, (int, float)) and value != 0:
                    raise ValueError(f'Verification reports {key}={value}')
                inspect(value)
        elif isinstance(node, list):
            for value in node:
                inspect(value)
    for audit in audits:
        inspect(audit['data'])
    if not final_markers:
        raise ValueError('Verification must explicitly report holdout_price_rows_read=0')
    return audits


def oracle_diagnostic():
    """After-the-fact complementarity, never a realizable forecast result."""
    from src.models.regime_ensemble_v9 import load_experts, joint_hit
    sources, manifest = load_experts(str(ROOT))
    output = {}
    for wm, experts in sources.items():
        dates = sorted(next(iter(experts.values())))
        if len(dates) != SESSIONS:
            raise ValueError('Oracle source population changed')
        for expert in experts.values():
            if sorted(expert) != dates:
                raise ValueError('Unaligned oracle source population')
        success = np.asarray([[joint_hit(expert[sid]) for expert in experts.values()] for sid in dates])
        union = success.max(axis=1)
        output[wm] = dict(sessions=len(dates), expert_count=len(experts),
            union_after_fact=float(union.mean()), successes=int(union.sum()),
            is_forecast_performance=False, usable_for_current_selection=False,
            interpretation='Hindsight requires the realized extremes; not a universal upper bound')
    if round(output['W1']['union_after_fact']*100, 2) != 40.75 or round(output['W2']['union_after_fact']*100, 2) != 23.28:
        raise ValueError('Previously audited fixed-library oracle has changed')
    return output, manifest


def is_control(result):
    return result['experiment_id'] == EXPERIMENTS[0] and result.get('method') == 'leaf_forest'


def target_decision(metrics):
    ci = metrics['joint_ci95']
    observed = metrics['joint_accuracy'] >= TARGET
    lower = bool(ci is not None and ci[0] >= TARGET)
    if not observed:
        message = '30 % observés non atteints.'
    elif not lower:
        message = '30 % observés atteints ; la borne basse IC95 reste sous 30 %.'
    else:
        message = ('30 % observés atteints et borne basse IC95 simple ≥30 % ; '
                   'cela ne corrige ni la sélection multiple ni l’absence de validation indépendante.')
    return dict(target_joint_coverage=TARGET, observed_at_least_30=observed,
                unadjusted_ci_lower_at_least_30=lower,
                independent_validation_established=False, interpretation=message)


def main(verification_paths=None, experiment_ids=None):
    experiments = tuple(sorted(
        f'EXP-20261125-{int(exp):03d}' if exp.isdigit() else exp
        for exp in (experiment_ids or EXPERIMENTS)))
    if len(set(experiments)) != len(experiments) or any(exp not in SUPPORTED_EXPERIMENTS for exp in experiments):
        raise ValueError('Unknown or duplicate experiment identifiers')
    if not set(EXPERIMENTS).issubset(experiments):
        raise ValueError('The four initially frozen experiment families are required')
    configs = {exp: discover_config(exp) for exp in experiments}
    expected_count = sum(config_result_count(configs[exp][1]) for exp in experiments)
    audits = require_verification(verification_paths, experiments)
    runs = []
    all_results = []
    row_cache = {}
    verified_rows = verified_forecasts = 0
    for exp in experiments:
        run = read(f'results/{exp}.json')
        manifest = read(f'data/manifests/{exp}.json')
        if run['experiment_id'] != exp or manifest['holdout_price_rows_read'] != 0:
            raise ValueError('Run identity or final-reserve fence mismatch')
        config_path, config = configs[exp]
        if run['config'] != config or manifest['config_sha256'] != digest(config_path):
            raise ValueError('Frozen config or config hash changed')
        if len(run['results']) != config_result_count(config):
            raise ValueError('Incomplete or changed frozen comparison population')
        if run['config']['holdout_start'] != '2025-01-01' or run['config']['width_models'] != ['W1', 'W2']:
            raise ValueError('Frozen holdout/width policy mismatch')
        source_index = {entry['file'].replace('\\', '/'): entry for entry in manifest['journals']}
        for entry in run['results']:
            result = dict(entry, experiment_id=exp)
            if result['mode'] != 'midnight' or result['metrics']['sessions'] != SESSIONS:
                raise ValueError('This report only compares all eligible midnight sessions')
            path = journal_path(exp, result['model'], result['width_model'])
            if path not in source_index or digest(path) != source_index[path]['sha256']:
                raise ValueError('Journal hash or manifest membership mismatch')
            rows = read(path)
            if len(rows) != SESSIONS or any(r['session'] >= '2025-01-01' for r in rows):
                raise ValueError('Journal crosses the frozen population/final boundary')
            actual = evaluate(rows)
            if actual != result['metrics']:
                raise ValueError('Stored metrics do not match independent recomputation')
            if actual['unscorable_targets'] != 23:
                raise ValueError('Target-certification population changed')
            result['is_control'] = is_control(result)
            result['journal_sha256'] = source_index[path]['sha256']
            row_cache[(exp, result['model'], result['width_model'])] = rows
            verified_rows += len(rows)
            verified_forecasts += actual['valid_predictions']
            all_results.append(result)
        runs.append(run)
    if len(all_results) != expected_count or sum(r['is_control'] for r in all_results) != 2:
        raise ValueError('Frozen comparison/control population mismatch')

    references = {}
    ref_rows = {}
    for wm, (exp, model, expected) in REFERENCES.items():
        path = journal_path(exp, model, wm)
        rows = read(path)
        metrics = evaluate(rows)
        if len(rows) != SESSIONS or metrics['joint_accuracy'] != expected:
            raise ValueError('Reference population or performance changed')
        references[wm] = dict(experiment_id=exp, model=model, width_model=wm,
                              metrics=metrics, journal_sha256=digest(path))
        ref_rows[wm] = rows

    comparisons = []
    for result in all_results:
        wm = result['width_model']
        rows = row_cache[(result['experiment_id'], result['model'], wm)]
        ref = ref_rows[wm]
        if [(r['session'], r.get('hod'), r.get('lod')) for r in rows] != [(r['session'], r.get('hod'), r.get('lod')) for r in ref]:
            raise ValueError('Paired comparison sessions or target labels differ')
        delta = hits(rows)-hits(ref)
        comparison = dict(experiment_id=result['experiment_id'], mode='midnight', model=result['model'],
            width_model=wm, reference_experiment=references[wm]['experiment_id'],
            reference_model=references[wm]['model'], joint_delta=float(delta.mean()),
            joint_delta_ci95=block_ci(delta, block=10, repetitions=2000, seed=271828))
        result['versus_reference'] = comparison
        comparisons.append(comparison)

    best = []
    best_new = []
    selections = []
    for wm in ['W1', 'W2']:
        result = max((r for r in all_results if r['width_model'] == wm), key=lambda r:r['metrics']['joint_accuracy'])
        novel = max((r for r in all_results if r['width_model'] == wm and not r['is_control']), key=lambda r:r['metrics']['joint_accuracy'])
        best_new.append(dict(experiment_id=novel['experiment_id'], model=novel['model'], width_model=wm,
                             metrics=novel['metrics'], versus_reference=novel['versus_reference']))
        rows = row_cache[(result['experiment_id'], result['model'], wm)]
        annual = {str(y): evaluate([r for r in rows if r['session'].startswith(str(y))]) for y in range(2019,2025)}
        state_metrics = {str(s): evaluate([r for r in rows if r.get('true_extension_state') == s]) for s in range(4)}
        state_metrics['unknown'] = evaluate([r for r in rows if r.get('true_extension_state') is None])
        if sum(m['sessions'] for m in state_metrics.values()) != SESSIONS:
            raise ValueError('State cohorts do not preserve eligible sessions')
        if any('future_hod' not in r or 'future_lod' not in r for r in rows):
            raise ValueError('Future-only outcomes missing from journals')
        future = evaluate([dict(r, hod=r['future_hod'], lod=r['future_lod']) for r in rows])
        outcome = dict(result, by_year=annual, by_realized_extension_state=state_metrics,
                       future_only_metrics=future, objective30=target_decision(result['metrics']))
        best.append(outcome)
        retain_reference = references[wm]['metrics']['joint_accuracy'] >= result['metrics']['joint_accuracy']
        selected = references[wm] if retain_reference else result
        selections.append(dict(width_model=wm, mode='midnight', experiment_id=selected['experiment_id'],
            model=selected['model'], joint_validation=selected['metrics']['joint_accuracy'],
            retained_previous=retain_reference, status='experimental_config_only_no_live_model',
            production_allowed=False, selection_basis='consulted validation point estimate; no independent promotion'))

    oracle, oracle_manifest = oracle_diagnostic()
    summaries = []
    for result in best:
        m = result['metrics']; c = result['versus_reference']
        summaries.append(f'| {result["width_model"]} | {result["experiment_id"]} / {result["model"]} | '
            f'{pct(m["joint_accuracy"])} | {interval(m["joint_ci95"])} | '
            f'{100*c["joint_delta"]:.2f} | {interval(c["joint_delta_ci95"])} | {m["valid_predictions"]}/{SESSIONS} |')
    lines = ['# Objectif 30 % à minuit — bilan v9', '',
        '25 novembre 2026. Les protocoles et paramètres de chaque lot sont figés avant leurs scores respectifs.',
        f'Premier gel déclaré `{FROZEN_COMMIT}` ; les commits réellement enregistrés par lot figurent en métadonnées.',
        f'**{len(all_results)} résultats : {len(all_results)-2} nouveaux et 2 contrôles.**',
        'Même population de **1 551 séances éligibles 2019–2024** par résultat ; aucune séance difficile supprimée.',
        'Les 23 cibles non certifiables et les prévisions manquantes restent des échecs au score global.',
        '**W1 = 50 points totaux par zone ; W2 = 50 × ancre / 27 000 ; tick 0,25. Test final NQ ≥2025 fermé.**', '',
        '## Meilleurs scores du lot', '',
        '| Cap | Modèle fixe choisi sur toute la validation | Joint | IC95 joint (%) | Δ vs référence (pp) | IC95 Δ (pp) | Publications |',
        '|---|---|---:|---|---:|---|---:|', *summaries, '',
        f'Référence W1 : {REFERENCES["W1"][0]} / {REFERENCES["W1"][1]}, **{pct(REFERENCES["W1"][2])}**.',
        f'Référence W2 : {REFERENCES["W2"][0]} / {REFERENCES["W2"][1]}, **{pct(REFERENCES["W2"][2])}**.', '',
        'Le meilleur modèle global est conservé identiquement dans les tableaux annuels et par état ;',
        'aucun choix rétrospectif du meilleur modèle de chaque année n’est présenté comme une prévision.', '',
        '## Familles évaluées', '',
        '- 015 : classification de densité conjointe, bins fixes/adaptatifs et factorisation autorégressive marginalisée ; contrôle forêt v8.',
        '- 016 : quantiles LightGBM, copule empirique et atomes à zéro, avec variante de sévérité normalisée EWMA.',
        '- 017 : sélection causale parmi 17 experts fixes, selon succès clos récents ou contexte/routage mensuel.',
        '- 018 : score supervisé de couverture simultanée de rectangles, deux contextes connus à minuit.',
        *(['- 019 : complément de routage basé sur la géométrie des seules zones disponibles au cutoff.']
          if 'EXP-20261125-019' in experiments else []), '',
        *(['- 020 : sélection distincte d’un expert HOD et d’un expert LOD ; une seule zone originale par côté, sans union ni élargissement.']
          if 'EXP-20261125-020' in experiments else []), '',
        'Les états d’extension courants sont énumérés ou prédits, jamais fournis depuis la vérité future.',
        'Le runner retire les HOD/LOD réalisés, extrêmes futurs, état réalisé et certification future de la requête courante.',
        'Aucune bougie terminée commençant à minuit n’est utilisée.', '',
        '## Tous les résultats', '',
        '| Expérience | Méthode / contexte | Statut | Cap | Publications | HOD | LOD | Joint | IC95 joint (%) | Δ(pp) | IC95 Δ(pp) |',
        '|---|---|---|---|---:|---:|---:|---:|---|---:|---|']
    for result in all_results:
        m = result['metrics']; c = result['versus_reference']
        lines.append(f'| {result["experiment_id"]} | {result["model"]} | '
            f'{"contrôle" if result["is_control"] else "nouveau"} | {result["width_model"]} | '
            f'{m["valid_predictions"]}/{m["sessions"]} | {pct(m["hod_accuracy"])} | '
            f'{pct(m["lod_accuracy"])} | {pct(m["joint_accuracy"])} | {interval(m["joint_ci95"])} | '
            f'{100*c["joint_delta"]:.2f} | {interval(c["joint_delta_ci95"])} |')

    for result in best:
        wm = result['width_model']
        lines += ['', f'## Détail {wm} — {result["model"]}', '',
            '| Année | Séances | Publications | HOD | LOD | Joint |', '|---|---:|---:|---:|---:|---:|']
        for year, metrics in result['by_year'].items():
            lines.append(f'| {year} | {metrics["sessions"]} | {metrics["valid_predictions"]} | '
                f'{pct(metrics["hod_accuracy"])} | {pct(metrics["lod_accuracy"])} | {pct(metrics["joint_accuracy"])} |')
        lines += ['', 'États réalisés : diagnostic après clôture seulement ; ils ne servent pas à sélectionner la prévision courante.', '',
            '| État | Séances | Publications | Joint |', '|---|---:|---:|---:|']
        for state, metrics in result['by_realized_extension_state'].items():
            lines.append(f'| {STATE_NAMES[state]} | {metrics["sessions"]} | {metrics.get("valid_predictions",0)} | {pct(metrics["joint_accuracy"])} |')
        future = result['future_only_metrics']
        lines += ['', f'Extrêmes futurs entre minuit et clôture : joint **{pct(future["joint_accuracy"])}**, '
            f'{future["sessions"]} séances et {future["valid_predictions"]} prévisions.',
            'Ce diagnostic ne remplace pas la cible HOD/LOD de toute la séance et ne constitue pas',
            'une évaluation indépendante d’un modèle entraîné spécifiquement sur les seuls extrema futurs absolus.']
        formation = result.get('formation_probability_metrics')
        if formation:
            lines += ['', f'Probabilités des quatre états, {formation["sessions"]} cibles mesurables : '
                f'Brier {formation["brier_multiclass"]:.4f}, climatologie passée {formation["climatology_brier"]:.4f}.',
                'Ces scores de probabilité ne constituent pas la couverture conjointe des zones.']

    lines += ['', '## Décision sur le palier 30 %', '']
    for result in best:
        decision = result['objective30']
        lines.append(f'- **{result["width_model"]} : {decision["interpretation"]}**')
    lines += ['', 'Un pourcentage observé ≥30 % et une borne basse IC95 ≥30 % sont deux critères distincts.',
        'Les IC sont obtenus par bootstrap circulaire de blocs de 10 séances, 2 000 répétitions, seed 271828.',
        'Ils ne corrigent pas la sélection du meilleur parmi les essais et les études antérieures.',
        'Même une borne basse simple au-dessus de 30 % ne remplace pas une validation indépendante.', '',
        '## Oracle : complémentarité après coup, pas performance prédictive', '',
        '| Bibliothèque fixe de 17 experts | Union après réalisation | Usage prédictif |',
        '|---|---:|---|',
        f'| W1 | {pct(oracle["W1"]["union_after_fact"])} | Aucun : extrêmes courants requis pour choisir le bon expert |',
        f'| W2 | {pct(oracle["W2"]["union_after_fact"])} | Aucun : extrêmes courants requis pour choisir le bon expert |', '',
        '**40,75 % et 23,28 % ne sont pas les performances d’un modèle disponible à minuit.**',
        'Cette union ne sert dans aucune variable, règle de choix ou score prédictif ;',
        'elle n’est pas non plus une borne universelle des performances possibles.',
        *(['Un éventuel oracle parmi les 289 paires HOD/LOD des 17 experts est lui aussi',
           'un diagnostic après réalisation, distinct de cette union de 17 prévisions complètes',
           'et distinct des scores causaux réellement obtenus par les sélecteurs020.']
          if 'EXP-20261125-020' in experiments else []),
        'Voir [l’audit descriptif des experts](MIDNIGHT_ERROR_AUDIT_V9.md).', '',
        '## Vérifications et limites conservées', '',
        f'{len(all_results)} journaux, **{verified_rows:,} lignes** et **{verified_forecasts:,} prévisions valides** audités/recalculés.',
        'Hashes des journaux rapprochés des manifestes, sessions et cibles appariées aux références.',
        '123 tests réussis avant le premier gel global ; 143 tests réussis après les compléments 019/020 et lors de la vérification finale.',
        'La validation a déjà été consultée : ces résultats restent exploratoires, avec biais de sélection et essais multiples.',
        'La bibliothèque d’experts et les fallbacks choisis à partir des études précédentes conservent ce biais.',
        'Le calendrier CME v2 partiellement certifié, le proxy ATR, les vintages IV retardés non totalement certifiés',
        'et les hypothèses de latence sont hérités du v8. Les années de calendrier macro inconnues restent manquantes.',
        'Aucun nouveau prix du test final n’a été décodé ; aucune largeur n’a été modifiée.',
        'Aucune activation en production, aucun ordre et aucune nouvelle prévision live ne résultent de ce bilan.',
        'La sélection de candidats pour une prochaine recherche est une métadonnée de validation, pas une promotion.', '',
        'Protocoles : `docs/MIDNIGHT_DENSITY_V9_PROTOCOL.md`, `docs/MIDNIGHT_QUANTILE_V9_PROTOCOL.md`,',
        '`docs/MIDNIGHT_ENSEMBLE_V9_PROTOCOL.md`, `docs/MIDNIGHT_COVERAGE_V9_PROTOCOL.md`.']

    summary = dict(experiment_ids=list(experiments), initial_frozen_commit_declared=FROZEN_COMMIT,
        run_commits={run['experiment_id']:run['code_commit'] for run in runs}, mode='midnight',
        results=len(all_results), new_results=len(all_results)-2, controls=2, eligible_sessions_per_result=SESSIONS,
        target_joint_coverage=TARGET, references=references, best=best, best_new=best_new,
        comparisons=comparisons, research_candidates=selections, verification=audits,
        oracle_after_fact=oracle, oracle_source_sha256=hashlib.sha256(json.dumps(oracle_manifest,sort_keys=True).encode()).hexdigest(),
        tests_before_freeze=123, rows_verified=verified_rows, forecasts_verified=verified_forecasts,
        final_test_opened=False, width_policy_unchanged=True, production_allowed=False,
        current_forecast_targets_excluded=True, selection_is_exploratory=True)
    (ROOT/'reports/MIDNIGHT_TARGET30_V9.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    (ROOT/'results/MIDNIGHT_TARGET30_V9_SUMMARY.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n', encoding='utf-8')
    print(json.dumps([dict(experiment_id=r['experiment_id'], model=r['model'], width_model=r['width_model'],
        joint=r['metrics']['joint_accuracy'], versus_reference=r['versus_reference'], objective30=r['objective30']) for r in best], indent=2))
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--verification', action='append', help='Optional completed aggregate verification JSON, or repeat per-run paths')
    parser.add_argument('--experiments', nargs='+', help='Frozen complete IDs, or numeric suffixes: 015 016 017 018 [019] [020]')
    args = parser.parse_args()
    main(args.verification, args.experiments)
