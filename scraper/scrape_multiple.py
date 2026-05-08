"""
examples/scrape_multiple.py
===========================
Scrape a list of URLs with stealth mode and save results to JSON.

Run:
    python examples/scrape_multiple.py
"""

import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stealth_scraper import scrape_multiple

URLS = [
    "https://httpbin.org/headers",
    "https://httpbin.org/user-agent",
    "https://httpbin.org/ip",
]

print("Scraping multiple URLs with stealth mode...\n")

results = scrape_multiple(
    urls      = URLS,
    delay_min = 1.0,
    delay_max = 2.5,
    retries   = 2,
    verbose   = True,
)

# ── Summary ───────────────────────────────────────────────────
print("\n" + "=" * 48)
success = sum(1 for r in results if r["success"])
print(f"  Results: {success}/{len(results)} successful")
print("=" * 48)

for r in results:
    status = f"{r['status']} OK" if r["success"] else f"FAILED — {r['message']}"
    print(f"  {r['url'][:45]:<45}  {status}")

# ── Save to JSON ──────────────────────────────────────────────
output_path = "scrape_results.json"
with open(output_path, "w", encoding="utf-8") as fh:
    # Don't save full HTML — just metadata
    slim = [
        {k: v for k, v in r.items() if k != "text"}
        for r in results
    ]
    json.dump(slim, fh, indent=2)

print(f"\nResults saved to {output_path}")
