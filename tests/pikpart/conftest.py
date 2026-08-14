import os
import re
from datetime import datetime

import pytest
from playwright.sync_api import sync_playwright

from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP
from apps.pikpart.pages.dashboard_page import DashboardPage
from apps.pikpart.pages.login_page import LoginPage


PROJECT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_SCREENSHOT_DIR = os.path.join(PROJECT_DIR, "dashboard", "failure_screenshots")


def env_flag(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def screenshot_name(nodeid: str) -> str:
    safe_nodeid = re.sub(r"[^A-Za-z0-9_.-]+", "_", nodeid).strip("_")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{timestamp}_{safe_nodeid[:140]}.png"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or not report.failed:
        return

    page = item.funcargs.get("browser_context")
    if page is None:
        return

    screenshot_dir = os.environ.get("PIKPART_SCREENSHOT_DIR", DEFAULT_SCREENSHOT_DIR)
    os.makedirs(screenshot_dir, exist_ok=True)
    screenshot_path = os.path.join(screenshot_dir, screenshot_name(item.nodeid))

    try:
        page.screenshot(path=screenshot_path, full_page=True)
        print(f"\n[SCREENSHOT] {screenshot_path}")
        print(f"[FAILED_URL] {page.url}\n")
    except Exception as exc:
        print(f"\n[SCREENSHOT_ERROR] Could not capture failure screenshot: {exc}\n")


@pytest.fixture(scope="function")
def browser_context():
    """
    Sets up a clean browser context with standard viewport dimensions
    for E2E testing against the external production environment.
    """
    with sync_playwright() as p:
        headless = env_flag("PIKPART_HEADLESS", True)
        slow_mo = int(os.environ.get("PIKPART_SLOW_MO", "0"))

        # Dashboard runs set PIKPART_HEADLESS=false so the live app is visible.
        browser = p.chromium.launch(headless=headless, slow_mo=slow_mo)
        # 1280x800 is a standard, responsive laptop viewport
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        yield page

        # Cleanup
        context.close()
        browser.close()


@pytest.fixture(scope="function")
def logged_in_page(browser_context):
    """Log in once and return an authenticated Playwright page."""
    login_page = LoginPage(browser_context)
    dashboard_page = DashboardPage(browser_context)

    login_page.login(LOGIN_NUMBER_4W, STATIC_OTP)
    dashboard_page.verify_on_dashboard()
    return browser_context
