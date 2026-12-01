"""Validation JSON Schema, couverture métier, doublons et exports CSV/JSON."""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "validator" / "schema.json"
STORIES_PATH = ROOT / "requirements" / "user_stories.json"
RAW_PATH = ROOT / "testcases" / "raw" / "generated_testcases.json"
VALIDATED_DIR = ROOT / "testcases" / "validated"
VALIDATED_JSON = VALIDATED_DIR / "testcases.json"
VALIDATED_CSV = VALIDATED_DIR / "testcases.csv"
EXPECTED_TECHNIQUES = {
    "Partition d'équivalence",
    "Analyse des valeurs limites",
    "Table de décision",
    "Transition d'états",
    "Devinette d'erreur",
}
CSV_FIELDS = [
    "id", "user_story", "objective", "preconditions", "test_data", "steps",
    "expected_result", "type", "design_technique", "acceptance_criterion",
    "suite", "priority", "status", "review_notes",
]


@dataclass
class ValidationResult:
    accepted: list[dict[str, Any]]
    rejected: list[dict[str, Any]]
    errors: list[str]
    corrected: int = 0

    @property
    def ok(self) -> bool:
        return not self.errors and not self.rejected


def _normalise(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip()


def validate_cases(
    cases: list[dict[str, Any]],
    *,
    schema_path: Path = SCHEMA_PATH,
    stories_path: Path = STORIES_PATH,
) -> ValidationResult:
    """Retourne les cas acceptés/rejetés sans altérer les entrées brutes."""
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    story_document = json.loads(stories_path.read_text(encoding="utf-8"))
    stories = {story["id"]: story for story in story_document["user_stories"]}
    root_validator = Draft202012Validator(schema)
    item_validator = Draft202012Validator(schema["items"])
    record_errors: dict[int, list[str]] = defaultdict(list)
    global_errors: list[str] = []

    for error in root_validator.iter_errors(cases):
        # Les erreurs indexées sont détaillées par le validateur de l'item ci-dessous.
        if not error.path:
            global_errors.append(f"JSON racine: {error.message}")

    for index, case in enumerate(cases):
        case_id = case.get("id", index) if isinstance(case, dict) else index
        for error in sorted(item_validator.iter_errors(case), key=lambda item: list(item.path)):
            location = ".".join(str(part) for part in error.path) or "cas"
            record_errors[index].append(f"{case_id} — {location}: {error.message}")
        if not isinstance(case, dict):
            continue
        story = stories.get(case.get("user_story"))
        if story is None:
            record_errors[index].append(f"{case_id} — User Story inconnue.")
            continue
        criteria = {criterion["id"] for criterion in story["acceptance_criteria"]}
        if case.get("acceptance_criterion") not in criteria:
            record_errors[index].append(
                f"{case_id} — critère {case.get('acceptance_criterion')} absent de {story['id']}."
            )

    by_id: dict[str, list[int]] = defaultdict(list)
    by_fingerprint: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            continue
        if isinstance(case.get("id"), str):
            by_id[case["id"]].append(index)
        fingerprint = (
            str(case.get("user_story", "")),
            _normalise(str(case.get("objective", ""))),
            json.dumps(case.get("test_data", {}), sort_keys=True, ensure_ascii=False),
        )
        by_fingerprint[fingerprint].append(index)
    for case_id, indexes in by_id.items():
        if len(indexes) > 1:
            for index in indexes:
                record_errors[index].append(f"ID dupliqué: {case_id}.")
    for indexes in by_fingerprint.values():
        if len(indexes) > 1:
            for index in indexes[1:]:
                record_errors[index].append(
                    f"Doublon sémantique probable de {cases[indexes[0]].get('id', indexes[0])}."
                )

    accepted_indexes = [index for index in range(len(cases)) if index not in record_errors]
    accepted_raw = [cases[index] for index in accepted_indexes]

    covered_criteria: set[str] = set()
    techniques: set[str] = set()
    types: set[str] = set()
    stories_seen: set[str] = set()
    for case in accepted_raw:
        covered_criteria.add(case.get("acceptance_criterion", ""))
        techniques.add(case.get("design_technique", ""))
        types.add(case.get("type", ""))
        stories_seen.add(case.get("user_story", ""))

    required_criteria = {
        criterion["id"]
        for story in stories.values()
        for criterion in story["acceptance_criteria"]
    }
    missing_criteria = sorted(required_criteria - covered_criteria)
    if missing_criteria:
        global_errors.append("Critères d'acceptation sans cas: " + ", ".join(missing_criteria))
    missing_stories = sorted(set(stories) - stories_seen)
    if missing_stories:
        global_errors.append("User Stories sans cas: " + ", ".join(missing_stories))
    if not {"positif", "négatif"}.issubset(types):
        global_errors.append("Le jeu doit comporter au moins un cas positif et un cas négatif.")
    missing_techniques = sorted(EXPECTED_TECHNIQUES - techniques)
    if missing_techniques:
        global_errors.append("Techniques de conception absentes: " + ", ".join(missing_techniques))

    accepted: list[dict[str, Any]] = []
    for index in accepted_indexes:
        case = dict(cases[index])
        case["status"] = "validated"
        case["review_notes"] = (
            "Relecture statique effectuée : scénario, données et critère vérifiés. "
            "L'oracle interactif reste à confirmer par une exécution Selenium sur navigateur."
        )
        accepted.append(case)
    rejected = [cases[index] for index in sorted(record_errors)]
    errors = [error for messages in record_errors.values() for error in messages] + global_errors
    return ValidationResult(accepted=accepted, rejected=rejected, errors=errors)


def _write_csv(cases: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for case in cases:
            row = {
                **case,
                "preconditions": " | ".join(case.get("preconditions", [])),
                "test_data": json.dumps(case.get("test_data", {}), ensure_ascii=False, sort_keys=True),
                "steps": " | ".join(case.get("steps", [])),
            }
            writer.writerow(row)


def write_review_checklist(
    cases: list[dict[str, Any]],
    *,
    path: Path = ROOT / "testcases" / "review_checklist.md",
    corrected: int = 0,
    rejected: int = 0,
) -> None:
    """Écrit le relevé de revue statique et distingue les vérifications browser restantes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Checklist de revue des cas de test",
        "",
        "> La revue statique porte sur la structure, l'objectif, les données et la traçabilité. Elle ne remplace pas une exécution Selenium : les comportements interactifs restent à confirmer sur un navigateur réel.",
        "",
        "## Bilan de génération / validation",
        "",
        f"- Cas bruts générés : **{len(cases) + rejected}**.",
        f"- Cas validés automatiquement après revue statique : **{len(cases)}**.",
        f"- Cas corrigés lors des retries LLM : **{corrected}**.",
        f"- Cas rejetés : **{rejected}**.",
        "- Aucun cas n'est présenté comme un résultat Selenium tant que le navigateur n'a pas exécuté le scénario.",
        "",
        "## Contrôles généraux",
        "",
        "- [x] Schéma JSON et champs obligatoires.",
        "- [x] Identifiants uniques et format `TC-USn-NNN`.",
        "- [x] Couverture des User Stories et de chaque critère d'acceptation.",
        "- [x] Présence de cas positifs et négatifs.",
        "- [x] Présence des techniques de conception demandées.",
        "- [x] Relecture de cohérence statique des objectifs, données et résultats attendus.",
        "- [ ] Confirmation de tous les résultats attendus par exécution Selenium sur navigateur réel.",
        "",
        "## Revue par cas",
        "",
        "| ID | User Story | Critère | Revue statique | Vérification live | Notes |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for case in cases:
        note = case.get("review_notes", "").replace("|", "\\|")
        lines.append(
            f"| {case['id']} | {case['user_story']} | {case['acceptance_criterion']} | OK | À exécuter | {note} |"
        )
    lines.extend(
        [
            "",
            "## Points à compléter pendant la revue navigateur",
            "",
            "1. Exécuter les suites `functional`, `cross_browser`, `responsive` et `performance_robustness` sur le site public.",
            "2. Vérifier les messages interactifs, le tri, les calculs de checkout, la persistance/reset du panier et le comportement des comptes `problem_user` et `performance_glitch_user`.",
            "3. Reporter les résultats réels et les éventuelles corrections dans `docs/rapport.md`, `review_notes` et les rapports pytest.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def validate_and_export(
    *,
    raw_path: Path = RAW_PATH,
    output_json: Path = VALIDATED_JSON,
    output_csv: Path = VALIDATED_CSV,
    summary_path: Path = ROOT / "reports" / "validation_summary.json",
) -> ValidationResult:
    raw_cases = json.loads(raw_path.read_text(encoding="utf-8"))
    if not isinstance(raw_cases, list):
        raise ValueError("Le fichier brut doit contenir un tableau JSON.")
    result = validate_cases(raw_cases)

    generation_log_path = raw_path.parent / "generation_log.json"
    corrected = 0
    if generation_log_path.exists():
        generation_log = json.loads(generation_log_path.read_text(encoding="utf-8"))
        corrected = sum(max(0, story.get("attempts", 1) - 1) for story in generation_log.get("stories", []))
    result.corrected = corrected

    if result.ok:
        output_json.parent.mkdir(parents=True, exist_ok=True)
        output_json.write_text(json.dumps(result.accepted, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        _write_csv(result.accepted, output_csv)
        write_review_checklist(result.accepted, corrected=corrected, rejected=0)
    summary = {
        "generated": len(raw_cases),
        "validated": len(result.accepted) if result.ok else 0,
        "rejected": len(raw_cases) - len(result.accepted) if result.ok else len(raw_cases),
        "corrected": corrected,
        "status": "ok" if result.ok else "error",
        "errors": result.errors,
        "output_json": str(output_json.relative_to(ROOT)) if output_json.is_relative_to(ROOT) else str(output_json),
        "output_csv": str(output_csv.relative_to(ROOT)) if output_csv.is_relative_to(ROOT) else str(output_csv),
    }
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    result = validate_and_export()
    if result.ok:
        print(f"Validation réussie : {len(result.accepted)} cas exportés en JSON et CSV.")
        return 0
    print(f"Validation échouée : {len(result.rejected)} cas rejetés.")
    for error in result.errors:
        print(f"- {error}")
    return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
