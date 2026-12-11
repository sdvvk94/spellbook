"""
This module contains all logic and models to mutate
quantities in the database
"""

from typing import Literal
import duckdb as dd
from pydantic import BaseModel


class QuantityMutation(BaseModel):
    """Class that describes a quantity mutation that needs to take place

    table (Literal["inventory", "assignments"]): table in which to mutate the quantities
    keys (dict[str, str]): key-pair values of the key fields, such as `pk` or `card_key`
        and the value of the specific record that needs updating, such
        as {"pk": "<hash">", "card_key": "fdn-227"}
    quantity_mutation (int): quantity that needs to be added to the primary_field. 
        Can be negative, in which case it is removed.
    primary_field (str): field that will be changed by `quantity_mutation`
    dependent_field: field that will be changed in the opposite direction. Optional.
    """

    table: Literal["inventory", "assignments"]
    keys: dict[str, str]
    quantity_mutation: int
    primary_field: str
    dependent_field: str | None = None


def mutate_quantity(db: dd.DuckDBPyConnection, mutation: QuantityMutation):
    """Mutates quantity in the given table and
    inverts that quantity in a dependent field

    Args:
        db (DuckDBPyConnection): current Spellbook database
        mutation (QuantityMutation): mutation object to process

    """

    key_fields = ",".join(mutation.keys.keys())
    key_values = ",".join(f"'{v}'" for v in mutation.keys.values())

    value_fields = f",\n{mutation.primary_field}"
    value_fields += f",\n{mutation.dependent_field}" if mutation.dependent_field else ""

    filter_clause = " AND ".join(f"{k} = '{v}'" for k, v in mutation.keys.items())

    update_clause = f" {mutation.primary_field} = {mutation.primary_field} + {mutation.quantity_mutation}"
    update_clause += (
        f"\n,{mutation.dependent_field} = {mutation.dependent_field} + {mutation.quantity_mutation * -1}"
        if mutation.dependent_field
        else ""
    )

    try:
        statement = f"""
            SELECT
                {key_fields}
                {value_fields}
            FROM 
                {mutation.table}
            WHERE 
                {filter_clause}
            """
        res = db.execute(statement).to_arrow_table().to_pylist()
    except dd.CatalogException as e:
        print("! Table not found")
        print(e)
        return
    except dd.BinderException as e:
        print("! At least one field not found in table")
        print(e)
        return

    if not res and mutation.quantity_mutation < 1:
        print(
            f"! Mutation not performed\n{mutation}\nKey does not exist and cannot insert a negative quantity"
        )
        return

    if not res:
        try:
            statement = f"""
                INSERT INTO {mutation.table}
                ({key_fields}, {mutation.primary_field})
                VALUES
                ({key_values}, {mutation.quantity_mutation})
                """
            db.execute(statement)
        except dd.ConversionException:
            print("! Operation failed")
            print(mutation)
            print(statement)
            return

    else:  # pk exists, update needed
        if res[0][mutation.primary_field] + mutation.quantity_mutation < 0:
            print("Doing this would leave you with a negative primary field")
            return

        if (
            mutation.dependent_field
            and res[0][mutation.dependent_field] + mutation.quantity_mutation * -1 < 0
        ):
            print("Doing this would leave you with a negative dependent field")
            return

        db.execute(
            f"""
                UPDATE {mutation.table}
                SET {update_clause}
                WHERE {filter_clause}
            """
        )
