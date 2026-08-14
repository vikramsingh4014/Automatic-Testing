import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import BASE_URL, LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_screenshot(browser_context):
    page = browser_context
    login_page = LoginPage(page)
    
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    time.sleep(3)
    page.goto(f"{BASE_URL}cart")
    time.sleep(5)
    
    print("Clicking SELECT ADDRESS...")
    page.locator("text=SELECT ADDRESS").first.dispatch_event("click")
    time.sleep(2)
    print("Selecting address by phone number...")
    page.locator(f"text={LOGIN_NUMBER_4W}").first.dispatch_event("click")
    time.sleep(3)
    
    page.screenshot(path="before_checkout.png")
    
    print("Clicking CHECKOUT...")
    page.locator("text=CHECKOUT").first.dispatch_event("click")
    time.sleep(5)
    
    page.screenshot(path="after_checkout.png")
    
    print("Done")
