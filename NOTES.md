# Website notes (for Connor and Claude)

Plain static site on GitHub Pages. No frameworks. Live today at https://local-lead-keeper.github.io/
(moving to https://localleadkeeper.com/ - see "Domain switch" below).

## The 5 settings (one file: `assets/config.js`)
| Setting | What it does | Empty means |
|---|---|---|
| STRIPE_LINK | "Get started" goes to the Stripe Payment Link ($80 setup + $120/month) | button says "Get started - email me" (opens an email to Connor) |
| BOOKING_URL | shows "book a 10-minute call" links | those links stay hidden |
| DEMO_NUMBER | shows "Call this number, hang up, and watch your phone" (write it like +18335550100) | box hidden, animated demo only |
| GOATCOUNTER_CODE | loads free visit counting (no cookies) | no counting script at all |
| SITE_BASE | the address used in search tags, share picture, sitemap | - (must be set) |

Changing STRIPE_LINK, BOOKING_URL, DEMO_NUMBER or GOATCOUNTER_CODE: edit config.js, commit, push. Nothing else.
Changing SITE_BASE: edit config.js, then run `python tools/build_site.py`, commit, push.

## How the pages are made
`tools/build_site.py` writes every page (home, 5 trade pages, privacy, terms, texting terms, 404, sitemap.xml,
robots.txt). Page text for the home + trade pages is inside that script (the `HOME` and `TRADES` lists); legal text
is in `tools/content/*.html`. Edit there, run the script, never edit the generated .html by hand.
`tools/check_site.py` checks that every internal link and anchor works (prints OK or the broken links).

## Visit counting (GoatCounter)
- Each page counts by its own path: `/`, `/hvac/`, `/plumbing/`, `/electrical/`, `/roofing/`, `/welding/`.
- Links in cold emails should look like `https://localleadkeeper.com/plumbing/?utm_source=email&utm_campaign=plumbing-1&utm_content=a`.
  GoatCounter shows utm_campaign under Campaigns and utm_source as the referrer. utm_content is counted as an
  event named `utm_content: a (/plumbing/)`. Clicks on "Get started" count as events `start-email` / `start-stripe`
  / `start-booking`; the demo-line button as `demo-call`; booking links as `book-call`.
- Visits from localhost are never counted.

## Domain switch (tomorrow, after buying localleadkeeper.com at Cloudflare) - do NOT do this before the domain exists
1. Cloudflare DNS for localleadkeeper.com (all "DNS only" / grey cloud, so GitHub can make the HTTPS certificate):
   - A records for `@`: 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153
   - AAAA records for `@`: 2606:50c0:8000::153, 2606:50c0:8001::153, 2606:50c0:8002::153, 2606:50c0:8003::153
   - CNAME `www` -> `local-lead-keeper.github.io`
2. In this repo: create a file named `CNAME` (no extension) at the top level containing exactly one line:
   `localleadkeeper.com`
3. In `assets/config.js` set `SITE_BASE: "https://localleadkeeper.com/",` then run `python tools/build_site.py`.
4. Commit + push. Then GitHub: repo Settings -> Pages -> Custom domain should show `localleadkeeper.com`
   (type it and Save if not) -> wait for the DNS check -> tick "Enforce HTTPS" (can take up to an hour to appear).
5. Check https://localleadkeeper.com/ and https://local-lead-keeper.github.io/ (the old address should now redirect).
6. GoatCounter: in its settings set the site address to https://localleadkeeper.com.
7. Safety (recommended by GitHub): Organization settings -> Pages -> "Add a domain" to verify localleadkeeper.com
   (one TXT record at Cloudflare), so nobody else can point a GitHub site at it. Never add a wildcard (`*`) DNS record.
Before step 4 works, Cloudflare must be the domain's nameserver (automatic when bought at Cloudflare).

## Retired files
The old site (Google listing care, monthly reports, $297 offer, press-1 demos, sample report PDF) is archived in
`C:\TradingBot_archive\2026-12-10-website-old\` with RESTORE.md.
