"""Public synthetic smoke suite: no private market files required in CI."""
import importlib
import unittest
from pathlib import Path


def test_imported_sparse_synthetic_suites():
    loader=unittest.TestLoader();suite=unittest.TestSuite()
    for name in ['test_nq_s01','test_nq_s02','test_nq_i06','test_nq_i08','test_nq_i09']:
        suite.addTests(loader.loadTestsFromModule(importlib.import_module('research.kestrel.'+name)))
    result=unittest.TestResult();suite.run(result)
    assert not result.errors and not result.failures,(result.errors,result.failures)
    assert result.testsRun>=20


def test_future_research_outputs_resolve_to_globex():
    core=importlib.import_module('research.kestrel.nq_n01');future=importlib.import_module('research.kestrel.nq_s02');root=Path(__file__).resolve().parents[1]
    assert core.ROOT==root
    assert future.OUT.is_relative_to(root) and future.PRIVATE.is_relative_to(root)
    assert future.CSV.is_relative_to(Path('D:/Projets/Kestrel/source/data/databento')) or future.CSV.is_absolute()
