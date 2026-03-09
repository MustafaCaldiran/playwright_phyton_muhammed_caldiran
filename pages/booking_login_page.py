from __future__ import annotations

import re
from datetime import datetime

from playwright.sync_api import Page, TimeoutError, expect

from pages.base_page import BasePage


class BookingLoginPage(BasePage):
    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.login_heading = page.get_by_role("heading", name="Account Login")
        self.summary_shipment_date = page.locator('[aria-label="ShipmentDate"]').last
        self.summary_shipment_cities = page.locator('[aria-label="ShipmentCity"]')
        self.summary_payment_items = page.locator('[aria-label="PaymentSummaryItem"]')

    def assert_loaded(self) -> None:
        expect(self.page).to_have_url(re.compile(r"/book/login"))
        expect(self.login_heading).to_be_visible()

    def assert_summary_shipment_date(self, date_string: str) -> None:
        expect(self.summary_shipment_date).to_have_text(self.format_summary_date(date_string))

    def assert_summary_origin_city(self, address: str) -> None:
        expect(self.summary_shipment_cities.first).to_have_text(self.extract_city_state(address))

    def assert_summary_destination_city(self, address: str) -> None:
        expect(self.summary_shipment_cities.nth(1)).to_have_text(self.extract_city_state(address))

    def assert_summary_item(self, item_label: str) -> None:
        expect(self.summary_payment_items.filter(has_text=item_label)).to_be_visible()

    def expand_shipping_accordion(self) -> None:
        shipping_accordion = self.page.get_by_role("button", name="Shipping")
        try:
            shipping_accordion.wait_for(state="visible", timeout=3000)
            shipping_accordion.click()
            expect(self.summary_payment_items.first).to_be_visible(timeout=5000)
        except TimeoutError:
            return

    def assert_summary_matches_challenge(
        self,
        delivery_date: str,
        origin: str,
        destination: str,
        items: list[str] | None = None,
    ) -> None:
        self.assert_summary_shipment_date(delivery_date)
        self.assert_summary_origin_city(origin)
        self.assert_summary_destination_city(destination)

        expected_items = items or []
        if expected_items:
            self.expand_shipping_accordion()
            for item in expected_items:
                self.assert_summary_item(item)

    @staticmethod
    def build_summary_item_label(item_category: str, item_size: str, item_index: int = 1) -> str:
        return f"{item_category} #{item_index} ({item_size})"

    @staticmethod
    def extract_city_state(address: str) -> str:
        parts = [part.strip() for part in address.split(",") if part.strip()]
        if len(parts) < 3:
            raise ValueError(f"Unsupported address format: {address}")
        return f"{parts[1]}, {parts[2]}"

    @staticmethod
    def normalize_date_label(date_string: str) -> str:
        match = re.search(r"([A-Za-z]+,\s+)?([A-Za-z]+\s+\d{1,2},\s+\d{4})", date_string)
        if match is None:
            raise ValueError(f"Unsupported date format: {date_string}")
        return match.group(2)

    def format_summary_date(self, date_string: str) -> str:
        normalized_date = self.normalize_date_label(date_string)
        date_value = datetime.strptime(normalized_date, "%B %d, %Y")
        weekdays = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        months = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "Jun.", "Jul.", "Aug.", "Sep.", "Oct.", "Nov.", "Dec."]
        day_name = weekdays[(date_value.weekday() + 1) % 7]
        month_name = months[date_value.month - 1]
        day = f"{date_value.day:02d}"
        return f"{day_name}, {month_name} {day}"
