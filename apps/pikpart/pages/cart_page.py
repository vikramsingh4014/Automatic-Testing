import time

from apps.pikpart.config import BASE_URL
from apps.pikpart.pages.base_page import BasePage


class CartPage(BasePage):
    def clear_cart(self):
        import time
        # Check if there are any items to delete
        delete_btns = self.page.locator("[aria-label='Delete Item']")
        count = delete_btns.count()
        while count > 0:
            try:
                delete_btns.first.click(timeout=3000)
                time.sleep(2) # wait for the item to be removed and backend to sync
                count = delete_btns.count()
            except Exception:
                break
        return self

    def verify_on_cart(self):
        """
        Navigates directly to the cart endpoint to avoid parsing header SVGs.
        """
        self.page.goto(f"{BASE_URL}cart")
        # Wait a moment for cart API to load products
        time.sleep(3)
        return self

    def navigate_to_cart(self):
        """
        Navigates directly to the cart endpoint to avoid parsing header SVGs.
        """
        self.page.goto(f"{BASE_URL}cart")
        # Wait a moment for cart API to load products
        time.sleep(3)
        return self

    def proceed_to_checkout(self):
        """
        Clicks the Checkout button in the cart summary.
        """
        # Checkout buttons usually contain "CHECKOUT", "PLACE ORDER", or "PROCEED"
        checkout_selector = "text=CHECKOUT"
        self.wait_for_visible(checkout_selector)
        self.force_click(checkout_selector)
        time.sleep(3)
        return self
