"""Smoke tests for cards.yaml — asserts Capital One, Citi, Discover entries exist with required fields."""
import yaml
from pathlib import Path

CARDS_YAML = Path(__file__).parent.parent / "cards.yaml"

REQUIRED_FIELDS = {"id", "name", "issuer", "url"}


def _load_by_issuer():
    data = yaml.safe_load(open(CARDS_YAML))
    cards_by_issuer = {}
    for card in data["cards"]:
        issuer = card.get("issuer")
        cards_by_issuer.setdefault(issuer, []).append(card)
    return cards_by_issuer


def test_capitalone_entry():
    cards_by_issuer = _load_by_issuer()
    entries = cards_by_issuer.get("capitalone")
    assert entries, "No capitalone entry found in cards.yaml"
    card = entries[0]
    for field in REQUIRED_FIELDS:
        assert field in card, f"Missing field {field!r} in capitalone entry"
    assert card["issuer"] == "capitalone"
    assert isinstance(card["id"], str) and card["id"], "id must be a non-empty string"


def test_citi_entry():
    cards_by_issuer = _load_by_issuer()
    entries = cards_by_issuer.get("citi")
    assert entries, "No citi entry found in cards.yaml"
    card = entries[0]
    for field in REQUIRED_FIELDS:
        assert field in card, f"Missing field {field!r} in citi entry"
    assert card["issuer"] == "citi"
    assert isinstance(card["id"], str) and card["id"], "id must be a non-empty string"


def test_discover_entry():
    cards_by_issuer = _load_by_issuer()
    entries = cards_by_issuer.get("discover")
    assert entries, "No discover entry found in cards.yaml"
    card = entries[0]
    for field in REQUIRED_FIELDS:
        assert field in card, f"Missing field {field!r} in discover entry"
    assert card["issuer"] == "discover"
    assert isinstance(card["id"], str) and card["id"], "id must be a non-empty string"


def test_usbank_entry():
    cards_by_issuer = _load_by_issuer()
    entries = cards_by_issuer.get("usbank")
    assert entries, "No usbank entry found in cards.yaml"
    card = entries[0]
    for field in REQUIRED_FIELDS:
        assert field in card, f"Missing field {field!r} in usbank entry"
    assert card["issuer"] == "usbank"
    assert isinstance(card["id"], str) and card["id"], "id must be a non-empty string"


def test_bilt_entry():
    cards_by_issuer = _load_by_issuer()
    entries = cards_by_issuer.get("bilt")
    assert entries, "No bilt entry found in cards.yaml"
    card = entries[0]
    for field in REQUIRED_FIELDS:
        assert field in card, f"Missing field {field!r} in bilt entry"
    assert card["issuer"] == "bilt"
    assert isinstance(card["id"], str) and card["id"], "id must be a non-empty string"
