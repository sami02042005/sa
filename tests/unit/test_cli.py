"""Tests unitaires du routage CLI vers les dossiers de suites pytest."""

import pytest

import main

pytestmark = pytest.mark.unit


def test_parser_accepte_run_suite_performance_robustness():
    args = main.build_parser().parse_args(["run", "--suite", "performance_robustness"])
    assert args.command == "run"
    assert args.suite == "performance_robustness"


def test_suite_cli_cible_directement_chaque_dossier_sans_marqueur_filtrant():
    assert main.SUITE_TARGETS["functional"] == [
        "automation/tests/functional",
        "automation/tests/performance_robustness/test_robustness.py::test_TC_US1_011_performance_glitch_user_delai_etendu",
    ]
    assert main.SUITE_TARGETS["cross_browser"] == ["automation/tests/cross_browser"]
    assert main.SUITE_TARGETS["responsive"] == ["automation/tests/responsive"]
    assert main.SUITE_TARGETS["performance_robustness"] == ["automation/tests/performance_robustness"]
    assert main.SUITE_TARGETS["all"] == []


def test_run_pytest_transmet_navigateur_url_et_mode(monkeypatch):
    captured = {}

    def fake_pytest_main(arguments):
        captured["arguments"] = arguments
        return pytest.ExitCode.OK

    monkeypatch.setattr(main.pytest, "main", fake_pytest_main)
    result = main._run_tests(
        "cross_browser", browser="firefox", base_url="https://example.test", headless=False
    )
    assert result == 0
    assert captured["arguments"] == [
        "automation/tests/cross_browser",
        "--browser",
        "firefox",
        "--base-url",
        "https://example.test",
        "--headed",
    ]
