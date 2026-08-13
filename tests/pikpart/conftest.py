import pytest
from playwright.sync_api import sync_playwright

from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP
from apps.pikpart.pages.dashboard_page import DashboardPage
from apps.pikpart.pages.login_page import LoginPage


@pytest.fixture(scope="function")
def browser_context():
    """
    Sets up a clean browser context with standard viewport dimensions
    for E2E testing against external UAT environments.
    """
    with sync_playwright() as p:
        # Launch chromium browser headless
        browser = p.chromium.launch(headless=True)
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
