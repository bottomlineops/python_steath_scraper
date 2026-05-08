# Python Stealth Scraper

**Bypass Cloudflare and anti-bot protection with 3 simple tricks.**  
No paid proxies. No headless browsers. Just Python's `requests` library.

As seen on [@BotTomLineOps](https://youtube.com/@BotTomLineOps) — subscribe for one free Python tool every week.

---

## The problem

```python
import requests
requests.get("https://target-site.com")
# → 403 Forbidden ❌
# → Access Denied
# → Powered by Cloudflare
```

Every developer hits this wall. Here is the fix.

---

## The fix — 3 tricks

### Trick 1: Rotate real browser User-Agents

Bots always use the same User-Agent (`python-requests/2.31.0`).
Real browsers rotate between Chrome, Safari, Firefox, and Edge.

```python
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0.0.0 ...",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) Safari/605.1.15 ...",
    "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Firefox/128.0",
]
headers["User-Agent"] = random.choice(USER_AGENTS)
```

### Trick 2: Send complete human-like headers

A real browser sends 10+ headers on every request.
Sending only `User-Agent` is a strong bot signal.

```python
headers = {
    "User-Agent":      random.choice(USER_AGENTS),
    "Accept":          "text/html,application/xhtml+xml,...",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Referer":         "https://www.google.com/",
    "DNT":             "1",
    "Connection":      "keep-alive",
    ...
}
```

### Trick 3: Random delay between requests

Bots send requests at fixed machine-speed intervals.
Humans pause, read, click — the delay is always slightly random.

```python
time.sleep(random.uniform(1.5, 4.2))
```

---

## Quick start

```bash
# 1. Install
pip install requests

# 2. Clone
git clone https://github.com/YOUR_USERNAME/python-stealth-scraper
cd python-stealth-scraper

# 3. Run the demo (side-by-side: naive vs stealth)
python stealth_scraper.py --demo

# 4. Scrape a URL
python stealth_scraper.py --url https://example.com
```

---

## Demo output

```
==============================================================
  PYTHON STEALTH SCRAPER — @BotTomLineOps
==============================================================
  Target: https://example.com
==============================================================

[ 1/2 ]  NAIVE approach
         requests.get(url)

         Status: 403  ← BLOCKED ❌

[ 2/2 ]  STEALTH approach (3 tricks)
         requests.get(url, headers=get_stealth_headers())

  [delay] 2.3s (human delay)
         Status:  200 OK  ✅
         Length:  48,291 bytes

==============================================================
  THE 3 TRICKS:
  1. Rotate real browser User-Agents
  2. Send complete human-like headers
  3. Random delay between requests — bots never wait
==============================================================
```

---

## Usage

```
python stealth_scraper.py [OPTIONS]

Options:
  --url URL             Target URL (default: httpbin.org/headers)
  --delay MIN MAX       Random delay range in seconds (default: 1.5 4.2)
  --timeout N           Request timeout in seconds (default: 15)
  --retries N           Retry attempts (default: 3)
  --demo                Side-by-side comparison: naive vs stealth
  --show-headers        Print stealth headers and exit
  --quiet               Suppress progress messages
```

### Examples

```bash
# Safe test — httpbin.org shows exactly what the server sees
python stealth_scraper.py

# Demo on a specific URL
python stealth_scraper.py --demo --url https://example.com

# Custom delay and retries
python stealth_scraper.py --url https://example.com --delay 2.0 6.0 --retries 5

# See your stealth headers
python stealth_scraper.py --show-headers

# Quiet mode — no progress output
python stealth_scraper.py --url https://example.com --quiet
```

---

## Use in your own code

```python
from stealth_scraper import stealth_get, scrape_multiple, get_stealth_headers

# Single URL
response, msg = stealth_get("https://example.com")
if response:
    print(response.text[:500])

# Multiple URLs
results = scrape_multiple([
    "https://example.com",
    "https://another-site.com",
], delay_min=1.5, delay_max=4.0)

for r in results:
    print(f"{r['url']} — {r['status']} — {r['length']:,} bytes")

# Just get the headers dict
import requests
headers  = get_stealth_headers(referer="https://www.google.com/")
response = requests.get("https://example.com", headers=headers, timeout=15)
```

---

## Project structure

```
python-stealth-scraper/
├── stealth_scraper.py          # Main module — 3 tricks + full API
├── requirements.txt            # requests only
├── examples/
│   ├── basic_usage.py          # Single URL example
│   ├── scrape_multiple.py      # Multiple URLs + JSON export
│   └── extract_emails.py       # Extract emails from a page
└── docs/
    └── how_it_works.md         # Deep dive into each trick
```

---

## When this works

| Protection | Works? | Notes |
|------------|--------|-------|
| Basic User-Agent checks | ✅ Yes | Trick 1 handles this |
| Header fingerprinting | ✅ Yes | Trick 2 handles this |
| Rate limiting | ✅ Yes | Trick 3 handles this |
| Cloudflare Bot Fight Mode | ✅ Usually | Tricks 1+2+3 combined |
| Cloudflare JS Challenge | ⚠️ Sometimes | May need Selenium |
| CAPTCHA | ❌ No | Use 2captcha or manual solving |
| Login-gated content | ❌ No | Use requests.Session with cookies |

---

## Responsible use

This tool is intended for:
- Scraping publicly available data you have a right to access
- Research and educational purposes
- Testing your own websites

Always check a site's `robots.txt` and Terms of Service before scraping.
Do not use this tool to access private data or violate any laws.

---

## Requirements

- Python 3.7+
- requests >= 2.31.0

---

## License

MIT — free to use, modify, and distribute.

---

## Channel

Subscribe for one free Python tool every week:  
**[youtube.com/@BotTomLineOps](https://youtube.com/@BotTomLineOps)**
