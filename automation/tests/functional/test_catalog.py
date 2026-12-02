"""Scénarios fonctionnels du catalogue et du tri."""

import pytest

from automation.pages.inventory_page import InventoryPage
from automation.pages.login_page import LoginPage
from automation.utils.config import settings


@pytest.fixture

def inventory(driver, base_url):
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    return InventoryPage(driver, base_url).wait_loaded()


@pytest.mark.functional
@pytest.mark.tc("TC-US2-001")
def test_TC_US2_001_catalogue_six_produits(inventory, case_data):
    case_data("TC-US2-001")
    names = inventory.product_names()
    prices = inventory.product_prices()
    assert len(names) == 6
    assert len(prices) == 6
    assert all(name for name in names)


@pytest.mark.functional
@pytest.mark.tc("TC-US2-002")
def test_TC_US2_002_tri_nom_a_z(inventory, case_data):
    case = case_data("TC-US2-002")
    inventory.sort_by(case["test_data"]["sort"])
    names = inventory.product_names()
    assert names == sorted(names, key=str.casefold)


@pytest.mark.functional
@pytest.mark.tc("TC-US2-003")
def test_TC_US2_003_tri_nom_z_a(inventory, case_data):
    case = case_data("TC-US2-003")
    inventory.sort_by(case["test_data"]["sort"])
    names = inventory.product_names()
    assert names == sorted(names, key=str.casefold, reverse=True)


@pytest.mark.functional
@pytest.mark.tc("TC-US2-004")
def test_TC_US2_004_tri_prix_croissant(inventory, case_data):
    case = case_data("TC-US2-004")
    inventory.sort_by(case["test_data"]["sort"])
    prices = inventory.product_prices()
    assert prices == sorted(prices)


@pytest.mark.functional
@pytest.mark.tc("TC-US2-005")
def test_TC_US2_005_tri_prix_decroissant(inventory, case_data):
    case = case_data("TC-US2-005")
    inventory.sort_by(case["test_data"]["sort"])
    prices = inventory.product_prices()
    assert prices == sorted(prices, reverse=True)


@pytest.mark.functional
@pytest.mark.tc("TC-US2-006")
def test_TC_US2_006_detail_du_produit(inventory, case_data):
    product = case_data("TC-US2-006")["test_data"]["product"]
    inventory.open_product(product)
    assert inventory.product_detail_name() == product


@pytest.mark.functional
@pytest.mark.tc("TC-US2-007")
def test_TC_US2_007_retour_du_detail_au_catalogue(inventory, case_data):
    product = case_data("TC-US2-007")["test_data"]["product"]
    inventory.open_product(product)
    inventory.driver.back()
    inventory.wait_loaded()
    assert product in inventory.product_names()


@pytest.mark.functional
@pytest.mark.tc("TC-US2-008")
def test_TC_US2_008_tri_ne_change_pas_les_produits(inventory, case_data):
    case = case_data("TC-US2-008")
    before = set(inventory.product_names())
    inventory.sort_by(case["test_data"]["sort"])
    after = inventory.product_names()
    assert set(after) == before
    assert len(after) == len(before) == 6


@pytest.mark.functional
@pytest.mark.tc("TC-US2-009")
def test_TC_US2_009_tri_prix_numerique(inventory, case_data):
    case = case_data("TC-US2-009")
    inventory.sort_by(case["test_data"]["sort"])
    prices = inventory.product_prices()
    assert all(left <= right for left, right in zip(prices, prices[1:]))


@pytest.mark.functional
@pytest.mark.tc("TC-US2-010")
def test_TC_US2_010_nom_et_image_ouvrent_le_meme_detail(inventory, case_data):
    product = case_data("TC-US2-010")["test_data"]["product"]
    inventory.open_product(product)
    assert inventory.product_detail_name() == product
    inventory.driver.back()
    inventory.wait_loaded()
    inventory.open_product_image(product)
    assert inventory.product_detail_name() == product


@pytest.mark.functional
@pytest.mark.tc("TC-US2-011")
def test_TC_US2_011_images_problem_user_sont_distinctes(driver, base_url, case_data):
    data = case_data("TC-US2-011")["test_data"]
    LoginPage(driver, base_url).open().login(data["username"], data["password"])
    inventory = InventoryPage(driver, base_url).wait_loaded()
    sources = inventory.product_image_sources()
    # SauceDemo reproduit un défaut connu pour problem_user : les 6 images pointent
    # vers le même asset manquant. Le signaler comme xfail plutôt que masquer le bug.
    if sources and len(set(sources)) == 1 and "sl-404" in sources[0]:
        pytest.xfail("Défaut connu de SauceDemo : problem_user affiche le même asset sl-404 pour les 6 produits.")
    assert len(sources) == 6
    assert len(set(sources)) == len(sources), f"Images produit répétées: {sources}"
