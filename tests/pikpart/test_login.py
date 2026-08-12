import pytest

from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP
from apps.pikpart.pages.dashboard_page import DashboardPage
from apps.pikpart.pages.login_page import LoginPage


@pytest.mark.pikpart
@pytest.mark.ui
def test_pikpart_4w_login_success(browser_context):
    """
    E2E UI test verifying successful login flow for the 4W profile
    on Pikpart UAT using phone authentication and static UAT OTP bypass.
    """
    page = browser_context

    # 1. Initialize Page Objects
    login_page = LoginPage(page)
    dashboard_page = DashboardPage(page)

    # 2. Execute Auth Steps
    print("Navigating to Pikpart UAT...")
    login_page.navigate()

    print("Opening login panel modal...")
    login_page.open_login_modal()

    print(f"Requesting UAT OTP for phone number: {LOGIN_NUMBER_4W}...")
    login_page.request_otp(LOGIN_NUMBER_4W)

    print(f"Entering static bypass OTP: {STATIC_OTP}...")
    login_page.submit_otp(STATIC_OTP)

    # 3. Assert Session State
    print("Checking authenticated state...")
    assert dashboard_page.is_logged_in() is True, "Login failed. Session state text indicates user is not logged in."
    print("🎉 E2E Authentication Success! Verified session landing page.")
