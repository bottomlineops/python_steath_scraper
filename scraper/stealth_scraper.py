"""
=============================================================================
PYTHON STEALTH SCRAPER
Bypass Cloudflare and anti-bot protection with 3 simple tricks.
=============================================================================

As seen on @BotTomLineOps YouTube channel.

The problem:
    import requests
    requests.get("https://target.com")  # → 403 BLOCKED ❌

The fix (3 tricks):
    1. Rotate real browser User-Agents
    2. Send complete human-like request headers
    3. Add random delay between requests

Usage:
    python stealth_scraper.py
    python stealth_scraper.py --url https://example.com
    python stealth_scraper.py --url https://example.com --delay 2.0 5.0
    python stealth_scraper.py --demo

GitHub:  https://github.com/YOUR_USERNAME/python-stealth-scraper
Channel: https://youtube.com/@BotTomLineOps
License: MIT
=============================================================================
"""

import argparse
import json
import random
import time
from typing import Optional, Tuple

try:
    import requests
    from requests import Response
except ImportError:
    raise SystemExit(
        "\n[ERROR] requests not installed.\n"
        "Run:  pip install requests\n"
    )

# ---------------------------------------------------------------------------
# TRICK 1 — Rotate real browser User-Agents
# ---------------------------------------------------------------------------
# Bots typically send the same User-Agent on every request, or use
# obviously bot-like strings like "python-requests/2.31.0".
# Rotating real, up-to-date browser UAs is the first line of defence.

USER_AGENTS = [
    # Chrome 125 on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    # Safari 17 on macOS Sonoma
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    # Firefox 128 on Linux
    "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0",
    # Edge 125 on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0",
    # Chrome 125 on macOS
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    # Chrome 124 on Android
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
]


# ---------------------------------------------------------------------------
# TRICK 2 — Send complete human-like request headers
# ---------------------------------------------------------------------------
# A real browser sends 8-12 headers on every request.
# Sending only User-Agent is a strong bot signal — real browsers never do this.
# The headers below match a typical Chrome 125 request exactly.

def get_stealth_headers(referer: str = "https://www.google.com/") -> dict:
    """
    Build a complete set of headers that look exactly like a real browser.

    Args:
        referer: The Referer header value. Using Google makes it look like
                 organic search traffic. You can also pass the site's own
                 homepage to simulate internal navigation.

    Returns:
        Dictionary of HTTP headers ready to pass to requests.get().
    """
    return {
        "User-Agent":                random.choice(USER_AGENTS),
        "Accept":                    (
            "text/html,application/xhtml+xml,application/xml;"
            "q=0.9,image/avif,image/webp,*/*;q=0.8"
        ),
        "Accept-Language":           "en-US,en;q=0.9",
        "Accept-Encoding":           "gzip, deflate, br",
        "Referer":                   referer,
        "DNT":                       "1",
        "Connection":                "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest":            "document",
        "Sec-Fetch-Mode":            "navigate",
        "Sec-Fetch-Site":            "cross-site",
        "Sec-Fetch-User":            "?1",
    }


# ---------------------------------------------------------------------------
# TRICK 3 — Random human-like delay
# ---------------------------------------------------------------------------
# Bots send requests at fixed machine-speed intervals.
# Humans pause, read, click — the delay is always slightly random.
# A random sleep of 1.5–4.2 seconds between requests defeats most
# rate-limit detection algorithms that rely on request frequency.

def human_delay(min_seconds: float = 1.5, max_seconds: float = 4.2) -> float:
    """
    Sleep for a random duration to mimic human browsing behaviour.

    Args:
        min_seconds: Minimum sleep time.
        max_seconds: Maximum sleep time.

    Returns:
        The actual number of seconds slept.
    """
    duration = random.uniform(min_seconds, max_seconds)
    time.sleep(duration)
    return duration


# ---------------------------------------------------------------------------
# MAIN API
# ---------------------------------------------------------------------------

