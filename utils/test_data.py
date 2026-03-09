from __future__ import annotations


SCENARIOS = {
    "challenge": {
        "shipmentType": "One-way",
        "origin": "1234 Main Street, Los Angeles, CA, USA",
        "destination": "4321 Main St, Miami Lakes, FL, USA",
        "itemType": "Golf Bag (Standard)",
        "itemCategory": "Golf Bags",
        "itemSize": "Standard",
        "items": [
            {
                "category": "Golf Bags",
                "quantity": 1,
                "sizes": ["Standard"],
            }
        ],
        "serviceLevel": "Ground",
        "deliveryDate": "Wednesday, April 8, 2026",
    },
    "two_golf_bags_ground": {
        "shipmentType": "One-way",
        "origin": "1234 Main Street, Los Angeles, CA, USA",
        "destination": "4321 Main St, Miami Lakes, FL, USA",
        "items": [
            {
                "category": "Golf Bags",
                "quantity": 2,
                "sizes": ["Standard", "Staff/XL"],
            }
        ],
        "serviceLevel": "Ground",
        "deliveryDate": "Wednesday, April 8, 2026",
    },
    "golf_and_luggage_ground": {
        "shipmentType": "One-way",
        "origin": "1234 Main Street, Los Angeles, CA, USA",
        "destination": "4321 Main St, Miami Lakes, FL, USA",
        "items": [
            {
                "category": "Golf Bags",
                "quantity": 1,
                "sizes": ["Standard"],
            },
            {
                "category": "Luggage",
                "quantity": 1,
                "sizes": ["Checked"],
            },
        ],
        "serviceLevel": "Ground",
        "deliveryDate": "Wednesday, April 8, 2026",
    },
    "two_luggage_second_day": {
        "shipmentType": "One-way",
        "origin": "1234 Main Street, Los Angeles, CA, USA",
        "destination": "4321 Main St, Miami Lakes, FL, USA",
        "items": [
            {
                "category": "Luggage",
                "quantity": 2,
                "sizes": ["Carry On", "Oversized"],
            }
        ],
        "serviceLevel": "Second Day Express",
        "deliveryDate": "Wednesday, April 8, 2026",
    },
}


def get_scenario_entries(selected_names: list[str] | None = None) -> list[tuple[str, dict]]:
    requested_names = [name for name in (selected_names or []) if name]
    if not requested_names:
        return list(SCENARIOS.items())

    entries = []
    for name in requested_names:
        scenario = SCENARIOS.get(name)
        if scenario is None:
            raise ValueError(f"Unknown scenario: {name}")
        entries.append((name, scenario))
    return entries
