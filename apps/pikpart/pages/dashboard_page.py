import time

from apps.pikpart.config import BASE_URL
from apps.pikpart.pages.base_page import BasePage


class DashboardPage(BasePage):
    """
    Page Object Model representing the main authenticated customer dashboard
    and landing search portal in Pikpart.
    """
    SEARCH_INPUT = "input[placeholder='Search Products']"
    CAR_VEHICLE_FILTER = "button:has-text('Car')"
    BIKE_VEHICLE_FILTER = "button:has-text('Bike')"
    ADD_TO_CART_BUTTON = "button:has-text('ADD TO CART')"
    OUT_OF_STOCK_BUTTON = "button:has-text('ITEM ON ORDER'), button:has-text('Item On Order')"

    CATEGORY_NAMES = [
        "Engine Parts",
        "Transmission",
        "Service Parts",
        "Brake System",
        "Belt & Chain Drive",
        "Filters",
        "Clutch System",
        "Consumable",
        "Control Cables",
        "Accessories",
        "Body Parts",
        "Electrical",
        "Gaskit & Rubber Parts",
        "Garage Equipment",
        "Suspension",
    ]

    def is_logged_in(self) -> bool:
        """Return True when logout/profile indicators are visible."""
        body_text = self.page.inner_text("body")
        return any(
            indicator in body_text
            for indicator in [
                "Logout",
                "Log out",
                "Log Out",
                "Sign Out",
                "Sign out",
                "Priya",
                "My Account",
            ]
        )

    def verify_on_dashboard(self):
        """Wait until the authenticated dashboard is ready."""
        for _ in range(15):
            if self.is_logged_in():
                return self
            time.sleep(1)
        raise AssertionError("User is not logged in or dashboard did not load.")

    def _scroll_to_load_products(self):
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight / 3)")
        time.sleep(1)
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight * 0.66)")
        time.sleep(1)

    def _try_add_from_current_page(self) -> bool:
        """Click the first in-stock ADD TO CART button on the current page."""
        time.sleep(3)
        self._scroll_to_load_products()

        add_buttons = self.page.locator(self.ADD_TO_CART_BUTTON)
        count = add_buttons.count()
        print(f"Found {count} ADD TO CART button(s) on page.")

        for index in range(count):
            button = add_buttons.nth(index)
            try:
                button.scroll_into_view_if_needed(timeout=5000)
                button.click(timeout=8000)
                time.sleep(3)
                print(f"Added product #{index + 1} to cart.")
                return True
            except Exception as exc:
                print(f"Could not add product #{index + 1}: {exc}")

        return False

    def _open_category(self, category_name: str) -> bool:
        """Open a homepage category tile or link."""
        try:
            locator = self.page.get_by_text(category_name, exact=True).first
            locator.scroll_into_view_if_needed(timeout=5000)
            locator.click(timeout=8000)
            time.sleep(4)
            return True
        except Exception as exc:
            print(f"Could not open category '{category_name}': {exc}")
            return False

    def add_first_available_product_to_cart(self):
        """
        Add the first purchasable product to cart.

        Products showing 'ITEM ON ORDER' are out of stock and are skipped.
        If nothing is available on the homepage, browse category pages until
        an ADD TO CART button is found.
        """
        if self._try_add_from_current_page():
            return self

        print("No in-stock product on homepage. Trying categories...")
        for category in self.CATEGORY_NAMES:
            self.page.goto(BASE_URL, wait_until="domcontentloaded")
            time.sleep(2)

            if not self._open_category(category):
                continue

            if self._try_add_from_current_page():
                print(f"Added product from category: {category}")
                return self

            print(f"No in-stock product in category: {category}")

        out_of_stock_count = self.page.locator(self.OUT_OF_STOCK_BUTTON).count()
        raise RuntimeError(
            "Could not find any in-stock product to add to cart. "
            f"Found {out_of_stock_count} out-of-stock item(s) on the last page checked."
        )

    def add_first_item_to_cart(self):
        """Backward-compatible alias used by older tests."""
        return self.add_first_available_product_to_cart()

    def select_vehicle_category(self, category: str):
        """Filter trending products by Car or Bike."""
        if category.upper() == "CAR":
            self.click_safely(self.CAR_VEHICLE_FILTER)
        elif category.upper() == "BIKE":
            self.click_safely(self.BIKE_VEHICLE_FILTER)
        time.sleep(2)
        return self

    def search_for_product(self, query: str):
        """Search products from the header search box."""
        self.fill_safely(self.SEARCH_INPUT, query)
        self.page.keyboard.press("Enter")
        self.page.wait_for_load_state("networkidle")
        return self
