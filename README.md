# pocket-scraper

Extracts credit card earn rates from issuer websites and stores them in SQLite. Uses Claude Haiku + crawl4ai for LLM-powered extraction. Falls back to hardcoded seed scripts for issuers that block headless browsers (Amex).

## Setup

```bash
pip install -r requirements.txt
crawl4ai-setup
export ANTHROPIC_API_KEY=sk-...
```

## Usage

```bash
# Extract earn rates for all cards in cards.yaml
python3 main.py

# Verbose output
python3 main.py --verbose

# Custom DB path (e.g. point at another service's database)
python3 main.py --db /path/to/cardoptimizer.db
```

Results are written to `data/cardoptimizer.db` by default.

## Adding a Card

1. Get the card's ID from the upstream API:
   ```bash
   curl -s "localhost:8080/api/cards?issuer=CHASE" | python3 -m json.tool
   ```

2. Add an entry to `cards.yaml`:
   ```yaml
   - id: "<32-char-hex-id>"
     name: Card Name
     issuer: chase
     url: https://issuer.com/card-page
   ```

3. Run `python3 main.py` — the LLM handles extraction automatically.

If the issuer blocks crawl4ai, create a `seeds/seed_{issuer}.py` following the pattern in `seeds/seed_amex.py`.

## Canonical Categories

All earn rates are normalized to one of 12 categories:

`dining` · `travel` · `groceries` · `gas` · `streaming` · `drugstore` · `entertainment` · `online_shopping` · `transit` · `home_improvement` · `business` · `other`

Aliases are managed in `categories.yaml`.

## Database Schema

```sql
earn_rates (
    card_id       TEXT,
    category      TEXT,
    multiplier    REAL,
    is_rotating   INTEGER,  -- 1 if category rotates quarterly
    caveats       TEXT,     -- spending caps, restrictions
    last_verified TEXT,     -- ISO-8601 UTC timestamp
    UNIQUE (card_id, category)
)
```

## Project Structure

```
main.py               # Entry point — orchestrates extraction pipeline
llm_extractor.py      # crawl4ai fetch + Claude Haiku extraction
normalizer.py         # Maps raw category strings to canonical values
db.py                 # SQLite layer
cards.yaml            # Cards to extract (add new cards here)
categories.yaml       # Canonical categories and issuer-specific aliases
seeds/
  seed_amex.py        # Hardcoded Amex rates (blocks headless browsers)
  seed_usbank.py      # Hardcoded US Bank rates (pending real card ID)
  seed_bilt.py        # Hardcoded Bilt rates (pending real card ID)
find_unknown_categories.py  # Dev tool: find unmapped category strings
tests/                # pytest suite
```
