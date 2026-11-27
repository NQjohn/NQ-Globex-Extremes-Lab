"""Close a descriptive support diagnostic; no predictive experiment."""
import json
import shutil
from . import nq_n01 as core


def main():
    out=core.ROOT/'research/kestrel/nq_i03_support_2026_r1';r=json.loads((out/'results.json').read_text());a=json.loads((out/'independent_count_audit.json').read_text());assert a['status'].startswith('PASS')
    failed=core.ROOT/'research/kestrel/nq_i03_support_2026';target=core.ROOT/'data/databento/nq_i03_support_failed_r0'
    assert failed.resolve().is_relative_to(core.ROOT.resolve()) and target.resolve().is_relative_to(core.ROOT.resolve())
    if failed.exists():
        assert not target.exists();shutil.move(str(failed),str(target))
    note='''# I03 : diagnostic clos, aucun nouveau modèle

Sur 155 séances 2026, les cinq cibles inconnues restent en échec. Tous les préfixes des 150 journées à cibles connues sont complets avant cutoff ; les cinq journées dont un préfixe est rompu restent au dénominateur.

| Catalogue oracle | H | L | Joint complet | Union complète | Joint strictement futur | Union strictement future |
|---|---:|---:|---:|---:|---:|---:|
| Records stricts, proximité ≤20 | 108 | 83 | 58 | 133 | 18 | 84 |
| Tous closes, proximité ≤20 | 116 | 89 | 67 | 138 | 24 | 89 |
| Records stricts, sans filtre de proximité | 138 | 138 | 127 | 149 | 35 | 101 |
| Tous closes, sans filtre de proximité | 138 | 138 | 127 | 149 | 35 | 101 |

Chaque nombre est un nombre de séances sur 155, choisi rétrospectivement parmi plusieurs événements. **Aucune de ces lignes n'est une politique prévisionnelle ou un winrate réalisable.** Les 5 722 candidats de record et 81 294 candidats aux closes incluent les deux côtés ; avec proximité, il en reste respectivement 4 441 et 10 593.

Le filtre de rejets excluait donc des occasions observables. Mais il reste à choisir causalement au plus un événement par côté. Les records courants peuvent surtout reconnaître un extrême déjà passé ; la stricte anticipation est séparée. Une clôture 5 minutes peut déjà être loin du record, et un centre limité à un record observé ne projette pas un nouveau prix futur. Ces faits ne démontrent ni l'existence d'un sélecteur fiable ni une impossibilité générale.

Deux tests synthétiques PASS : invariance au futur, égalage sans nouveau record, trou/disponibilité tardive interrompant le préfixe, doublons refusés. Second calcul vectorisé indépendant du générateur et du compteur : toutes les captures et tailles des catalogues reproduites exactement sur 155 dates. Les labels et la source fournisseur sont communs ; les délais ne sont pas certifiés à la précision d'un tick.

Première exécution interrompue à la sérialisation d'un entier NumPy, avant sortie complète. La révision r1 ne change que la conversion explicite en entier Python ; le gel et la sortie incomplète sont conservés dans le répertoire privé d'échec. Aucun seuil n'a changé et aucun apprentissage n'a été effectué.

Suite autorisée : audit puis diagnostic identique à une minute, sur cache existant admissible ou agrégation privée du brut 1 seconde filtré par rowgroups. Ne pas inventer de premières occurrences à la minute si elles ne sont pas reconstruites et cohérentes avec les cibles 5 minutes. Aucun nouveau modèle avant ces comptes.
'''
    with (core.ROOT/'docs/NQ_I03_CLOSEOUT.md').open('x',encoding='utf-8',newline='\n') as f:f.write(note)
    core.save(out/'resume.json',dict(status='closed_descriptive_no_model',active_workers=[],sessions=155,unknown_targets=5,report='docs/NQ_I03_CLOSEOUT.md',next='one_minute_source_audit_then_same_support_diagnostic',new_fits=0,new_policies=0,R2_changed=False,push_not_attempted=True))
    p=core.ROOT/'docs/REPRISE.md';p.write_bytes(('## I03 clos : support élargi, pas de modèle\n\n[Clôture](NQ_I03_CLOSEOUT.md) : oracle proche joint 58/155 records, 67/155 tous closes ; sans proximité 127/155, surtout reconnaissance passée. Audit de comptage PASS, deux tests PASS. Prochaine étape autorisée : même diagnostic à une minute après audit du cache/source ; aucun fit. I02 commit local 516dbd2, push non retenté.\n\n').encode()+p.read_bytes())
    print('I03 closed; no model or push')


if __name__=='__main__':main()
