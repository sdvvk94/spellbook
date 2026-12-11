"""
Module that handles all database operations, such as initializing tables,
fetching reference data, updating reference data, and checking the integrity
of the database. 
"""

import duckdb as dd
import jinja2
from spellbook.scryfall import get_latest_bulk_set_uri
from spellbook.parsers import get_mana_cost_from_mana_cost_string


def _is_database_empty(db: dd.DuckDBPyConnection) -> bool:
    """Checks to see if the database is empty

    Args
        db (dd.DuckDBPyConnection): connection to the current DuckDB/Spellbook database

    Returns
        bool: True if empty, False if not empty
    """
    available_tables = db.execute(
        "SELECT table_name FROM information_schema.tables"
    ).fetchall()

    return available_tables == []


def update_reference_data(db: dd.DuckDBPyConnection) -> dd.DuckDBPyConnection:
    """Gets the latest reference data from Scryfall and UPSERTs it into `cards` and `card_faces`

    Args
        db (dd.DuckDBPyConnection): connection to the current Spellbook database

    Returns
        dd.DuckDBPyConnection | None: connection to Spellbook database or None if not valid
    """
    url = get_latest_bulk_set_uri("default_cards")
    print(f". Loading from {url}")

    update_reference_data_template = jinja2.Environment(
        loader=jinja2.FileSystemLoader("spellbook/templates/")
    ).get_template("update.jinja")

    db.execute(update_reference_data_template.render({"url": url}))

    return db


def create_database(file_name: str) -> None:
    """Creates a Spellbook database in an empty DuckDB
    To use the new database, use `open`

    Args
        file_name (str): name of the database file

    Returns
        None
    """
    db = dd.connect(file_name)
    db.create_function("convert_to_cmc", get_mana_cost_from_mana_cost_string)

    if not _is_database_empty(db):
        print(f"! Database {file_name} is not empty, ", end="")

    create_table_statements = jinja2.Environment(
        loader=jinja2.FileSystemLoader("spellbook/templates/")
    ).get_template("tables.jinja")

    db.execute(create_table_statements.render())
    update_reference_data(db=db)
    db.commit()


def open_database(file_name: str) -> dd.DuckDBPyConnection | None:
    """Opens a Spellbook database from file

    When opening, the integrity/completeness of the database is checked. Returns None if
    database is not a Spellbook database.

    Args
        file_name (str): name of the database file

    Returns
        dd.DuckDBPyConnection: connection to the current DuckDB/Spellbook database
    """
    db = dd.connect(file_name)
    db.create_function("convert_to_cmc", get_mana_cost_from_mana_cost_string)

    return db
