from apps.pikpart.pages.base_page import BasePage
import time

class PaymentPage(BasePage):
    def complete_payment_via_netbanking(self, status: str = "SUCCESS"):
        """
        Interacts with the Cashfree iframe to select Netbanking -> Kotak Mahindra Bank,
        then handles the external simulator page to enter OTP and click the given status.
        status can be: "SUCCESS", "PENDING", "USER_DROPPED", "FAILED"
        """
        print(f"Waiting for Payment Gateway (Simulating {status})...")
        time.sleep(5)
        
        try:
            # The Cashfree modal iframe is usually the last one injected dynamically
            # and may have a base64 encoded name without a src attribute
            cf_frame = self.page.frame_locator("iframe").last
            
            # Wait for it to be ready
            time.sleep(5)

            # 1. Click Net Banking option from "Other Payment Options"
            print("Clicking Net Banking...")
            # Use exact href locator to avoid ambiguity with the Favourites section
            cf_frame.locator("a[href='/checkout/payment-method/net-banking']").click(timeout=15000)
            time.sleep(2)

            # 2. Select Kotak Mahindra Bank from the list
            print("Selecting Kotak Mahindra Bank...")
            # We can use the bank name text
            cf_frame.locator("text=Kotak Mahindra Bank").last.click(timeout=10000)
            time.sleep(2)
                
            # 3. Click Proceed to Pay
            print("Clicking Proceed to Pay...")
            try:
                with self.page.expect_popup(timeout=5000) as popup_info:
                    cf_frame.locator("button:has-text('Proceed to Pay')").click(timeout=10000)
                print("Popup detected!")
            except:
                print("No popup detected, clicking normally.")
                try:
                    cf_frame.locator("button:has-text('Proceed to Pay')").click(timeout=5000)
                except:
                    pass
            
            # Wait for simulator page to load
            time.sleep(10)
            
            def get_locator_anywhere(selector):
                # Search newest pages (like popups) first
                for p in reversed(self.page.context.pages):
                    if p.locator(selector).count() > 0:
                        return p.locator(selector).first
                    for f in reversed(p.frames):
                        if f.locator(selector).count() > 0:
                            return f.locator(selector).first
                return None
            
            # 4. On Simulator page, enter OTP
            print("Entering OTP 111000...")
            try:
                # Use exact ID from Cashfree simulator
                otp_input = get_locator_anywhere("#basic-otp")
                if otp_input:
                    otp_input.fill("111000")
                    time.sleep(1)
            except Exception as e:
                print(f"Could not fill OTP (might not be required): {e}")
            
            # 5. Click the simulation status div
            print(f"Clicking {status} status option...")
            status_div = get_locator_anywhere(f"div[data-status='{status.upper()}']")
            if status_div:
                status_div.click(timeout=10000)
                time.sleep(1)
            else:
                raise Exception(f"Could not find status div {status} anywhere!")
                
            if status.upper() == 'FAILED':
                # Select a failure reason
                print("Selecting failure reason...")
                get_locator_anywhere("button#txMsg").click(timeout=5000)
                time.sleep(1)
                get_locator_anywhere("span.dropdown-item.txMsg").first.click(timeout=5000)
                time.sleep(1)
                
            # 6. Click Submit
            print("Clicking Submit...")
            submit_btn = get_locator_anywhere("button:has-text('Submit')")
            if submit_btn:
                submit_btn.click(timeout=10000)
            else:
                raise Exception("Could not find Submit button!")
                
        except Exception as e:
            print(f"Payment gateway interaction failed: {e}")
            raise e
            
        time.sleep(8)
        return self
