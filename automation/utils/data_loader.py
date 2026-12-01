"""Chargement des cas validés pour les scénarios data-driven."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CASES_PATH = ROOT / "testcases" / "validated" / "testcases.json"


def load_validated_cases(path: Path = DEFAULT_CASES_PATH) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"Fichier de cas validés introuvable : {path}")
    cases = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(cases, list):
        raise ValueError("Le fichier des cas validés doit contenir un tableau JSON.")
    invalid = [case.get("id", "inconnu") for case in cases if case.get("status") != "validated"]
    if invalid:
        raise ValueError("Cas non validés dans le fichier de test : " + ", ".join(invalid))
    return cases


def get_case(case_id: str, path: Path = DEFAULT_CASES_PATH) -> dict[str, Any]:
    for case in load_validated_cases(path):
        if case["id"] == case_id:
            return case
    raise KeyError(f"Cas de test validé introuvable : {case_id}")
