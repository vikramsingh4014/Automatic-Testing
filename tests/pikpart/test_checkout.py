import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.pages.dashboard_page import DashboardPage
from apps.pikpart.pages.cart_page import CartPage
from apps.pikpart.pages.checkout_page import CheckoutPage
from apps.pikpart.pages.payment_page import PaymentPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_pikpart_e2e_checkout(browser_context):
    page = browser_context
    login_page = LoginPage(page)
    dashboard_page = DashboardPage(page)
    cart_page = CartPage(page)
    checkout_page = CheckoutPage(page)
    payment_page = PaymentPage(page)
    
    print("\n[1] Navigating and logging in...")
    try:
        login_page.navigate()
        login_page.open_login_modal()
        login_page.request_otp(LOGIN_NUMBER_4W)
        login_page.submit_otp(STATIC_OTP)
        
        print("[2] Adding product to cart...")
        dashboard_page.verify_on_dashboard()
        dashboard_page.add_first_available_product_to_cart()
        time.sleep(3) # Wait for cart update
        
        print("[3] Navigating to Cart...")
        cart_page.navigate_to_cart()
        cart_page.proceed_to_checkout()
        
        print("[4] Checkout - Selecting Address...")
        checkout_page.select_first_address()
        checkout_page.proceed_to_payment()
        
        print("[5] Interacting with Payment Gateway...")
        payment_page.complete_payment_via_netbanking()
        print("[6] E2E Flow complete. Checking URL:", page.url)
    finally:
        # Dump body text to see the page state
        with open("checkout_e2e_final_dump.txt", "w", encoding="utf-8") as f:
            f.write(page.inner_text("body"))
