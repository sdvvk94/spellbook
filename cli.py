"""
This module is the entry point for the Scryfall CLI. 
"""

import duckdb as dd
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory

from spellbook import database
from spellbook import deltafile
from spellbook import export


def run_command(
    parts: list[str], db: dd.DuckDBPyConnection | None
) -> dd.DuckDBPyConnection | None:
    """Routes the parts to the right database operation functions.

    Args:
        parts (list[str]): the CLI command split into multiple elements,
            e.g. ['delta', 'collection/testj25.md']
        db (dd.DuckDBPyConnection or None): connection to the
            current Spellbook database or None

    Returns:
        dd.DuckDBPyConnection: connection to Spellbook database or None if no database is open
    """
    # Commands that can be used when a Spellbook database is open
    if db:
        match parts:
            case ["close"]:
                db.close()
                print(". Database closed")
                return None

            case ["delta", *args] if len(args) == 1:
                print(deltafile.read_delta_file(db, args[0]))
                print(f". File {args[0]} processed")

            case ["export", *args] if len(args) == 1:
                if args[0] == "archidekt":
                    export.archidekt(db)
                    print(". Archidekt export completed.")
                elif args[0] == "html":
                    export.html_grid(db)
                    print(". HTML export completed.")

            case ["update"]:
                database.update_reference_data(db)
                print(". Reference data updated.")

    # Commands that can be used when a Spellbook database is NOT open
    elif not db:
        match parts:
            case ["open", db_name] if db_name:
                db = database.open_database(db_name)
                if db:
                    print(f". Database {db_name} opened.")

    # Commands that can be used whenever
    match parts:
        case ["create", db_name] if db_name:
            database.create_database(db_name)
            print(
                f". Database {db_name} created. Use `open {db_name}` to open and use it."
            )

    return db


def main():
    """Routes input as split into parts to the right database operation functions.

    Args:
        NULL

    Returns:
        NULL
    """
    db = None

    session = PromptSession(history=FileHistory(".spellbook_history"))
    print("Welcome to Spellbook!")

    while True:
        try:
            command = session.prompt("spellbook> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("Use 'exit' to exit or 'close' to close the current database")
            continue

        parts = [c.lower().strip() for c in command.split()]

        if parts == []:
            continue

        if parts[0] == "exit":
            if db:
                db.close()
            return

        db = run_command(parts, db)


if __name__ == "__main__":
    main()
