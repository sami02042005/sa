"""Tests unitaires du routage CLI vers les marqueurs pytest."""

import pytest

import main

pytestmark = pytest.mark.unit


def test_parser_accepte_run_suite_performance_robustness():
    args = main.build_parser().parse_args(["run", "--suite", "performance_robustness"])
    assert args.command == "run"
    assert args.suite == "performance_robustness"


def test_suite_cli_mappe_performance_robustness_au_marqueur():
    assert main.SUITE_MARKERS["performance_robustness"] == "performance"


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
        "-m", "cross_browser", "--browser", "firefox", "--base-url", "https://example.test", "--headed"
    ]
