"""Page Object des étapes information, récapitulatif et confirmation."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By

from automation.pages.base_page import BasePage
from automation.utils.helpers import parse_money


class CheckoutPage(BasePage):
    FIRST_NAME = (By.CSS_SELECTOR, "[data-test='firstName']")
    LAST_NAME = (By.CSS_SELECTOR, "[data-test='lastName']")
    POSTAL_CODE = (By.CSS_SELECTOR, "[data-test='postalCode']")
    CONTINUE = (By.CSS_SELECTOR, "[data-test='continue']")
    CANCEL = (By.CSS_SELECTOR, "[data-test='cancel']")
    ERROR = (By.CSS_SELECTOR, "[data-test='error']")
    FINISH = (By.CSS_SELECTOR, "[data-test='finish']")
    ITEM = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    QUANTITY = (By.CSS_SELECTOR, "[data-test='item-quantity']")
    SUBTOTAL = (By.CSS_SELECTOR, "[data-test='subtotal-label']")
    TAX = (By.CSS_SELECTOR, "[data-test='tax-label']")
    TOTAL = (By.CSS_SELECTOR, "[data-test='total-label']")
    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")

    def wait_step_one(self) -> "CheckoutPage":
        self.wait_visible(self.FIRST_NAME)
        self.wait_url_contains("checkout-step-one.html")
        return self

    def fill_information(self, first_name: str = "", last_name: str = "", postal_code: str = "") -> None:
        values = ((self.FIRST_NAME, first_name), (self.LAST_NAME, last_name), (self.POSTAL_CODE, postal_code))
        for locator, value in values:
            field = self.wait_visible(locator)
            field.clear()
            if value:
                field.send_keys(value)
                self.wait.until(
                    lambda driver: self._field_value_is(driver, locator, value),
                    f"La valeur du champ {locator[1]} n'a pas été enregistrée.",
                )

    @staticmethod
    def _field_value_is(driver: Any, locator: tuple[str, str], expected: str) -> bool:
        try:
            return driver.find_element(*locator).get_attribute("value") == expected
        except StaleElementReferenceException:
            return False

    def submit_information(self) -> None:
        self.click(self.CONTINUE)

    def continue_to_overview(self) -> None:
        self.submit_information()
        self.wait.until(self._checkout_advanced_or_rejected)
        if "checkout-step-two.html" not in self.driver.current_url:
            raise AssertionError(f"Le formulaire de checkout a été refusé : {self.error_message()}")

    def _checkout_advanced_or_rejected(self, driver: Any) -> bool:
        if "checkout-step-two.html" in driver.current_url:
            return True
        try:
            return any(element.is_displayed() for element in driver.find_elements(*self.ERROR))
        except StaleElementReferenceException:
            return False

    def error_message(self) -> str:
        return self.wait_visible(self.ERROR).text.strip()

    def wait_step_two(self) -> "CheckoutPage":
        self.wait_visible(self.SUBTOTAL)
        self.wait_url_contains("checkout-step-two.html")
        return self

    def summary_item_names(self) -> list[str]:
        rows = self.driver.find_elements(*self.ITEM) or self.driver.find_elements(By.CSS_SELECTOR, ".cart_item")
        result = []
        for row in rows:
            name = row.find_element(*self.NAME) if row.find_elements(*self.NAME) else row.find_element(By.CSS_SELECTOR, ".inventory_item_name")
            result.append(name.text.strip())
        return result

    def summary_quantities(self) -> list[int]:
        rows = self.driver.find_elements(*self.ITEM) or self.driver.find_elements(By.CSS_SELECTOR, ".cart_item")
        result = []
        for row in rows:
            quantity = row.find_elements(*self.QUANTITY) or row.find_elements(By.CSS_SELECTOR, ".cart_quantity")
            result.append(int(quantity[0].text.strip()))
        return result

    def summary_amount(self, locator: tuple[str, str]) -> Decimal:
        return parse_money(self.wait_visible(locator).text)

    def subtotal(self) -> Decimal:
        return self.summary_amount(self.SUBTOTAL)

    def tax(self) -> Decimal:
        return self.summary_amount(self.TAX)

    def total(self) -> Decimal:
        return self.summary_amount(self.TOTAL)

    def finish(self) -> None:
        self.click(self.FINISH)
        self.wait_url_contains("checkout-complete.html")

    def confirmation_message(self) -> str:
        return self.wait_visible(self.COMPLETE_HEADER).text.strip()

    def cancel(self) -> None:
        self.click(self.CANCEL)
        self.wait.until(lambda driver: "cart.html" in driver.current_url or "inventory.html" in driver.current_url)
