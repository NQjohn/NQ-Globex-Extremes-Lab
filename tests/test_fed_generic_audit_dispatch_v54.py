"""The generic adapter must reach the independent gate before private reads."""
import pytest

from scripts import audit_fed_policy_context_v54 as source_audit
from scripts import verify_midnight_target30_v9 as generic


def test_new_feature_dispatch_never_reads_payloads_after_failed_source_gate(monkeypatch):
    manifest_path = 'data/manifests/fed_policy_context_features_v54.json'
    config_path = 'configs/midnight_fed_policy_context_v54.json'
    reads = []
    def read(name):
        reads.append(name)
        if name == manifest_path:
            return {'output': 'must-not-read-private-features'}
        if name == config_path:
            return {'feature_audit_bindings': {'path': 'invented-binding', 'sha256': 'a'*64}}
        raise AssertionError('Private payload read before source gate')
    def reject(*args):
        raise ValueError('Synthetic source gate refused')
    monkeypatch.setattr(generic, 'read', read)
    monkeypatch.setattr(source_audit, 'preflight', reject)
    with pytest.raises(ValueError, match='source gate refused'):
        generic.verify_features({'feature_manifest': manifest_path})
    assert reads == [manifest_path, config_path]
