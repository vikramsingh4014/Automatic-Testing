import logging

from playwright.sync_api import Page


logger = logging.getLogger("pikpart_pom")

class BasePage:
    """
    Base Page Object containing common element interaction wrappers
    built to handle slow UAT page loading safely and prevent timeouts.
    """
    def __init__(self, page: Page):
        self.page = page

    def click_safely(self, selector: str, timeout: float = 10000, no_wait_after: bool = False):
        """
        Clicks the element, leveraging Playwright's built-in auto-waiting.
        Allows bypassing page load waits via `no_wait_after=True` for fast SPA updates.
        """
        logger.info(f"Clicking selector: '{selector}' safely")
        self.page.locator(selector).first.click(no_wait_after=no_wait_after, timeout=timeout)

    def force_click(self, selector: str, timeout: float = 5000):
        """
        Forces a click by dispatching the event directly, bypassing Playwright's
        actionability, stability, and navigation waits.
        """
        logger.info(f"Force clicking selector: '{selector}'")
        try:
            self.page.locator(selector).first.dispatch_event("click", timeout=timeout)
        except Exception as e:
            logger.warning(f"Force click on {selector} failed: {e}")

    def fill_safely(self, selector: str, text: str, timeout: float = 10000):
        """
        Enters text into the field, leveraging Playwright's built-in auto-waiting.
        """
        logger.info(f"Filling selector: '{selector}' with text: '{text}' safely")
        locator = self.page.locator(selector).first
        locator.fill("", timeout=timeout)
        locator.fill(text, timeout=timeout)

    def wait_for_visible(self, selector: str, timeout: float = 10000):
        """
        Waits until element is visible on the DOM.
        """
        return self.page.wait_for_selector(selector, state="visible", timeout=timeout)

    def wait_for_hidden(self, selector: str, timeout: float = 10000):
        """
        Waits until element is hidden or removed from DOM.
        """
        return self.page.wait_for_selector(selector, state="hidden", timeout=timeout)

    def get_text_safely(self, selector: str, timeout: float = 10000) -> str:
        """
        Retrieves text content from element safely.
        """
        self.page.wait_for_selector(selector, state="visible", timeout=timeout)
        return self.page.locator(selector).first.inner_text().strip()
