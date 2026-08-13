import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_pay_now_razorpay(browser_context):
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
    page.locator("span.MuiRadio-root").first.click()
    time.sleep(2)
    
    try:
        page.locator("text=CHECKOUT").first.click(force=True)
    except Exception as e:
        page.locator("button:has-text('CHECKOUT')").first.click(force=True)
    time.sleep(6)
    
    # Now we are on the /cart/checkout page
    print("Clicking Pay Now...")
    page.locator("text=Pay Now").first.click(force=True)
    time.sleep(8) # wait for razorpay iframe to load
    
    page.screenshot(path="after_pay_now.png")
    
    with open("razorpay_check5.txt", "w", encoding="utf-8") as f:
        f.write(f"Frames: {len(page.frames)}\n")
        for fr in page.frames:
            f.write(f"Frame URL: {fr.url}\n")
            if 'razorpay' in fr.url or 'pay' in fr.url or 'checkout' in fr.url:
                try:
                    f.write(fr.inner_text("body"))
                except:
                    pass
