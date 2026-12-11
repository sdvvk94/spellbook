"""
This module contains the API handling for the Scryfall API
"""

import requests

SKRYFALL_BULK_DATA_ENDPOINT = "https://api.scryfall.com/bulk-data"
DEFAULT_SET_TO_FETCH = "default_cards"


def get_latest_bulk_set_uri(set_type: str = DEFAULT_SET_TO_FETCH) -> str | None:
    """Gets the URl for the latest reference data set from Scryfall.

    Args:
        set_type (str, default DEFAULT_SET_TO_FETCH): data set that should be downloaded.
            Options include "default_cards", "all_cards", and others.
            Only "default_cards" has been tested and validated.
    Returns:
        str | None: URI to latest dataset | None
    """
    headers = {"User-Agent": "Spellbook", "Accept": "application/json"}

    response = requests.get(SKRYFALL_BULK_DATA_ENDPOINT, headers=headers, timeout=10)

    if not response.ok:
        response.raise_for_status()

    bulk_objects = response.json()["data"]

    for obj in bulk_objects:
        if obj["type"] == set_type:
            return obj["jsonl_download_uri"]

    return None
