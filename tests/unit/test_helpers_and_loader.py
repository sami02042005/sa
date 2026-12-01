"""Tests unitaires des conversions et du chargement de données validées."""

import json
from decimal import Decimal
from pathlib import Path

import pytest

from automation.utils.data_loader import get_case, load_validated_cases
from automation.utils.helpers import money_text, navigation_load_time_ms, parse_money

ROOT = Path(__file__).resolve().parents[2]
CASES_PATH = ROOT / "testcases" / "validated" / "testcases.json"


@pytest.mark.unit
def test_parse_montant_simple():
    assert parse_money("$29.99") == Decimal("29.99")


@pytest.mark.unit
def test_parse_montant_avec_separateur_milliers():
    assert parse_money("$1,234.50") == Decimal("1234.50")


@pytest.mark.unit
def test_parse_montant_depuis_libelle_total():
    assert parse_money("Item total: $129.94") == Decimal("129.94")


@pytest.mark.unit
def test_parse_montant_negatif():
    assert parse_money("-$0.50") == Decimal("-0.50")


@pytest.mark.unit
def test_parse_montant_invalide_est_signale():
    with pytest.raises(ValueError, match="Montant illisible"):
        parse_money("prix inconnu")


@pytest.mark.unit
def test_format_monnaie_arrondit_a_deux_decimales():
    assert money_text(Decimal("10.126")) == "$10.13"


@pytest.mark.unit
def test_navigation_timing_retourne_load_event():
    class Driver:
        @staticmethod
        def execute_script(_script):
            return {"loadEventEnd": 245.5, "responseStart": 80.0}

    assert navigation_load_time_ms(Driver()) == 245.5


@pytest.mark.unit
def test_navigation_timing_indisponible_est_signale():
    class Driver:
        @staticmethod
        def execute_script(_script):
            return None

    with pytest.raises(RuntimeError, match="Navigation Timing API"):
        navigation_load_time_ms(Driver())


@pytest.mark.unit
def test_chargement_des_52_cas_valides():
    cases = load_validated_cases(CASES_PATH)
    assert len(cases) == 52
    assert all(case["status"] == "validated" for case in cases)


@pytest.mark.unit
def test_recherche_cas_valide():
    case = get_case("TC-US1-001", CASES_PATH)
    assert case["user_story"] == "US1"
    assert case["acceptance_criterion"] == "US1-AC01"


@pytest.mark.unit
def test_recherche_cas_absent_leve_keyerror():
    with pytest.raises(KeyError, match="introuvable"):
        get_case("TC-US9-999", CASES_PATH)


@pytest.mark.unit
def test_chargement_absent_leve_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="introuvable"):
        load_validated_cases(tmp_path / "missing.json")


@pytest.mark.unit
def test_chargement_refuse_un_cas_non_valide(tmp_path):
    path = tmp_path / "cases.json"
    path.write_text(json.dumps([{"id": "TC-US1-001", "status": "draft"}]), encoding="utf-8")
    with pytest.raises(ValueError, match="non validés"):
        load_validated_cases(path)


@pytest.mark.unit
def test_chargement_refuse_une_racine_non_tableau(tmp_path):
    path = tmp_path / "cases.json"
    path.write_text(json.dumps({"case": 1}), encoding="utf-8")
    with pytest.raises(ValueError, match="tableau JSON"):
        load_validated_cases(path)
