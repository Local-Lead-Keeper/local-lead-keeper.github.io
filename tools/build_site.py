"""Builds every page of the Local Lead Keeper website from one place.

Run from anywhere:  python tools/build_site.py
- Reads SITE_BASE from assets/config.js (the one place to switch the domain).
- Writes index.html, the 5 trade pages (hvac/, plumbing/, electrical/, roofing/, welding/), privacy.html,
  terms.html, sms-terms.html, 404.html, sitemap.xml and robots.txt.
- Legal page text lives in tools/content/*.html. Standard library only; prints one line.
"""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
CONTENT = Path(__file__).resolve().parent / "content"
EMAIL = "connor.localleadkeeper@gmail.com"
UPDATED = "2026-12-10"
YEAR = "2026"


def site_base() -> str:
    text = (ROOT / "assets" / "config.js").read_text(encoding="utf-8")
    m = re.search(r'SITE_BASE:\s*"(https://[^"\s]+)"', text)
    if not m:
        raise SystemExit("SITE_BASE missing or not https:// in assets/config.js")
    base = m.group(1)
    return base if base.endswith("/") else base + "/"


BASE = site_base()

CSP = (
    "default-src 'none'; script-src 'self' https://gc.zgo.at; style-src 'self'; "
    "img-src 'self' https://*.goatcounter.com; font-src 'self'; connect-src https://*.goatcounter.com; "
    "manifest-src 'self'; base-uri 'none'; form-action 'none'; require-trusted-types-for 'script'"
)

TICK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
BRAND_SVG = (
    '<svg class="brand-mark" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#0b2a45"/>'
    '<path d="M8 10.5a2.5 2.5 0 0 1 2.5-2.5h11a2.5 2.5 0 0 1 2.5 2.5v7a2.5 2.5 0 0 1-2.5 2.5H14l-4.2 3.6c-.5.4-1.3.1-1.3-.6'
    'V20.4A2.5 2.5 0 0 1 8 18z" fill="#ffffff"/><path d="M12.5 14.2l2.3 2.3 4.7-4.7" fill="none" stroke="#c2410c" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
ICONS = {
    "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "phone": (
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 '
        "19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 "
        '2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>'
    ),
    "tool": (
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.7 6.3a4 4 0 0 0 5 5L22 14l-3 3-2.3-2.3a4 4 0 0 0-5-5'
        'L9 7l3-3z"/><path d="M9 12l-6 6 3 3 6-6"/></svg>'
    ),
}

TRADE_LINKS = [
    ("hvac/", "HVAC"),
    ("plumbing/", "Plumbing"),
    ("electrical/", "Electrical"),
    ("roofing/", "Roofing"),
    ("welding/", "Welding &amp; fabrication"),
]

START_MAIL = "mailto:{}?subject={}&body={}".format(
    EMAIL,
    quote("Get started with Local Lead Keeper"),
    quote(
        "Hi Connor,\n\nI'd like to get started with the missed-call text-back.\n\nBusiness name:\n"
        "Best phone number to reach me:\n\nThanks"
    ),
)

# ---------------------------------------------------------------- page data
HOME = {
    "slug": "",
    "title": "Missed Call Text Back for Local Businesses | Local Lead Keeper",
    "desc": (
        "Miss a call and the caller gets a text from your business in seconds, before they call the next guy. "
        "$120/month + $80 setup. Keep your number. No long-term contract."
    ),
    "eyebrow": "Missed-call text-back for busy local businesses",
    "next": "the next guy",
    "when": "When you're with a customer, on a job or on another call",
    "biz": "Your Business",
    "reply": "Hi, can someone come out this week? Need a quote.",
    "audience": "Owner-run local businesses",
    "service": "Missed-call text-back",
    "tiles": [
        (
            "tool",
            "You're on a job",
            "Hands full, phone buzzing in your pocket. By the time you look, they've moved on.",
        ),
        (
            "phone",
            "You're on another call",
            "The second caller hears ringing or voicemail, hangs up and tries the next name on Google.",
        ),
        (
            "clock",
            "It's after hours",
            "Calls still come in at dinner time and on weekends. A text in the morning keeps you in the running.",
        ),
    ],
    "night": "A caller who rings at 11 PM gets their text at 8 AM the next morning.",
}

