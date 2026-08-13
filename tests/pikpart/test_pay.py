import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_pay_modal(browser_context):
    page = browser_context
    login_page = LoginPage(page)
    
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    time.sleep(3)
    page.goto("https://uat.pikpart.com/cart")
    time.sleep(3)
    
    try:
        page.locator("text=SELECT ADDRESS").first.dispatch_event("click")
        time.sleep(2)
        page.locator("text=Home").first.dispatch_event("click")
        time.sleep(2)
        page.locator("text=CHECKOUT").first.dispatch_event("click")
        time.sleep(6) # wait for razorpay
        
        # Check if there is an iframe
        frames = page.frames
        print(f"Number of frames: {len(frames)}")
        for f in frames:
            print(f"Frame URL: {f.url}")
            if "razorpay" in f.url or "pay" in f.url:
                try:
                    with open("razorpay_frame_dump.txt", "w", encoding="utf-8") as file:
                        file.write(f.inner_text("body"))
                except Exception as e:
                    print("Error dumping frame:", e)
                    
        # Or maybe it's not an iframe but the main page?
        with open("pay_page_dump.txt", "w", encoding="utf-8") as f2:
            f2.write(page.inner_text("body"))
            
    except Exception as e:
        print("Error in pay test:", e)
