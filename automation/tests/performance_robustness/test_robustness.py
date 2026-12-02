"""Mesures browser et cas robustesse; aucun sleep fixe n'est utilisé."""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from automation.pages.cart_page import CartPage
from automation.pages.checkout_page import CheckoutPage
from automation.pages.inventory_page import InventoryPage
from automation.pages.login_page import LoginPage
from automation.pages.menu_page import MenuPage
from automation.utils.config import settings
from automation.utils.helpers import navigation_load_time_ms


def _begin_checkout(driver, base_url):
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    inventory = InventoryPage(driver, base_url).wait_loaded()
    inventory.add_product(inventory.product_names()[0])
    inventory.open_cart()
    CartPage(driver, base_url).wait_loaded().checkout()
    return CheckoutPage(driver, base_url).wait_step_one()


@pytest.mark.performance
@pytest.mark.tc("TC-US1-001")
def test_TC_US1_001_navigation_timing_sous_le_seuil_configure(driver, base_url, case_data):
    credentials = case_data("TC-US1-001")["test_data"]
    LoginPage(driver, base_url).open().login(credentials["username"], credentials["password"])
    InventoryPage(driver, base_url).wait_loaded()
    elapsed_ms = navigation_load_time_ms(driver)
    assert elapsed_ms <= settings.page_load_threshold_ms, (
        f"loadEventEnd={elapsed_ms:.0f} ms, seuil={settings.page_load_threshold_ms} ms"
    )


@pytest.mark.functional
@pytest.mark.performance
@pytest.mark.tc("TC-US1-011")
def test_TC_US1_011_performance_glitch_user_delai_etendu(driver, base_url, case_data):
    data = case_data("TC-US1-011")["test_data"]
    LoginPage(driver, base_url).open().login(data["username"], data["password"])
    heading = WebDriverWait(driver, 40).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-test='title']"))
    )
    assert heading.text.strip() == "Products"
    assert driver.current_url.endswith("/inventory.html")


@pytest.mark.performance
@pytest.mark.tc("TC-US1-001")
def test_TC_US1_001_dix_connexions_deconnexion_consecutives(driver, base_url, case_data):
    credentials = case_data("TC-US1-001")["test_data"]
    login = LoginPage(driver, base_url)
    for _ in range(10):
        login.open()
        login.login(credentials["username"], credentials["password"])
        InventoryPage(driver, base_url).wait_loaded()
        MenuPage(driver, base_url).open_menu()
        MenuPage(driver, base_url).logout()
        assert login.is_open()


@pytest.mark.performance
@pytest.mark.tc("TC-US3-008")
def test_TC_US3_008_double_clic_rapide_sur_ajout_ne_duplique_pas(driver, base_url, case_data):
    case = case_data("TC-US3-008")
    product = case["test_data"]["product"]
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    inventory = InventoryPage(driver, base_url).wait_loaded()
    inventory.double_click_add_product(product)
    # L'invariant de ce scénario est l'absence de doublon; sur l'UI SauceDemo,
    # le second clic peut déjà viser le bouton Remove et ramener le panier à zéro.
    assert inventory.cart_count() <= case["test_data"]["items"]


@pytest.mark.performance
@pytest.mark.tc("TC-US4-005")
def test_TC_US4_005_refresh_pendant_checkout_conserve_une_page_coherente(driver, base_url, case_data):
    case_data("TC-US4-005")
    checkout = _begin_checkout(driver, base_url)
    driver.refresh()
    checkout.wait_step_one()
    assert driver.current_url.endswith("/checkout-step-one.html")
    assert driver.find_element(*CheckoutPage.FIRST_NAME).is_displayed()


@pytest.mark.performance
@pytest.mark.tc("TC-US3-006")
def test_TC_US3_006_retour_navigateur_checkout_vers_panier(driver, base_url, case_data):
    case_data("TC-US3-006")
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    inventory = InventoryPage(driver, base_url).wait_loaded()
    product = inventory.product_names()[0]
    inventory.add_product(product)
    inventory.open_cart()
    CartPage(driver, base_url).wait_loaded().checkout()
    CheckoutPage(driver, base_url).wait_step_one()
    driver.back()
    cart = CartPage(driver, base_url).wait_loaded()
    assert product in cart.item_names()


@pytest.mark.performance
@pytest.mark.tc("TC-US5-004")
def test_TC_US5_004_url_inventaire_directe_sans_login_est_protegee(driver, base_url, case_data):
    case = case_data("TC-US5-004")
    driver.get(f"{base_url}{case['test_data']['url']}")
    login = LoginPage(driver, base_url)
    assert "You can only access '/inventory.html' when you are logged in" in login.error_message()


@pytest.mark.performance
@pytest.mark.tc("TC-US5-010")
def test_TC_US5_010_session_standard_apres_refresh(driver, base_url, case_data):
    credentials = case_data("TC-US5-010")["test_data"]
    LoginPage(driver, base_url).open().login(credentials["username"], credentials["password"])
    inventory = InventoryPage(driver, base_url).wait_loaded()
    driver.refresh()
    assert inventory.wait_loaded().heading_text() == "Products"
