from __future__ import annotations

import re

from playwright.sync_api import Locator, Page, TimeoutError, expect


class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page

    def navigate(self, url: str) -> None:
        self.page.goto(url, wait_until="domcontentloaded")

    def type_carefully(self, locator: Locator, text: str, delay: int = 50, clear_first: bool = True) -> None:
        locator.click()
        if clear_first:
            locator.fill("")
        self.page.keyboard.type(text, delay=delay)

    def wait_for_autocomplete(self, timeout: int = 15000) -> None:
        self.page.wait_for_selector(
            '[role="listbox"], .pac-container, [data-testid*="autocomplete"]',
            timeout=timeout,
        )

    def wait_for_autocomplete_option(self, text_or_regex, timeout: int = 15000) -> None:
        self.wait_for_autocomplete(timeout)
        expect(self.page.get_by_role("option").filter(has_text=text_or_regex).first).to_be_visible(timeout=timeout)

    def dismiss_country_note_if_present(self, timeout: int = 8000) -> None:
        try:
            button = self.page.get_by_role("button", name="I understand")
            button.wait_for(state="visible", timeout=timeout)
            button.click()
            button.wait_for(state="hidden", timeout=5000)
            expect(self.page.locator("#headlessui-portal-root")).to_be_empty(timeout=3000)
        except TimeoutError:
            return

    def accept_cookies_if_present(self, timeout: int = 5000) -> None:
        try:
            button = self.page.get_by_role("button", name=re.compile(r"accept all cookies", re.I))
            button.wait_for(state="visible", timeout=timeout)
            button.click()
            button.wait_for(state="hidden", timeout=3000)
        except TimeoutError:
            return
