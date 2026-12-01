import os
import sys

import numpy as np
import pandas as pd
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
import wmtrank  # noqa: E402
from compare import concordance  # noqa: E402
import run_extension  # noqa: E402


def test_released_combination_ignores_direction():
    # Two domains with p = 0.001, one favouring each system: the released formula calls it significant.
    assert wmtrank.combine([0.001, 0.001], "released") < 0.001


def test_signed_combination_cancels_opposite_domains():
    # One-sided p of 0.0005 and 0.9995 in the same direction give Z near 0.
    assert wmtrank.combine([0.0005, 0.9995], "signed") > 0.9


def test_signed_combination_concordant_is_two_sided():
    p = wmtrank.combine([0.01, 0.01], "signed")
    z = 2 * 2.3263478740408408 / np.sqrt(2)
    from scipy import stats
    assert p == pytest.approx(2 * stats.norm.sf(z))


def test_released_two_sided_null_domain_pulls_down():
    assert wmtrank.combine([0.9], "released") > 0.5


def _stats(pmap):
    return {k: {"p": v} for k, v in pmap.items()}


def test_ranks_and_clusters():
    order = pd.Series({"A": 3.0, "B": 2.0, "C": 1.0})
    st = _stats({("A", "B"): 0.5, ("A", "C"): 0.01, ("B", "C"): 0.01})
    assert wmtrank.ranks(order, st) == {"A": (1, 2), "B": (1, 2), "C": (3, 3)}
    assert wmtrank.clusters(order, st) == {"A": 1, "B": 1, "C": 2}


def test_clusters_chain():
    order = pd.Series({"A": 3.0, "B": 2.0, "C": 1.0})
    st = _stats({("A", "B"): 0.5, ("A", "C"): 0.01, ("B", "C"): 0.5})
    assert wmtrank.clusters(order, st) == {"A": 1, "B": 1, "C": 1}


def test_concordance():
    assert concordance([1.0, 2.0, 0.0]) == "concordant"
    assert concordance([1.0, -0.5]) == "discordant"


def test_mqm_penalty():
    assert wmtrank.mqm_penalty("Fluency/Punctuation", "minor") == -0.1
    assert wmtrank.mqm_penalty("Accuracy/Mistranslation", "major") == -5.0
    assert wmtrank.mqm_penalty("Non-translation!", "major") == -25.0
    assert wmtrank.mqm_penalty(np.nan, np.nan) == 0.0


def test_decide_and_mechanism():
    assert run_extension.decide(0.03, 0.10) == "supported"
    assert run_extension.decide(0.0, 0.01) == "tie"
    assert run_extension.decide(0.01, 0.05) == "inconclusive"
    assert run_extension.mechanism(4, 4).startswith("inconclusive")
    assert run_extension.mechanism(10, 8) == "consistent"
    assert run_extension.mechanism(10, 7) == "not consistent"


def test_bootstrap_is_seeded_and_bounded():
    a = run_extension.cluster_bootstrap([1, 2, 3], [10, 10, 10])
    assert a == run_extension.cluster_bootstrap([1, 2, 3], [10, 10, 10])
    assert 0.1 <= a[0] <= a[1] <= 0.3


def test_cohort_excludes_dev_slice():
    assert not set(run_extension.COHORT) & run_extension.DEV_LPS


def test_runner_refuses_existing_run_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: [])
    os.makedirs(tmp_path / "results" / "run-x")
    with pytest.raises(FileExistsError):
        run_extension.main("run-x")


def test_runner_refuses_broken_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        run_extension.main("run-y")
