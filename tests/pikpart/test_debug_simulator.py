import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_debug_simulator(browser_context):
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
    page.locator("span.MuiRadio-root").first.click(force=True)
    time.sleep(2)
    
    try:
        page.locator("text=CHECKOUT").first.click(force=True)
    except:
        page.locator("button:has-text('CHECKOUT')").first.click(force=True)
    time.sleep(6)
    
    page.locator("text=Pay Now").first.click(force=True)
    time.sleep(5)
    
    cf_frame = page.frame_locator("iframe").last
    time.sleep(5)
    cf_frame.locator("a[href='/checkout/payment-method/net-banking']").click(timeout=15000)
    time.sleep(2)
    cf_frame.locator("text=Kotak Mahindra Bank").last.click(timeout=10000)
    time.sleep(2)
    
    with page.expect_popup(timeout=10000) as popup_info:
        cf_frame.locator("button:has-text('Proceed to Pay')").click(timeout=10000)
    
    sim_page = popup_info.value
    time.sleep(5)
    
    with open("simulator_dump.html", "w", encoding="utf-8") as f:
        f.write(sim_page.content())
    print("Simulator dump complete!")
