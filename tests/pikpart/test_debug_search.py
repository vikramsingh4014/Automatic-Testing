import pytest
import time
from apps.pikpart.pages.login_page import LoginPage
from apps.pikpart.pages.dashboard_page import DashboardPage
from apps.pikpart.config import LOGIN_NUMBER_4W, STATIC_OTP

@pytest.mark.pikpart
@pytest.mark.ui
def test_debug_search(browser_context):
    page = browser_context
    login_page = LoginPage(page)
    dashboard_page = DashboardPage(page)
    
    login_page.navigate()
    login_page.open_login_modal()
    login_page.request_otp(LOGIN_NUMBER_4W)
    login_page.submit_otp(STATIC_OTP)
    
    time.sleep(3)
    
    print("Searching for filter...")
    dashboard_page.search_for_product("filter")
    time.sleep(5)
    
    page.screenshot(path="search_results.png")
    
    # Dump HTML
    with open("search_results.html", "w", encoding="utf-8") as f:
        f.write(page.content())
        
    print("Dumped search results!")
