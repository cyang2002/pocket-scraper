"""
Quick test: Tavily extract on a BoA card page + US Bank page.
Usage: TAVILY_API_KEY=tvly-xxx python3 test_tavily.py
"""
import os
from tavily import TavilyClient

API_KEY = os.environ.get("TAVILY_API_KEY")
if not API_KEY:
    raise SystemExit("Set TAVILY_API_KEY env var first: export TAVILY_API_KEY=tvly-xxx")

client = TavilyClient(api_key=API_KEY)

URLS = [
    "https://www.bankofamerica.com/credit-cards/products/cash-back-credit-card/",
    "https://www.usbank.com/credit-cards/bank-smartly-visa-signature-credit-card.html",
]

for url in URLS:
    print(f"\n{'='*60}")
    print(f"URL: {url}")
    print("="*60)
    try:
        response = client.extract(urls=url)
        for result in response.get("results", []):
            print(result.get("raw_content", "")[:2000])
    except Exception as e:
        print(f"ERROR: {e}")