def stealth_get(
    url:         str,
    delay_min:   float = 1.5,
    delay_max:   float = 4.2,
    timeout:     int   = 15,
    retries:     int   = 3,
    referer:     str   = "https://www.google.com/",
    verbose:     bool  = True,
) -> Tuple[Optional[Response], str]:
    """
    Perform a stealth HTTP GET request with all 3 tricks applied.

    Args:
        url:       Target URL to scrape.
        delay_min: Minimum random delay in seconds (Trick 3).
        delay_max: Maximum random delay in seconds (Trick 3).
        timeout:   Request timeout in seconds.
        retries:   Number of retry attempts on recoverable errors.
        referer:   Referer header value (Trick 2).
        verbose:   Print progress messages.

    Returns:
        Tuple of (Response object or None, human-readable status message).

    Example:
        response, msg = stealth_get("https://example.com")
        if response:
            print(response.text[:500])
    """
    for attempt in range(1, retries + 1):
        # TRICK 3: human-like delay before every request
        waited = human_delay(delay_min, delay_max)
        if verbose:
            print(f"  [delay] {waited:.1f}s (attempt {attempt}/{retries})")

        # TRICKS 1 + 2: rotate UA + full human headers
        headers = get_stealth_headers(referer=referer)

        try:
            response = requests.get(
                url,
                headers=headers,
                timeout=timeout,
                allow_redirects=True,
            )

            if response.status_code == 200:
                return response, "200 OK"

            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After", "")
                wait = float(retry_after) if retry_after.isdigit() else 10.0
                if verbose:
                    print(f"  [429] Rate limited — waiting {wait:.0f}s...")
                time.sleep(wait)
                continue

            if response.status_code in (403, 401):
                if attempt < retries:
                    if verbose:
                        print(
                            f"  [{response.status_code}] Rotating headers, "
                            f"retrying..."
                        )
                    continue
                return (
                    None,
                    f"{response.status_code} blocked after {retries} attempts",
                )

            if response.status_code >= 500:
                if attempt < retries:
                    backoff = 2 ** attempt
                    if verbose:
                        print(f"  [{response.status_code}] Server error — "
                              f"backing off {backoff}s...")
                    time.sleep(backoff)
                    continue
                return None, f"Server error {response.status_code}"

            # Other status codes — return as-is
            return response, str(response.status_code)

        except requests.exceptions.Timeout:
            if verbose:
                print(f"  [timeout] Attempt {attempt}/{retries}")
        except requests.exceptions.ConnectionError as exc:
            if verbose:
                print(f"  [conn error] {exc}")
        except requests.exceptions.RequestException as exc:
            return None, f"Request failed: {exc}"

    return None, f"All {retries} attempts failed"


def scrape_multiple(
    urls:      list,
    delay_min: float = 1.5,
    delay_max: float = 4.0,
    timeout:   int   = 15,
    retries:   int   = 3,
    verbose:   bool  = True,
) -> list:
    """
    Scrape a list of URLs with stealth mode applied to each.

    Args:
        urls:      List of URL strings to scrape.
        delay_min: Minimum random delay between requests.
        delay_max: Maximum random delay between requests.
        timeout:   Per-request timeout in seconds.
        retries:   Retry attempts per URL.
        verbose:   Print progress messages.

    Returns:
        List of result dicts with keys: url, status, length, text, message.
    """
    results = []
    for i, url in enumerate(urls, 1):
        if verbose:
            print(f"\n[{i}/{len(urls)}] {url}")
        response, msg = stealth_get(
            url=url,
            delay_min=delay_min,
            delay_max=delay_max,
            timeout=timeout,
            retries=retries,
            verbose=verbose,
        )
        results.append({
            "url":     url,
            "status":  response.status_code if response else None,
            "length":  len(response.text) if response else 0,
            "text":    response.text if response else "",
            "message": msg,
            "success": response is not None and response.status_code == 200,
        })
    return results


# ---------------------------------------------------------------------------
# DEMO — side by side comparison
# ---------------------------------------------------------------------------