TRADES = [
    {
        "slug": "hvac",
        "title": "Missed Call Text Back for HVAC Companies | Local Lead Keeper",
        "desc": (
            "Missed call text back for HVAC companies: when you can't answer a no-heat or no-AC call, the caller gets a "
            "text from your business in seconds. $120/month + $80 setup. Keep your number."
        ),
        "eyebrow": "Missed-call text-back for HVAC companies",
        "next": "the next HVAC company",
        "when": "When you're in an attic, on a roof or under a unit",
        "biz": "Your HVAC Company",
        "reply": "Our furnace stopped working and the house is getting cold. Can someone come today?",
        "audience": "HVAC companies",
        "service": "Missed-call text-back for HVAC companies",
        "tiles": [
            (
                "clock",
                "No heat at dinner time",
                "A family with a dead furnace calls you first. If nobody answers, they call the next number they find.",
            ),
            (
                "phone",
                "AC quits in a heat wave",
                "On hot days the phone rings all day. Every call you can't take is a job someone else can get.",
            ),
            (
                "tool",
                "You're in an attic or a crawl space",
                "You can't answer with your hands full. A text in seconds tells them you got their call.",
            ),
        ],
        "night": "A no-heat call at 11 PM gets its text at 8 AM. You still get the missed-call alert, so if you take night emergencies you can call back yourself.",
    },
    {
        "slug": "plumbing",
        "title": "Missed Call Text Back for Plumbers | Local Lead Keeper",
        "desc": (
            "Missed call text back for plumbers: when you can't answer a call about a burst pipe or a leak, the caller "
            "gets a text from your business in seconds. $120/month + $80 setup. Keep your number."
        ),
        "eyebrow": "Missed-call text-back for plumbers",
        "next": "the next plumber",
        "when": "When you're under a sink or in the middle of a job",
        "biz": "Your Plumbing Company",
        "reply": "A pipe burst under the kitchen sink and there's water everywhere. Can you come out?",
        "audience": "Plumbers",
        "service": "Missed-call text-back for plumbers",
        "tiles": [
            (
                "clock",
                "Burst pipe, water on the floor",
                "Nobody waits on a leak. If you can't pick up, they call the next plumber right away.",
            ),
            (
                "phone",
                "Water heater out",
                "No hot water is urgent for them. A quick text tells them they reached a real business that got their call.",
            ),
            (
                "tool",
                "You're under a sink",
                "Wet hands, phone in the truck. The text goes out for you while you finish the job.",
            ),
        ],
        "night": "A burst-pipe call at 11 PM gets its text at 8 AM. You still get the missed-call alert, so if you take night emergencies you can call back yourself.",
    },
    {
        "slug": "electrical",
        "title": "Missed Call Text Back for Electricians | Local Lead Keeper",
        "desc": (
            "Missed call text back for electricians: when you can't answer a call about a power problem or a quote, the "
            "caller gets a text from your business in seconds. $120/month + $80 setup. Keep your number."
        ),
        "eyebrow": "Missed-call text-back for electricians",
        "next": "the next electrician",
        "when": "When you're up a ladder or working in a panel",
        "biz": "Your Electric Company",
        "reply": "Half our outlets stopped working and the breaker keeps tripping. Can you take a look this week?",
        "audience": "Electricians",
        "service": "Missed-call text-back for electricians",
        "tiles": [
            (
                "clock",
                "Power's out in half the house",
                "Callers with a power problem want an answer fast. If it rings out, they keep dialing.",
            ),
            (
                "phone",
                "Panel and EV charger quotes",
                "Bigger jobs start with one phone call. Miss it and the quote can go to someone else.",
            ),
            (
                "tool",
                "You're up a ladder or in a panel",
                "You shouldn't grab the phone mid-job. The text answers for you.",
            ),
        ],
        "night": "A call about a power problem at 11 PM gets its text at 8 AM. You still get the missed-call alert, so you can call back yourself if it can't wait.",
    },
    {
        "slug": "roofing",
        "title": "Missed Call Text Back for Roofers | Local Lead Keeper",
        "desc": (
            "Missed call text back for roofers: when you can't answer a call about a storm leak or a roof quote, the "
            "caller gets a text from your business in seconds. $120/month + $80 setup. Keep your number."
        ),
        "eyebrow": "Missed-call text-back for roofers",
        "next": "the next roofer",
        "when": "When you're up on a roof",
        "biz": "Your Roofing Company",
        "reply": "Storm last night and now water is coming through the ceiling. Can someone check the roof?",
        "audience": "Roofing contractors",
        "service": "Missed-call text-back for roofers",
        "tiles": [
            (
                "clock",
                "Storm leaks",
                "After a storm, homeowners call roofer after roofer until someone answers. Answer first, by text.",
            ),
            (
                "tool",
                "You're up on a roof",
                "You can't climb down for every call. The text goes out while you keep working.",
            ),
            (
                "phone",
                "Repair and replacement quotes",
                "A roof is a big job. Don't let one go to voicemail and then to someone else.",
            ),
        ],
        "night": "A storm-leak call at 11 PM gets its text at 8 AM. You still get the missed-call alert, so you can call back yourself if you want to.",
    },
    {
        "slug": "welding",
        "title": "Missed Call Text Back for Welders and Fab Shops | Local Lead Keeper",
        "desc": (
            "Missed call text back for welders and fabrication shops: when you can't answer a call about a repair or a "
            "mobile job, the caller gets a text from your business in seconds. $120/month + $80 setup."
        ),
        "eyebrow": "Missed-call text-back for welding and fabrication",
        "next": "the next welder",
        "when": "When your hood is down and the arc is going",
        "biz": "Your Welding Shop",
        "reply": "Need a trailer hitch welded and a gate repaired. Do you do mobile work?",
        "audience": "Welding and fabrication shops",
        "service": "Missed-call text-back for welders and fabrication shops",
        "tiles": [
            (
                "tool",
                "Hood down, mid-weld",
                "You can't stop a bead to answer. The caller gets a text instead of a phone that rings out.",
            ),
            (
                "phone",
                "Out on a mobile welding job",
                "On a farm, a job site or a roadside repair, the shop phone rings with nobody there.",
            ),
            (
                "clock",
                "Shop fabrication quotes",
                "Railings, gates, trailers, custom parts: each quote call could be a good job. Keep it.",
            ),
        ],
        "night": "A call at 11 PM gets its text at 8 AM. You still get the missed-call alert, so you can call back yourself if you want to.",
    },
]


