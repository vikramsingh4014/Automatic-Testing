import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.pages.dashboard_page import DashboardPage
from apps.pikpart.pages.cart_page import CartPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_debug_cart(browser_context):
    page = browser_context
    login_page = LoginPage(page)
    dashboard_page = DashboardPage(page)
    cart_page = CartPage(page)
    
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    time.sleep(5)
    
    # Go to cart
    cart_page.navigate_to_cart()
    time.sleep(5)
    time.sleep(5)
    
    # Dump Cart HTML
    with open("cart_page.html", "w", encoding="utf-8") as f:
        f.write(page.content())
    print("Dumped cart page!")
