from __future__ import annotations

import re

from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class HomePage(BasePage):
    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page)
        self.base_url = base_url
        self.origin_field = page.get_by_role("combobox", name="Where from?")
        self.destination_field = page.get_by_role("combobox", name="Where to?")
        self.trip_type_button = page.get_by_role("button", name=re.compile(r"round trip|one way", re.I))
        self.one_way_option = page.get_by_role("option", name="One way")
        self.get_started_button = page.get_by_role("button", name="Get started").first
        self.hero_heading = page.get_by_role("heading", name=re.compile(r"Skip Baggage Claim", re.I))
        self.first_autocomplete_suggestion = page.get_by_role("option").first

    def goto(self) -> None:
        self.navigate(self.base_url)
        self.accept_cookies_if_present()
        expect(self.hero_heading).to_be_visible()
        expect(self.get_started_button).to_be_disabled()

    def select_one_way_shipment(self) -> None:
        self.trip_type_button.click()
        self.one_way_option.click()
        expect(self.trip_type_button).to_contain_text("One way")

    def fill_origin_address(self, address: str) -> None:
        self.origin_field.fill(address)
        expect(self.first_autocomplete_suggestion).to_be_visible(timeout=15000)
        self.first_autocomplete_suggestion.click()
        expect(self.origin_field).not_to_have_value("")

    def fill_destination_address(self, address: str) -> None:
        self.destination_field.fill(address)
        expect(self.first_autocomplete_suggestion).to_be_visible(timeout=15000)
        self.first_autocomplete_suggestion.click()
        expect(self.destination_field).not_to_have_value("")

    def start_quote(self, shipment_type: str, origin: str, destination: str) -> None:
        if re.search(r"one[- ]way", shipment_type, re.I):
            self.select_one_way_shipment()

        self.fill_origin_address(origin)
        self.fill_destination_address(destination)
        expect(self.get_started_button).to_be_enabled()
        self.get_started_button.click()
