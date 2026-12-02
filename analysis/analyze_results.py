"""Analyse pytest JSON, métriques par suite/US/technique et matrice finale."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from generator.llm_client import LLMClient
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RESULTS = ROOT / "reports" / "test-results.json"
DEFAULT_CASES = ROOT / "testcases" / "validated" / "testcases.json"
OUTPUT_JSON = ROOT / "reports" / "analysis.json"
OUTPUT_MATRIX = ROOT / "reports" / "traceability_matrix.csv"
OUTPUT_ANOMALIES = ROOT / "reports" / "anomalies.md"
_TC_PATTERN = re.compile(r"TC[-_]US([1-5])[-_](\d{3})")
_SUITE_NAMES = ("functional", "cross_browser", "responsive", "performance", "unit")


def _stringify(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    except TypeError:
        return str(value)


def extract_case_ids(test: dict[str, Any]) -> list[str]:
    """Extrait les IDs du nodeid et des propriétés pytest-json-report."""
    candidates = [str(test.get("nodeid", ""))]
    for keyword in test.get("keywords", []) or []:
        candidates.append(str(keyword))
    properties = test.get("user_properties", []) or []
    if isinstance(properties, dict):
        candidates.extend(str(value) for value in properties.values())
    else:
        for item in properties:
            if isinstance(item, (list, tuple)) and len(item) == 2:
                candidates.append(str(item[1]))
            elif isinstance(item, dict):
                candidates.append(str(item.get("value", "")))
    ids: list[str] = []
    for text in candidates:
        for match in _TC_PATTERN.finditer(text):
            case_id = f"TC-US{match.group(1)}-{match.group(2)}"
            if case_id not in ids:
                ids.append(case_id)
    return ids


def _suite_names(test: dict[str, Any]) -> list[str]:
    nodeid = str(test.get("nodeid", ""))
    raw_keywords = test.get("keywords", []) or []
    keywords = {str(raw_keywords)} if isinstance(raw_keywords, str) else {str(value) for value in raw_keywords}
    suites: list[str] = []
    for marker in _SUITE_NAMES:
        if marker in keywords or f"/{marker}/" in f"/{nodeid}/":
            suites.append("performance_robustness" if marker == "performance" else marker)
    if "/performance_robustness/" in f"/{nodeid.split('::', 1)[0].strip('/')}/" and "performance_robustness" not in suites:
        suites.append("performance_robustness")
    return suites or ["non classée"]


def _failure_text(test: dict[str, Any]) -> str:
    values = [test.get("longrepr")]
    for phase in ("setup", "call", "teardown"):
        phase_data = test.get(phase)
        if isinstance(phase_data, dict):
            values.append(phase_data.get("longrepr"))
            values.append(phase_data.get("crash"))
    return "\n".join(_stringify(value) for value in values if value)


def classify_failure(test: dict[str, Any]) -> tuple[str, str]:
    """Classement heuristique; toute conclusion reste à confirmer par revue QA."""
    detail = _failure_text(test)
    nodeid = str(test.get("nodeid", ""))
    lowered = f"{nodeid}\n{detail}".lower()
    if "problem_user" in lowered:
        return "bug applicatif probable", "Échec du scénario dédié à problem_user; vérifier visuellement l'image et reproduire."
    if any(token in lowered for token in ("nosuchdriver", "browser absent", "connection refused", "name or service not known", "err_connection", "dns")):
        return "environnement", "Navigateur, driver ou connectivité probablement indisponible."
    if any(token in lowered for token in ("nosuchelementexception", "staleelementreferenceexception", "invalidselectorexception")):
        return "script probable", "Localisateur ou synchronisation du script probablement à corriger."
    if "assertionerror" in lowered or "assert " in lowered:
        return "bug applicatif probable", "Assertion de résultat échouée; vérifier d'abord l'oracle et les données."
    if any(token in lowered for token in ("timeoutexception", "timeout", "temporarily unavailable")):
        return "flaky / indéterminé", "Délai dépassé; répéter et comparer la trace avant de conclure à un défaut produit."
    return "script / environnement à examiner", "La cause n'est pas déterminée automatiquement; inspection manuelle requise."


def _metrics(tests: list[dict[str, Any]]) -> dict[str, Any]:
    counts = {
        status: sum(test.get("outcome") == status for test in tests)
        for status in ("passed", "failed", "skipped", "xfailed")
    }
    # Les échecs attendus (xfail) et les prérequis absents (skipped) ne sont
    # ni des succès ni des tests effectivement passés.
    executed = counts["passed"] + counts["failed"]
    return {
        "total": len(tests),
        **counts,
        "pass_rate_percent": round(100 * counts["passed"] / executed, 2) if executed else None,
    }


def _write_traceability_matrix(cases: list[dict[str, Any]], tests: list[dict[str, Any]], path: Path) -> None:
    runs_by_case: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for test in tests:
        for case_id in extract_case_ids(test):
            runs_by_case[case_id].append(test)
    fieldnames = [
        "user_story", "acceptance_criterion", "test_case_id", "script", "suite", "result", "classification", "notes"
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for case in cases:
            matching = runs_by_case.get(case["id"], [])
            if not matching:
                writer.writerow(
                    {
                        "user_story": case["user_story"],
                        "acceptance_criterion": case["acceptance_criterion"],
                        "test_case_id": case["id"],
                        "script": "",
                        "suite": case["suite"],
                        "result": "non exécuté",
                        "classification": "",
                        "notes": "Aucun test pytest correspondant dans le rapport fourni.",
                    }
                )
                continue
            for test in matching:
                outcome = str(test.get("outcome", "inconnu"))
                script = str(test.get("nodeid", "")).split("::", 1)[0]
                suites = ";".join(_suite_names(test))
                category, note = classify_failure(test) if outcome == "failed" else ("", "")
                if outcome == "xfailed":
                    category = "défaut connu (échec attendu)"
                    details = _failure_text(test)
                    if "XFailed:" in details:
                        note = details.partition("XFailed:")[2].splitlines()[0].strip()
                    else:
                        note = "Scénario marqué comme échec attendu."
                if outcome == "skipped":
                    details = _failure_text(test)
                    if "Skipped:" in details:
                        note = details.split("Skipped:", 1)[1].strip().rstrip("')\"").strip()
                    else:
                        note = details.splitlines()[-1] if details else "Prérequis indisponible."
                    category = "environnement / prérequis"
                writer.writerow(
                    {
                        "user_story": case["user_story"],
                        "acceptance_criterion": case["acceptance_criterion"],
                        "test_case_id": case["id"],
                        "script": script,
                        "suite": suites,
                        "result": outcome,
                        "classification": category,
                        "notes": note,
                    }
                )


def _optional_llm_summary(anomalies: list[dict[str, str]]) -> str | None:
    client = LLMClient()
    if client.config.provider == "mock":
        return "Non exécuté : le fournisseur est en mode mock, qui ne résume pas les résultats."
    prompt = (
        "Résume en français ces anomalies de tests SauceDemo en JSON strict avec la clé `summary`. "
        "Ne crée aucun résultat absent des données. Données: "
        + json.dumps(anomalies, ensure_ascii=False)
    )
    response = client.generate(prompt)
    try:
        payload = json.loads(response)
        return str(payload.get("summary", ""))
    except json.JSONDecodeError:
        return response


def analyze_results(
    results_path: Path = DEFAULT_RESULTS,
    cases_path: Path = DEFAULT_CASES,
    *,
    output_json: Path = OUTPUT_JSON,
    matrix_path: Path = OUTPUT_MATRIX,
    anomalies_path: Path = OUTPUT_ANOMALIES,
    llm_summary: bool = False,
) -> dict[str, Any]:
    if not results_path.exists():
        raise FileNotFoundError(f"Rapport pytest JSON introuvable : {results_path}")
    report = json.loads(results_path.read_text(encoding="utf-8"))
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    tests = report.get("tests", [])
    if not isinstance(tests, list):
        raise ValueError("Le rapport pytest ne contient pas de liste `tests`.")

    suites: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_story: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_technique: dict[str, list[dict[str, Any]]] = defaultdict(list)
    case_map = {case["id"]: case for case in cases}
    anomalies: list[dict[str, str]] = []
    for test in tests:
        for suite in _suite_names(test):
            suites[suite].append(test)
        for case_id in extract_case_ids(test):
            case = case_map.get(case_id)
            if case:
                by_story[case["user_story"]].append(test)
                by_technique[case["design_technique"]].append(test)
        outcome = test.get("outcome")
        if outcome == "failed":
            category, note = classify_failure(test)
        elif outcome == "xfailed":
            category = "défaut connu (échec attendu)"
            details = _failure_text(test)
            note = (
                details.partition("XFailed:")[2].splitlines()[0].strip()
                if "XFailed:" in details
                else "Scénario marqué comme échec attendu."
            )
        else:
            continue
        anomalies.append(
            {
                "test": str(test.get("nodeid", "")),
                "case_ids": ",".join(extract_case_ids(test)),
                "category": category,
                "note": note,
                "details": _failure_text(test)[:2000],
            }
        )

    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_report": str(results_path),
        "tests": _metrics(tests),
        "by_suite": {suite: _metrics(items) for suite, items in sorted(suites.items())},
        "by_user_story": {story: _metrics(items) for story, items in sorted(by_story.items())},
        "by_design_technique": {technique: _metrics(items) for technique, items in sorted(by_technique.items())},
        "anomalies": anomalies,
        "note": "Classification heuristique; les échecs et les attentes restent à confirmer par revue QA.",
    }
    if llm_summary:
        summary["llm_summary"] = _optional_llm_summary(anomalies)

    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _write_traceability_matrix(cases, tests, matrix_path)
    lines = [
        "# Anomalies et analyse des résultats",
        "",
        f"- Tests présents dans le rapport : {summary['tests']['total']}",
        f"- Réussis : {summary['tests']['passed']}",
        f"- Échoués : {summary['tests']['failed']}",
        f"- Échecs attendus (xfail) : {summary['tests']['xfailed']}",
        f"- Skippés : {summary['tests']['skipped']}",
        f"- Taux de réussite des cas exécutés : {summary['tests']['pass_rate_percent'] if summary['tests']['pass_rate_percent'] is not None else 'non calculable (aucun cas exécuté)'}%",
        "",
        "> Les skips signalent des prérequis d'environnement absents, pas des succès. Un xfail est un défaut connu, explicitement attendu et toujours visible; il n'est pas compté comme succès. La classification des échecs est heuristique.",
        "",
        "## Échecs/anomalies",
        "",
    ]
    if not anomalies:
        lines.append("Aucun échec n'est présent dans le rapport fourni. Cela n'implique pas qu'un scénario skippé a réussi.")
    else:
        for anomaly in anomalies:
            lines.extend(
                [
                    f"### {anomaly['test']}",
                    f"- Cas : {anomaly['case_ids'] or 'non relié'}",
                    f"- Classement : **{anomaly['category']}**",
                    f"- Note : {anomaly['note']}",
                    "",
                ]
            )
    anomalies_path.parent.mkdir(parents=True, exist_ok=True)
    anomalies_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyse les résultats pytest SauceDemo")
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--llm-summary", action="store_true", help="Demander un résumé facultatif au LLM configuré")
    args = parser.parse_args()
    summary = analyze_results(args.results, args.cases, llm_summary=args.llm_summary)
    print(
        f"Analyse créée : {summary['tests']['passed']} réussis, {summary['tests']['failed']} échoués, "
        f"{summary['tests']['xfailed']} xfail (échecs attendus), {summary['tests']['skipped']} skippés."
    )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
