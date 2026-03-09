from __future__ import annotations

import pytest
from playwright.sync_api import expect

from config.settings import settings
from pages.booking_login_page import BookingLoginPage
from pages.booking_step1_page import BookingStep1Page
from pages.home_page import HomePage
from utils.test_data import get_scenario_entries


def _scenario_params() -> list[pytest.ParamSpec]:
    return [
        pytest.param(name, scenario, id=name)
        for name, scenario in get_scenario_entries(settings.selected_scenarios)
    ]


@pytest.mark.parametrize(("scenario_name", "scenario"), _scenario_params())
def test_booking_flow(page, scenario_name: str, scenario: dict) -> None:
    home_page = HomePage(page, settings.base_url)
    booking_page = BookingStep1Page(page, settings.base_url)
    login_page = BookingLoginPage(page)

    home_page.goto()
    home_page.start_quote(
        shipment_type=scenario["shipmentType"],
        origin=scenario["origin"],
        destination=scenario["destination"],
    )
    booking_page.assert_loaded()
    booking_page.dismiss_weather_warning_if_present()

    challenge_items = booking_page.get_challenge_items(scenario)
    booking_page.configure_items(challenge_items)
    booking_page.select_delivery_date(scenario["deliveryDate"])
    booking_page.select_shipping_method(scenario["serviceLevel"])

    booking_page.proceed_to_next_step()
    login_page.assert_loaded()
    login_page.assert_summary_matches_challenge(
        delivery_date=scenario["deliveryDate"],
        origin=scenario["origin"],
        destination=scenario["destination"],
        items=[
            login_page.build_summary_item_label(item["category"], size, index)
            for item in challenge_items
            for index, size in enumerate(item["sizes"], start=1)
        ],
    )


def test_requires_completed_fields_before_moving_to_traveler_details(page) -> None:
    home_page = HomePage(page, settings.base_url)

    home_page.goto()
    expect(home_page.get_started_button).to_be_disabled()
    expect(home_page.origin_field).to_be_visible()
