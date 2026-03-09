from __future__ import annotations

import re

from playwright.sync_api import Page, TimeoutError, expect

from pages.base_page import BasePage


class BookingStep1Page(BasePage):
    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page)
        self.base_url = base_url
        self.service_level_labels = {
            "Ground": "Ground",
            "Three Day Express": "Three Day Express",
            "Next Day Express": "Next Day Express",
            "Second Day Express": "Second Day Express",
        }
        self.trip_type_button = page.get_by_role("button", name=re.compile(r"round trip|one way", re.I))
        self.one_way_option = page.get_by_role("option", name="One way")
        self.origin_field = page.get_by_role("combobox", name="Where from?")
        self.destination_field = page.get_by_role("combobox", name="Where to?")
        self.first_autocomplete_suggestion = page.get_by_role("option").first
        self.weather_warning_dismiss_button = page.get_by_role("button", name="I understand")
        self.save_button = page.get_by_role("button", name="Save")
        self.select_date_button = page.get_by_role("button", name="Please select a date")
        self.date_button = page.get_by_role(
            "button",
            name=re.compile(r"please select a date|[a-z]{3} \d{1,2}, \d{4}", re.I),
        )
        self.show_more_options_button = page.get_by_role("button", name=re.compile(r"Show More Options", re.I))
        self.next_button = page.get_by_role("button", name="Next: Traveler Details").first
        self.shipping_options_heading = page.get_by_role("heading", name="Shipping Options")
        self.shipment_speeds_heading = page.get_by_role("heading", name="Shipment Speeds")
        self.order_summary = page.get_by_role("heading", name="Order Summary")

    def goto(self) -> None:
        self.navigate(f"{self.base_url}/book/ship")
        self.accept_cookies_if_present()
        self.assert_loaded()

    def assert_loaded(self) -> None:
        current_url = self.page.url
        if re.search(r"validate\.perfdrive\.com|shieldsquare", current_url, re.I):
            raise RuntimeError(
                f"Navigation was blocked by Ship Sticks bot protection at {current_url}. "
                "The test runner is reaching a CAPTCHA page instead of the booking flow."
            )
        expect(self.shipping_options_heading).to_be_visible()
        self.accept_cookies_if_present()

    def dismiss_weather_warning_if_present(self) -> None:
        try:
            self.weather_warning_dismiss_button.wait_for(state="visible", timeout=5000)
            self.weather_warning_dismiss_button.click()
            self.weather_warning_dismiss_button.wait_for(state="hidden", timeout=5000)
        except TimeoutError:
            return

    def save_addresses(self) -> None:
        try:
            self.save_button.wait_for(state="visible", timeout=5000)
            expect(self.save_button).to_be_enabled()
            self.save_button.click()
        except TimeoutError:
            pass
        self.dismiss_country_note_if_present()

    def select_delivery_date(self, date_string: str) -> None:
        expect(self.select_date_button).to_be_enabled(timeout=5000)
        self.select_date_button.click()

        calendar_panel = self.page.locator('[role="grid"]').locator("..").first
        next_month_button = calendar_panel.get_by_role("button").nth(1)
        normalized_date = self.normalize_date_label(date_string)
        match = re.search(r"([A-Za-z]+)\s+\d+,\s+(\d{4})", normalized_date)
        if match is None:
            raise ValueError(f"Unsupported date format: {date_string}")

        target_month_name = match.group(1)
        target_year = match.group(2)

        for _ in range(36):
            month_label = calendar_panel.locator("text=/[A-Za-z]+ \\d{4}/").first.text_content()
            if month_label and target_month_name in month_label and target_year in month_label:
                break
            next_month_button.click()

        expect(calendar_panel.get_by_text(f"{target_month_name} {target_year}")).to_be_visible()
        self.page.get_by_role("gridcell", name=normalized_date).click()

        short_month = target_month_name[:3]
        day_number = re.search(r"\d+", normalized_date).group(0)
        expect(self.date_button).to_have_text(re.compile(fr"{short_month} {day_number}, {target_year}", re.I))
        expect(self.shipment_speeds_heading).to_be_visible()

    def select_shipping_method(self, service_level: str) -> None:
        expect(self.shipment_speeds_heading).to_be_visible(timeout=10000)
        resolved_service_level = self.resolve_service_level_label(service_level)

        expect(self.page.get_by_text(re.compile(r"Ground", re.I)).first).to_be_visible(timeout=15000)

        if re.search(r"Second Day Express", resolved_service_level, re.I):
            self.show_more_shipping_options_if_present()
            expect(self.page.get_by_text(re.compile(resolved_service_level, re.I)).first).to_be_visible(timeout=10000)

        service_radio = self.page.get_by_role("radio", name=re.compile(resolved_service_level, re.I)).first
        expect(service_radio).to_be_visible(timeout=10000)
        service_radio.click()
        expect(service_radio).to_be_checked()

    def show_more_shipping_options_if_present(self) -> None:
        try:
            self.show_more_options_button.wait_for(state="visible", timeout=5000)
            self.show_more_options_button.click()
        except TimeoutError:
            return

    def add_item(self, item_category: str, quantity: int = 1) -> None:
        increase_button = self.page.get_by_role(
            "button",
            name=re.compile(fr"Increase {self.escape_regex(item_category)} count", re.I),
        )
        self.page.get_by_role("heading", name="Item Details").scroll_into_view_if_needed()
        for _ in range(quantity):
            expect(increase_button).to_be_enabled()
            increase_button.click()
        expect(self.order_summary).to_be_visible()

    def select_item_size(self, item_category: str, size_label: str, item_index: int = 1) -> None:
        item_label_text = f"{item_category} #{item_index}"
        item_section = self.page.get_by_text(item_label_text, exact=True).locator("..")
        size_button = item_section.get_by_role("button", name=re.compile(self.escape_regex(size_label), re.I))
        size_button.scroll_into_view_if_needed()
        expect(size_button).to_be_visible(timeout=5000)
        size_button.click()

    def configure_items(self, item_configs: list[dict]) -> None:
        normalized_items = self.normalize_item_configs(item_configs)
        for item in normalized_items:
            self.add_item(item["category"], item["quantity"])
            for index, size in enumerate(item["sizes"], start=1):
                self.select_item_size(item["category"], size, index)

    def normalize_item_configs(self, item_configs: list[dict]) -> list[dict]:
        normalized_items = []
        for item in item_configs:
            sizes = item.get("sizes") or ([item["size"]] * item.get("quantity", 1) if item.get("size") else [])
            quantity = item.get("quantity") or len(sizes) or 1
            if len(sizes) != quantity:
                raise ValueError(
                    f"Item config mismatch for {item['category']}: quantity={quantity}, sizes={len(sizes)}"
                )
            normalized_items.append(
                {
                    "category": item["category"],
                    "quantity": quantity,
                    "sizes": sizes,
                }
            )
        return normalized_items

    def get_challenge_items(self, challenge: dict) -> list[dict]:
        if challenge.get("items"):
            return self.normalize_item_configs(challenge["items"])

        return self.normalize_item_configs(
            [
                {
                    "category": challenge["itemCategory"],
                    "quantity": 1,
                    "sizes": [challenge["itemSize"]],
                }
            ]
        )

    def proceed_to_next_step(self) -> None:
        expect(self.next_button).to_be_enabled()
        self.next_button.click()

    @staticmethod
    def normalize_date_label(date_string: str) -> str:
        match = re.search(r"([A-Za-z]+,\s+)?([A-Za-z]+\s+\d{1,2},\s+\d{4})", date_string)
        if match is None:
            raise ValueError(f"Unsupported date format: {date_string}")
        return match.group(2)

    def resolve_service_level_label(self, service_level: str) -> str:
        resolved_label = self.service_level_labels.get(service_level)
        if resolved_label is None:
            raise ValueError(f"Unsupported service level: {service_level}")
        return resolved_label

    @staticmethod
    def escape_regex(value: str) -> str:
        return re.escape(value)
