"""
examples/basic_usage.py
=======================
Minimal example — scrape a single URL with stealth mode.

Run:
    python examples/basic_usage.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stealth_scraper import stealth_get, get_stealth_headers

# ── Single URL ────────────────────────────────────────────────
print("Example 1: single URL")
print("-" * 40)

response, msg = stealth_get(
    url       = "https://httpbin.org/headers",
    delay_min = 1.0,
    delay_max = 2.0,
)

if response:
    print(f"Status  : {response.status_code}")
    print(f"Length  : {len(response.text):,} bytes")
    print(f"Preview : {response.text[:200]}")
else:
    print(f"Failed  : {msg}")

# ── Show headers ──────────────────────────────────────────────
import json
print("\nExample 2: what the server sees")
print("-" * 40)
print(json.dumps(get_stealth_headers(), indent=2))
