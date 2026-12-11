"""
Module that processes "delta files": Markdown 
files of cards to add to or remove from a 
Spellbook inventory, or to assign them to 
or deassign them from an assignment.
"""

import re
from hashlib import sha256
import duckdb as dd
from pydantic import BaseModel
from spellbook.mutate_quantity import mutate_quantity, QuantityMutation


class DeltaFileStatistics(BaseModel):
    """Simple class to get some nice looking
    statistics after loading a delta file
    """

    set_commands: int = 0
    comments: int = 0
    mutations: dict = {}


def create_mutation_from_line(
    raw_line: str, default_set_code: str
) -> list[QuantityMutation] | None:
    """Creates a list of QuantityMutation from a
    line read from a delta file

    Args
        raw_line (str): the line as read from the file

    Returns
        list[QuantityMutation] | None: a list of mutations that can be
        fed into mutate_quantity.mutate_quantity() or None
    """
    line = re.split(r"[|]", raw_line[0])

    if len(line) == 1:  # no assignment:
        line = re.split(r"[,]", raw_line[0])

        mutation = QuantityMutation(
            table="inventory",
            keys={
                "card_key": ("" if default_set_code is None else default_set_code + "-")
                + line[0],
                "pk": sha256(
                    (
                        ("" if default_set_code is None else default_set_code + "-")
                        + line[0]
                    ).encode("utf-8")
                ).hexdigest(),
            },
            quantity_mutation=1 if len(line) == 1 else int(line[1]),
            primary_field="available_quantity",
        )
        return [mutation]

    if len(line) == 2:  # assignment
        card = re.split(r"[,]", line[0])
        assignment = line[1]

        mutations = []

        mutations += [
            QuantityMutation(
                table="assignments",
                keys={
                    "card_key": (
                        "" if default_set_code is None else default_set_code + "-"
                    )
                    + card[0],
                    "assignment": assignment,
                },
                quantity_mutation=1 if len(card) == 1 else int(card[1]),
                primary_field="quantity",
            )
        ]

        mutations += [
            QuantityMutation(
                table="inventory",
                keys={
                    "card_key": (
                        "" if default_set_code is None else default_set_code + "-"
                    )
                    + card[0],
                    "pk": sha256(
                        (
                            ("" if default_set_code is None else default_set_code + "-")
                            + card[0]
                        ).encode("utf-8")
                    ).hexdigest(),
                },
                quantity_mutation=1 if len(card) == 1 else int(card[1]),
                primary_field="assigned_quantity",
                dependent_field="available_quantity",
            )
        ]
        return mutations

    return None


def read_delta_file(
    db: dd.DuckDBPyConnection, file_path: str
) -> DeltaFileStatistics | None:
    """Function that reads and processes a delta file
    with stock mutations.
    """
    try:
        delta_file = open(file_path, "r", encoding="utf-8")
    except FileNotFoundError:
        print(f"! File {file_path} could not be found. Try again.")
        return None

    print(". Started processing delta file...")

    statistics = DeltaFileStatistics()
    default_set_code = None
    mutations_to_perform = []

    for line in delta_file:
        clean_line = line.strip().split()

        # Empty or comment line
        if (
            len(clean_line) == 0
            or len(clean_line) >= 1
            and clean_line[0].startswith("#")
        ):
            statistics.comments += 1
            continue

        # !set command line
        if clean_line[0] == "!set":
            statistics.set_commands += 1
            if len(clean_line) == 2:
                default_set_code = clean_line[1]
                continue
            if len(clean_line) == 1:
                default_set_code = None
                continue
            print(f"! Processing halted: invalid !set command {clean_line}")
            print(
                "! No changes to the database were made yet, amend the file and try again."
            )
            return None

        # all other lines
        mutations_to_perform += create_mutation_from_line(
            clean_line, default_set_code=default_set_code
        )

    card_keys_to_check = {
        mutation.keys["card_key"] for mutation in mutations_to_perform
    }
    for card_key in card_keys_to_check:

        res = (
            db.execute(
                "SELECT card_key FROM cards WHERE card_key = ?",
                [card_key],
            )
            .to_arrow_table()
            .to_pylist()
        )

        if not res:
            print(
                f"! Processing halted: card_key {card_key} does not exist in reference data."
            )
            print(
                "! No changes to the database were made yet, amend the file and try again."
            )
            return None

    print(". Updating database...")

    # ROADMAP: make this a transaction with rollback on error
    for mutation in mutations_to_perform:
        mutate_quantity(db=db, mutation=mutation)
        if mutation.table in statistics.mutations:
            statistics.mutations[mutation.table] += 1
        else:
            statistics.mutations[mutation.table] = 1

    return statistics
