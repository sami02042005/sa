"""Classe commune pour les attentes explicites et les éléments partagés."""

from __future__ import annotations

from typing import Any

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from automation.utils.config import settings
from automation.utils.helpers import wait_clickable, wait_visible


class BasePage:
    def __init__(self, driver: Any, base_url: str | None = None):
        self.driver = driver
        self.base_url = (base_url or settings.base_url).rstrip("/")
        self.wait = WebDriverWait(driver, settings.wait_timeout_seconds)

    def open_path(self, path: str = "") -> None:
        self.driver.get(f"{self.base_url}/{path.lstrip('/')}")

    def wait_visible(self, locator: tuple[str, str]):
        return wait_visible(self.driver, locator)

    def wait_clickable(self, locator: tuple[str, str]):
        return wait_clickable(self.driver, locator)

    def wait_url_contains(self, value: str) -> str:
        self.wait.until(EC.url_contains(value))
        return self.driver.current_url

    def heading_text(self) -> str:
        heading = self.wait_visible((By.CSS_SELECTOR, "[data-test='title']"))
        return heading.text.strip()

    def click(self, locator: tuple[str, str]) -> None:
        self.wait_clickable(locator).click()