# ---------------------------------------------------------------- shared shell
def head(title, desc, path, rel, ld=None, noindex=False, og_title=None):
    url = BASE + path
    og_img = BASE + "assets/img/og.png"
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    ld_html = (
        '<script type="application/ld+json">\n'
        + json.dumps(ld, indent=2, ensure_ascii=False).replace("</", "<\\/")
        + "\n</script>\n"
        if ld
        else ""
    )
    canon = "" if noindex else f'<link rel="canonical" href="{escape(url)}">\n'
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
{robots}{canon}<meta property="og:type" content="website">
<meta property="og:site_name" content="Local Lead Keeper">
<meta property="og:title" content="{escape(og_title or title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{escape(url)}">
<meta property="og:image" content="{escape(og_img)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Local Lead Keeper: Missed a call? They get a text from you in seconds.">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b2a45">
<link rel="icon" href="{rel}assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{rel}assets/img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{rel}assets/img/apple-touch-icon.png">
<link rel="preload" href="{rel}assets/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{rel}assets/css/site.css">
<script src="{rel}assets/config.js" defer></script>
<script src="{rel}assets/js/site.js" defer></script>
{ld_html}"""


def header(home, anchor_prefix):
    nav = "".join(
        f'\n      <a href="{anchor_prefix}#{a}">{t}</a>'
        for a, t in (
            ("how", "How it works"),
            ("try", "Try it"),
            ("cost", "Cost of missed calls"),
            ("price", "Price"),
            ("faq", "FAQ"),
        )
    )
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-row">
    <a class="brand" href="{home}" aria-label="Local Lead Keeper, home">
      {BRAND_SVG}
      <span class="brand-name">Local Lead <span>Keeper</span></span>
    </a>
    <nav class="nav" id="site-nav" aria-label="Main">{nav}
    </nav>
    <a class="btn btn-sm header-cta" href="{anchor_prefix}#price">Get started</a>
    <button class="menu-btn" type="button" aria-controls="site-nav" aria-expanded="false" aria-label="Open menu">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-open" d="M4 7h16M4 12h16M4 17h16"/><path class="i-close" d="M6 6l12 12M18 6L6 18"/></svg>
    </button>
  </div>
</header>
"""


def footer(rel, home):
    trades = "".join(f'\n          <li><a href="{rel}{p}">{t}</a></li>' for p, t in TRADE_LINKS)
    return f"""<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <p class="footer-brand">Local Lead Keeper</p>
      <p>Missed-call text-back for busy local businesses.</p>
      <p>Operated by Connor Haas, Norfolk, Virginia. Local Lead Keeper is a registered assumed name in Virginia.</p>
    </div>
    <nav aria-label="Trades">
      <p class="footer-h">For your trade</p>
      <ul class="footer-links">
          <li><a href="{home}">All local businesses</a></li>{trades}
      </ul>
    </nav>
    <nav aria-label="Footer">
      <p class="footer-h">Info</p>
      <ul class="footer-links">
          <li><a href="{rel}privacy.html">Privacy</a></li>
          <li><a href="{rel}terms.html">Terms</a></li>
          <li><a href="{rel}sms-terms.html">Texting terms</a></li>
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
      </ul>
    </nav>
  </div>
  <div class="wrap"><p class="copyright">&copy; {YEAR} Local Lead Keeper. All rights reserved.</p></div>
</footer>
"""


def document(head_html, body_html, comment=""):
    return f"""<!doctype html>
{comment}<html lang="en">
<head>
{head_html}</head>
<body>
{body_html}</body>
</html>
"""


