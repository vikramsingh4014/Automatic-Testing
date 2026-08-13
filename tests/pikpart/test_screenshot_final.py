import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_screenshot_final(browser_context):
    page = browser_context
    login_page = LoginPage(page)
    
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    time.sleep(3)
    page.goto("https://uat.pikpart.com/cart")
    time.sleep(5)
    
    page.locator("text=SELECT ADDRESS").first.dispatch_event("click")
    time.sleep(2)
    page.locator("input[type='radio']").first.dispatch_event("click")
    time.sleep(3)
    
    page.screenshot(path="after_radio.png")
    
    # Check if there is an X button or similar to close the modal
    try:
        page.locator("button.MuiIconButton-root, svg[data-testid='CloseIcon']").first.dispatch_event("click")
        time.sleep(1)
    except:
        pass
        
    page.screenshot(path="before_checkout_final.png")
    
    page.locator("text=CHECKOUT").first.dispatch_event("click")
    time.sleep(5)
    
    page.screenshot(path="after_checkout_final.png")
    
    with open("razorpay_check2.txt", "w", encoding="utf-8") as f:
        f.write(f"Frames: {len(page.frames)}\n")
        for fr in page.frames:
            f.write(f"Frame URL: {fr.url}\n")