def run_demo(url: str) -> None:
    """
    Show the difference between a naive request and a stealth request.
    This is the exact demo shown in the @BotTomLineOps YouTube Short.
    """
    sep = "=" * 62

    print(f"\n{sep}")
    print("  PYTHON STEALTH SCRAPER — @BotTomLineOps")
    print(f"{sep}")
    print(f"  Target: {url}")
    print(f"{sep}\n")

    # ── Naive approach ────────────────────────────────────────
    print("[ 1/2 ]  NAIVE approach")
    print("         import requests")
    print('         requests.get(url)  # no headers\n')

    try:
        naive_resp = requests.get(url, timeout=10)
        naive_code = naive_resp.status_code
    except Exception as exc:
        naive_code = f"ERROR: {exc}"

    if str(naive_code) == "200":
        print(f"         Status: {naive_code} OK\n")
    else:
        print(f"         Status: {naive_code}  ← BLOCKED ❌\n")

    # ── Stealth approach ──────────────────────────────────────
    print("[ 2/2 ]  STEALTH approach (3 tricks)")
    print("         requests.get(url, headers=get_stealth_headers())\n")

    response, msg = stealth_get(
        url=url, delay_min=1.0, delay_max=2.5, retries=2
    )

    if response:
        print(f"         Status:  {response.status_code} OK  ✅")
        print(f"         Length:  {len(response.text):,} bytes")
        print(f"         Message: {msg}")
    else:
        print(f"         Status:  {msg}")

    # ── Summary ───────────────────────────────────────────────
    print(f"\n{sep}")
    print("  THE 3 TRICKS:")
    print("  1. Rotate real browser User-Agents")
    print("  2. Send complete human-like headers (Accept, Referer, DNT...)")
    print("  3. Random delay between requests — bots never wait")
    print(f"{sep}")
    print("  Full code: search BotTomLineOps on GitHub")
    print("  Channel:   youtube.com/@BotTomLineOps")
    print(f"{sep}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Python Stealth Scraper — bypass anti-bot protection",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  # Safe test — see your headers as the server sees them
  python stealth_scraper.py

  # Scrape a specific URL
  python stealth_scraper.py --url https://example.com

  # Custom delay range and retries
  python stealth_scraper.py --url https://example.com --delay 2.0 5.0 --retries 5

  # Side-by-side demo: naive vs stealth
  python stealth_scraper.py --demo

  # Side-by-side demo on a custom URL
  python stealth_scraper.py --demo --url https://example.com

  # Show what your stealth headers look like
  python stealth_scraper.py --show-headers
        """,
    )
    parser.add_argument(
        "--url",
        default="https://httpbin.org/headers",
        help="URL to scrape (default: httpbin.org/headers — safe for testing)",
    )
    parser.add_argument(
        "--delay",
        nargs=2, type=float, default=[1.5, 4.2],
        metavar=("MIN", "MAX"),
        help="Random delay range in seconds (default: 1.5 4.2)",
    )
    parser.add_argument(
        "--timeout",
        type=int, default=15,
        help="Request timeout in seconds (default: 15)",
    )
    parser.add_argument(
        "--retries",
        type=int, default=3,
        help="Retry attempts per URL (default: 3)",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run side-by-side comparison: naive vs stealth",
    )
    parser.add_argument(
        "--show-headers",
        action="store_true",
        help="Print the stealth headers and exit",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress progress messages",
    )
    return parser


def main() -> None:
    parser = _build_parser()
    args   = parser.parse_args()

    if args.show_headers:
        print("\nStealth headers (what the server sees):")
        print(json.dumps(get_stealth_headers(), indent=2))
        return

    if args.demo:
        run_demo(args.url)
        return

    verbose = not args.quiet
    print(f"\n[*] Stealth GET: {args.url}")
    print(
        f"[*] Delay: {args.delay[0]}–{args.delay[1]}s  "
        f"Timeout: {args.timeout}s  "
        f"Retries: {args.retries}\n"
    )

    response, msg = stealth_get(
        url       = args.url,
        delay_min = args.delay[0],
        delay_max = args.delay[1],
        timeout   = args.timeout,
        retries   = args.retries,
        verbose   = verbose,
    )

    if response is not None:
        print(f"\n[+] Status  : {response.status_code} — {msg}")
        print(f"[+] Length  : {len(response.text):,} bytes")
        print(f"[+] Encoding: {response.encoding}")
        print(f"\n[+] Content preview:\n{'-'*40}")
        print(response.text[:600])
        print(f"{'-'*40}\n")
    else:
        print(f"\n[-] Failed: {msg}\n")


if __name__ == "__main__":
    main()
