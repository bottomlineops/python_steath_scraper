"""
examples/extract_emails.py
==========================
Scrape a page with stealth mode and extract all email addresses.

Run:
    python examples/extract_emails.py
    python examples/extract_emails.py --url https://example.com
"""

import sys
import os
import re
import argparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stealth_scraper import stealth_get

# Blocked domains — skip these false positives
BLOCKED_DOMAINS = {
    "example.com", "test.com", "sentry.io",
    "googleapis.com", "w3.org", "schema.org",
}

BLOCKED_EXTENSIONS = {".png", ".jpg", ".gif", ".svg", ".css", ".js"}

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")


def extract_emails(text: str, html: str) -> list:
    """Extract emails from visible text and mailto: links."""
    candidates = set()
    candidates.update(EMAIL_RE.findall(text))
    candidates.update(EMAIL_RE.findall(html))
    result = []
    for email in candidates:
        e      = email.lower()
        domain = e.split("@", 1)[-1]
        if domain in BLOCKED_DOMAINS:
            continue
        if any(e.endswith(ext) for ext in BLOCKED_EXTENSIONS):
            continue
        result.append(e)
    return sorted(result)


def main():
    parser = argparse.ArgumentParser(
        description="Extract emails from a URL using stealth mode"
    )
    parser.add_argument(
        "--url",
        default="https://httpbin.org/html",
        help="URL to scrape (default: httpbin.org/html)",
    )
    args = parser.parse_args()

    print(f"\n[*] Scraping: {args.url}")
    response, msg = stealth_get(
        url       = args.url,
        delay_min = 1.0,
        delay_max = 2.5,
        verbose   = True,
    )

    if not response:
        print(f"[-] Failed: {msg}")
        return

    # Simple text extraction (no BeautifulSoup needed for email-only tasks)
    html  = response.text
    # Strip tags for plain text pass
    text  = re.sub(r"<[^>]+>", " ", html)
    text  = re.sub(r"\s+", " ", text)

    emails = extract_emails(text, html)

    print(f"\n[+] Status : {response.status_code}")
    print(f"[+] Emails found: {len(emails)}")
    if emails:
        for e in emails:
            print(f"    {e}")
    else:
        print("    (none found on this page)")


if __name__ == "__main__":
    main()
