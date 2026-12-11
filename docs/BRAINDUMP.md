# Braindump

Document to catch everything that might need to be done or thought about in this project.

## Principles 

### Database operations

- Always use `db.execute()` to run queries.
- Always use parameterized queries, not f-strings.
- If a `db.execute()` call contains only one SQL statement, no semicolon is required.
- If a `db.execute()` call contains multiple SQL statements, semicolons separating them is not indented and lives at the top level. The final statement does not get a semicolon.
- If the output of `db.execute()` is needed for further processing, the output is always fetched using `to_arrow_table().to_pylist()` to get native Python objects.

## To do
- Documentation of table layout
- Documentation for users and developers
- Storage locations?
- More elaborate export options:
    - lists
    - tables
    - sorting options
    - assignments

## Philosophical

- Library/package or standalone?
