"""Tests unitaires du générateur, du schéma et des invariants de validation."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from generator.generate_testcases import _parse_and_check, generate_all
from generator.llm_client import LLMClient, LLMConfig
from generator.mock_data import cases_for_story
from generator.prompts import build_generation_prompt, build_repair_prompt
from validator.validate_testcases import validate_cases

pytestmark = pytest.mark.unit

ROOT = Path(__file__).resolve().parents[2]
STORIES_PATH = ROOT / "requirements" / "user_stories.json"
RAW_PATH = ROOT / "testcases" / "raw" / "generated_testcases.json"


@pytest.fixture(scope="module")
def raw_cases():
    return json.loads(RAW_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def stories():
    return json.loads(STORIES_PATH.read_text(encoding="utf-8"))["user_stories"]


def test_mock_fournit_un_mode_hors_ligne(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    assert LLMConfig.from_env().provider == "mock"


def test_fournisseur_inconnu_est_refuse(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "unknown")
    with pytest.raises(ValueError, match="non pris en charge"):
        LLMConfig.from_env()


def test_cle_absente_produit_un_message_sans_secret(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY n'est pas défini"):
        LLMClient().generate("prompt")


def test_prompt_indique_role_istqb_format_strict_et_couverture(stories):
    prompt = build_generation_prompt(stories[0])
    assert "ISTQB" in prompt
    assert "JSON valide" in prompt
    assert "valeurs limites" in prompt
    assert "few-shot" in prompt.lower()
    assert "US1-AC01" in prompt


def test_prompt_de_correction_contient_erreur_et_sortie():
    prompt = build_repair_prompt("prompt initial", "{bad", "JSONDecodeError")
    assert "JSONDecodeError" in prompt
    assert "{bad" in prompt
    assert "prompt initial" in prompt


def test_parse_refuse_objet_a_la_racine():
    with pytest.raises(ValueError, match="tableau de cas de test"):
        _parse_and_check('{"id": "TC-US1-001"}')


def test_parse_refuse_champ_obligatoire_absent():
    with pytest.raises(ValueError, match="Champs manquants"):
        _parse_and_check('[{"id": "TC-US1-001"}]')


@pytest.mark.parametrize("story_id", ["US1", "US2", "US3", "US4", "US5"])
def test_mock_genere_entre_huit_et_douze_cas_par_story(story_id, stories):
    story = next(item for item in stories if item["id"] == story_id)
    generated = cases_for_story(story)
    assert 8 <= len(generated) <= 12
    assert all(case["user_story"] == story_id for case in generated)


def test_client_mock_retourne_json_deterministe(stories):
    client = LLMClient(LLMConfig("mock", "mock-v1"))
    story = stories[0]
    first = client.generate("prompt", mock_story=story)
    second = client.generate("prompt", mock_story=story)
    assert first == second
    assert len(json.loads(first)) == len(cases_for_story(story))


class RetryClient:
    def __init__(self):
        self.config = LLMConfig("mock", "unit-test")
        self.calls: dict[str, int] = {}

    def generate(self, _prompt, *, mock_story=None):
        story_id = mock_story["id"]
        self.calls[story_id] = self.calls.get(story_id, 0) + 1
        if self.calls[story_id] == 1:
            return "```json\nINVALIDE\n```"
        return json.dumps(cases_for_story(mock_story), ensure_ascii=False)


def test_generation_repare_une_sortie_mal_formee_au_retry(tmp_path, stories):
    client = RetryClient()
    output = tmp_path / "raw.json"
    log = tmp_path / "log.json"
    generated = generate_all(client=client, output_path=output, log_path=log, retry_max=3)
    assert len(generated) == 52
    assert all(count == 2 for count in client.calls.values())
    assert all(entry["attempts"] == 2 for entry in json.loads(log.read_text(encoding="utf-8"))["stories"])


class AlwaysInvalidClient:
    config = LLMConfig("mock", "unit-test")

    def __init__(self):
        self.calls = 0

    def generate(self, _prompt, *, mock_story=None):
        self.calls += 1
        return "not-json"


def test_generation_sarrete_apres_trois_tentatives(tmp_path):
    client = AlwaysInvalidClient()
    with pytest.raises(ValueError, match="après 3 tentatives"):
        generate_all(client=client, output_path=tmp_path / "raw.json", log_path=tmp_path / "log.json", retry_max=3)
    assert client.calls == 3


def test_validate_accept_all_cases(raw_cases):
    result = validate_cases(raw_cases)
    assert result.ok
    assert len(result.accepted) == 52
    assert result.rejected == []
    assert all(case["status"] == "validated" for case in result.accepted)
    assert all(case["review_notes"] for case in result.accepted)


def test_validate_rejette_des_ids_dupliques(raw_cases):
    cases = copy.deepcopy(raw_cases)
    cases[1]["id"] = cases[0]["id"]
    result = validate_cases(cases)
    assert not result.ok
    assert any("ID dupliqué" in error for error in result.errors)


def test_validate_detecte_un_doublon_semantique(raw_cases):
    cases = copy.deepcopy(raw_cases)
    duplicate = copy.deepcopy(cases[0])
    duplicate["id"] = "TC-US1-099"
    cases.append(duplicate)
    result = validate_cases(cases)
    assert not result.ok
    assert any("Doublon sémantique" in error for error in result.errors)


def test_validate_detecte_un_critere_non_couvert(raw_cases):
    cases = [case for case in copy.deepcopy(raw_cases) if case["acceptance_criterion"] != "US1-AC01"]
    result = validate_cases(cases)
    assert any("US1-AC01" in error for error in result.errors)


def test_validate_exige_mix_positif_negatif(raw_cases):
    cases = copy.deepcopy(raw_cases)
    for case in cases:
        case["type"] = "positif"
    result = validate_cases(cases)
    assert any("positif et un cas négatif" in error for error in result.errors)


def test_validate_exige_toutes_les_techniques(raw_cases):
    cases = copy.deepcopy(raw_cases)
    for case in cases:
        case["design_technique"] = "Partition d'équivalence"
    result = validate_cases(cases)
    assert any("Techniques de conception absentes" in error for error in result.errors)


def test_validate_rejette_un_statut_invalide(raw_cases):
    cases = copy.deepcopy(raw_cases)
    cases[0]["status"] = "approved"
    result = validate_cases(cases)
    assert any("'approved'" in error for error in result.errors)
