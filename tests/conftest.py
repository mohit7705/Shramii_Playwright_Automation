"""Launch Chromium once and isolate every test in its own browser context."""

import os
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path

import pytest
from playwright.sync_api import Browser, Error, Page, sync_playwright

SITE = "https://www.saucedemo.com/"
ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def password() -> str:
    value = os.getenv("SAUCEDEMO_PASSWORD")
    if not value or not value.strip():
        pytest.fail("Set SAUCEDEMO_PASSWORD from the Sauce Demo login page.", pytrace=False)
    return value


@pytest.fixture(scope="session")
def browser(password: str) -> Iterator[Browser]:
    # Validate the environment before starting the browser.
    options = {}
    if executable := os.getenv("CHROMIUM_EXECUTABLE"):
        options["executable_path"] = executable
    if proxy := os.getenv("SAUCEDEMO_PROXY"):
        options["proxy"] = {"server": proxy}

    with sync_playwright() as playwright:
        playwright.selectors.set_test_id_attribute("data-test")
        chromium = playwright.chromium.launch(headless=True, **options)
        try:
            print(f"\nTarget {SITE} | Chromium {chromium.version} | headless")
            yield chromium
        finally:
            chromium.close()


@pytest.fixture
def page(browser: Browser) -> Iterator[Page]:
    context = browser.new_context(viewport={"width": 1366, "height": 768})
    try:
        tab = context.new_page()
        tab.set_default_timeout(15_000)
        yield tab
    finally:
        context.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Capture a failed call before fixture teardown without obscuring its error."""
    outcome = yield
    report = outcome.get_result()
    page = item.funcargs.get("page")
    if not report.failed or page is None or page.is_closed():
        return
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = ROOT / "evidence" / "screenshots" / f"{item.name}_{stamp}.png"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(
            path=path,
            full_page=True,
            mask=[page.get_by_test_id("password"), page.get_by_test_id("login-password")],
            timeout=5_000,
        )
        report.sections.append(("Failure screenshot", str(path.relative_to(ROOT))))
    except (Error, OSError) as error:
        report.sections.append(("Screenshot unavailable", type(error).__name__))


@pytest.fixture(scope="session")
def site() -> str:
    return SITE
