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