# ---------------------------------------------------------------- landing page
def ld_service(d, url):
    data = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": d["service"],
        "serviceType": "Missed call text back",
        "description": d["desc"],
        "url": url,
        "areaServed": {"@type": "Country", "name": "United States"},
        "audience": {"@type": "BusinessAudience", "name": d["audience"]},
        "provider": {
            "@type": "LocalBusiness",
            "name": "Local Lead Keeper",
            "url": BASE,
            "email": EMAIL,
            "image": BASE + "assets/img/og.png",
            "logo": BASE + "assets/img/apple-touch-icon.png",
            "founder": {"@type": "Person", "name": "Connor Haas"},
            "address": {
                "@type": "PostalAddress",
                "addressLocality": "Norfolk",
                "addressRegion": "VA",
                "addressCountry": "US",
            },
            "areaServed": {"@type": "Country", "name": "United States"},
        },
        "offers": {
            "@type": "Offer",
            "price": "120.00",
            "priceCurrency": "USD",
            "description": "$120 per month, month to month (cancel with 30 days' notice), plus an $80 one-time setup fee.",
        },
    }
    return data


def ticks(items):
    return "".join(f"\n          <li>{TICK}<span>{t}</span></li>" for t in items)


def landing(d):
    slug = d["slug"]
    rel = "../" if slug else ""
    home = rel or "./"
    path = f"{slug}/" if slug else ""
    url = BASE + path
    biz = escape(d["biz"])
    reply = escape(d["reply"])
    nxt = d["next"]
    first_text = f'Hi, this is <span class="biz" data-biz="{biz}">{biz}</span> - sorry we missed your call! How can we help? Reply STOP to opt out.'
    first_plain = f"Hi, this is {biz} - sorry we missed your call! How can we help? Reply STOP to opt out."
    tiles = "".join(
        f"""
      <div class="tile">
        <span class="tile-icon">{ICONS[i]}</span>
        <h3>{escape(t)}</h3>
        <p>{escape(p)}</p>
      </div>"""
        for i, t, p in d["tiles"]
    )
    trades = "".join(
        f'\n        <li><a href="{rel}{p}"{' aria-current="page"' if p == path else ""}>{t}</a></li>'
        for p, t in TRADE_LINKS
    )
    all_link = (
        f'<li><a href="{home}"{' aria-current="page"' if not slug else ""}>All local businesses</a></li>'
    )
    start_btn = (
        f'<a class="btn btn-block" data-start data-goatcounter-click="start-email" href="{escape(START_MAIL)}" '
        f'data-label-stripe="Get started - $80 setup + $120/month" data-label-book="Get started - book a 10-minute call">'
        "Get started - email me</a>"
    )
    questions = (
        '<p>Questions? Reply to my email, or write to <a href="mailto:' + EMAIL + '">' + EMAIL + "</a>"
        '<span data-booking hidden>, or <a data-booking-link href="#price" data-goatcounter-click="book-call">book a 10-minute call</a></span>.</p>'
    )

    body = f"""
<main id="main">

<section class="hero" aria-labelledby="hero-h">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow">{escape(d["eyebrow"])}</p>
      <h1 id="hero-h">Missed a call? They get a text from you in seconds &ndash; before they call {
        escape(nxt)
    }.</h1>
      <p class="lead">{
        escape(d["when"])
    }, your caller gets one friendly text from your business. Their reply comes straight to your cell. Your number stays the same.</p>
      <ul class="hero-ticks">{
        ticks(
            [
                "Your phone number stays the same",
                "No long-term contract: month to month",
                "Usually live within a week",
            ]
        )
    }
      </ul>
      <div class="hero-cta">
        <a class="btn" href="#price">Get started</a>
        <a class="text-link" href="#try">or see it work first</a>
      </div>
      <p class="hero-price">$120/month + $80 one-time setup.</p>
    </div>
    <figure class="phone-fig">
      <div class="phone" role="img" aria-label="Example: a caller's phone shows a text from {biz}: {
        first_plain
    } The caller replies: {reply}">
        <div class="phone-screen" aria-hidden="true">
          <div class="phone-notch"></div>
          <div class="phone-top">
            <span class="phone-avatar"><svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7z"/></svg></span>
            <p class="phone-contact">Toll-free texting number</p>
            <p class="phone-sub">Text Message &middot; Today 2:14 PM</p>
          </div>
          <div class="phone-msgs">
            <p class="bubble in">{first_text}</p>
            <p class="bubble out">{reply}</p>
            <p class="meta right">Delivered</p>
          </div>
          <div class="phone-input">Text Message</div>
        </div>
      </div>
      <figcaption class="phone-cap">The real text your callers get, with your business name. (Example reply.)</figcaption>
    </figure>
  </div>
</section>

<section class="section" id="why" aria-labelledby="why-h">
  <div class="wrap">
    <div class="head">
      <h2 id="why-h">Sound familiar?</h2>
      <p class="section-lead">Lots of callers don't leave a voicemail. They just call the next name on Google. A text from you in seconds tells them they reached a real business that will get back to them.</p>
    </div>
    <div class="tiles">{tiles}
    </div>
  </div>
</section>

<section class="section soft" id="how" aria-labelledby="how-h">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">How it works</p>
      <h2 id="how-h">Three steps, and I do most of the work</h2>
    </div>
    <ol class="steps">
      <li class="step">
        <span class="step-num" aria-hidden="true">1</span>
        <h3>You sign up</h3>
        <p>Pay online, then fill in a short form about your business and pick how your text should read.</p>
        <span class="step-time">A few minutes</span>
      </li>
      <li class="step">
        <span class="step-num" aria-hidden="true">2</span>
        <h3>I set it up</h3>
        <p>I get your toll-free texting number, register it with the phone companies so your texts get delivered, and load your business name. You can follow each step on your own status page.</p>
        <span class="step-time">Phone-company approval: about 3 business days</span>
      </li>
      <li class="step">
        <span class="step-num" aria-hidden="true">3</span>
        <h3>You forward missed calls</h3>
        <p>You turn on "forward calls I don't answer" on your business phone. I send you the exact steps for your phone company. Then we run a test call and you're live.</p>
        <span class="step-time">About 2 minutes</span>
      </li>
    </ol>
    <div class="keep-number">
      {TICK}
      <p><strong>Your number stays the same.</strong> Customers still call the number on your truck, your cards and your Google listing. Only calls you don't answer go to the text-back line. Setup is usually live within a week.</p>
    </div>
  </div>
</section>

<section class="section" id="try" aria-labelledby="try-h">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">Try it yourself</p>
      <h2 id="try-h">See exactly what your callers get</h2>
    </div>
    <div class="try-grid">
      <div>
        <div class="demo-call" data-demo-call hidden>
          <h3>Call this number, hang up, and watch your phone</h3>
          <p>It's my own text-back line: <strong data-demo-number></strong>. You'll hear the greeting, then get one text. Reply STOP any time. Msg &amp; data rates may apply.</p>
          <a class="btn" data-demo-tel data-goatcounter-click="demo-call" href="#try">Call the demo line</a>
        </div>
        <div class="card" data-demo>
          <span class="example-tag">Example</span>
          <h3 data-demo-fallback>Here's what happens when you miss a call</h3>
          <p class="demo-caption" aria-live="off" data-intro="Press Play to watch a missed call turn into a text."></p>
          <div class="demo-controls">
            <button class="dbtn dbtn-play" type="button">Play</button>
            <button class="dbtn dbtn-pause" type="button" disabled>Pause</button>
          </div>
          <div class="demo-stage" aria-hidden="true">
            <div class="mini">
              <div class="mini-screen">
                <p class="mini-label">Your caller's phone</p>
                <div class="call-card" data-step="1" data-until="4" hidden>
                  <p class="call-state">Calling</p>
                  <p class="call-who"><span data-biz="{biz}">{biz}</span></p>
                  <p class="call-state ringing" data-step="1" data-until="2" hidden>Ringing...</p>
                  <p class="call-state" data-step="2" data-until="3" hidden>No answer: greeting plays</p>
                  <p class="call-state" data-step="3" data-until="4" hidden>Call ended</p>
                </div>
                <p class="greet" data-step="2" data-until="4" hidden>"Hi, you've reached <span data-biz="{
        biz
    }">{
        biz
    }</span>. Sorry we can't get to the phone right now. Leave a message, and we'll also send you a text in a moment so you can reach us easily."</p>
                <p class="meta" data-step="4">Text Message &middot; 2:14 PM</p>
                <p class="bubble in" data-step="4">Hi, this is <span data-biz="{biz}">{
        biz
    }</span> - sorry we missed your call! How can we help? Reply STOP to opt out.</p>
                <p class="bubble out" data-step="5">{reply}</p>
              </div>
            </div>
            <div class="mini">
              <div class="mini-screen">
                <p class="mini-label">Your cell phone</p>
                <p class="alert-card" data-step="4"><b>Missed call alert</b>(757) 555-0142 called at 2:14 PM. We texted them. Voicemail: tap to listen.</p>
                <p class="alert-card" data-step="6"><b>Their reply</b>(757) 555-0142: "{reply}"</p>
                <p class="alert-card" data-step="7"><b>You</b>Call or text them back when you're free.</p>
              </div>
            </div>
          </div>
          <ol class="demo-steps">
            <li data-ms="2600">A customer calls your business. You're busy and can't pick up.</li>
            <li data-ms="5200">The call goes to your text-back line. They hear a short greeting that says a text is coming, and they can leave a message.</li>
            <li data-ms="2000">They hang up.</li>
            <li data-ms="3800">Within seconds they get one text from your business. You get an alert with their number, the time and the voicemail.</li>
            <li data-ms="3000">They text back what they need.</li>
            <li data-ms="3000">Their reply comes straight to your cell.</li>
            <li data-ms="3200">You call or text them back when you're free, before they call {
        escape(nxt)
    }.</li>
          </ol>
          <p class="card-note">Made-up example: the phone number is fictional and the wording of your alerts may differ slightly.</p>
        </div>
      </div>

      <div class="card">
        <h3><label for="biz-name">Type your business name</label></h3>
        <p class="card-note">See the exact text your callers would get.</p>
        <div class="field">
          <input type="text" id="biz-name" maxlength="60" autocomplete="organization" placeholder="{
        biz
    }" spellcheck="false">
        </div>
        <fieldset class="field">
          <legend>Who is the text from?</legend>
          <label class="choice"><input type="radio" name="text-style" value="we" checked><span>Your business<small>"Hi, this is [business] - sorry we missed your call!..."</small></span></label>
          <label class="choice"><input type="radio" name="text-style" value="me"><span>You, by first name<small>"Hey, it's [you] with [business] - sorry I missed your call!..."</small></span></label>
        </fieldset>
        <div class="field" id="first-wrap" hidden>
          <label for="first-name">Your first name <span class="hint">Optional</span></label>
          <input type="text" id="first-name" maxlength="20" autocomplete="given-name" spellcheck="false">
        </div>
        <div class="preview-out">
          <p class="mini-label">Your caller sees</p>
          <p class="bubble in preview-bubble" id="preview-text">{first_plain}</p>
          <p class="count" aria-live="polite"><span id="preview-count">{
        len(first_plain)
    } of 160 characters</span><span id="preview-fit" class="ok">Fits in one text</span></p>
          <p class="preview-note" id="preview-note" aria-live="polite"></p>
          <p class="preview-note">Plain letters only and under 160 characters, so it arrives as one clean text. Your business name is always in it (the phone companies require that), and it always ends with "Reply STOP to opt out."</p>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section soft" id="cost" aria-labelledby="cost-h">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">Missed-call cost calculator</p>
      <h2 id="cost-h">What do missed calls cost you?</h2>
      <p class="section-lead">Put in your own numbers. This is a rough estimate, not a promise.</p>
    </div>
    <div class="calc">
      <div class="calc-inputs card">
        <div class="field">
          <label for="calc-calls">Missed calls a week <span class="hint">Calls you couldn't answer</span></label>
          <input type="number" id="calc-calls" inputmode="decimal" min="0" max="1000" step="1" value="5">
        </div>
        <div class="field">
          <label for="calc-job">Average job value <span class="hint">What a typical job is worth to you</span></label>
          <div class="input-unit"><span aria-hidden="true">$</span><input type="number" id="calc-job" inputmode="decimal" min="0" max="1000000" step="10" value="300"></div>
        </div>
        <div class="field">
          <label for="calc-share">Share who call someone else <span class="hint">Your best guess. 50% is just a starting point.</span></label>
          <div class="input-unit"><input type="number" id="calc-share" inputmode="decimal" min="0" max="100" step="5" value="50"><span aria-hidden="true">%</span></div>
        </div>
      </div>
      <div class="calc-result" aria-live="polite">
        <p>Money walking away each month <strong>(estimate)</strong></p>
        <p class="big" id="calc-money">$3,250</p>
        <p class="calc-math" id="calc-math">5 missed calls a week &times; 4.33 weeks &times; 50% who call someone else = about 10.8 jobs a month, &times; $300 each.</p>
        <div class="calc-vs"><span>Local Lead Keeper:</span><span class="price">$120/month</span></div>
        <p id="calc-cover">One job a month that you'd otherwise lose, at your average of $300, is more than the $120.</p>
      </div>
    </div>
    <p class="calc-disclaimer">An estimate with your own numbers: missed calls a week &times; 4.33 weeks in a month &times; the share who call someone else &times; your average job. A text gives you a better chance to win those callers back. It can't promise they'll book.</p>
  </div>
</section>

<section class="section" id="price" aria-labelledby="price-h">
  <div class="wrap">
    <div class="head">
      <p class="eyebrow">Price</p>
      <h2 id="price-h">One simple price. No long-term contract.</h2>
    </div>
    <div class="price-wrap">
      <div class="price-card">
        <p class="price-line"><span class="price-big">$120</span><span class="price-per">/month</span></p>
        <p class="price-setup">+ $80 one-time setup</p>
        <ul class="ticks">{
        ticks(
            [
                "One text to each mobile caller you miss, in seconds (at most one a day; night calls get it the next morning)",
                "Your own toll-free texting number, registered with the phone companies",
                "Your choice of wording: from the business, or from you by first name",
                "An alert on your cell for each missed call: their number, the time and the voicemail",
                "Customer replies come straight to your cell",
                "Quiet hours: late-night callers get their text in the morning",
                "STOP and HELP replies handled for you",
                "Set up for you, with a private status page",
                "Month to month. Cancel with 30 days' notice",
            ]
        )
    }
        </ul>
        {start_btn}
        <p class="price-terms" data-start-note hidden>Secure checkout by Stripe. After you pay, you go straight to a short form about your business.</p>
        <p class="price-terms" data-email-note hidden>Email me and I'll send you the sign-up link and answer any questions.</p>
        <div class="questions">
          {questions}
        </div>
      </div>
      <div>
        <h3>What happens after you sign up</h3>
        <ol class="after-pay">
          <li><p>You get a thank-you email right away, with a link to your private status page.</p></li>
          <li><p>You fill in a short form: your business name, your cell for alerts, and how your text should read.</p></li>
          <li><p>I set up your texting number and send it to the phone companies for approval (about 3 business days).</p></li>
          <li><p>You turn on forwarding for calls you don't answer. It takes about 2 minutes, and I send the steps for your phone company.</p></li>
          <li><p>We run a test call. Then you're live, usually within a week of signing up.</p></li>
        </ol>
        <div class="promise">
          <p><strong>My setup promise:</strong> if I can't get your setup working, you get back everything you paid: the $80 setup and your first month. No long-term contract. Your phone number was always yours and stays yours.</p>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section soft" id="faq" aria-labelledby="faq-h">
  <div class="wrap narrow">
    <div class="head">
      <h2 id="faq-h">Questions owners ask</h2>
    </div>
    <div class="faq">
      <details>
        <summary>Do I keep my phone number?</summary>
        <div><p>Yes. Nothing changes for your customers. You only turn on forwarding for calls you don't answer, so those calls go to your text-back line. Calls you pick up work exactly like today.</p></div>
      </details>
      <details>
        <summary>What does the text say?</summary>
        <div><p>You pick one of two versions:</p>
        <p>"Hi, this is [your business] - sorry we missed your call! How can we help? Reply STOP to opt out."</p>
        <p>"Hey, it's [your first name] with [your business] - sorry I missed your call! How can I help? Reply STOP to opt out."</p>
        <p>Your business name is always in it, it never promises a call-back time, and there are no links or ads. Try it in the box above.</p></div>
      </details>
      <details>
        <summary>What happens when they reply?</summary>
        <div><p>Their reply is forwarded to your cell as a text, with their number. You call or text them back from your own phone when you're free.</p></div>
      </details>
      <details>
        <summary>What about landlines?</summary>
        <div><p><strong>If the caller is on a landline:</strong> texts can't reach landlines, so they don't get one. You still get the missed-call alert with their number and voicemail, so you can call back.</p>
        <p><strong>If your business phone is a landline:</strong> that's usually fine, as long as your phone company lets you forward calls you don't answer. If it can't be made to work, you get your $80 setup fee back.</p></div>
      </details>
      <details>
        <summary>What about calls at night?</summary>
        <div><p>Texts only go out between 8 AM and 9 PM your local time, or a shorter window if your state requires it. {
        escape(d["night"])
    }</p></div>
      </details>
      <details>
        <summary>What if someone replies STOP?</summary>
        <div><p>They get one confirmation and are never texted from your number again. HELP gets a short reply with your business name and how to reach you. You don't have to do anything.</p></div>
      </details>
      <details>
        <summary>Can I cancel anytime?</summary>
        <div><p>Yes. It's month to month: email me and your plan ends 30 days later. If a monthly charge lands inside those 30 days, it's a full month and your text-back stays on until that month ends. No long-term contract and no cancellation fee. When you leave, you turn off the forwarding (I'll send the steps) and your phone works just like before.</p></div>
      </details>
      <details>
        <summary>What if you can't get it working?</summary>
        <div><p>Then you get back everything you paid: the $80 setup and your first month. For example: if the phone companies won't approve your texting number, or your phone company can't forward your missed calls to it. Normal cancellations don't get a refund.</p></div>
      </details>
      <details>
        <summary>Is it legal?</summary>
        <div><p>It's built to follow the texting rules. The text is informational, not marketing, and only goes to someone who just called your business. When a text is coming, the greeting says so. Every text has your business name and "Reply STOP to opt out", and STOP always works. Your texting number is registered with the phone companies before any text goes out, texts only go out during daytime hours, and each caller gets at most one text a day.</p>
        <p>I'm not a lawyer, and this isn't legal advice. If you have a special situation, ask your own lawyer. The details are in my <a href="{
        rel
    }sms-terms.html">texting terms</a>.</p></div>
      </details>
      <details>
        <summary>How long until it's live?</summary>
        <div><p>Usually within a week. Phone-company approval of your texting number takes about 3 business days. Then you do your 2-minute forwarding step and we run a test call. If anything takes longer, you'll see it on your status page and I'll tell you why.</p></div>
      </details>
      <details>
        <summary>Can callers still leave a voicemail?</summary>
        <div><p>Yes. The greeting says your business name, invites them to leave a message and tells them a text is on the way. You get a link to the voicemail in your missed-call alert.</p></div>
      </details>
      <details>
        <summary>Why a toll-free texting number?</summary>
        <div><p>The phone companies usually approve toll-free texting numbers faster, so you're live sooner. Callers know who it is because your business name is in every text.</p></div>
      </details>
    </div>
  </div>
</section>

<section class="section dark" id="about" aria-labelledby="about-h">
  <div class="wrap trust">
    <div>
      <p class="eyebrow">Who you'll work with</p>
      <h2 id="about-h">A real person in Norfolk, Virginia</h2>
      <p class="section-lead">I'm Connor Haas. Local Lead Keeper is my own small business, a registered assumed name in Virginia. I set up every client myself, and you deal with me directly by email.</p>
      <p>I'm new, so you won't find reviews here yet, and I won't fake any. Instead you get a setup promise, no long-term contract, and a status page that shows every step.</p>
    </div>
    <div class="trust-card">
      <ul class="ticks">{
        ticks(
            [
                "Everything refunded if I can't get it working",
                "Month to month, 30 days' notice to cancel",
                "Your phone number stays yours",
                "No marketing texts to your customers, ever",
                "You reach me directly",
            ]
        )
    }
      </ul>
    </div>
  </div>
</section>

<section class="final" aria-labelledby="final-h">
  <div class="wrap narrow center">
    <h2 id="final-h">Stop losing the calls you miss.</h2>
    <p class="section-lead">$120/month + $80 setup. Usually live within a week.</p>
    <a class="btn" href="#price">Get started</a>
    <p>Built for busy trades and local businesses:</p>
    <ul class="trades">
        {all_link}{trades}
    </ul>
  </div>
</section>

</main>
"""
    ld = ld_service(d, url)
    html = document(
        head(d["title"], d["desc"], path, rel, ld=ld),
        header(home, "") + body + footer(rel, home),
    )
    out = ROOT / slug / "index.html" if slug else ROOT / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8", newline="\n")
    return path


