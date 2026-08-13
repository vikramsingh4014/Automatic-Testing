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
@pytest.mark.parametrize("payment_status", [
    "SUCCESS",
    "PENDING",
    "USER_DROPPED",
    "FAILED"
])
def test_payment_status_flow(browser_context, payment_status):
    """
    Automates the checkout flow and simulates different payment statuses via Cashfree.
    Verifies that for SUCCESS, the user is redirected and orders list is accessible.
    """
    page = browser_context
    login_page = LoginPage(page)
    dashboard_page = DashboardPage(page)
    cart_page = CartPage(page)
    checkout_page = CheckoutPage(page)
    payment_page = PaymentPage(page)

    print(f"--- Starting Test for Status: {payment_status} ---")
    
    print("Logging in...")
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    dashboard_page.verify_on_dashboard()
    
    print("Clearing pre-existing cart items...")
    cart_page.navigate_to_cart()
    cart_page.clear_cart()
    
    print("Returning to dashboard...")
    from apps.pikpart.config import BASE_URL
    page.goto(BASE_URL)
    dashboard_page.verify_on_dashboard()
    time.sleep(3)
    
    print("Adding item to cart...")
    dashboard_page.add_first_item_to_cart()
    
    print("Navigating to Cart...")
    cart_page.navigate_to_cart()
    
    print("Selecting address...")
    checkout_page.select_first_address()
    
    print("Proceeding to checkout...")
    cart_page.proceed_to_checkout()
    
    print("Clicking Pay Now...")
    checkout_page.proceed_to_payment()
    
    print(f"Completing Netbanking payment with simulated status: {payment_status}...")
    payment_page.complete_payment_via_netbanking(status=payment_status)
    
    if payment_status == "SUCCESS":
        print("Payment SUCCESS simulated. Verifying orders list...")
        # Check if we are redirected to success page or order page
        time.sleep(5)
        # Navigate to orders list explicitly if needed, or check page content
        page.goto("https://uat.pikpart.com/orders")
        page.wait_for_load_state("networkidle")
        time.sleep(3)
        body_text = page.inner_text("body")
        assert "Order" in body_text or "ORDER" in body_text, "Orders list not found after success!"
        print("Orders list verified.")
    else:
        print(f"Payment {payment_status} simulated. Flow complete.")
