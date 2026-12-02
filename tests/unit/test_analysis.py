"""Tests unitaires de l'analyse des rapports, sur données synthétiques isolées."""

import csv
import json
from pathlib import Path

import pytest

from analysis.analyze_results import (
    _metrics,
    _suite_names,
    analyze_results,
    classify_failure,
    extract_case_ids,
)

ROOT = Path(__file__).resolve().parents[2]
CASES_PATH = ROOT / "testcases" / "validated" / "testcases.json"


@pytest.mark.unit
def test_extraction_tc_depuis_nodeid_underscore():
    test = {"nodeid": "automation/tests/functional/test_x.py::test_TC_US3_008_exemple"}
    assert extract_case_ids(test) == ["TC-US3-008"]


@pytest.mark.unit
def test_extraction_tc_depuis_propriete_pytest():
    test = {"nodeid": "test_x.py::test_case", "user_properties": [["tc_id", "TC-US4-009"]]}
    assert extract_case_ids(test) == ["TC-US4-009"]


@pytest.mark.unit
def test_extraction_tc_depuis_marqueur_hyphen():
    test = {"nodeid": "test_x.py::test", "user_properties": [{"name": "tc_id", "value": "TC-US2-011"}]}
    assert extract_case_ids(test) == ["TC-US2-011"]


@pytest.mark.unit
def test_suite_est_detectee_depuis_le_chemin():
    test = {"nodeid": "automation/tests/cross_browser/test_x.py::test_TC_US1_001", "keywords": []}
    assert _suite_names(test) == ["cross_browser"]


@pytest.mark.unit
def test_performance_robustness_est_reconnue():
    test = {"nodeid": "automation/tests/performance_robustness/test_x.py::test_TC_US1_011", "keywords": []}
    assert _suite_names(test) == ["performance_robustness"]


@pytest.mark.unit
def test_classement_problem_user_comme_bug_probable():
    test = {"nodeid": "test_TC_US2_011_problem_user", "outcome": "failed", "call": {"longrepr": "AssertionError"}}
    category, _ = classify_failure(test)
    assert category == "bug applicatif probable"


@pytest.mark.unit
def test_classement_absence_driver_comme_environnement():
    test = {"nodeid": "test_login", "outcome": "failed", "call": {"longrepr": "NoSuchDriverException"}}
    category, _ = classify_failure(test)
    assert category == "environnement"


@pytest.mark.unit
def test_classement_localisateur_comme_script():
    test = {"nodeid": "test_catalog", "outcome": "failed", "call": {"longrepr": "NoSuchElementException"}}
    category, _ = classify_failure(test)
    assert category == "script probable"


@pytest.mark.unit
def test_classement_timeout_comme_flaky():
    test = {"nodeid": "test_login", "outcome": "failed", "call": {"longrepr": "TimeoutException"}}
    category, _ = classify_failure(test)
    assert category == "flaky / indéterminé"


@pytest.mark.unit
def test_taux_de_reussite_exclut_les_skips():
    result = _metrics([{"outcome": "passed"}, {"outcome": "failed"}, {"outcome": "skipped"}])
    assert result["total"] == 3
    assert result["passed"] == 1
    assert result["failed"] == 1
    assert result["skipped"] == 1
    assert result["xfailed"] == 0
    assert result["pass_rate_percent"] == 50.0


@pytest.mark.unit
def test_xfail_est_compte_a_part_sans_augmenter_le_taux_de_reussite():
    result = _metrics([{"outcome": "passed"}, {"outcome": "xfailed"}])
    assert result["total"] == 2
    assert result["passed"] == 1
    assert result["xfailed"] == 1
    assert result["pass_rate_percent"] == 100.0


@pytest.mark.unit
def test_taux_non_calculable_sans_tests_executes():
    assert _metrics([{"outcome": "skipped"}])["pass_rate_percent"] is None


@pytest.mark.unit
def test_analyse_cree_json_anomalies_et_matrice(tmp_path):
    synthetic = {
        "tests": [
            {
                "nodeid": "automation/tests/functional/test_auth.py::test_TC_US1_001_login",
                "outcome": "passed",
                "keywords": ["functional"],
                "user_properties": [["tc_id", "TC-US1-001"]],
            },
            {
                "nodeid": "automation/tests/functional/test_catalog.py::test_TC_US2_002_tri_prix",
                "outcome": "failed",
                "keywords": ["functional"],
                "user_properties": [["tc_id", "TC-US2-002"]],
                "call": {"longrepr": "AssertionError: images are duplicated"},
            },
            {
                "nodeid": "automation/tests/cross_browser/test_TC_US4_009[edge]",
                "outcome": "skipped",
                "keywords": ["cross_browser"],
                "user_properties": [["tc_id", "TC-US4-009"]],
                "setup": {"longrepr": "No browser installed"},
            },
            {
                "nodeid": "automation/tests/functional/test_catalog.py::test_TC_US2_011_problem_user",
                "outcome": "xfailed",
                "keywords": ["functional", "xfail"],
                "user_properties": [["tc_id", "TC-US2-011"]],
                "call": {"longrepr": "_pytest.outcomes.XFailed: SauceDemo missing image asset"},
            },
        ]
    }
    report_path = tmp_path / "results.json"
    report_path.write_text(json.dumps(synthetic), encoding="utf-8")
    summary = analyze_results(
        report_path,
        CASES_PATH,
        output_json=tmp_path / "analysis.json",
        matrix_path=tmp_path / "traceability.csv",
        anomalies_path=tmp_path / "anomalies.md",
    )
    assert summary["tests"] == {
        "total": 4,
        "passed": 1,
        "failed": 1,
        "skipped": 1,
        "xfailed": 1,
        "pass_rate_percent": 50.0,
    }
    assert summary["anomalies"][0]["category"] == "bug applicatif probable"
    assert summary["anomalies"][1]["category"] == "défaut connu (échec attendu)"
    assert (tmp_path / "analysis.json").exists()
    assert "problem_user" in (tmp_path / "anomalies.md").read_text(encoding="utf-8")
    with (tmp_path / "traceability.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert any(row["test_case_id"] == "TC-US1-001" and row["result"] == "passed" for row in rows)
    assert any(row["test_case_id"] == "TC-US4-009" and row["result"] == "skipped" for row in rows)
    assert any(row["test_case_id"] == "TC-US2-011" and row["result"] == "xfailed" for row in rows)
