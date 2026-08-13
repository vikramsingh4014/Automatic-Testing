import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_final_flow(browser_context):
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
    print("Selecting address by radio button...")
    page.locator("input[type='radio']").first.click(force=True)
    time.sleep(3)
    
    print("Clicking CHECKOUT...")
    page.locator("text=CHECKOUT").first.dispatch_event("click")
    time.sleep(8) # wait for razorpay
    
    with open("razorpay_check.txt", "w", encoding="utf-8") as f:
        f.write(f"Frames: {len(page.frames)}\n")
        for fr in page.frames:
            f.write(f"Frame URL: {fr.url}\n")
            if 'razorpay' in fr.url or 'pay' in fr.url:
                try:
                    f.write(fr.inner_text("body"))
                except Exception as e:
                    f.write(str(e))
                    
    print("Done")
