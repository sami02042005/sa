"""Matrice de couverture User Story → critère → cas de test."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
STORIES_PATH = ROOT / "requirements" / "user_stories.json"
CASES_PATH = ROOT / "testcases" / "validated" / "testcases.json"
OUTPUT_PATH = ROOT / "reports" / "coverage_matrix.csv"


def build_coverage_rows(
    stories: list[dict[str, Any]], cases: list[dict[str, Any]]
) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for story in stories:
        story_cases = [case for case in cases if case.get("user_story") == story["id"]]
        for criterion in story["acceptance_criteria"]:
            matched = [case for case in story_cases if case.get("acceptance_criterion") == criterion["id"]]
            rows.append(
                {
                    "user_story": story["id"],
                    "criterion_id": criterion["id"],
                    "criterion": criterion["then"],
                    "test_case_ids": ";".join(case["id"] for case in matched),
                    "coverage": "couvert" if matched else "non couvert",
                }
            )
    return rows


def write_coverage_matrix(
    stories_path: Path = STORIES_PATH,
    cases_path: Path = CASES_PATH,
    output_path: Path = OUTPUT_PATH,
) -> list[dict[str, str]]:
    story_document = json.loads(stories_path.read_text(encoding="utf-8"))
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    rows = build_coverage_rows(story_document["user_stories"], cases)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["user_story", "criterion_id", "criterion", "test_case_ids", "coverage"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main() -> int:
    rows = write_coverage_matrix()
    covered = sum(row["coverage"] == "couvert" for row in rows)
    print(f"Matrice créée : {covered}/{len(rows)} critères couverts dans {OUTPUT_PATH}.")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
