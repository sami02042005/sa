"""Parcours clés paramétrés sur les navigateurs disponibles."""

import pytest

from automation.pages.cart_page import CartPage
from automation.pages.checkout_page import CheckoutPage
from automation.pages.inventory_page import InventoryPage
from automation.pages.login_page import LoginPage
from automation.utils.config import settings

BROWSERS = ["chrome", "firefox", "edge"]


@pytest.mark.cross_browser
@pytest.mark.tc("TC-US1-001")
@pytest.mark.parametrize("browser", BROWSERS)
def test_TC_US1_001_cross_browser_login_valide(driver, browser, base_url, case_data):
    case = case_data("TC-US1-001")
    LoginPage(driver, base_url).open().login(case["test_data"]["username"], case["test_data"]["password"])
    inventory = InventoryPage(driver, base_url).wait_loaded()
    assert inventory.heading_text() == "Products"


@pytest.mark.cross_browser
@pytest.mark.tc("TC-US3-001")
@pytest.mark.parametrize("browser", BROWSERS)
def test_TC_US3_001_cross_browser_ajout_panier(driver, browser, base_url, case_data):
    case = case_data("TC-US3-001")
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    inventory = InventoryPage(driver, base_url).wait_loaded()
    product = inventory.product_names()[0]
    inventory.add_product(product)
    assert inventory.cart_count() == case["test_data"]["items"]
    inventory.open_cart()
    assert CartPage(driver, base_url).wait_loaded().item_names() == [product]


@pytest.mark.cross_browser
@pytest.mark.tc("TC-US4-009")
@pytest.mark.parametrize("browser", BROWSERS)
def test_TC_US4_009_cross_browser_checkout_confirmation(driver, browser, base_url, case_data):
    case = case_data("TC-US4-009")["test_data"]
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    inventory = InventoryPage(driver, base_url).wait_loaded()
    inventory.add_product(inventory.product_names()[0])
    inventory.open_cart()
    CartPage(driver, base_url).wait_loaded().checkout()
    checkout = CheckoutPage(driver, base_url).wait_step_one()
    checkout.fill_information(case["first_name"], case["last_name"], case["postal_code"])
    checkout.continue_to_overview()
    checkout.finish()
    assert checkout.confirmation_message() == "Thank you for your order!"
