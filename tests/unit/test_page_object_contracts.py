"""Contrats entre les données métier et les contrôles Selenium de SauceDemo."""

import pytest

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
