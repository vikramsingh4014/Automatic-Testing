import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_debug_cashfree2(browser_context):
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
    time.sleep(10)
    
    # Let's dump all iframes and their attributes
    with open("iframe_debug.txt", "w", encoding="utf-8") as f:
        iframes = page.locator("iframe").all()
        f.write(f"Total iframes: {len(iframes)}\n")
        for i, ifr in enumerate(iframes):
            f.write(f"Iframe {i}:\n")
            f.write(f"  src: {ifr.get_attribute('src')}\n")
            f.write(f"  name: {ifr.get_attribute('name')}\n")
            f.write(f"  class: {ifr.get_attribute('class')}\n")
            f.write(f"  id: {ifr.get_attribute('id')}\n")
            
    # And dump the frames from page.frames
    with open("frames_debug.txt", "w", encoding="utf-8") as f:
        f.write(f"Total page.frames: {len(page.frames)}\n")
        for i, fr in enumerate(page.frames):
            f.write(f"Frame {i}:\n")
            f.write(f"  url: {fr.url}\n")
            f.write(f"  name: {fr.name}\n")
            if 'cashfree.com/checkout' in fr.url:
                try:
                    f.write(f"  body: {fr.locator('body').inner_html()}\n")
                except Exception as e:
                    f.write(f"  error getting body: {e}\n")
    print("Debug dump complete!")
