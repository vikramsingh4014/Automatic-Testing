import asyncio
import os
from playwright.async_api import async_playwright

UAT_URL = "https://uat.pikpart.com/"
PHONE = "8271891345"
OTP = "123456"

async def inspect():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        page = await context.new_page()

        print("Navigating to UAT...")
        try:
            await page.goto(UAT_URL, wait_until="domcontentloaded", timeout=15000)
        except:
            pass

        print("Clicking Login/Register...")
        await page.locator("text=Login/Register").first.evaluate("el => el.click()")
        
        await page.wait_for_selector("input[placeholder='00000-00000']", state="visible")
        await page.locator("input[placeholder='00000-00000']").first.fill(PHONE)
        
        await page.locator("button:has-text('Get OTP')").first.evaluate("el => el.click()")
        
        await page.wait_for_selector("input[placeholder='0']", state="visible")
        inputs = page.locator("input[placeholder='0']")
        for i, digit in enumerate(OTP):
            await inputs.nth(i).fill(digit)
            
        await page.locator("button:has-text('Verify & Login')").first.evaluate("el => el.click()")
        await asyncio.sleep(5)
        
        print("Clicking first ADD TO CART button...")
        add_to_cart_btn = page.locator("button:has-text('ADD TO CART')").first
        await add_to_cart_btn.evaluate("el => el.click()")
        await asyncio.sleep(3)

        print("Looking for Cart link/button...")
        # Get all links
        links = await page.locator("a").all()
        for link in links:
            try:
                href = await link.get_attribute("href")
                if href and "cart" in href.lower():
                    print(f"Found Cart link: {href}")
                    await link.evaluate("el => el.click()")
                    break
            except:
                pass

        await asyncio.sleep(5)
        print("On Cart Page. Looking for Checkout button...")
        
        buttons = await page.locator("button, a").all()
        for b in buttons:
            try:
                text = await b.inner_text()
                if "checkout" in text.lower() or "place order" in text.lower() or "pay" in text.lower() or "proceed" in text.lower():
                    print(f"Found Checkout element: '{text}'")
                    await b.evaluate("el => el.click()")
                    break
            except:
                pass
        
        await asyncio.sleep(5)
        print("On Checkout/Payment Page. Dumping body text:")
        body = await page.inner_text("body")
        print(body[:1000])

        await browser.close()

if __name__ == "__main__":
    asyncio.run(inspect())
