"""Page Object du menu latéral de navigation."""

from __future__ import annotations

from typing import Any

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from automation.pages.base_page import BasePage


class MenuPage(BasePage):
    OPEN_BUTTON = (By.ID, "react-burger-menu-btn")
    CLOSE_BUTTON = (By.ID, "react-burger-cross-btn")
    ALL_ITEMS = (By.ID, "inventory_sidebar_link")
    ABOUT = (By.ID, "about_sidebar_link")
    LOGOUT = (By.ID, "logout_sidebar_link")
    RESET = (By.ID, "reset_sidebar_link")

    def open_menu(self) -> None:
        self.click(self.OPEN_BUTTON)
        self.wait_visible(self.LOGOUT)

    def close_menu(self) -> None:
        buttons = self.driver.find_elements(*self.CLOSE_BUTTON)
        if buttons and buttons[0].is_displayed():
            buttons[0].click()
            self.wait.until(EC.invisibility_of_element_located(self.LOGOUT))

    def is_open(self) -> bool:
        links = self.driver.find_elements(*self.LOGOUT)
        return bool(links and links[0].is_displayed())

    def go_all_items(self) -> None:
        self.click(self.ALL_ITEMS)
        self.wait_url_contains("inventory.html")

    def logout(self) -> None:
        self.click(self.LOGOUT)
        self.wait_visible((By.CSS_SELECTOR, "[data-test='username']"))

    def reset_app_state(self) -> None:
        self.click(self.RESET)
