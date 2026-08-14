import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import BASE_URL, LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_screenshot_final2(browser_context):
    page = browser_context
    login_page = LoginPage(page)
    
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    time.sleep(3)
    page.goto(f"{BASE_URL}cart")
    time.sleep(5)
    
    print("Clicking SELECT ADDRESS...")
    page.locator("text=SELECT ADDRESS").first.dispatch_event("click")
    time.sleep(2)
    
    print("Clicking Address Text with Mouse...")
    page.locator(f"text={LOGIN_NUMBER_4W}").first.click(force=True)
    time.sleep(2)
    
    page.screenshot(path="after_radio2.png")
    
    print("Pressing Escape to close modal...")
    page.keyboard.press("Escape")
    time.sleep(2)
    
    # Just in case, try clicking the X button by bounding box
    try:
        # The X button is usually in the top right of the modal
        close_btn = page.locator("svg[data-testid='CloseIcon']")
        if close_btn.count() > 0:
            close_btn.first.click(force=True)
            time.sleep(1)
    except:
        pass
        
    page.screenshot(path="before_checkout2.png")
    
    print("Clicking CHECKOUT...")
    # Use click(force=True) for checkout just to be completely sure!
    try:
        page.locator("text=CHECKOUT").first.click(force=True)
    except Exception as e:
        page.locator("button:has-text('CHECKOUT')").first.click(force=True)
    time.sleep(6)
    
    page.screenshot(path="after_checkout2.png")
    
    with open("razorpay_check3.txt", "w", encoding="utf-8") as f:
        f.write(f"Frames: {len(page.frames)}\n")
        for fr in page.frames:
            f.write(f"Frame URL: {fr.url}\n")
