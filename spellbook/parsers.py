"""
This module contains parsers/converters for the specific
string formats that Scryfall uses, e.g. mana cost
"""

import re


def convert_card_input_to_card_keys(s: str) -> list[str]:
    """Convert a long string of (possible) card keys to a list of card keys.

    Centralized spot for the sanitation and formatting of the card keys.
    Note: this function does not check if the card keys are actually valid.

    "fdn- 227, fdn-521, FDN-009"
    ▼
    "fdn-227,fdn-521,FDN-009"
    ▼
    "fdn-227,fdn-521,fdn-009"
    ▼
    "fdn-227,fdn-521,fdn-9"
    ▼
    ["fdn-227","fdn-521","fdn-9"]

    Args:
        s (str): the long and possibly messy input string containing one or more card keys

    Returns:
        list[str]: a list of sanitized card keys ready for use.
    """

    s = (
        s.replace(" ", "")
        .replace("\t", "")
        .replace("\r\n", "")
        .replace("\n", "")
        .lower()
    )

    if not re.match(r"^[a-z0-9]+-[0-9]+(?:,[a-z0-9]+-[0-9]+)*$", s):
        raise ValueError(
            f"! Input {s} not valid: needs a comma separated str of <set>-<collector number>"
        )

    raw_cards = s.split(",")
    cards = []
    for card in raw_cards:
        set_code = card.split("-")[0]

        collector_number = card.split("-")[1]
        collector_number = collector_number.lstrip("0")
        if collector_number == "":
            raise ValueError(
                f"! Input not valid: collector number of entered card has only zeroes: {card}"
            )

        cards += [f"{set_code}-{collector_number}"]

    return cards


#####
# Mana cost (string) functions
#####
def get_mana_cost_from_mana_cost_string(mana_cost_string: str) -> int:
    """Convert mana_cost string of a Scryfall card object to mana cost.

    The string is first cleaned up somewhat as below:
    {1}{G/W}{G/W}{G/W}
    ▼
    {1}|{G/W}|{G/W}|{G/W}
    ▼
    1|G/W|G/W|G/W
    ▼
    1|GW|GW|GW
    ▼
    ["1", "GW", "GW", "GW"]

    Args:
        mana_cost_string (str): mana cost string as returned by Scryfall

    Returns:
        int: converted mana cost (CMC)
    """
    mana_cost = 0
    if mana_cost_string == "":
        return mana_cost

    sep = "|"
    mana_cost_string = (
        mana_cost_string.replace("}{", f"}}{sep}{{")
        .replace("{", "")
        .replace("}", "")
        .replace("/", "")
    )

    for mc in mana_cost_string.split(sep):
        if mc.isnumeric():  # "3"
            mana_cost += int(mc)
        elif mc.isalpha():  # "G", "GW", etc.
            mana_cost += 1
        elif mc.isalnum():  # "2U", "2R"
            mana_cost += int("".join(char for char in mc if char.isdigit()))
        else:
            raise ValueError("! Something went wrong:", mana_cost_string, mc)

    return mana_cost
