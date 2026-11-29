"""
AU HYROX/Functional-Training Gear Radar - price fetcher

These retailer sites block plain HTTP scraping (confirmed: 429 Too Many
Requests from urllib/requests on product pages even with a single
request and a real User-Agent), but render fine in a real browser.
So this uses Playwright (headless Chromium) and reads the standard
schema.org Product JSON-LD block every Shopify store embeds - far more
reliable than scraping CSS, since it's intended to be machine-read.

Usage:
    python scripts/fetch_prices.py
"""
import json
import os
import re
import time
import datetime
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS_PATH = os.path.join(ROOT, "products.json")
HISTORY_PATH = os.path.join(ROOT, "data", "price_history.json")
LATEST_PATH = os.path.join(ROOT, "data", "latest_prices.json")

REQUEST_DELAY_S = 4  # be a polite, infrequent visitor - not a scraper hammering the site


def load_json(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def extract_product_jsonld(page):
    scripts = page.locator('script[type="application/ld+json"]')
    count = scripts.count()
    for i in range(count):
        try:
            data = json.loads(scripts.nth(i).inner_text())
        except Exception:
            continue
        candidates = data if isinstance(data, list) else [data]
        for c in candidates:
            if isinstance(c, dict) and c.get("@type") == "Product":
                return c
    return None


def main():
    products = load_json(PRODUCTS_PATH, {}).get("products", [])
    history = load_json(HISTORY_PATH, [])
    latest = load_json(LATEST_PATH, {})

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
        ))

        for prod in products:
            print(f"Checking {prod['id']}...")
            try:
                page.goto(prod["url"], timeout=30000, wait_until="domcontentloaded")
                page.wait_for_timeout(1500)
                ld = extract_product_jsonld(page)
            except Exception as e:
                print(f"  [error] {prod['id']}: {e}")
                time.sleep(REQUEST_DELAY_S)
                continue

            if not ld:
                print(f"  [warn] {prod['id']}: no Product JSON-LD found")
                time.sleep(REQUEST_DELAY_S)
                continue

            offers = ld.get("offers", {})
            if isinstance(offers, list):
                offers = offers[0] if offers else {}

            record = {
                "product_id": prod["id"],
                "category": prod["category"],
                "retailer": prod["retailer"],
                "name": ld.get("name"),
                "price": offers.get("price"),
                "currency": offers.get("priceCurrency", "AUD"),
                "in_stock": "InStock" in (offers.get("availability") or ""),
                "url": prod["url"],
                "sku": ld.get("sku"),
                "checked_at": datetime.datetime.utcnow().isoformat() + "Z",
            }

            prev = latest.get(prod["id"])
            price_changed = prev and prev.get("price") != record["price"]

            latest[prod["id"]] = record
            history.append(record)

            tag = " (PRICE CHANGED)" if price_changed else ""
            print(f"  {record['name']}: {record['currency']} {record['price']}{tag}")

            time.sleep(REQUEST_DELAY_S)

        browser.close()

    save_json(LATEST_PATH, latest)
    save_json(HISTORY_PATH, history[-2000:])  # cap history file size
    print(f"\nDone. {len(latest)} products tracked.")


if __name__ == "__main__":
    main()