# ---------------------------------------------------------------- legal pages + 404
LEGAL = [
    (
        "privacy.html",
        "Privacy Policy | Local Lead Keeper",
        "How Local Lead Keeper handles information: website visitors, clients, and the people who call our clients.",
    ),
    (
        "terms.html",
        "Terms | Local Lead Keeper",
        "Terms for the Local Lead Keeper website and the missed-call text-back service: price, billing, cancelling and the setup refund.",
    ),
    (
        "sms-terms.html",
        "Texting Terms | Local Lead Keeper",
        "Texting terms for the Local Lead Keeper missed-call text-back: who gets a text, how often, quiet hours, and how to stop (STOP) or get help (HELP).",
    ),
    (
        "sms-opt-in.html",
        "How Callers Agree to Get Our Text | Local Lead Keeper",
        "Step by step: how a caller agrees to get one text from the Local Lead Keeper missed-call text-back, and how to stop (STOP) or get help (HELP).",
    ),
]
AI_NOTE = "<!-- Draft by AI - lawyer review when affordable -->\n"


def legal(name, title, desc):
    body_html = (CONTENT / name).read_text(encoding="utf-8").replace("{{EMAIL}}", EMAIL)
    main = f'<main id="main">\n{body_html}\n</main>\n'
    html = document(
        head(title, desc, name, ""),
        header("./", "./") + main + footer("", "./"),
        comment=AI_NOTE,
    )
    (ROOT / name).write_text(html, encoding="utf-8", newline="\n")
    return name


