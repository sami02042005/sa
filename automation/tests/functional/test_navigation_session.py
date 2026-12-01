"""Scénarios fonctionnels menu, logout, protection des routes et reset."""

import pytest
from selenium.webdriver.common.by import By

from automation.pages.cart_page import CartPage
from automation.pages.inventory_page import InventoryPage
from automation.pages.login_page import LoginPage
from automation.pages.menu_page import MenuPage
from automation.utils.config import settings


@pytest.fixture

def inventory(driver, base_url):
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    return InventoryPage(driver, base_url).wait_loaded()


@pytest.mark.functional
@pytest.mark.tc("TC-US5-001")
def test_TC_US5_001_menu_lateral_visible(inventory, case_data):
    case_data("TC-US5-001")
    menu = MenuPage(inventory.driver)
    menu.open_menu()
    assert menu.is_open()
    assert inventory.driver.find_element(*MenuPage.ALL_ITEMS).is_displayed()
    assert inventory.driver.find_element(*MenuPage.LOGOUT).is_displayed()
    assert inventory.driver.find_element(*MenuPage.RESET).is_displayed()


@pytest.mark.functional
@pytest.mark.tc("TC-US5-002")
def test_TC_US5_002_navigation_all_items(inventory, case_data):
    case_data("TC-US5-002")
    menu = MenuPage(inventory.driver)
    menu.open_menu()
    menu.go_all_items()
    assert inventory.heading_text() == "Products"


@pytest.mark.functional
@pytest.mark.tc("TC-US5-003")
def test_TC_US5_003_logout_ferme_session(inventory, base_url, case_data):
    case_data("TC-US5-003")
    MenuPage(inventory.driver).open_menu()
    MenuPage(inventory.driver).logout()
    login = LoginPage(inventory.driver, base_url)
    assert login.is_open()
    inventory.driver.get(f"{base_url}/inventory.html")
    assert "You can only access '/inventory.html' when you are logged in" in login.error_message()


@pytest.mark.functional
@pytest.mark.tc("TC-US5-004")
def test_TC_US5_004_acces_direct_inventory_sans_session(driver, base_url, case_data):
    case = case_data("TC-US5-004")
    path = case["test_data"]["url"]
    driver.get(f"{base_url}{path}")
    login = LoginPage(driver, base_url)
    assert login.is_open()
    assert f"You can only access '{path}' when you are logged in" in login.error_message()


@pytest.mark.functional
@pytest.mark.tc("TC-US5-005")
def test_TC_US5_005_acces_direct_cart_sans_session(driver, base_url, case_data):
    case = case_data("TC-US5-005")
    path = case["test_data"]["url"]
    driver.get(f"{base_url}{path}")
    login = LoginPage(driver, base_url)
    assert login.is_open()
    assert f"You can only access '{path}' when you are logged in" in login.error_message()


@pytest.mark.functional
@pytest.mark.tc("TC-US5-006")
def test_TC_US5_006_acces_direct_checkout_sans_session(driver, base_url, case_data):
    case = case_data("TC-US5-006")
    path = case["test_data"]["url"]
    driver.get(f"{base_url}{path}")
    login = LoginPage(driver, base_url)
    assert login.is_open()
    assert f"You can only access '{path}' when you are logged in" in login.error_message()


@pytest.mark.functional
@pytest.mark.tc("TC-US5-007")
def test_TC_US5_007_reset_vide_panier(inventory, case_data):
    case = case_data("TC-US5-007")
    product = inventory.product_names()[0]
    inventory.add_product(product)
    assert inventory.cart_count() == case["test_data"]["items"]
    menu = MenuPage(inventory.driver)
    menu.open_menu()
    menu.reset_app_state()
    assert inventory.cart_count() == 0


@pytest.mark.functional
@pytest.mark.tc("TC-US5-008")
def test_TC_US5_008_reset_conserve_session(inventory, case_data):
    case = case_data("TC-US5-008")
    inventory.add_product(inventory.product_names()[0])
    menu = MenuPage(inventory.driver)
    menu.open_menu()
    menu.reset_app_state()
    menu.close_menu()
    assert inventory.cart_count() == 0
    assert inventory.heading_text() == "Products"
    assert "inventory.html" in inventory.driver.current_url


@pytest.mark.functional
@pytest.mark.tc("TC-US5-009")
def test_TC_US5_009_retour_apres_logout_ne_revele_pas_le_catalogue(driver, base_url, case_data):
    case_data("TC-US5-009")
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    InventoryPage(driver, base_url).wait_loaded()
    menu = MenuPage(driver, base_url)
    menu.open_menu()
    menu.logout()
    driver.back()
    login = LoginPage(driver, base_url)
    assert login.is_open()


@pytest.mark.functional
@pytest.mark.tc("TC-US5-010")
def test_TC_US5_010_session_apres_actualisation(driver, base_url, case_data):
    case_data("TC-US5-010")
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    inventory = InventoryPage(driver, base_url).wait_loaded()
    driver.refresh()
    inventory.wait_loaded()
    assert inventory.heading_text() == "Products"
    assert driver.find_elements(By.CSS_SELECTOR, "[data-test='inventory-item']")
