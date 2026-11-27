"""Standalone reliability/frequency figures from chronological archived scores."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from . import nq_n01 as core
from .nq_calibration_c01 import OUT,PRIVATE

def interval(v):
    return '—' if v is None else f'{v[0]:.2%}–{v[1]:.2%}'

def main():
    data=json.loads((OUT/'evaluation.json').read_text());assert data['source_sha256']==core.digest(Path(__file__).with_name('nq_calibration_c01.py'))
    for key,digest in data['source_archive_sha256'].items():
        family,name=key.split('/');assert core.digest(core.ROOT/f'data/databento/{family}_20261126/{name}')==digest
    rows=json.loads((PRIVATE/'chronological_scores.json').read_text())
    for r in rows:
        if r['probability'] is not None:assert r['fit']['max_label_end']<core.epoch_seconds([r['publication_utc']])[0]
    matplotlib.rcParams['svg.hashsalt']='nq-c01-fixed';fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    colors={'nq_n03':'#166eaa','nq_n04':'#bf4d26'}
    for col,clock in enumerate(['18:00','00:00']):
        ax=axes[0,col];ax.plot([0,1],[0,1],color='#888888',ls='--',lw=1,label='Parité')
        ax.set(title=f'Fiabilité reconstruite — {clock} NY',xlabel='Probabilité candidate moyenne',ylabel='Succès anticipés observés')
        ax.set_xlim(0,.2);ax.set_ylim(0,.2);ax.grid(alpha=.2)
        lower=axes[1,col];lower.axhline(.5,color='#888888',ls='--',lw=1,label='Cible globale 50 %')
        lower.set(title=f'Précision et fréquence — {clock} NY',xlabel='Fréquence de sélection / 259 séances',ylabel='Taux de succès')
        lower.set_xlim(0,1.02);lower.set_ylim(0,1.02);lower.grid(alpha=.2)
        for family in ['nq_n03','nq_n04']:
            m=data['results'][family+'/'+clock];bins=[b for b in m['reliability'] if b['n']]
            x=[b['mean_predicted'] for b in bins];y=[b['observed'] for b in bins]
            ax.plot(x,y,'o-',color=colors[family],label=family.upper())
            for b in bins:
                lo,hi=b['ci95'];ax.vlines(b['mean_predicted'],lo,hi,color=colors[family],alpha=.45)
                ax.annotate(f"n={b['n']}",(b['mean_predicted'],b['observed']),xytext=(4,5 if family=='nq_n03' else -12),textcoords='offset points',fontsize=8,color=colors[family])
            tt=[t for t in m['thresholds'] if t['selected']]
            lower.plot([t['frequency'] for t in tt],[t['conditional'] for t in tt],'o-',color=colors[family],label=family.upper()+' conditionnel')
            lower.plot([t['frequency'] for t in tt],[t['global_rate'] for t in tt],':',color=colors[family],label=family.upper()+' global')
        for a in [ax,lower]:
            a.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1));a.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1));a.legend(fontsize=8)
    fig.suptitle('NQ C01 — développement2024 réutilisé ; aucune confiance live validée',fontsize=13)
    png=OUT/'reliability_frequency.png';svg=OUT/'reliability_frequency.svg';fig.savefig(png,dpi=150);fig.savefig(svg,metadata={'Date':None});plt.close(fig)
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n',encoding='utf-8',newline='\n')
    text=['# NQ C01 — confiance candidate, fiabilité et fréquence','',
        'Diagnostic sur prévisions archivées réellement calculées chronologiquement. Niveaux inchangés. 2017–2024 réutilisé ; aucun test indépendant, aucune probabilité live certifiée, aucun seuil sélectionné ni indicateur activé.',
        '', '[Protocole gelé](NQ_C01_CALIBRATION_PROTOCOL.md). Quatre séries fixes N03 path/N04 résidus ×18h/00h, sans choisir après coup. Régression logistique monotone sur concentration, uniquement sur756prévisions antérieures clôturées ; minimum252observations et10succès. Contrôle constant calculé sur le même passé. Les concentrations brutes ne sont pas des probabilités.',
        'Cible : succès conjoint anticipé vérifié ; les cibles inconnues comptent comme non-succès vérifiés. Cela ne mesure pas l’échec physique réel de ces séances manquantes. Toutes les259séances2024 restent dans le taux global. Les niveaux diagnostiques sont séparés du statut de confiance, qui reste unverified_research.',
        '', '![Courbes fiabilité et fréquence](../research/kestrel/nq_c01_20261126/reliability_frequency.png)',
        '', '## Scores propres sur exactement les mêmes jours', '',
        '| Série | Scores /259 | Succès scorés | Brier candidat / constant | Log-loss candidat / constant |',
        '|---|---:|---:|---:|---:|']
    for key,m in data['results'].items():
        p=m['proper_scores']
        text.append(f"| {key} | {m['scored']}/259 | {p['successes'] if p else 0} | {p['brier']:.5f} / {p['constant_brier']:.5f} | {p['log_loss']:.5f} / {p['constant_log_loss']:.5f} |" if p else f"| {key} | 0/259 | — | — | — |")
    text+=['', '## Fiabilité — effectifs et incertitude', '',
        '| Série | Bin candidat | n | Moyenne prédite | Succès observés | Taux et IC95 descriptif |',
        '|---|---:|---:|---:|---:|---:|']
    for key,m in data['results'].items():
        for b in m['reliability']:
            text.append(f"| {key} | {b['low']:.0%}–{b['high']:.0%} | {b['n']} | {b['mean_predicted']:.2%} | {b['successes']} | {b['observed']:.2%} ({interval(b['ci95'])}) |" if b['n'] else f"| {key} | {b['low']:.0%}–{b['high']:.0%} | 0 | — | — | — |")
    text+=['', '## Fréquence et abstention — aucun seuil retenu', '',
        '| Série | Seuil | Sélections | Fréquence | Succès | Conditionnel (IC95) | Global /259 | Abstentions |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for key,m in data['results'].items():
        for t in m['thresholds']:
            cond='—' if t['conditional'] is None else f"{t['conditional']:.2%} ({interval(t['conditional_ci95'])})"
            text.append(f"| {key} | {t['threshold']:.0%} | {t['selected']} | {t['frequency']:.2%} | {t['successes']} | {cond} | {t['global_rate']:.2%} | {t['abstentions']} |")
    text+=['', 'L’abstention peut modifier la précision conditionnelle, jamais transformer un non-succès en succès global. Une sélection vide n’a aucune précision définie. Les bins et seuils peu fournis restent visibles dans les tableaux. Les axes de fiabilité sont limités à20% pour rendre les faibles probabilités lisibles ; les sorties JSON conservent tous les bins.',
        'IC descriptifs par blocs de quatre semaines de l’ensemble du calendrier2024,2000réplicats,seed26011. Pas de correction pour multiplicité/réutilisation, ni garantie prospective. Les scores propres ponctuels ne démontrent aucune amélioration statistique ou calibration individuelle. Aucun taux de50% sur sous-groupe ne remplace la cible globale.',
        f"Nombre de fits de calibration non convergés dans toute l’archive : {data['fits_failed']}. Ces cas n’émettent pas de score. Les transformations/fits n’emploient que des labels clôturés ; vérification de chaque max_label_end. Les22comparaisons de niveaux demeurent inchangées ; ce lot ajoute4séries diagnostiques et24points de seuil, sans optimisation de seuil.",
        'Suite : aucune promotion de confiance sans validation sur un périmètre intact ou des publications prospectives archivées. Ne pas consommer le holdout pour choisir un seuil. Les deux niveaux diagnostiques quotidiens peuvent continuer à exister avec statut non validé. R2 et alertes intacts ; aucune production.']
    report=core.ROOT/'docs/NQ_C01_CALIBRATION_RESULTS.md';report.write_text('\n'.join(text)+'\n',encoding='utf-8',newline='\n')
    verification=dict(chronological_rows=len(rows),all_fit_labels_closed_before_publication=True,levels_unchanged=True,confidence_status='unverified_research',
        source_sha256=core.digest(Path(__file__)),results_sha256=core.digest(OUT/'evaluation.json'),figure_sha256=core.digest(png),designated_holdout_rows_read=0)
    p=OUT/'verification.json'
    if p.exists():assert json.loads(p.read_text())==verification
    else:core.save(p,verification)
    print(json.dumps({k:dict(scored=m['scored'],max_global=max(t['global_rate'] for t in m['thresholds'])) for k,m in data['results'].items()},indent=2))
    print(str(png))

if __name__=='__main__':main()
