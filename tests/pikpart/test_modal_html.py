import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_modal_html(browser_context):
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
    
    # Dump the full html
    html = page.content()
    with open("modal_html.txt", "w", encoding="utf-8") as f:
        f.write(html)
        
    print("Done")
