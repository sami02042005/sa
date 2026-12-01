"""Page Object du panier."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from selenium.webdriver.common.by import By

from automation.pages.base_page import BasePage
from automation.utils.helpers import parse_money


class CartPage(BasePage):
    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    ITEM = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    QUANTITY = (By.CSS_SELECTOR, "[data-test='item-quantity']")
    CHECKOUT = (By.CSS_SELECTOR, "[data-test='checkout']")
    CONTINUE = (By.CSS_SELECTOR, "[data-test='continue-shopping']")

    def wait_loaded(self) -> "CartPage":
        self.wait_visible(self.TITLE)
        self.wait_url_contains("cart.html")
        return self

    def rows(self):
        rows = self.driver.find_elements(*self.ITEM)
        return rows or self.driver.find_elements(By.CSS_SELECTOR, ".cart_item")

    def item_names(self) -> list[str]:
        result = []
        for row in self.rows():
            name = row.find_element(*self.NAME) if row.find_elements(*self.NAME) else row.find_element(By.CSS_SELECTOR, ".inventory_item_name")
            result.append(name.text.strip())
        return result

    def item_quantities(self) -> list[int]:
        result = []
        for row in self.rows():
            elements = row.find_elements(*self.QUANTITY) or row.find_elements(By.CSS_SELECTOR, ".cart_quantity")
            result.append(int(elements[0].text.strip()))
        return result

    def item_prices(self) -> list[Decimal]:
        result = []
        for row in self.rows():
            price = row.find_element(*self.PRICE) if row.find_elements(*self.PRICE) else row.find_element(By.CSS_SELECTOR, ".inventory_item_price")
            result.append(parse_money(price.text))
        return result

    def is_empty(self) -> bool:
        return len(self.rows()) == 0

    def checkout(self) -> None:
        self.click(self.CHECKOUT)
        self.wait_url_contains("checkout-step-one.html")

    def continue_shopping(self) -> None:
        self.click(self.CONTINUE)
        self.wait_url_contains("inventory.html")

    def remove_product(self, product_name: str) -> None:
        for row in self.rows():
            name = row.find_element(*self.NAME) if row.find_elements(*self.NAME) else row.find_element(By.CSS_SELECTOR, ".inventory_item_name")
            if name.text.strip() == product_name:
                row.find_element(By.CSS_SELECTOR, "button[data-test^='remove'], button.cart_button").click()
                return
        raise LookupError(f"Produit absent du panier : {product_name}")
