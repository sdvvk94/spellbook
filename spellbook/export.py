"""
This module contains all export functionality
to different file formats. The functions directly 
output to hard coded file paths. 
"""

from dataclasses import dataclass
import duckdb as dd


@dataclass
class Card:
    """Represent a Card for HTML exporting purposes"""

    name: str
    card_key: str
    mana_cost: str
    type_line: str
    oracle_text: str
    scryfall_uri: str
    rarity: str
    power: str = ""
    toughness: str = ""
    face_number: str = ""
    total_quantity: int = "-"

    @classmethod
    def from_dict(cls, data: dict):
        """Construct a Card instance from a dictionary.

        Args:
            data (dict): incoming dict from db.execute().to_arrow_table().to_pylist()

        Returns:
            Card object
        """
        return cls(
            name=data.get("name", None),
            card_key=data.get("card_key", "-"),
            mana_cost=data.get("mana_cost", "-"),
            type_line=data.get("type_line", "-"),
            oracle_text=data.get("oracle_text", "-"),
            scryfall_uri=data.get("scryfall_uri", "https://scryfall.com"),
            power=data.get("power", "-"),
            toughness=data.get("toughness", "-"),
            face_number=data.get("face_number", ""),
            total_quantity=data.get("available_quantity")
            + data.get("assigned_quantity"),
            rarity={"common": "C", "uncommon": "U", "rare": "R", "mythic": "M"}.get(
                data["rarity"]
            ),
        )

    # ROADMAP: the HTML template should move to Jinja
    def to_div(self) -> str:
        """Returns the fully formatted HTML string for this specific card."""

        # Safely format Power/Toughness only if they exist
        if self.power and self.toughness:
            pt_string = f"{self.power}/{self.toughness}"
        else:
            pt_string = ""

        return f"""
        <div style="display: flex; flex-direction: column; border: 2px solid #222; border-radius: 12px; width: 350px; padding: 15px; font-family: 'Helvetica Neue', Helvetica, sans-serif; box-sizing: border-box;">
            <div style="display: flex; justify-content: space-between; align-items: baseline; font-weight: bold; font-size: 1.1em;">
                <span>{self.name}{" <code>Q:" + str(self.total_quantity) + "</code>" if self.total_quantity > 1 else ""}</i></span>
                <span>{self.mana_cost}</span>
            </div>
            <hr style="border: 0; border-top: 1px solid #777; margin: 10px 0;">
            <div style="font-weight: bold; font-style: italic; margin-bottom: 8px; font-size: 0.95em;">
                {self.type_line}
            </div>
            <div style="flex-grow: 1; font-size: 0.9em; line-height: 1.4;">
                {self.oracle_text.replace("\n", "<br />")}
            </div>
            <hr style="border: 0; border-top: 1px solid #777; margin: 10px 0;">
            <div style="display: flex; justify-content: space-between; font-weight: bold; font-size: 1.1em;">
                <span><i>{self.rarity}</i> <a href="{self.scryfall_uri}">{self.card_key}{':' + str(self.face_number) if self.face_number else ""} </a></span>
                <span>{pt_string}</span>
            </div>
        </div>
        """


def html_grid(db: dd.DuckDBPyConnection):
    """Writes the current inventory to output/inventory.html.

    Args
        db (dd.DuckDBPyConnection or None): connection to the
            current Spellbook database or None

    Returns
        NULL
    """
    res = (
        db.execute(
            """
        SELECT
            c.pk,
            c.name,
            i.available_quantity,
            i.assigned_quantity,
            c.card_key,
            c.keywords,
            c.rarity,
            c.scryfall_uri,
            cf.face_name,
            cf.toughness,
            cf.power,
            cf.mana_cost,
            cf.type_line,
            cf.oracle_text,
            cf.face_number
        FROM
            cards c
            
            INNER JOIN inventory i 
            ON c.pk = i.pk AND (available_quantity > 0 OR assigned_quantity > 0)                        

            LEFT JOIN card_faces cf 
            ON c.pk = cf.pk
        ORDER BY
            c.set_code,
            c.collector_number ASC,
            face_number ASC
        """
        )
        .to_arrow_table()
        .to_pylist()
    )

    cards = [Card.from_dict(c) for c in res]

    # ROADMAP: the HTML template should move to Jinja
    grid = "<html><head>"
    grid += '<meta charset="UTF-8">'
    grid += """
    <style>
  /* Base dark mode for the document */
  body {
    background-color: #121212 !important;
    color: #e0e0e0 !important;
  }

  /* Overriding the inline backgrounds and borders on the card containers */
  div {
    background-color: #1e1e1e !important;
    border-color: #444 !important;
    color: #e0e0e0 !important;
  }

  /* Ensuring all spans switch to light text */
  span {
    color: #e0e0e0 !important;
  }

  /* Softening the hardcoded horizontal rules */
  hr {
    border-top-color: #444 !important;
  }

  /* Adapting links for dark mode contrast */
  a {
    color: #90caf9 !important;
  }

  a:hover {
    color: #e3f2fd !important;
  }
    </style>"""
    grid += "</head><body>\n"
    grid += '<div style="display: flex; flex-wrap: wrap; gap: 20px; justify-content: flex-start; padding: 20px;">\n'

    for card in cards:
        grid += card.to_div()

    grid += "</div>"
    grid += "</body>"

    with open("output/inventory.html", "w", encoding="utf-8") as f:
        f.write(grid)


def archidekt(db: dd.DuckDBPyConnection) -> None:
    """Exports the full inventory as a CSV that can be read in Archidekt,
    using Scryfall ID based on `id` and Quantity based on `total_quantity`

    Args:
        db (dd.DuckDBPyConnection or None): connection to the
            current Spellbook database or None

    Returns:
        NULL
    """
    res = (
        db.execute(
            """
        SELECT 
            c.id, 
            i.available_quantity + i.assigned_quantity AS total_quantity 
        FROM inventory i 
        
        INNER JOIN cards c
        ON i.pk = c.pk        
        """
        )
        .to_arrow_table()
        .to_pylist()
    )

    with open("output/archidekt.csv", "w", encoding="utf-8") as archidekt_file:
        archidekt_file.write("Scryfall ID,Quantity\n")

        for r in res:
            archidekt_file.write(f"{r["id"]},{r["total_quantity"]}\n")
