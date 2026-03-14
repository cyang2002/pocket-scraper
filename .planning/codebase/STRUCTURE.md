# STRUCTURE.md — pocket-scraper

## Directory Layout

```
pocket-scraper/
├── main.py               # Entry point — scrape + normalize + store
├── normalizer.py         # Category alias resolution
├── db.py                 # SQLite read/write layer
├── cards.yaml            # Card definitions (id, issuer, url, name)
├── categories.yaml       # Canonical categories + aliases
├── requirements.txt      # Python dependencies
├── pytest.ini            # Test configuration
│
├── tests/
│   ├── __init__.py
│   ├── test_normalizer.py  # Unit tests for normalizer.py
│   └── test_db.py          # Integration tests for db.py
│
├── data/                 # Runtime output (gitignored)
│   └── cardoptimizer.db  # SQLite database (created on first run)
│
├── html_dumps/           # Dev/research snapshots (untracked)
│   ├── analysis.md       # Notes from HTML analysis
│   ├── citi.html
│   ├── capitalone.html
│   ├── discover.html
│   ├── wellsfargo.html
│   ├── usbank.html
│   └── barclays.html
│
├── seed_amex.py          # One-off Amex seed script (dev tool, untracked)
├── analyze_html.py       # HTML structure analysis helper (untracked)
├── dump_html.py          # Save rendered HTML to disk helper (untracked)
├── diag_issuers.py       # Diagnostic script for issuer HTML (untracked)
│
└── .planning/            # GSD planning docs
    └── codebase/         # Codebase map documents
```

## Key File Locations

| Purpose | File |
|---------|------|
| Main entry point | `main.py::main()` |
| Issuer parsers | `main.py::parse_chase()`, `main.py::parse_amex()` |
| Parser registry | `main.py::PARSERS` dict |
| JS-render wait selectors | `main.py::WAIT_SELECTORS` dict |
| Category normalization | `normalizer.py::normalize()` |
| Alias data | `categories.yaml` |
| Card definitions | `cards.yaml` |
| DB schema + upsert | `db.py` |
| Default DB path | `db.py::DB_PATH` |

## Naming Conventions

**Files**: lowercase, single-word or underscore-separated (`normalizer.py`, `test_db.py`)

**Functions**:
- Public: `verb_noun` (`parse_chase`, `normalize`, `upsert_earn_rate`)
- Private: `_verb_noun` (`_parse_chase_sentence`, `_normalize_key`, `_normalize_category`)

**Variables**:
- Module globals (mutable state): `_UPPER_CASE` (`_ALIAS_MAP`, `_CANONICAL`)
- Regex constants: `_NAME_RE` suffix (`_CHASE_MULTIPLIER_RE`, `_AMEX_HIDDEN_RE`)
- Local variables: `snake_case`

## Where to Add New Code

**New issuer parser:**
1. Add `parse_<issuer>(soup) -> list[tuple[float, str, str | None]]` to `main.py`
2. Register in `PARSERS` dict: `"issuer_key": parse_<issuer>`
3. Add wait selector to `WAIT_SELECTORS` dict

**New card:**
1. Add entry to `cards.yaml` with `id`, `issuer`, `url`, `name`

**New category:**
1. Add to `canonical` list in `categories.yaml`
2. Add aliases under that canonical name in `categories.yaml`

**New DB operation:**
1. Add function to `db.py`, use `get_conn()` context manager

**New tests:**
1. Unit tests → `tests/test_<module>.py`
2. Use `tmp_path` fixture for DB tests
3. Use real `categories.yaml` for normalizer tests (no mocking)
