"""Vérifie menu burger, contenu et absence de débordement horizontal."""

import pytest
from selenium.webdriver.common.by import By

from automation.pages.inventory_page import InventoryPage
from automation.pages.login_page import LoginPage
from automation.pages.menu_page import MenuPage
from automation.utils.config import settings

VIEWPORTS = [(375, 667), (768, 1024), (1366, 768), (1920, 1080)]


@pytest.mark.responsive
@pytest.mark.tc("TC-US5-001")
@pytest.mark.parametrize("viewport", VIEWPORTS, ids=["mobile-375", "tablet-768", "laptop-1366", "desktop-1920"])
def test_TC_US5_001_responsive_menu_contenu_et_debordement(driver, base_url, viewport, case_data):
    case_data("TC-US5-001")
    LoginPage(driver, base_url).open().login(settings.username, settings.password)
    inventory = InventoryPage(driver, base_url).wait_loaded()
    width, height = viewport
    driver.set_window_size(width, height)

    burger = driver.find_element(By.ID, "react-burger-menu-btn")
    cart = driver.find_element(*InventoryPage.CART_LINK)
    assert burger.is_displayed() and burger.is_enabled()
    assert cart.is_displayed() and cart.is_enabled()
    assert len(inventory.product_names()) == 6

    menu = MenuPage(driver, base_url)
    menu.open_menu()
    assert menu.is_open()
    logout = driver.find_element(*MenuPage.LOGOUT)
    assert logout.is_displayed() and logout.is_enabled()

    dimensions = driver.execute_script(
        "return {viewport: document.documentElement.clientWidth, body: document.body.scrollWidth, "
        "root: document.documentElement.scrollWidth};"
    )
    assert max(dimensions["body"], dimensions["root"]) <= dimensions["viewport"], (
        f"Débordement horizontal au viewport {width}x{height}: {dimensions}"
    )
