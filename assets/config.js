// Local Lead Keeper website settings - the ONLY file to edit for these five values.
// Change a value, save, commit and push. Leave a value as "" (empty) to keep that feature switched off.
// Keep the quotes and the comma at the end of each line.
window.LLK_CONFIG = {
  // Stripe Payment Link for "$80 setup + $120/month" (starts with https://buy.stripe.com/).
  // Empty -> "Get started" opens an email to Connor instead (or the booking page, if BOOKING_URL is set).
  STRIPE_LINK: "",

  // Free booking page for a 10-minute call (for example a Google Calendar booking page; starts with https://).
  // Empty -> every "book a 10-minute call" link stays hidden.
  BOOKING_URL: "",

  // The demo texting number, once the phone companies approve it. Write it like +18335550100 (plus, 1, ten digits).
  // Empty -> the "Call this number, hang up, and watch your phone" box stays hidden; the animated demo shows instead.
  DEMO_NUMBER: "",

  // GoatCounter code for free visit counting (no cookies, no banner). If your GoatCounter dashboard is
  // https://llk.goatcounter.com the code is "llk". Empty -> no counting script is loaded at all.
  GOATCOUNTER_CODE: "",

  // The site's main web address, ending with a slash. Used for search-engine tags, the share picture and the sitemap.
  // To switch domains: change it here, then run  python tools/build_site.py  (rewrites every page + sitemap.xml + robots.txt).
  SITE_BASE: "https://local-lead-keeper.github.io/",
};
