import time

from apps.pikpart.config import UAT_URL
from apps.pikpart.pages.base_page import BasePage


class LoginPage(BasePage):
    """
    Page Object Model representing the login screen & authentication modal
    for the Pikpart UAT application.
    """
    # Selectors
    LOGIN_REGISTER_TRIGGER = "text=Login/Register"
    PHONE_INPUT = "input[placeholder='00000-00000']"
    GET_OTP_BUTTON = "button:has-text('Get OTP')"
    OTP_DIGIT_INPUTS = "input[placeholder='0']"
    VERIFY_LOGIN_BUTTON = "button:has-text('Verify & Login')"

    def navigate(self):
        """
        Navigates to the UAT landing page.
        """
        try:
            self.page.goto(UAT_URL, wait_until="domcontentloaded", timeout=10000)
        except Exception:
            # Suppress timeout to release navigation locks
            pass
        # Wait for the login trigger to be visible
        self.wait_for_visible(self.LOGIN_REGISTER_TRIGGER)
        return self

    def open_login_modal(self):
        """
        Clicks on Login/Register header item to open authentication modal.
        """
        self.force_click(self.LOGIN_REGISTER_TRIGGER)
        # Wait for modal overlay to slide in
        self.wait_for_visible(self.PHONE_INPUT)
        return self

    def request_otp(self, phone: str):
        """
        Fills phone field and requests verification OTP.
        """
        self.fill_safely(self.PHONE_INPUT, phone)
        self.force_click(self.GET_OTP_BUTTON)
        # Wait for OTP digits to load on screen
        self.wait_for_visible(self.OTP_DIGIT_INPUTS)
        return self

    def submit_otp(self, otp: str):
        """
        Fills the 6-digit UAT static OTP and clicks Verify & Login.
        """
        # Distribute digits to consecutive inputs
        inputs = self.page.locator(self.OTP_DIGIT_INPUTS)
        for i, digit in enumerate(otp):
            inputs.nth(i).fill(digit)

        # Click submit via JS to bypass any outstanding frame navigation states
        self.force_click(self.VERIFY_LOGIN_BUTTON)
        # Wait a few seconds for token validation and redirect to complete
        time.sleep(5)
        return self
