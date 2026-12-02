"""Page Object du catalogue produits."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import Select

from automation.pages.base_page import BasePage
from automation.utils.helpers import parse_money


class InventoryPage(BasePage):
    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    SORT = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    ITEM = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    SORT_VALUE_ALIASES = {"price_asc": "lohi", "price_desc": "hilo"}
    SORT_OPTION_VALUES = frozenset({"az", "za", "lohi", "hilo"})

    def wait_loaded(self) -> "InventoryPage":
        self.wait_visible(self.TITLE)
        self.wait_url_contains("inventory.html")
        return self

    def product_cards(self):
        cards = self.driver.find_elements(*self.ITEM)
        if not cards:  # Repli uniquement pour les versions de démonstration sans data-test sur le conteneur.
            cards = self.driver.find_elements(By.CSS_SELECTOR, ".inventory_item")
        return cards

    def product_names(self) -> list[str]:
        self.wait.until(lambda driver: len(self.product_cards()) > 0)
        names = []
        for card in self.product_cards():
            element = card.find_element(*self.NAME) if card.find_elements(*self.NAME) else card.find_element(By.CSS_SELECTOR, ".inventory_item_name")
            names.append(element.text.strip())
        return names

    def product_prices(self) -> list[Decimal]:
        self.wait.until(lambda driver: len(self.product_cards()) > 0)
        result: list[Decimal] = []
        for card in self.product_cards():
            element = card.find_element(*self.PRICE) if card.find_elements(*self.PRICE) else card.find_element(By.CSS_SELECTOR, ".inventory_item_price")
            result.append(parse_money(element.text))
        return result

    def product_image_sources(self) -> list[str]:
        self.wait.until(lambda driver: len(self.product_cards()) > 0)
        sources: list[str] = []
        for card in self.product_cards():
            image = card.find_element(By.CSS_SELECTOR, "[data-test='inventory-item-img'], img.inventory_item_img")
            sources.append(image.get_attribute("src") or "")
        return sources

    @classmethod
    def _sort_option_value(cls, value: str) -> str:
        """Convertit les alias métier vers les valeurs du select SauceDemo."""
        option_value = cls.SORT_VALUE_ALIASES.get(value, value)
        if option_value not in cls.SORT_OPTION_VALUES:
            raise ValueError(f"Tri inconnu: {value}. Valeurs acceptées: {sorted(cls.SORT_OPTION_VALUES)}")
        return option_value

    def sort_by(self, value: str) -> None:
        option_value = self._sort_option_value(value)
        Select(self.wait_visible(self.SORT)).select_by_value(option_value)
        self.wait.until(lambda _driver: self._order_matches(option_value))

    def _order_matches(self, value: str) -> bool:
        names = self.product_names()
        prices = self.product_prices()
        if value == "az":
            return names == sorted(names, key=str.casefold)
        if value == "za":
            return names == sorted(names, key=str.casefold, reverse=True)
        if value == "lohi":
            return prices == sorted(prices)
        if value == "hilo":
            return prices == sorted(prices, reverse=True)
        return True

    def _card_for(self, product_name: str):
        for card in self.product_cards():
            name = card.find_element(*self.NAME) if card.find_elements(*self.NAME) else card.find_element(By.CSS_SELECTOR, ".inventory_item_name")
            if name.text.strip() == product_name:
                return card
        raise LookupError(f"Produit introuvable dans le catalogue : {product_name}")

    def _wait_for_cart_count(self, expected: int) -> None:
        def count_matches(_driver) -> bool:
            try:
                return self.cart_count() == expected
            except StaleElementReferenceException:
                # Le badge est remplacé pendant le rerendu React après le clic.
                return False

        self.wait.until(count_matches, f"Le badge du panier n'a pas atteint {expected} article(s).")

    def add_product(self, product_name: str) -> None:
        expected_count = self.cart_count() + 1
        card = self._card_for(product_name)
        button = card.find_element(By.CSS_SELECTOR, "button[data-test^='add-to-cart'], button.btn_inventory")
        button.click()
        self._wait_for_cart_count(expected_count)

    def remove_product(self, product_name: str) -> None:
        expected_count = max(0, self.cart_count() - 1)
        card = self._card_for(product_name)
        button = card.find_element(By.CSS_SELECTOR, "button[data-test^='remove'], button.btn_inventory")
        button.click()
        self._wait_for_cart_count(expected_count)

    def double_click_add_product(self, product_name: str) -> None:
        """Envoie un double-clic réel sur le bouton pour vérifier l'idempotence."""
        button = self._card_for(product_name).find_element(
            By.CSS_SELECTOR, "button[data-test^='add-to-cart'], button.btn_inventory"
        )
        ActionChains(self.driver).double_click(button).perform()

    def add_detail_product(self) -> None:
        expected_count = self.cart_count() + 1
        button = self.wait_clickable((By.CSS_SELECTOR, "button[data-test^='add-to-cart'], button.btn_inventory"))
        button.click()
        self._wait_for_cart_count(expected_count)

    def open_product(self, product_name: str) -> None:
        self._card_for(product_name).find_element(*self.NAME).click()
        self.wait_url_contains("inventory-item.html")

    def open_product_image(self, product_name: str) -> None:
        card = self._card_for(product_name)
        image = card.find_element(By.CSS_SELECTOR, "[data-test='inventory-item-img'], .inventory_item_img")
        image.click()
        self.wait_url_contains("inventory-item.html")

    def product_detail_name(self) -> str:
        return self.wait_visible(self.NAME).text.strip()

    def cart_count(self) -> int:
        # Récupérer de nouveau le badge s'il est remplacé entre find_elements
        # et la lecture du texte lors du rendu asynchrone.
        for _attempt in range(2):
            badges = self.driver.find_elements(*self.BADGE)
            if not badges:
                return 0
            try:
                text = badges[0].text.strip()
            except StaleElementReferenceException:
                continue
            return int(text) if text else 0
        raise StaleElementReferenceException("Le badge du panier a été remplacé pendant sa lecture.")

    def open_cart(self) -> None:
        # Le lien peut manquer un clic pendant un rerendu lent; un second essai
        # n'est effectué que si le navigateur est toujours sur le catalogue.
        for attempt in range(2):
            self.click(self.CART_LINK)
            try:
                self.wait_url_contains("cart.html")
                return
            except TimeoutException:
                still_on_inventory = "inventory.html" in self.driver.current_url
                if attempt == 1 or not still_on_inventory:
                    raise
