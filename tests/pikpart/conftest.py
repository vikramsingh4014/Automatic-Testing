import pytest
from playwright.sync_api import sync_playwright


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
