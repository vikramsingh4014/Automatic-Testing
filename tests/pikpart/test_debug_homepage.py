import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_debug_homepage(browser_context):
    page = browser_context
    login_page = LoginPage(page)
    
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    time.sleep(5)
    page.wait_for_load_state("networkidle")
    
    # Scroll down to load lazy products
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    time.sleep(5)
    
    with open("homepage.html", "w", encoding="utf-8") as f:
        f.write(page.content())
    print("Dumped homepage!")
