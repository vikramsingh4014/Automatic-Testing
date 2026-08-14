import os
import sys
import time

from apps.pikpart.config import BASE_URL
from apps.pikpart.pages.base_page import BasePage


class LoginPage(BasePage):
    """
    Page Object Model representing the login screen and authentication modal
    for the Pikpart application.
    """
    LOGIN_REGISTER_TRIGGER = "text=Login/Register"
    PHONE_INPUT = "input[placeholder='00000-00000']"
    GET_OTP_BUTTON = "button:has-text('Get OTP')"
    OTP_DIGIT_INPUTS = "input[placeholder='0']"
    VERIFY_LOGIN_BUTTON = "button:has-text('Verify & Login')"

    def navigate(self):
        """Navigates to the production landing page."""
        try:
            self.page.goto(BASE_URL, wait_until="domcontentloaded", timeout=30000)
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
        Fills the received OTP and clicks Verify & Login.
        Production OTPs must be entered from the latest message received by the login number.
        """
        otp = self.resolve_otp(otp)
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

    def resolve_otp(self, otp: str | None) -> str:
        otp = otp or os.environ.get("PIKPART_OTP")

        if not otp:
            otp = self.wait_for_runtime_otp()

        otp = "".join(ch for ch in otp if ch.isdigit())
        if len(otp) < 6:
            raise ValueError("Pikpart OTP must contain at least 6 digits.")

        return otp[:6]

    def wait_for_runtime_otp(self) -> str:
        otp_file = os.environ.get("PIKPART_OTP_FILE")

        if otp_file:
            print("[OTP_REQUIRED] Enter the OTP received on the login number.", flush=True)
            deadline = time.time() + 300
            while time.time() < deadline:
                if os.path.exists(otp_file):
                    with open(otp_file, encoding="utf-8") as f:
                        return f.read().strip()
                time.sleep(1)

            raise TimeoutError("Timed out waiting for Pikpart OTP from dashboard.")

        if sys.stdin.isatty():
            print("\n[Pikpart OTP Required] Enter the OTP received on the login number to continue.")
            return input("Pikpart OTP: ").strip()

        raise RuntimeError("Pikpart OTP is required, but no runtime OTP channel is available.")

    def login(self, phone: str, otp: str):
        """Complete login helper used by end-to-end tests."""
        self.navigate()
        self.open_login_modal()
        self.request_otp(phone)
        self.submit_otp(otp)
        return self
