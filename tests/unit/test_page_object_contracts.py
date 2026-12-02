"""Contrats entre les données métier et les contrôles Selenium de SauceDemo."""

import pytest
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support.ui import WebDriverWait

from automation.pages.base_page import BasePage
from automation.pages.inventory_page import InventoryPage


@pytest.mark.unit
@pytest.mark.parametrize(
    ("case_value", "select_value"),
    [
        ("az", "az"),
        ("za", "za"),
        ("price_asc", "lohi"),
        ("price_desc", "hilo"),
        ("lohi", "lohi"),
        ("hilo", "hilo"),
    ],
)
def test_tri_metier_est_converti_vers_la_valeur_du_select(case_value, select_value):
    assert InventoryPage._sort_option_value(case_value) == select_value


@pytest.mark.unit
def test_tri_inconnu_est_refuse_avant_interaction_selenium():
    with pytest.raises(ValueError, match="Tri inconnu"):
        InventoryPage._sort_option_value("price_random")


@pytest.mark.unit
def test_lecture_du_titre_reessaie_si_le_dom_est_rendu_a_nouveau():
    class Heading:
        text_reads = 0

        @property
        def text(self):
            self.text_reads += 1
            if self.text_reads == 1:
                raise StaleElementReferenceException("Le titre vient d'être remplacé par le DOM.")
            return "Products"

        @staticmethod
        def is_displayed():
            return True

    class Driver:
        def __init__(self):
            self.heading = Heading()

        def find_element(self, *_locator):
            return self.heading

    driver = Driver()
    page = BasePage(driver)
    page.wait = WebDriverWait(driver, timeout=1, poll_frequency=0.001)

    assert page.heading_text() == "Products"
    assert driver.heading.text_reads == 2
