# Spellbook

Python CLI app for managing Magic: the Gathering collections in a DuckDB database

## Introduction

In August 2026, I got into playing Magic: The Gathering. I've been building out my collection, building decks and playing with friends ever since.
At the same time, I was looking for a side project around DuckDB: a lightweight, modern equivalent for SQLite with lots of interesting features, like reading directly from JSON and Parquet files and a modern SQL dialect.

Combining of all this, Spellbook was born. It is a Python CLI app that you can use to keep track of your Magic: The Gathering card collection and the decks you've built. The resulting DuckDB can be easily queried or exported to other formats for further analysis.

## Main components

### Dataset
Each day, Scryfall publishes [bulk data sets](https://scryfall.com/docs/api/bulk-data) of all MTG cards ever printed. Scryfall uses this bulk data as its main reference set. It creates a local copy of it in a DuckDB database, and uses that copy as a reference set for your own collection and decks. 

Whenever you want -- for example: when a new set releases -- you can update this reference data and track the new/updated cards in your inventory.

### Card keys

Scryfall uses the set code and the collector number of a card to identify each card ever printed. 

For example, the card Necromancer's Covenant from the set Commander 2015 has the set code `c15` and collector number `229`. You can see that in the URL: `https://scryfall.com/card/c15/229/necromancers-covenant`, and these two elements are also printed in the bottom left corner of a card. 

![c15-229](https://cards.scryfall.io/normal/front/3/5/3559d8f2-eed2-425f-b9de-a18ad6fddcb5.jpg?1783938059)

Combine these elements into a string separated by a hypen, and you get a __card key__: `c15-229`. A card key is quick to type and it is a unique and recognizable identifier; each printing of each card has one. This card key is used to track all cards in Spellbook.

### Inventory and assignments

Each Spellbook database has an _inventory_. Each card has an available quantity and an assigned quantity. A card enters Spellbook as available, and can then be assigned to any _assignment_ you define. This can be a deck, a storage box or binder, or a person you reserve a card for. 

## Delta files

Adding or removing cards from your inventory and assigning and deassigning cards from assignments is done through _delta files_. These are Markdown-inspired plain text files that can be read, on command, by Spellbook. In a delta file you can add card keys with quantities and optional assignments to add, remove or (de)assign cards.

Here is an example:
```markdown
## Example: Foundations Jumpstart cards  
j25-87  
j25-88  
j25-89  
j25-87,3 
j25-87,3|deck_black_white  
j25-87|deck_black_white  
j25-87,-4|deck_black_white
!set j25 
88
87,2
!set
j25-667,100
```
You can use Markdown headers as comments. Using the full card key without any quantities will add one of this card to the available quantity in your inventory.

Adding a comma and a whole number will add or remove that much from your available quantity. This number can be positive or negative.

If you add a pipe (`|`) followed by a string it will assign that card to or deassign that card from an assignment; in this case a black and white deck. 

You can use a _set command_ as a shortcut. In this case we set the set code for Foundations Jumpstart, `j25` as the default set to use from that point onwards, and we don't have to type it out every time. Use `!set` without a set code to reset this, or set another default set. 

Spellbook will keep track of your stock levels at all times and make sure you do not add, remove or (de)assign cards you do not have enough of. 

Personally, I have large delta files with stocktakes and delta files with the assignments that I track using Git. With this, I can recreate my database at any point. 

## Usage

_More detailed setup instructions will be put here later_

The following external dependencies need to be installed through pip:
- `duckdb`
- `jinja2`
- `prompt_toolkit`
- `pydantic`

The commands below assume you have cloned the code and started Spellbook in your terminal using 
<code>$ python cli.py</code>

---
```
spellbook> create collection.db
```
Spellbook fetches the latest data set from Scryfall, and creates a new Spellbook database `collection.db` in the current directory. If the database already exists, nothing will happen. 

---
```
spellbook> open collection.db
```
Spellbook opens the database `collection.db` in the current directory. If all goes well, all commands you enter from that point will affect this database. 

---
```
spellbook> delta collection/stocktake_reality_fracture.md
```
Spellbook opens the delta file `collection/stocktake_reality_fracture.md` and processes it. If there is any issue, it will report the issue and no changes will be written to your database. If not, your collection and/or assignments will be updated.

---
```
spellbook> export {archidekt|html}
```
Spellbook will export your inventory to either Archidekt csv or HTML grid in the `folder` output in your current working directory. 
_Note_: this functionality will be further refined and expanded later.

---
```
spellbook> update collection.db
```
Spellbook fetches the latest data set from Scryfall and updates the reference data.

---
```
spellbook> close
```
Spellbook closes the currently open database.

---
```
spellbook> exit
```
Spellbook closes the currently open database and exits.

## Resources and acknowledgements

- [Magic: The Gathering](https://magic.wizards.com/en): the game!  
- [Wizards of the Coast](https://company.wizards.com/en): the makers of Magic: The Gathering. Portions of Spellbook are unofficial Fan Content permitted under the Wizards of the Coast Fan Content Policy. Scryfall is not produced by or endorsed by Wizards of the Coast.
- [DuckDB](https://duckdb.org/): used in this project to manage all the data operations  
- [Scryfall](https://scryfall.com): the leading online resource on all Magic: the Gathering cards and the main data source for Spellbook  
- [Archidekt](https://archidekt.com): a widely used online deck building tool that Spellbook exports can be imported to for deck brewing.


