# Roadmap

Below are all the things I want to implement at some point in no particular order.

- Use Jinja templates for the HTML exports  
- More useful exports: full overview of inventory and assignments
- Archidekt exports should be more customizable
- Export paths should not be hardcoded  
- Even if a delta file is syntactically sound, during the actual database operations you may run out of stock. The quantity mutations should be performed as a transaction that rolls back if any error occurs. 
- A quantity mutation log in which the delta file comments/headers are logged.
- Refinements to the CLI: the currently opened database should be visible in the prompt. 
- More data! So far I've been quite selective in which data is fetched from Scryfall, but we could easily expand that if needed.