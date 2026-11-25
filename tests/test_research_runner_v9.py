from experiments.run_extensions_v7 import publication_query,make_model


def test_current_query_hides_all_outcome_fields():
    row=dict(hod=1,lod=2,future_hod=3,future_lod=4,true_extension_state=3,
        training_valid=True,valid=True,anchor=100,observed=[102,99],features={'past':.1})
    q=publication_query(row)
    assert not {'hod','lod','future_hod','future_lod','true_extension_state','training_valid'} & q.keys()
    assert q['valid'] and q['anchor']==100 and q['observed']==[102,99]


def test_model_factory_only_local_models():
    try:make_model('bad',[],{'model_factories':{'bad':{'module':'os','class':'path'}}})
    except ValueError:pass
    else:raise AssertionError('Nonlocal factory accepted')
