import pytest
from playwright.sync_api import sync_playwright


@pytest.mark.ui
def test_user_flow_e2e(live_server):
    """
    E2E UI test verifying the full user registration, login, profile view,
    and logout lifecycle inside the browser using Playwright.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        # Navigate to target app frontend
        page.goto(live_server)

        # Verify page title
        assert "Enterprise Portal Under Test" in page.title()

        # --- REGISTRATION PROCESS ---
        # Toggle registration panel
        page.click("#toggle-register-link")

        # Enter registration inputs
        page.fill("#register-name", "E2E UI Tester")
        page.fill("#register-email", "e2e_tester@example.com")
        page.fill("#register-password", "secure_e2e_pass_123")

        # Submit form
        page.click("#register-submit")

        # Check that we return to sign in view
        page.wait_for_selector("#login-card", state="visible", timeout=5000)

        # --- LOGIN PROCESS ---
        # Fill login form
        page.fill("#login-email", "e2e_tester@example.com")
        page.fill("#login-password", "secure_e2e_pass_123")

        # Click Sign In
        page.click("#login-submit")

        # Wait for profile screen to render
        page.wait_for_selector("#profile-container", state="visible", timeout=5000)

        # Verify profile content details
        name_text = page.inner_text("#profile-name")
        email_text = page.inner_text("#profile-email")
        assert name_text == "E2E UI Tester"
        assert email_text == "e2e_tester@example.com"

        # --- LOGOUT PROCESS ---
        # Click Sign Out
        page.click("#logout-btn")

        # Verify transition back to Login screen
        page.wait_for_selector("#login-card", state="visible", timeout=5000)

        browser.close()
