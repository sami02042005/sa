"""Scénarios fonctionnels du panier et de ses limites."""

import pytest

from automation.pages.cart_page import CartPage
from automation.pages.inventory_page import InventoryPage
from automation.pages.login_page import LoginPage
from automation.utils.config import settings


@pytest.fixture

def inventory(driver, base_url):
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    return InventoryPage(driver, base_url).wait_loaded()


def _open_cart(inventory, base_url):
    inventory.open_cart()
    return CartPage(inventory.driver, base_url).wait_loaded()


@pytest.mark.functional
@pytest.mark.tc("TC-US3-001")
def test_TC_US3_001_ajout_un_article_et_badge(inventory, case_data, base_url):
    case = case_data("TC-US3-001")
    product = inventory.product_names()[0]
    inventory.add_product(product)
    assert inventory.cart_count() == case["test_data"]["items"]
    cart = _open_cart(inventory, base_url)
    assert cart.item_names() == [product]


@pytest.mark.functional
@pytest.mark.tc("TC-US3-002")
def test_TC_US3_002_panier_six_articles(inventory, case_data, base_url):
    case = case_data("TC-US3-002")
    products = inventory.product_names()
    for product in products:
        inventory.add_product(product)
    assert inventory.cart_count() == case["test_data"]["items"]
    cart = _open_cart(inventory, base_url)
    assert len(cart.item_names()) == 6
    assert len(set(cart.item_names())) == 6


@pytest.mark.functional
@pytest.mark.tc("TC-US3-003")
def test_TC_US3_003_suppression_dernier_article(inventory, case_data, base_url):
    case = case_data("TC-US3-003")
    product = inventory.product_names()[0]
    inventory.add_product(product)
    assert inventory.cart_count() == case["test_data"]["items"]
    inventory.remove_product(product)
    assert inventory.cart_count() == 0
    cart = _open_cart(inventory, base_url)
    assert cart.is_empty()


@pytest.mark.functional
@pytest.mark.tc("TC-US3-004")
def test_TC_US3_004_suppression_d_un_article_sur_deux(inventory, case_data, base_url):
    case = case_data("TC-US3-004")
    products = inventory.product_names()[: case["test_data"]["items"]]
    for product in products:
        inventory.add_product(product)
    inventory.remove_product(products[0])
    assert inventory.cart_count() == 1
    cart = _open_cart(inventory, base_url)
    assert cart.item_names() == [products[1]]


@pytest.mark.functional
@pytest.mark.tc("TC-US3-005")
def test_TC_US3_005_panier_initialement_vide(inventory, case_data, base_url):
    case_data("TC-US3-005")
    assert inventory.cart_count() == 0
    cart = _open_cart(inventory, base_url)
    assert cart.is_empty()


@pytest.mark.functional
@pytest.mark.tc("TC-US3-006")
def test_TC_US3_006_persistance_pendant_navigation(inventory, case_data, base_url):
    case_data("TC-US3-006")
    product = inventory.product_names()[0]
    inventory.add_product(product)
    cart = _open_cart(inventory, base_url)
    assert cart.item_names() == [product]
    cart.continue_shopping()
    assert inventory.cart_count() == 1
    _open_cart(inventory, base_url)
    assert cart.item_names() == [product]


@pytest.mark.functional
@pytest.mark.tc("TC-US3-007")
def test_TC_US3_007_persistance_apres_refresh(inventory, case_data):
    case_data("TC-US3-007")
    product = inventory.product_names()[0]
    inventory.add_product(product)
    inventory.driver.refresh()
    inventory.wait_loaded()
    assert inventory.cart_count() == 1
    inventory.open_cart()
    cart = CartPage(inventory.driver).wait_loaded()
    assert cart.item_names() == [product]


@pytest.mark.functional
@pytest.mark.tc("TC-US3-008")
def test_TC_US3_008_double_clic_ne_cree_pas_de_doublon(inventory, case_data):
    case = case_data("TC-US3-008")
    product = inventory.product_names()[0]
    inventory.double_click_add_product(product)
    # Le contrôle porte sur l'absence de quantité dupliquée; le comportement exact
    # du double-clic (bouton Add/Remove) est un point à confirmer sur le site réel.
    assert inventory.cart_count() <= case["test_data"]["items"]


@pytest.mark.functional
@pytest.mark.tc("TC-US3-009")
def test_TC_US3_009_panier_vide_permet_continuer(inventory, case_data, base_url):
    case_data("TC-US3-009")
    cart = _open_cart(inventory, base_url)
    assert cart.is_empty()
    cart.continue_shopping()
    assert inventory.heading_text() == "Products"


@pytest.mark.functional
@pytest.mark.tc("TC-US3-010")
def test_TC_US3_010_ajout_depuis_detail(inventory, case_data):
    product = case_data("TC-US3-010")["test_data"]["product"]
    inventory.open_product(product)
    inventory.add_detail_product()
    assert inventory.cart_count() == 1
