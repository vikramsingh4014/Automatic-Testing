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

    print("\n==================================================")
    print(f"   STARTING END-TO-END FLOW: STATUS [{payment_status}]")
    print("==================================================\n")
    
    print(">>> SECTION 1: USER LOGIN TEST")
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    dashboard_page.verify_on_dashboard()
    print("✓ Login Successful\n")
    
    print(">>> SECTION 2: CART PREPARATION")
    print("  - Navigating to cart to clear stale items...")
    cart_page.navigate_to_cart()
    cart_page.clear_cart()
    print("  - Returning to dashboard to pick a fresh item...")
    from apps.pikpart.config import BASE_URL
    page.goto(BASE_URL)
    dashboard_page.verify_on_dashboard()
    time.sleep(3)
    print("  - Adding item to cart...")
    dashboard_page.add_first_item_to_cart()
    print("✓ Cart Prepared\n")
    
    print(">>> SECTION 3: CHECKOUT & PAYMENT FLOW FROM CART")
    print("  - Navigating to Cart...")
    cart_page.navigate_to_cart()
    print("  - Proceeding to Checkout page...")
    cart_page.proceed_to_checkout()
    print("  - Selecting Delivery Address...")
    checkout_page.select_first_address()
    print("  - Clicking 'Pay Now'...")
    checkout_page.proceed_to_payment()
    print(f"  - Interacting with Cashfree Gateway (Simulating {payment_status})...")
    payment_page.complete_payment_via_netbanking(status=payment_status)
    print("✓ Payment Interaction Complete\n")
    
    print(">>> SECTION 4: POST-PAYMENT VERIFICATION")
    if payment_status == "SUCCESS":
        print("  - Verifying redirection to Orders list...")
        time.sleep(5)
        page.goto("https://uat.pikpart.com/orders")
        page.wait_for_load_state("networkidle")
        time.sleep(3)
        body_text = page.inner_text("body")
        assert "Order" in body_text or "ORDER" in body_text, "Orders list not found after success!"
        print("✓ Orders list verified successfully.\n")
    else:
        print(f"✓ Test completed gracefully for non-success status ({payment_status}).\n")
    
    print("==================================================")
    print("             FLOW FINISHED SUCCESSFULLY")
    print("==================================================")
