# CONVENTIONS.md — pocket-scraper

## Language & Style

- **Python 3.10+** with `from __future__ import annotations` for forward reference support
- **PEP 8** naming: `snake_case` for variables/functions, `UPPER_CASE` for module-level constants/regexes
- **Private helpers** prefixed with `_` (e.g., `_parse_chase_sentence`, `_normalize_key`, `_ALIAS_MAP`)
- **Module-level docstrings** on all files describing purpose in one paragraph
- **Function docstrings** on public functions only; private helpers are undocumented

## Naming Conventions

| Item | Convention | Example |
|------|-----------|---------|
| Regex constants | `_UPPER_RE` prefix | `_CHASE_MULTIPLIER_RE`, `_AMEX_HIDDEN_RE` |
| Parser functions | `parse_<issuer>` | `parse_chase`, `parse_amex` |
| Private helpers | `_verb_noun` | `_parse_chase_sentence`, `_normalize_category` |
| Global state | `_UPPER_CASE` | `_ALIAS_MAP`, `_CANONICAL` |
| Entry points | `main()` | `main.py::main()` |

## Imports

- Standard library first, then third-party, then local (PEP 8 order)
- Local modules imported after `sys.path.insert(0, ...)` with `# noqa: E402` suppression
- `from __future__ import annotations` always at top

## Patterns

### Parser pattern
Each issuer parser takes a `BeautifulSoup` object and returns `list[tuple[float, str, str | None]]`:
```python
def parse_<issuer>(soup: BeautifulSoup) -> list[tuple[float, str, str | None]]:
    # (multiplier, raw_category, caveat_or_none)
```

### Registry pattern
Parsers registered in module-level dicts for dispatch by issuer string:
```python
PARSERS = {"chase": parse_chase, "amex": parse_amex}
WAIT_SELECTORS = {"chase": "div.product-hero-card-point", ...}
```

### Global state with init function
`normalizer.py` uses module globals initialized by an explicit `load_aliases()` call:
```python
_ALIAS_MAP: dict[str, str] = {}
def load_aliases(path: Path = _DEFAULT_CONFIG) -> None:
    global _ALIAS_MAP, _CANONICAL
    ...
```

### CSS class matching
Amex uses substring matching for CSS module class names (which change on deploy):
```python
soup.find_all("li", class_=lambda c: c and any("_listItem_" in cls for cls in c))
```

## Error Handling

- **Logging over exceptions**: warnings logged via `log.warning(...)`, execution continues
- **Graceful skip**: unrecognized issuers and unparseable cards log and return `0`
- **Top-level try/except**: `scrape_card()` wrapped in `try/except Exception` in main loop
- **No custom exceptions**: standard Python exceptions only

## Type Hints

- All public function signatures fully annotated
- Return type `str | None` used for optional strings (Python 3.10+ union syntax)
- Tuple types spelled out: `tuple[float, str, str | None]`

## Configuration

- Card list in `cards.yaml` (YAML, human-editable)
- Category aliases in `categories.yaml` (YAML, loaded at runtime)
- No environment variables or `.env` files used
