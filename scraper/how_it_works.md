# How It Works — Python Stealth Scraper

A deep dive into why each trick works and what anti-bot systems are actually detecting.

---

## What anti-bot systems detect

Modern anti-bot services like Cloudflare, Akamai, and PerimeterX don't just
check one thing — they build a **fingerprint** of every request and score it
for bot-likelihood. The score is based on dozens of signals:

| Signal | Bot behaviour | Human behaviour |
|--------|--------------|-----------------|
| User-Agent | Fixed or missing | Varies by browser/OS |
| Request headers | 1-3 headers | 10+ headers |
| Header order | Alphabetical (library default) | Browser-defined order |
| Request timing | Fixed intervals (e.g. 100ms) | Random 1-5s |
| Referer | Missing | google.com or previous page |
| Accept-Language | Missing or wrong | en-US,en;q=0.9 |
| JS fingerprint | N/A (no JS) | Canvas, WebGL, fonts |
| TLS fingerprint | Python's OpenSSL | Browser's TLS stack |

The 3 tricks in this library address the first 5 signals — the easiest
and most common detection vectors for simple scrapers.

---

## Trick 1 — User-Agent rotation

**Why it works:**  
`python-requests/2.31.0` is the default User-Agent sent by the requests
library. It is on every anti-bot blocklist in the world. Even switching to
any real browser UA removes 90% of simple blocks.

**Why rotation matters:**  
Some sites flag IPs that consistently use the same UA across many requests.
Rotating between 5-6 real, recent browser UAs breaks this pattern.

**What to avoid:**  
- Outdated UAs (Chrome 90 in 2025 is suspicious)
- Mismatched UAs (claiming to be mobile Safari but sending desktop headers)
- Fake UAs that don't exist in the wild

---

## Trick 2 — Human headers

**Why it works:**  
A real Chrome request sends around 12 headers in a specific order. The
requests library sends 3-4 headers in alphabetical order. The difference
is immediately detectable.

The most important headers to include:

```
Accept              — what content types the browser accepts
Accept-Language     — user's language preference
Accept-Encoding     — compression support (gzip, br)
Referer             — where the user came from
DNT                 — Do Not Track preference
Connection          — keep-alive vs close
Upgrade-Insecure-Requests — HTTPS preference
Sec-Fetch-*         — browser navigation metadata (Chrome only)
```

**The Referer trick:**  
Setting `Referer: https://www.google.com/` makes it look like organic
search traffic — the most common source of legitimate visitors. Some sites
will also accept the site's own homepage as Referer (simulating internal
navigation).

---

## Trick 3 — Random delay

**Why it works:**  
Bot detection systems track request frequency per IP. A bot scraping 100
pages will typically send requests every 50-200ms. A human browsing 100
pages takes 1-10 minutes.

The random component is critical — a fixed 2-second delay is still a bot
pattern. `random.uniform(1.5, 4.2)` produces a realistic distribution that
matches human reading and clicking behaviour.

**Recommended delay ranges:**

| Use case | Delay range | Notes |
|----------|-------------|-------|
| Aggressive (risky) | 0.5–1.5s | May trigger rate limits |
| Standard | 1.5–4.2s | Good balance of speed/safety |
| Conservative | 3.0–8.0s | Very safe, slow |
| Long session | 2.0–15.0s | Mimics careful human reading |

---

## What these tricks do NOT cover

**JavaScript fingerprinting:**  
Many modern sites run JavaScript that collects browser fingerprints
(canvas hash, WebGL renderer, installed fonts, screen resolution).
The requests library cannot execute JavaScript. Use Playwright or
Selenium for JS-rendered pages.

**TLS fingerprinting:**  
Your TLS handshake reveals you're using Python's OpenSSL, not a real
browser. Tools like `tls-client` can spoof browser TLS fingerprints.

**CAPTCHA:**  
Google reCAPTCHA, hCaptcha, and Cloudflare Turnstile require human
interaction or a solving service like 2captcha.

**IP reputation:**  
If your IP is flagged (e.g. a datacenter IP), headers won't help.
Use residential proxies for high-security targets.

---

## Further reading

- [Cloudflare Bot Management](https://www.cloudflare.com/products/bot-management/)
- [requests documentation](https://docs.python-requests.org/)
- [httpbin.org](https://httpbin.org) — inspect your own requests