def not_found():
    # 404 is served for any missing path, so links here start with "/" (site root) instead of being relative.
    body_html = f"""<main id="main">
<section class="notfound">
  <div class="wrap narrow">
    <p class="big" aria-hidden="true">404</p>
    <h1>Sorry, that page isn't here.</h1>
    <p>The link may be old or mistyped. Everything about the missed-call text-back is on the home page.</p>
    <p><a class="btn" href="/">Go to the home page</a></p>
    <p>Looking for something? Email me: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  </div>
</section>
</main>
"""
    html = document(
        head(
            "Page not found | Local Lead Keeper",
            "This page could not be found.",
            "404.html",
            "/",
            noindex=True,
        ),
        header("/", "/") + body_html + footer("/", "/"),
    )
    (ROOT / "404.html").write_text(html, encoding="utf-8", newline="\n")


def sitemap(paths):
    urls = "".join(
        f"  <url>\n    <loc>{escape(BASE + p)}</loc>\n    <lastmod>{UPDATED}</lastmod>\n  </url>\n"
        for p in paths
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls
        + "</urlset>\n",
        encoding="utf-8",
        newline="\n",
    )
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8", newline="\n"
    )


def main():
    paths = [landing(HOME)] + [landing(t) for t in TRADES]
    paths += [legal(*x) for x in LEGAL]
    not_found()
    sitemap(paths)
    print(f"OK: built {len(paths) + 1} pages + sitemap.xml + robots.txt for {BASE}")


if __name__ == "__main__":
    main()
