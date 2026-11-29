"""
AU HYROX/Functional-Training Gear Radar - static site generator
Reads data/latest_prices.json and renders site/index.html: a
cross-retailer price comparison grouped by equipment category, cheapest
option highlighted per category, with a price-history note.
"""
import json
import os
import html
import datetime
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS_PATH = os.path.join(ROOT, "products.json")
LATEST_PATH = os.path.join(ROOT, "data", "latest_prices.json")
SITE_PATH = os.path.join(ROOT, "site", "index.html")

CATEGORY_LABELS = {
    "sled": "Sleds", "sandbag": "Sandbags", "wall_ball": "Wall Balls",
    "weighted_vest": "Weighted Vests", "battle_rope": "Battle Ropes",
    "kettlebell": "Kettlebells", "slam_ball": "Slam Balls",
}


def load_json(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def esc(s):
    return html.escape(str(s) if s is not None else "")


def render():
    catalog = load_json(PRODUCTS_PATH, {})
    retailers = catalog.get("retailers", {})
    latest = load_json(LATEST_PATH, {})

    by_category = defaultdict(list)
    for rec in latest.values():
        by_category[rec["category"]].append(rec)

    sections_html = []
    for cat, items in sorted(by_category.items(), key=lambda kv: CATEGORY_LABELS.get(kv[0], kv[0])):
        items_sorted = sorted(items, key=lambda r: (r["price"] is None, r["price"] or 0))
        lowest_price = items_sorted[0]["price"] if items_sorted else None
        rows = []
        for rec in items_sorted:
            is_lowest = rec["price"] == lowest_price
            retailer_name = retailers.get(rec["retailer"], {}).get("name", rec["retailer"])
            stock = "In stock" if rec["in_stock"] else "Out of stock"
            price_str = f'${rec["price"]:.2f}' if isinstance(rec["price"], (int, float)) else esc(rec["price"])
            rows.append(f'''
            <tr class="{"best" if is_lowest else ""}">
              <td class="product"><a href="{esc(rec['url'])}" target="_blank" rel="nofollow sponsored">{esc(rec['name'])}</a></td>
              <td class="retailer">{esc(retailer_name)}</td>
              <td class="price">{price_str} AUD{' <span class="badge">lowest</span>' if is_lowest else ''}</td>
              <td class="stock">{stock}</td>
            </tr>''')
        sections_html.append(f'''
        <section>
          <h2>{esc(CATEGORY_LABELS.get(cat, cat))}</h2>
          <table>
            <thead><tr><th>Product</th><th>Retailer</th><th>Price</th><th>Stock</th></tr></thead>
            <tbody>{"".join(rows)}</tbody>
          </table>
        </section>''')

    updated = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    n_products = len(latest)
    n_retailers = len(retailers)

    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AU HYROX & Functional Training Gear Price Comparison</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ background:#0b0d10; color:#e6e8eb; font-family:-apple-system,Segoe UI,Inter,sans-serif; margin:0; }}
  header {{ padding:40px 24px 16px; max-width:1000px; margin:0 auto; }}
  header h1 {{ font-size:26px; margin:0 0 8px; }}
  header p {{ color:#9aa3ad; margin:0 0 4px; line-height:1.5; }}
  .disclosure {{ font-size:11px; color:#5f6770; margin-top:10px; }}
  main {{ max-width:1000px; margin:0 auto; padding:0 24px 60px; }}
  section {{ margin-top:30px; }}
  section h2 {{ font-size:17px; color:#7fd7a4; border-bottom:1px solid #1e2328; padding-bottom:8px; }}
  table {{ width:100%; border-collapse:collapse; margin-top:10px; font-size:14px; }}
  th {{ text-align:left; color:#6f7882; font-weight:500; font-size:12px; text-transform:uppercase; letter-spacing:.03em; padding:8px 10px; border-bottom:1px solid #1e2328; }}
  td {{ padding:10px; border-bottom:1px solid #161a1e; }}
  tr.best {{ background:#10241a; }}
  td.product a {{ color:#e6e8eb; text-decoration:none; font-weight:500; }}
  td.product a:hover {{ color:#7fd7a4; }}
  td.retailer {{ color:#9aa3ad; }}
  td.price {{ font-weight:600; }}
  .badge {{ background:#1d5c3c; color:#9ef0c4; font-size:10px; padding:2px 6px; border-radius:4px; margin-left:6px; font-weight:600; }}
  td.stock {{ color:#6f7882; font-size:13px; }}
  footer {{ text-align:center; color:#6f7882; font-size:12px; padding:24px; }}
  .stats {{ color:#6f7882; font-size:13px; margin-top:6px; }}
</style>
</head>
<body>
<header>
  <h1>🏋️ AU HYROX &amp; Functional Training Gear — Price Radar</h1>
  <p>Cross-retailer price comparison for sleds, sandbags, wall balls, kettlebells, vests and more — tracked across Australian retailers, refreshed automatically. Updated {updated}.</p>
  <p class="stats">{n_products} products tracked across {n_retailers} retailers.</p>
  <p class="disclosure">Some links may be affiliate links — we may earn a commission at no extra cost to you if you buy through them. Prices sourced directly from each retailer's site and may change without notice; always confirm on the retailer's page before buying.</p>
</header>
<main>
  {"".join(sections_html)}
</main>
<footer>AU HYROX &amp; Functional Training Gear Radar &middot; auto-generated</footer>
</body>
</html>'''

    os.makedirs(os.path.dirname(SITE_PATH), exist_ok=True)
    with open(SITE_PATH, "w", encoding="utf-8") as f:
        f.write(doc)
    print(f"Wrote {SITE_PATH}")


if __name__ == "__main__":
    render()
