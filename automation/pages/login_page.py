"""Page Object de l'écran de connexion."""

from __future__ import annotations

from typing import Any

from selenium.webdriver.common.by import By

from automation.pages.base_page import BasePage


class LoginPage(BasePage):
    USERNAME = (By.CSS_SELECTOR, "[data-test='username']")
    PASSWORD = (By.CSS_SELECTOR, "[data-test='password']")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "[data-test='login-button']")
    ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    def __init__(self, driver: Any, base_url: str | None = None):
        super().__init__(driver, base_url)

    def open(self) -> "LoginPage":
        self.open_path()
        self.wait_visible(self.USERNAME)
        self.wait_visible(self.PASSWORD)
        return self

    def enter_username(self, username: str) -> None:
        field = self.wait_visible(self.USERNAME)
        field.clear()
        field.send_keys(username)

    def enter_password(self, password: str) -> None:
        field = self.wait_visible(self.PASSWORD)
        field.clear()
        field.send_keys(password)

    def submit(self) -> None:
        self.click(self.LOGIN_BUTTON)

    def login(self, username: str, password: str) -> None:
        self.enter_username(username)
        self.enter_password(password)
        self.submit()

    def error_message(self) -> str:
        return self.wait_visible(self.ERROR).text.strip()

    def is_open(self) -> bool:
        return bool(self.driver.find_elements(*self.USERNAME))
