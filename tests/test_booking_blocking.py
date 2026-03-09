from __future__ import annotations

import pytest
from playwright.sync_api import expect

from config.settings import settings
from pages.booking_step1_page import BookingStep1Page


def test_bot_protection_is_reported_explicitly(page) -> None:
    booking_page = BookingStep1Page(page, settings.base_url)

    error = None
    try:
        booking_page.goto()
    except RuntimeError as caught_error:
        error = caught_error

    if error is not None:
        assert "bot protection" in str(error)
        return

    expect(booking_page.shipping_options_heading).to_be_visible()
