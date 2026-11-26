from scripts import verify_midnight_target30_v9 as generic
from scripts import audit_cpi_feature_lineage_v51 as source


def test_windows_path_dispatch_preserves_frozen_identities(monkeypatch):
    manifest = {'feature_manifest': r'data\manifests\cpi_context_features_v51.json',
                'feature_input': r'data\processed\cpi_context_examples_v51.json',
                'feature_input_sha256': 'EXACT_SHA', 'other_identity': 'unchanged'}
    before = dict(manifest)
    feature = {'output': 'data/processed/cpi_context_examples_v51.json'}
    monkeypatch.setattr(generic, 'read', lambda _: feature)
    def verify(received, fm):
        assert fm is feature
        assert received == {**before, 'feature_input': feature['output']}
        return 'verified', ['synthetic eligible row']
    monkeypatch.setattr(source, 'verify_feature_lineage', verify)
    assert generic.verify_features(manifest) == ('verified', ['synthetic eligible row'])
    assert manifest == before
