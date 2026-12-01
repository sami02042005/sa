"""Fixtures pytest, sélection navigateur et captures d'écran en échec."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pytest

from automation.utils.config import settings
from automation.utils.data_loader import get_case, load_validated_cases
from automation.utils.driver_factory import BrowserUnavailable, create_driver


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("saucedemo")
    group.addoption("--browser", action="store", default=None, help="Navigateur local: chrome, firefox ou edge")
    group.addoption("--base-url", action="store", default=None, help="URL de base SauceDemo")
    group.addoption("--headless", action="store_true", dest="headless", default=None, help="Exécuter en mode headless")
    group.addoption("--headed", action="store_true", dest="headed", default=False, help="Afficher la fenêtre du navigateur")


def pytest_configure(config: pytest.Config) -> None:
    Path("reports").mkdir(exist_ok=True)
    settings.screenshot_dir.mkdir(parents=True, exist_ok=True)


def pytest_runtest_setup(item: pytest.Item) -> None:
    for marker in item.iter_markers(name="tc"):
        if marker.args:
            item.user_properties.append(("tc_id", str(marker.args[0])))


@pytest.fixture
def browser(request: pytest.FixtureRequest) -> str:
    # Un @pytest.mark.parametrize("browser", ...) remplace le défaut de config.
    param = getattr(request, "param", None)
    return str(param or request.config.getoption("--browser") or settings.browser).lower()


@pytest.fixture
def base_url(request: pytest.FixtureRequest) -> str:
    return (request.config.getoption("--base-url") or settings.base_url).rstrip("/")


@pytest.fixture
def driver(request: pytest.FixtureRequest, browser: str):
    headless = False if request.config.getoption("--headed") else request.config.getoption("--headless")
    try:
        instance = create_driver(browser=browser, headless=headless)
    except BrowserUnavailable as exc:
        pytest.skip(str(exc))
    yield instance
    instance.quit()


@pytest.fixture(scope="session")
def validated_cases() -> list[dict[str, Any]]:
    return load_validated_cases()


@pytest.fixture
def case_data(validated_cases: list[dict[str, Any]]):
    by_id = {case["id"]: case for case in validated_cases}

    def _lookup(case_id: str) -> dict[str, Any]:
        if case_id not in by_id:
            raise KeyError(f"Cas non trouvé dans le JSON validé : {case_id}")
        return by_id[case_id]

    return _lookup


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]):
    outcome = yield
    report = outcome.get_result()
    if not report.failed:
        return
    driver_instance = getattr(item, "funcargs", {}).get("driver")
    if driver_instance is None:
        return
    safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", item.nodeid)[:120]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = settings.screenshot_dir / f"{safe_name}-{stamp}.png"
    try:
        if driver_instance.save_screenshot(str(path)):
            item.user_properties.append(("screenshot", str(path)))
            report.sections.append(("Capture d'écran", str(path)))
    except Exception as exc:  # la capture ne doit jamais masquer l'échec initial
        report.sections.append(("Capture d'écran", f"Impossible de capturer : {exc.__class__.__name__}"))
