from apps.pikpart.pages.base_page import BasePage
import time

class CheckoutPage(BasePage):
    def select_first_address(self):
        """
        Selects the first available address if required.
        """
        # Click the SELECT ADDRESS button to open the modal
        select_address_btn = "text=SELECT ADDRESS"
        try:
            self.force_click(select_address_btn)
            time.sleep(2)
            
            # Click the radio button wrapper to select the first saved address
            # Must use actual click(force=True) for React to register the onChange event!
            self.page.locator("span.MuiRadio-root").first.click(force=True)
            time.sleep(2)
        except Exception as e:
            print(f"Address selection skipped or failed: {e}")
        return self

    def proceed_to_payment(self):
        """
        Clicks the Pay Now button to navigate to Razorpay/Cashfree gateway.
        """
        # The button on /cart/checkout is usually 'Pay Now'
        pay_btn_selector = "text=Pay Now"
        try:
            self.force_click(pay_btn_selector)
        except Exception:
            self.page.locator("button:has-text('Pay Now')").first.click(force=True)
        time.sleep(5)
        return self
