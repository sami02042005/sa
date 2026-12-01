"""Création WebDriver multi-navigateurs avec skip explicite si absent."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from automation.utils.config import settings


class BrowserUnavailable(RuntimeError):
    """Signale l'absence du navigateur ou de son driver local."""


_BROWSER_BINARIES = {
    "chrome": ("CHROME_BINARY", ("google-chrome", "google-chrome-stable", "chrome", "chromium", "chromium-browser")),
    "chromium": ("CHROME_BINARY", ("chromium", "chromium-browser", "google-chrome", "chrome")),
    "firefox": ("FIREFOX_BINARY", ("firefox",)),
    "edge": ("EDGE_BINARY", ("microsoft-edge", "microsoft-edge-stable", "msedge", "edge")),
    "msedge": ("EDGE_BINARY", ("microsoft-edge", "microsoft-edge-stable", "msedge", "edge")),
}


def _find_browser(browser: str) -> str | None:
    env_name, candidates = _BROWSER_BINARIES[browser]
    configured = os.getenv(env_name)
    if configured and Path(configured).is_file():
        return configured
    return next((path for candidate in candidates if (path := shutil.which(candidate))), None)


def create_driver(browser: str | None = None, headless: bool | None = None):
    """Construit Chrome, Firefox ou Edge; lève BrowserUnavailable si non lançable."""
    from selenium import webdriver
    from selenium.common.exceptions import NoSuchDriverException, WebDriverException

    selected = (browser or settings.browser).strip().lower()
    if selected not in _BROWSER_BINARIES:
        raise ValueError(f"Navigateur non pris en charge: {selected}. Choix: chrome, firefox, edge.")
    use_headless = settings.headless if headless is None else headless
    remote = settings.remote_url

    if selected in {"chrome", "chromium"}:
        options = webdriver.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        if use_headless:
            options.add_argument("--headless=new")
        binary = _find_browser(selected)
        if binary:
            options.binary_location = binary
    elif selected == "firefox":
        options = webdriver.FirefoxOptions()
        options.add_argument("-headless") if use_headless else None
        binary = _find_browser(selected)
        if binary:
            options.binary_location = binary
    else:
        options = webdriver.EdgeOptions()
        if use_headless:
            options.add_argument("--headless=new")
        binary = _find_browser(selected)
        if binary:
            options.binary_location = binary

    # En mode local, ne pas laisser Selenium Manager tenter un téléchargement
    # sans navigateur; un skip est alors plus rapide et honnête.
    if not remote and not _find_browser(selected):
        raise BrowserUnavailable(
            f"Navigateur {selected} absent du PATH. Installez-le ou configurez "
            f"{_BROWSER_BINARIES[selected][0]}, ou utilisez SELENIUM_REMOTE_URL."
        )

    try:
        if remote:
            driver = webdriver.Remote(command_executor=remote, options=options)
        elif selected in {"chrome", "chromium"}:
            driver = webdriver.Chrome(options=options)
        elif selected == "firefox":
            driver = webdriver.Firefox(options=options)
        else:
            driver = webdriver.Edge(options=options)
    except (NoSuchDriverException, WebDriverException) as exc:
        raise BrowserUnavailable(f"Impossible de démarrer {selected}: {exc.__class__.__name__}: {exc}") from exc

    driver.set_page_load_timeout(settings.page_load_timeout_seconds)
    driver.implicitly_wait(0)
    driver.set_window_size(1366, 768)
    return driver
