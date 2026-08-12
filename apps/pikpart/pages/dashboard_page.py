from apps.pikpart.pages.base_page import BasePage


class DashboardPage(BasePage):
    """
    Page Object Model representing the main authenticated customer dashboard
    and landing search portal in Pikpart.
    """
    # Selectors
    SEARCH_INPUT = "input[placeholder='Search Products']"
    CAR_VEHICLE_FILTER = "button:has-text('Car')"
    BIKE_VEHICLE_FILTER = "button:has-text('Bike')"

    def is_logged_in(self) -> bool:
        """
        Determines if the session is successfully logged in by checking
        for logout indicators in the body text.
        """
        # Read visible body text
        body_text = self.page.inner_text("body")
        # Support various logout indicators or profile texts
        return any(indicator in body_text for indicator in [
            "Logout", "Log out", "Log Out", "Sign Out", "Sign out", "Priya", "My Account"
        ])

    def select_vehicle_category(self, category: str):
        """
        Filters categories by clicking 'Car' or 'Bike' on the dashboard.
        """
        if category.upper() == "CAR":
            self.click_safely(self.CAR_VEHICLE_FILTER)
        elif category.upper() == "BIKE":
            self.click_safely(self.BIKE_VEHICLE_FILTER)
        return self

    def search_for_product(self, query: str):
        """
        Fills query in the header search input field.
        """
        self.fill_safely(self.SEARCH_INPUT, query)
        self.page.keyboard.press("Enter")
        # Wait for search results grid
        self.page.wait_for_load_state("networkidle")
        return self
