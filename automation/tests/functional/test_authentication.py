"""Scénarios fonctionnels d'authentification."""

import pytest

from automation.pages.inventory_page import InventoryPage
from automation.pages.login_page import LoginPage


@pytest.mark.functional
@pytest.mark.tc("TC-US1-001")
def test_TC_US1_001_connexion_standard_valide(driver, base_url, case_data):
    data = case_data("TC-US1-001")["test_data"]
    LoginPage(driver, base_url).open().login(data["username"], data["password"])
    inventory = InventoryPage(driver, base_url).wait_loaded()
    assert inventory.heading_text() == "Products"
    assert driver.current_url.endswith("/inventory.html")


@pytest.mark.functional
@pytest.mark.tc("TC-US1-002")
def test_TC_US1_002_mot_de_passe_incorrect(driver, base_url, case_data):
    data = case_data("TC-US1-002")["test_data"]
    login = LoginPage(driver, base_url).open()
    login.login(data["username"], data["password"])
    assert "Username and password do not match" in login.error_message()
    assert login.is_open()


@pytest.mark.functional
@pytest.mark.tc("TC-US1-003")
def test_TC_US1_003_nom_utilisateur_absent(driver, base_url, case_data):
    data = case_data("TC-US1-003")["test_data"]
    login = LoginPage(driver, base_url).open()
    login.login(data["username"], data["password"])
    assert "Username is required" in login.error_message()
    assert login.is_open()


@pytest.mark.functional
@pytest.mark.tc("TC-US1-004")
def test_TC_US1_004_mot_de_passe_absent(driver, base_url, case_data):
    data = case_data("TC-US1-004")["test_data"]
    login = LoginPage(driver, base_url).open()
    login.login(data["username"], data["password"])
    assert "Password is required" in login.error_message()
    assert login.is_open()


@pytest.mark.functional
@pytest.mark.tc("TC-US1-005")
def test_TC_US1_005_compte_verrouille(driver, base_url, case_data):
    data = case_data("TC-US1-005")["test_data"]
    login = LoginPage(driver, base_url).open()
    login.login(data["username"], data["password"])
    assert "Sorry, this user has been locked out" in login.error_message()
    assert login.is_open()


@pytest.mark.functional
@pytest.mark.tc("TC-US1-006")
def test_TC_US1_006_nom_utilisateur_inconnu(driver, base_url, case_data):
    data = case_data("TC-US1-006")["test_data"]
    login = LoginPage(driver, base_url).open()
    login.login(data["username"], data["password"])
    assert "Username and password do not match" in login.error_message()


@pytest.mark.functional
@pytest.mark.tc("TC-US1-007")
def test_TC_US1_007_casse_identifiant(driver, base_url, case_data):
    data = case_data("TC-US1-007")["test_data"]
    login = LoginPage(driver, base_url).open()
    login.login(data["username"], data["password"])
    assert "Username and password do not match" in login.error_message()


@pytest.mark.functional
@pytest.mark.tc("TC-US1-008")
def test_TC_US1_008_espaces_identifiant(driver, base_url, case_data):
    data = case_data("TC-US1-008")["test_data"]
    login = LoginPage(driver, base_url).open()
    login.login(data["username"], data["password"])
    assert "Username and password do not match" in login.error_message()


@pytest.mark.functional
@pytest.mark.tc("TC-US1-009")
def test_TC_US1_009_aucune_session_apres_echec(driver, base_url, case_data):
    data = case_data("TC-US1-009")["test_data"]
    login = LoginPage(driver, base_url).open()
    login.login(data["username"], data["password"])
    assert "Username and password do not match" in login.error_message()
    driver.get(f"{base_url}/inventory.html")
    assert login.is_open()
    assert "You can only access '/inventory.html' when you are logged in" in login.error_message()


@pytest.mark.functional
@pytest.mark.tc("TC-US1-010")
def test_TC_US1_010_problem_user_peut_sauthentifier(driver, base_url, case_data):
    data = case_data("TC-US1-010")["test_data"]
    LoginPage(driver, base_url).open().login(data["username"], data["password"])
    inventory = InventoryPage(driver, base_url).wait_loaded()
    assert inventory.heading_text() == "Products"


@pytest.mark.functional
@pytest.mark.tc("TC-US1-011")
def test_TC_US1_011_performance_glitch_user_finit_par_se_connecter(driver, base_url, case_data):
    data = case_data("TC-US1-011")["test_data"]
    LoginPage(driver, base_url).open().login(data["username"], data["password"])
    inventory = InventoryPage(driver, base_url).wait_loaded()
    assert inventory.heading_text() == "Products"
