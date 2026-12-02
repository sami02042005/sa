"""Tests des attentes explicites autour des mises à jour asynchrones du panier."""

import pytest
from selenium.common.exceptions import StaleElementReferenceException

from automation.pages.inventory_page import InventoryPage


@pytest.mark.unit
def test_badge_panier_est_relu_jusqua_l_attendu_apres_un_clic():
    class Wait:
        @staticmethod
        def until(predicate, _message=""):
            for _ in range(5):
                if predicate(None):
                    return True
            raise AssertionError("L'attente aurait dû observer la mise à jour du badge.")

    page = object.__new__(InventoryPage)
    page.wait = Wait()
    counts = iter([0, 0, 1])
    page.cart_count = lambda: next(counts)

    assert page._wait_for_cart_count(1) is None


@pytest.mark.unit
def test_badge_panier_reessaie_si_le_badge_est_remplace_pendant_le_rendu():
    class Wait:
        @staticmethod
        def until(predicate, _message=""):
            for _ in range(5):
                if predicate(None):
                    return True
            raise AssertionError("L'attente aurait dû réessayer après le rerendu.")

    page = object.__new__(InventoryPage)
    page.wait = Wait()
    attempts = 0

    def read_count():
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise StaleElementReferenceException("Le badge vient d'être remplacé.")
        return 1

    page.cart_count = read_count
    assert page._wait_for_cart_count(1) is None
    assert attempts == 2


@pytest.mark.unit
def test_lecture_badge_recherche_un_nouvel_element_apres_stale():
    class StaleBadge:
        @property
        def text(self):
            raise StaleElementReferenceException("Le badge précédent a été remplacé.")

    class CurrentBadge:
        text = "2"

    class Driver:
        def __init__(self):
            self.lookups = 0

        def find_elements(self, *_locator):
            self.lookups += 1
            return [StaleBadge() if self.lookups == 1 else CurrentBadge()]

    page = object.__new__(InventoryPage)
    page.driver = Driver()

    assert page.cart_count() == 2
    assert page.driver.lookups == 2


@pytest.mark.unit
def test_lecture_badge_ne_confond_pas_deux_rendus_stale_avec_panier_vide():
    class StaleBadge:
        @property
        def text(self):
            raise StaleElementReferenceException("Le badge est en cours de remplacement.")

    class Driver:
        def find_elements(self, *_locator):
            return [StaleBadge()]

    page = object.__new__(InventoryPage)
    page.driver = Driver()

    with pytest.raises(StaleElementReferenceException):
        page.cart_count()
