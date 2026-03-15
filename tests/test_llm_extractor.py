"""Unit test stubs for llm_extractor.py — RED phase (llm_extractor.py does not exist yet)."""
import logging
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import llm_extractor
from db import ensure_schema, get_conn

ROOT = Path(__file__).parent.parent


@pytest.fixture
def tmp_db(tmp_path):
    db_path = tmp_path / "test.db"
    ensure_schema(db_path)
    return db_path


# ---------------------------------------------------------------------------
# Stub 1 — LLM-02: HTML stripping
# ---------------------------------------------------------------------------

def test_strip_html():
    html = (
        "<html>"
        "<head><script>alert('xss')</script></head>"
        "<nav><a href='/'>Home</a></nav>"
        "<body><p>text</p></body>"
        "</html>"
    )
    result = llm_extractor.strip_html(html)

    assert "<script>" not in result, "strip_html should remove <script> tags"
    assert "<nav>" not in result, "strip_html should remove <nav> tags"
    assert "text" in result, "strip_html should preserve visible text content"


# ---------------------------------------------------------------------------
# Stub 2 — LLM-02: fetch_html returns a (bool, str) tuple
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_fetch_html_returns_tuple():
    mock_result = MagicMock()
    mock_result.success = True
    mock_result.html = "<html/>"

    mock_crawler = AsyncMock()
    mock_crawler.__aenter__ = AsyncMock(return_value=mock_crawler)
    mock_crawler.__aexit__ = AsyncMock(return_value=False)
    mock_crawler.arun = AsyncMock(return_value=mock_result)

    with patch("llm_extractor.AsyncWebCrawler", return_value=mock_crawler):
        result = await llm_extractor.fetch_html("https://example.com")

    assert isinstance(result, tuple), "fetch_html should return a tuple"
    assert len(result) == 2, "fetch_html should return a 2-tuple"
    success, html = result
    assert success is True
    assert html == "<html/>"


# ---------------------------------------------------------------------------
# Stub 3 — LLM-03: normalize output from Haiku response
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_normalize_haiku_output():
    import json

    haiku_payload = json.dumps(
        {"earn_rates": [{"category": "dining", "multiplier": 3.0, "caveats": None}]}
    )

    mock_content = MagicMock()
    mock_content.text = haiku_payload

    mock_message = MagicMock()
    mock_message.content = [mock_content]

    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_message

    mock_crawl_result = MagicMock()
    mock_crawl_result.success = True
    mock_crawl_result.html = "<html><body><p>3x dining</p></body></html>"

    mock_crawler = AsyncMock()
    mock_crawler.__aenter__ = AsyncMock(return_value=mock_crawler)
    mock_crawler.__aexit__ = AsyncMock(return_value=False)
    mock_crawler.arun = AsyncMock(return_value=mock_crawl_result)

    with (
        patch("llm_extractor.AsyncWebCrawler", return_value=mock_crawler),
        patch("llm_extractor.anthropic.Anthropic", return_value=mock_client),
    ):
        rates = await llm_extractor.extract_rates_from_html(
            "<html><body><p>3x dining</p></body></html>", "Test Card"
        )

    assert len(rates) >= 1, "Should return at least one earn rate"
    category = rates[0]["category"]

    from normalizer import normalize
    normalized = normalize(category)
    assert normalized == "dining", f"Expected 'dining', got {normalized!r}"


# ---------------------------------------------------------------------------
# Stub 4 — LLM-01: fallback triggered when crawl4ai is blocked
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_fallback_triggered_on_block(tmp_db, caplog):
    mock_result = MagicMock()
    mock_result.success = False
    mock_result.html = ""

    mock_crawler = AsyncMock()
    mock_crawler.__aenter__ = AsyncMock(return_value=mock_crawler)
    mock_crawler.__aexit__ = AsyncMock(return_value=False)
    mock_crawler.arun = AsyncMock(return_value=mock_result)

    card = {
        "id": "test123",
        "issuer": "nonexistent_issuer",
        "name": "Test Card",
        "url": "https://example.com/card",
    }

    with (
        patch("llm_extractor.AsyncWebCrawler", return_value=mock_crawler),
        caplog.at_level(logging.WARNING),
    ):
        await llm_extractor.process_card(card, db_path=tmp_db)

    assert any(
        "nonexistent_issuer" in record.message for record in caplog.records
    ), "Expected WARNING log containing the issuer name when crawl fails"

    with get_conn(tmp_db) as conn:
        count = conn.execute("SELECT COUNT(*) FROM earn_rates").fetchone()[0]
    assert count == 0, f"Expected 0 rows in earn_rates, got {count}"


# ---------------------------------------------------------------------------
# Stub 5 — LLM-03: unmappable category is skipped, not stored
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_unmappable_category_skipped(tmp_db, caplog):
    import json

    haiku_payload = json.dumps(
        {
            "earn_rates": [
                {
                    "category": "supermarkets_and_grocery_stores_xyz",
                    "multiplier": 2.0,
                    "caveats": None,
                }
            ]
        }
    )

    mock_content = MagicMock()
    mock_content.text = haiku_payload

    mock_message = MagicMock()
    mock_message.content = [mock_content]

    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_message

    mock_crawl_result = MagicMock()
    mock_crawl_result.success = True
    mock_crawl_result.html = "<html><body><p>2x groceries</p></body></html>"

    mock_crawler = AsyncMock()
    mock_crawler.__aenter__ = AsyncMock(return_value=mock_crawler)
    mock_crawler.__aexit__ = AsyncMock(return_value=False)
    mock_crawler.arun = AsyncMock(return_value=mock_crawl_result)

    card = {
        "id": "test456",
        "issuer": "test_issuer",
        "name": "Test Card 2",
        "url": "https://example.com/card2",
    }

    with (
        patch("llm_extractor.AsyncWebCrawler", return_value=mock_crawler),
        patch("llm_extractor.anthropic.Anthropic", return_value=mock_client),
        caplog.at_level(logging.WARNING),
    ):
        await llm_extractor.process_card(card, db_path=tmp_db)

    with get_conn(tmp_db) as conn:
        count = conn.execute("SELECT COUNT(*) FROM earn_rates").fetchone()[0]
    assert count == 0, f"Expected 0 rows for unmappable category, got {count}"

    assert any(
        "normalize" in record.message.lower() or "skipping" in record.message.lower()
        for record in caplog.records
    ), "Expected WARNING log mentioning 'normalize' or 'skipping'"
