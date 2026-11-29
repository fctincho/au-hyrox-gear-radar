# AU HYROX & Functional Training Gear Price Radar

Cross-retailer price comparison for HYROX/functional-training equipment
(sleds, sandbags, wall balls, kettlebells, vests, battle ropes, slam
balls) across Australian retailers - the gap found in research: every
AU retailer's own site is a biased single-brand catalog, and no neutral
comparison exists.

## Why Playwright, not requests
These retailer sites (Shopify-based) return `429 Too Many Requests` to
plain HTTP clients (`urllib`/`requests`) even for a single polite
request, but render fine in a real browser. So `fetch_prices.py` drives
headless Chromium via Playwright and reads the standard schema.org
`Product` JSON-LD block every Shopify store embeds (price, stock, SKU) -
reliable, structured, no CSS-selector guessing.

## Structure
- `products.json` - retailers + curated list of tracked product URLs by
  category. Add more retailers/products here as coverage expands.
- `scripts/fetch_prices.py` - loads each product page in headless
  Chromium, extracts price/stock/SKU from JSON-LD, appends to
  `data/price_history.json`, updates `data/latest_prices.json`.
- `scripts/build_site.py` - renders `site/index.html`: a dark-themed
  comparison table per equipment category, cheapest option highlighted.

## Monetization (see project tracker in Obsidian for full model)
- Commission Factory affiliate network - confirmed live programs:
  VERVE Fitness 5%, Red Equipment 10%, Torpedo7 8%, RunDNA 7%,
  Technogym AU 5%, Gym Plus 2.56%. Requires a Commission Factory
  advertiser account (human step - business/bank details).
- Amazon Associates AU (~3%, commonly cited rate, not independently
  verified) for smaller accessories.
- Display ads (AdSense from day one; Ezoic once ~10k sessions/mo)
  as a secondary layer once there's traffic.

## Setup
```
python3 -m venv .venv
source .venv/Scripts/activate   # or .venv/bin/activate on linux/mac
pip install -r requirements.txt
python -m playwright install chromium
python scripts/fetch_prices.py
python scripts/build_site.py
```

## Status
Retailers tracked: VERVE Fitness (10 products), Lifespan Fitness (9
products) - 19 products live-tested with real AUD prices. More
retailers (Again Faster, Rebel Sport, Red Equipment, Torpedo7) were
checked but either had no easily-discoverable catalog structure in this
pass or blocked even headless-browser access (Rebel Sport) - worth a
second pass before go-live.
