"""Scénarios fonctionnels du formulaire et du récapitulatif checkout."""

from decimal import Decimal

import pytest

from automation.pages.cart_page import CartPage
from automation.pages.checkout_page import CheckoutPage
from automation.pages.inventory_page import InventoryPage
from automation.pages.login_page import LoginPage
from automation.utils.config import settings


def _checkout_step_one(driver, base_url, products_count=1):
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    inventory = InventoryPage(driver, base_url).wait_loaded()
    products = inventory.product_names()[:products_count]
    for product in products:
        inventory.add_product(product)
    inventory.open_cart()
    cart = CartPage(driver, base_url).wait_loaded()
    cart.checkout()
    return CheckoutPage(driver, base_url).wait_step_one(), products


@pytest.mark.functional
@pytest.mark.tc("TC-US4-001")
def test_TC_US4_001_prenom_obligatoire(driver, base_url, case_data):
    data = case_data("TC-US4-001")["test_data"]
    checkout, _ = _checkout_step_one(driver, base_url)
    checkout.fill_information(data["first_name"], data["last_name"], data["postal_code"])
    checkout.submit_information()
    assert "First Name is required" in checkout.error_message()
    assert driver.current_url.endswith("/checkout-step-one.html")


@pytest.mark.functional
@pytest.mark.tc("TC-US4-002")
def test_TC_US4_002_nom_obligatoire(driver, base_url, case_data):
    data = case_data("TC-US4-002")["test_data"]
    checkout, _ = _checkout_step_one(driver, base_url)
    checkout.fill_information(data["first_name"], data["last_name"], data["postal_code"])
    checkout.submit_information()
    assert "Last Name is required" in checkout.error_message()
    assert driver.current_url.endswith("/checkout-step-one.html")


@pytest.mark.functional
@pytest.mark.tc("TC-US4-003")
def test_TC_US4_003_code_postal_obligatoire(driver, base_url, case_data):
    data = case_data("TC-US4-003")["test_data"]
    checkout, _ = _checkout_step_one(driver, base_url)
    checkout.fill_information(data["first_name"], data["last_name"], data["postal_code"])
    checkout.submit_information()
    assert "Postal Code is required" in checkout.error_message()
    assert driver.current_url.endswith("/checkout-step-one.html")


@pytest.mark.functional
@pytest.mark.tc("TC-US4-004")
def test_TC_US4_004_tous_les_champs_vides(driver, base_url, case_data):
    data = case_data("TC-US4-004")["test_data"]
    checkout, _ = _checkout_step_one(driver, base_url)
    checkout.fill_information(data["first_name"], data["last_name"], data["postal_code"])
    checkout.submit_information()
    assert "First Name is required" in checkout.error_message()


@pytest.mark.functional
@pytest.mark.tc("TC-US4-005")
def test_TC_US4_005_formulaire_valide_ouvre_overview(driver, base_url, case_data):
    data = case_data("TC-US4-005")["test_data"]
    checkout, _ = _checkout_step_one(driver, base_url)
    checkout.fill_information(data["first_name"], data["last_name"], data["postal_code"])
    checkout.continue_to_overview()
    assert checkout.summary_item_names()
    assert driver.current_url.endswith("/checkout-step-two.html")


@pytest.mark.functional
@pytest.mark.tc("TC-US4-006")
def test_TC_US4_006_articles_identiques_au_panier(driver, base_url, case_data):
    data = case_data("TC-US4-006")["test_data"]
    checkout, expected_products = _checkout_step_one(driver, base_url, products_count=data["items"])
    checkout.fill_information(data["first_name"], data["last_name"], data["postal_code"])
    checkout.continue_to_overview()
    assert checkout.summary_item_names() == expected_products
    assert checkout.summary_quantities() == [1, 1]


@pytest.mark.functional
@pytest.mark.tc("TC-US4-007")
def test_TC_US4_007_sous_total_somme_des_lignes(driver, base_url, case_data):
    data = case_data("TC-US4-007")["test_data"]
    inventory = InventoryPage(driver, base_url)
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    inventory.wait_loaded()
    products = inventory.product_names()[:data["items"]]
    expected_prices = inventory.product_prices()[:data["items"]]
    for product in products:
        inventory.add_product(product)
    inventory.open_cart()
    cart = CartPage(driver, base_url).wait_loaded()
    cart.checkout()
    checkout = CheckoutPage(driver, base_url).wait_step_one()
    checkout.fill_information(data["first_name"], data["last_name"], data["postal_code"])
    checkout.continue_to_overview()
    assert checkout.subtotal() == sum(expected_prices, Decimal("0.00"))


@pytest.mark.functional
@pytest.mark.tc("TC-US4-008")
def test_TC_US4_008_total_egal_sous_total_plus_taxes(driver, base_url, case_data):
    data = case_data("TC-US4-008")["test_data"]
    checkout, _ = _checkout_step_one(driver, base_url, products_count=data["items"])
    checkout.fill_information(data["first_name"], data["last_name"], data["postal_code"])
    checkout.continue_to_overview()
    assert checkout.total() == checkout.subtotal() + checkout.tax()


@pytest.mark.functional
@pytest.mark.tc("TC-US4-009")
def test_TC_US4_009_confirmation_commande(driver, base_url, case_data):
    data = case_data("TC-US4-009")["test_data"]
    checkout, _ = _checkout_step_one(driver, base_url)
    checkout.fill_information(data["first_name"], data["last_name"], data["postal_code"])
    checkout.continue_to_overview()
    checkout.finish()
    assert checkout.confirmation_message() == "Thank you for your order!"


@pytest.mark.functional
@pytest.mark.tc("TC-US4-010")
def test_TC_US4_010_annuler_checkout_sans_commande(driver, base_url, case_data):
    case_data("TC-US4-010")
    checkout, _ = _checkout_step_one(driver, base_url)
    checkout.cancel()
    assert "cart.html" in driver.current_url
    assert "checkout-complete.html" not in driver.current_url
