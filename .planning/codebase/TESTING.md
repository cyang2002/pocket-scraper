# TESTING.md — pocket-scraper

## Framework

- **pytest** — `pytest.ini` configures `testpaths = tests` and `asyncio_mode = auto`
- No async tests currently; `asyncio_mode = auto` is pre-configured for future use
- No mocking library in use; tests use real files and temp SQLite databases

## Test Structure

```
tests/
  __init__.py
  test_normalizer.py   # Unit tests for normalizer.py
  test_db.py           # Integration tests for db.py
```

## Test Files

### `test_normalizer.py`
- **Scope**: Unit tests for `normalize()` and `load_aliases()`
- **Fixture**: `autouse=True` fixture calls `load_aliases()` before each test using the real `categories.yaml`
- **Coverage**: Alias resolution, direct canonical match, normalization rules (case, spaces, hyphens), unmapped returns `None`, all 12 canonical categories defined
- **14 tests** total

### `test_db.py`
- **Scope**: Integration tests for `ensure_schema()`, `upsert_earn_rate()`, `get_conn()`
- **Fixture**: `tmp_db` uses `tmp_path` pytest fixture to create an isolated temp-file SQLite DB per test
- **Why temp-file not `:memory:`**: WAL mode requires a real file path
- **Coverage**: Insert new row, upsert (no duplicate), `last_verified` set and updated, WAL mode enabled, multiple categories per card
- **6 tests** total

## Running Tests

```bash
pytest                   # run all tests
pytest -v                # verbose output
pytest tests/test_db.py  # specific file
```

## Mocking Strategy

- **No mocks** — tests use real `categories.yaml` and real SQLite files
- DB tests use `tmp_path` for isolation (each test gets a fresh DB)
- No HTML fixture files exist; parsers (`parse_chase`, `parse_amex`) have **zero test coverage**

## Coverage Gaps

- `parse_chase()` and `parse_amex()` — no tests
- `scrape_card()` end-to-end — no test
- `fetch_html()` — no test (requires Playwright/network)
- `_normalize_category()` — no test (thin wrapper, but untested)
- `main.py` CLI — no test

## Conventions

- Test function names: `test_<what>_<condition>` (e.g., `test_upsert_updates_existing_row`)
- One assertion concept per test; some tests have multiple `assert` statements for the same concept
- No `@pytest.mark` usage currently
- No parametrize usage; cases written as separate functions
