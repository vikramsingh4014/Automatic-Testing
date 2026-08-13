import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_screenshot_final3(browser_context):
    page = browser_context
    login_page = LoginPage(page)
    
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    time.sleep(3)
    page.goto("https://uat.pikpart.com/cart")
    time.sleep(5)
    
    print("Clicking SELECT ADDRESS...")
    page.locator("text=SELECT ADDRESS").first.dispatch_event("click")
    time.sleep(2)
    
    print("Clicking Radio wrapper...")
    page.locator("span.MuiRadio-root").first.click()
    time.sleep(2)
    
    page.screenshot(path="after_radio3.png")
    
    # We will not press escape or close the modal manually, let's see if clicking the radio closes it automatically!
    
    print("Clicking CHECKOUT...")
    try:
        page.locator("text=CHECKOUT").first.click(force=True)
    except Exception as e:
        page.locator("button:has-text('CHECKOUT')").first.click(force=True)
    time.sleep(6)
    
    page.screenshot(path="after_checkout3.png")
    
    with open("razorpay_check4.txt", "w", encoding="utf-8") as f:
        f.write(f"Frames: {len(page.frames)}\n")
        for fr in page.frames:
            f.write(f"Frame URL: {fr.url}\n")
