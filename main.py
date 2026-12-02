"""CLI projet : generate, validate, run, analyze et all."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

import pytest

from analysis.analyze_results import analyze_results
from generator.generate_testcases import generate_all
from validator.coverage_report import write_coverage_matrix
from validator.validate_testcases import validate_and_export

# Cibler directement les dossiers évite de collecter puis de désélectionner
# les tests des autres suites. Le test performance_glitch est aussi fonctionnel.
SUITE_TARGETS = {
    "functional": [
        "automation/tests/functional",
        "automation/tests/performance_robustness/test_robustness.py::test_TC_US1_011_performance_glitch_user_delai_etendu",
    ],
    "cross_browser": ["automation/tests/cross_browser"],
    "responsive": ["automation/tests/responsive"],
    "performance_robustness": ["automation/tests/performance_robustness"],
    "all": [],
}


def _run_tests(
    suite: str,
    *,
    browser: str | None = None,
    base_url: str | None = None,
    headless: bool | None = None,
) -> int:
    Path("reports").mkdir(exist_ok=True)
    arguments = list(SUITE_TARGETS[suite])
    if browser:
        arguments.extend(["--browser", browser])
    if base_url:
        arguments.extend(["--base-url", base_url])
    if headless is True:
        arguments.append("--headless")
    elif headless is False:
        arguments.append("--headed")
    return int(pytest.main(arguments))


def _add_runtime_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--browser", choices=["chrome", "firefox", "edge"], help="Navigateur local (défaut: .env)")
    parser.add_argument("--base-url", help="URL SauceDemo alternative")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--headless", action="store_true", dest="headless", help="Forcer le mode headless")
    mode.add_argument("--headed", action="store_false", dest="headless", help="Afficher le navigateur")
    parser.set_defaults(headless=None)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Automatisation intelligente des tests SauceDemo",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("generate", help="Générer les cas bruts par LLM ou mock")
    commands.add_parser("validate", help="Valider et exporter JSON/CSV")

    run = commands.add_parser("run", help="Lancer une suite pytest")
    run.add_argument("--suite", choices=list(SUITE_TARGETS), default="all")
    _add_runtime_options(run)

    analyze = commands.add_parser("analyze", help="Analyser le rapport JSON pytest")
    analyze.add_argument("--results", type=Path, default=Path("reports/test-results.json"))
    analyze.add_argument("--llm-summary", action="store_true", help="Demander facultativement un résumé au LLM configuré")

    all_command = commands.add_parser("all", help="Générer, valider, exécuter toutes les suites puis analyser")
    _add_runtime_options(all_command)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "generate":
        cases = generate_all()
        print(f"{len(cases)} cas bruts générés.")
        return 0
    if args.command == "validate":
        result = validate_and_export()
        if not result.ok:
            for error in result.errors:
                print(f"ERREUR: {error}")
            return 1
        rows = write_coverage_matrix()
        print(f"{len(result.accepted)} cas validés; {sum(row['coverage'] == 'couvert' for row in rows)}/{len(rows)} critères couverts.")
        return 0
    if args.command == "run":
        return _run_tests(
            args.suite,
            browser=args.browser,
            base_url=args.base_url,
            headless=args.headless,
        )
    if args.command == "analyze":
        summary = analyze_results(args.results, llm_summary=args.llm_summary)
        print(f"Analyse terminée : {summary['tests']['total']} tests au rapport.")
        return 0
    if args.command == "all":
        raw = generate_all()
        print(f"Génération : {len(raw)} cas bruts.")
        validation = validate_and_export()
        if not validation.ok:
            for error in validation.errors:
                print(f"ERREUR validation: {error}")
            return 1
        write_coverage_matrix()
        pytest_status = _run_tests(
            "all",
            browser=args.browser,
            base_url=args.base_url,
            headless=args.headless,
        )
        analysis = analyze_results()
        print(
            "Résultats réels : "
            f"{analysis['tests']['passed']} passed, {analysis['tests']['failed']} failed, "
            f"{analysis['tests']['xfailed']} xfailed, {analysis['tests']['skipped']} skipped."
        )
        return pytest_status
    raise AssertionError(f"Commande non traitée: {args.command}")


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
