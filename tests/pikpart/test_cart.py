import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_pikpart_cart_flow(browser_context):
    page = browser_context
    login_page = LoginPage(page)
    
    print("\nNavigating and logging in...")
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    print("Logged in. Waiting for dashboard products to load...")
    time.sleep(5)
    
    print("Current URL:", page.url)
    
    # Try to find ADD TO CART button
    cart_buttons = page.locator("button:has-text('ADD TO CART')")
    count = cart_buttons.count()
    print(f"Found {count} ADD TO CART buttons.")
    
    if count > 0:
        print("Clicking the first ADD TO CART button...")
        try:
            cart_buttons.first.dispatch_event("click")
        except Exception as e:
            print("Failed to click ADD TO CART:", e)
        time.sleep(3)
        
    # Look for the Cart header link/icon
    print("Looking for cart link in header...")
    links = page.locator("a").all()
    cart_link = None
    for link in links:
        try:
            href = link.get_attribute("href")
            if href and "cart" in href.lower():
                print(f"Cart link found: {href}")
                cart_link = link
                break
        except:
            pass
            
    if cart_link:
        print("Clicking cart link...")
        cart_link.dispatch_event("click")
        time.sleep(4)
        
        print("Current URL:", page.url)
        print("Looking for Checkout button...")
        buttons = page.locator("button, a").all()
        for b in buttons:
            try:
                text = b.inner_text()
                if text and ("checkout" in text.lower() or "place order" in text.lower() or "pay" in text.lower()):
                    print(f"Found checkout element: {text}")
                    b.dispatch_event("click")
                    break
            except:
                pass
        
        time.sleep(4)
        print("Current URL after checkout click:", page.url)
    
    # Dump body to file
    with open("checkout_body_dump.txt", "w", encoding="utf-8") as f:
        f.write(page.inner_text("body"))
        
    print("Done inspecting.")
