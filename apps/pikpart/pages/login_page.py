import time

from apps.pikpart.config import UAT_URL
from apps.pikpart.pages.base_page import BasePage


class LoginPage(BasePage):
    """
    Page Object Model representing the login screen and authentication modal
    for the Pikpart UAT application.
    """
    LOGIN_REGISTER_TRIGGER = "text=Login/Register"
    PHONE_INPUT = "input[placeholder='00000-00000']"
    GET_OTP_BUTTON = "button:has-text('Get OTP')"
    OTP_DIGIT_INPUTS = "input[placeholder='0']"
    VERIFY_LOGIN_BUTTON = "button:has-text('Verify & Login')"

    def navigate(self):
        """Navigates to the UAT landing page."""
        try:
            self.page.goto(UAT_URL, wait_until="domcontentloaded", timeout=30000)
        except Exception:
            pass
        self.wait_for_visible(self.LOGIN_REGISTER_TRIGGER)
        return self

    def open_login_modal(self):
        """Opens the Login/Register modal."""
        self.page.get_by_text("Login/Register", exact=True).first.click(timeout=10000)
        self.page.locator(self.PHONE_INPUT).wait_for(state="visible", timeout=15000)
        return self

    def request_otp(self, phone: str):
        """Fills phone field and requests verification OTP."""
        phone_input = self.page.locator(self.PHONE_INPUT).first
        phone_input.fill("")
        phone_input.fill(phone)
        self.click_safely(self.GET_OTP_BUTTON, timeout=15000)

        otp_input = self.page.locator(self.OTP_DIGIT_INPUTS).first
        otp_input.wait_for(state="visible", timeout=20000)
        return self

    def submit_otp(self, otp: str):
        """
        Fills the UAT OTP and clicks Verify & Login.
        UAT accepts any 6-digit OTP value.
        """
        inputs = self.page.locator(f"{self.OTP_DIGIT_INPUTS}:visible")
        if inputs.count() == 0:
            self.page.locator(self.OTP_DIGIT_INPUTS).first.wait_for(
                state="visible",
                timeout=10000,
            )
            inputs = self.page.locator(f"{self.OTP_DIGIT_INPUTS}:visible")

        for index, digit in enumerate(otp[:6]):
            inputs.nth(index).fill(digit, timeout=5000)

        verify_button = self.page.locator(self.VERIFY_LOGIN_BUTTON).first
        verify_button.wait_for(state="visible", timeout=10000)
        verify_button.click(timeout=15000)
        time.sleep(5)
        return self

    def login(self, phone: str, otp: str):
        """Complete login helper used by end-to-end tests."""
        self.navigate()
        self.open_login_modal()
        self.request_otp(phone)
        self.submit_otp(otp)
        return self
