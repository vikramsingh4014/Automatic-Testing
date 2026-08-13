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
def test_full_checkout_flow(browser_context):
    """
    Automates the end-to-end checkout flow for Pikpart 4W customer:
    1. Login
    2. Add an available item to the cart
    3. Navigate to Cart
    4. Select a saved address
    5. Proceed to Checkout
    6. Click Pay Now
    7. Complete Netbanking Payment (Cashfree Sandbox)
    """
    page = browser_context
    login_page = LoginPage(page)
    dashboard_page = DashboardPage(page)
    cart_page = CartPage(page)
    checkout_page = CheckoutPage(page)
    payment_page = PaymentPage(page)

    print("Logging in...")
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    dashboard_page.verify_on_dashboard()
    
    print("Adding item to cart...")
    dashboard_page.add_first_available_product_to_cart()
    
    print("Navigating to Cart...")
    cart_page.navigate_to_cart()
    
    print("Selecting address...")
    checkout_page.select_first_address()
    
    print("Proceeding to checkout...")
    cart_page.proceed_to_checkout()
    
    print("Clicking Pay Now...")
    checkout_page.proceed_to_payment()
    
    print("Completing Netbanking payment...")
    payment_page.complete_payment_via_netbanking()
    
    print("End-to-End flow completed.")
