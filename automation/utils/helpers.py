"""Fonctions utilitaires Selenium et calculs indépendants de la page."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from automation.utils.config import settings


def wait_visible(driver: Any, locator: tuple[str, str], timeout: int | None = None):
    return WebDriverWait(driver, timeout or settings.wait_timeout_seconds).until(
        EC.visibility_of_element_located(locator)
    )


def wait_clickable(driver: Any, locator: tuple[str, str], timeout: int | None = None):
    return WebDriverWait(driver, timeout or settings.wait_timeout_seconds).until(
        EC.element_to_be_clickable(locator)
    )


def parse_money(text: str) -> Decimal:
    """Convertit un montant affiché (ex. `$29.99`) en Decimal sans erreur flottante."""
    cleaned = re.sub(r"[^0-9,.-]", "", text).replace(",", "")
    try:
        return Decimal(cleaned).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except InvalidOperation as exc:
        raise ValueError(f"Montant illisible : {text!r}") from exc


def money_text(value: Decimal) -> str:
    return f"${value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}"


def navigation_load_time_ms(driver: Any) -> float:
    """Lit l'API Navigation Timing; retourne loadEventEnd en millisecondes."""
    timing = driver.execute_script(
        "const n = performance.getEntriesByType('navigation')[0]; "
        "return n ? {loadEventEnd:n.loadEventEnd, responseStart:n.responseStart} : null;"
    )
    if not timing or not timing.get("loadEventEnd"):
        raise RuntimeError("Navigation Timing API ne fournit pas loadEventEnd.")
    return float(timing["loadEventEnd"])
