"""Génère des cas bruts, avec réparation JSON limitée à trois tentatives."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from generator.llm_client import LLMClient
from generator.prompts import build_generation_prompt, build_repair_prompt

ROOT = Path(__file__).resolve().parents[1]
STORIES_PATH = ROOT / "requirements" / "user_stories.json"
RAW_DIR = ROOT / "testcases" / "raw"
_REQUIRED_FIELDS = {
    "id", "user_story", "objective", "preconditions", "test_data", "steps",
    "expected_result", "type", "design_technique", "acceptance_criterion",
    "suite", "priority", "status", "review_notes",
}


def load_stories(path: Path = STORIES_PATH) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    stories = payload["user_stories"]
    if not isinstance(stories, list) or not stories:
        raise ValueError("Aucune User Story à générer.")
    return stories


def _parse_and_check(output: str) -> list[dict[str, Any]]:
    parsed = json.loads(output)
    if not isinstance(parsed, list):
        raise ValueError("La racine JSON doit être un tableau de cas de test.")
    for index, case in enumerate(parsed):
        if not isinstance(case, dict):
            raise ValueError(f"Le cas à l'index {index} n'est pas un objet JSON.")
        missing = sorted(_REQUIRED_FIELDS - case.keys())
        if missing:
            raise ValueError(f"Champs manquants au cas {index}: {', '.join(missing)}")
    return parsed


def generate_all(
    *,
    client: LLMClient | None = None,
    stories_path: Path = STORIES_PATH,
    output_path: Path = RAW_DIR / "generated_testcases.json",
    log_path: Path = RAW_DIR / "generation_log.json",
    retry_max: int = 3,
) -> list[dict[str, Any]]:
    """Génère et sauvegarde un tableau brut par exécution.

    `retry_max` compte la première génération : au maximum trois appels au LLM.
    Les réponses brutes ne sont pas mises dans les logs; seuls les erreurs de format
    et le nombre de tentatives sont conservés.
    """
    if not 1 <= retry_max <= 3:
        raise ValueError("retry_max doit être compris entre 1 et 3.")
    llm = client or LLMClient()
    all_cases: list[dict[str, Any]] = []
    generation_log: list[dict[str, Any]] = []

    for story in load_stories(stories_path):
        prompt = build_generation_prompt(story)
        current_prompt = prompt
        errors: list[str] = []
        cases: list[dict[str, Any]] | None = None
        for attempt in range(1, retry_max + 1):
            output = llm.generate(current_prompt, mock_story=story)
            try:
                cases = _parse_and_check(output)
                break
            except (json.JSONDecodeError, ValueError) as exc:
                errors.append(str(exc))
                if attempt < retry_max:
                    current_prompt = build_repair_prompt(prompt, output, str(exc))
        if cases is None:
            raise ValueError(
                f"JSON toujours invalide pour {story['id']} après {retry_max} tentatives: {errors[-1]}"
            )
        all_cases.extend(cases)
        generation_log.append(
            {"user_story": story["id"], "attempts": len(errors) + 1, "repair_errors": errors, "generated": len(cases)}
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(all_cases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log_path.write_text(
        json.dumps({"provider": llm.config.provider, "cases_generated": len(all_cases), "stories": generation_log}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return all_cases


def main() -> int:
    cases = generate_all()
    print(f"Génération terminée : {len(cases)} cas bruts dans {RAW_DIR}.")
    return 0


if __name__ == "__main__":  # pragma: no cover - exécution CLI directe
    raise SystemExit(main())
