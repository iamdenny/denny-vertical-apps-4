#!/usr/bin/env python3
"""Generate vertical landing pages at scale. Runs in GitHub Actions so
thousands of pages ship with a single push (no per-file approvals)."""
import os, itertools, sys, json, hashlib, html

TARGET = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
START = int(os.environ.get('START', '0'))
BASE = os.environ.get('BASE_URL', 'https://iamdenny.github.io/denny-vertical-apps')
OUT = sys.argv[2] if len(sys.argv) > 2 else "_site"
GA = "G-1468N9BD7R"

TRADES = ("florist bakery butcher cafe restaurant bar pub brewery winery distillery cheese-shop "
"seafood-market produce-stand plant-shop nursery hardware-store bike-shop ski-rental boat-rental "
"party-rental costume-shop jewelry-store tailor dry-cleaner laundromat car-detailing tire-shop "
"mechanic vet-clinic pet-boarding dog-trainer stable music-teacher tutor dance-studio martial-arts "
"yoga-studio pilates-studio gym climbing-gym golf-course tennis-club bowling-alley escape-room "
"pottery-studio art-studio cooking-school language-school driving-school flight-school sailing-school "
"surf-school ski-school summer-camp daycare preschool clinic dentist optician pharmacy funeral-home "
"storage parking coworking photo-studio event-venue church farm-stand apiary egg-farm dairy print-shop "
"sign-shop embroidery screen-printer trophy-shop frame-shop barber salon tattoo-studio photographer "
"caterer food-truck coffee-roaster meal-prep pet-groomer wedding-vendor rental-shop auto-parts "
"wine-shop csa-farm meat-share wholesale-bakery wholesale-florist").split()

ANGLES = [
 ("booking","Booking","online booking with deposits and reminders"),
 ("delivery-date","Delivery Dates","checkout-enforced delivery dates and daily caps"),
 ("capacity","Capacity Caps","daily capacity limits that stop overselling"),
 ("waitlist","Waitlists","waitlists that backfill cancellations automatically"),
 ("subscriptions","Subscriptions","subscriptions with skips, swaps and pauses"),
 ("reminders","Reminders","SMS reminders that cut no-shows"),
 ("deposits","Deposits","deposits and no-show protection at checkout"),
 ("pickup","Pickup Slots","pickup time slots with ready alerts"),
 ("gift-cards","Gift Cards","gift cards that actually get redeemed"),
 ("loyalty","Loyalty","loyalty points without another plastic card"),
]

CITIES = ("new-york los-angeles chicago houston phoenix philadelphia san-antonio san-diego dallas "
"austin jacksonville fort-worth columbus charlotte indianapolis san-francisco seattle denver "
"nashville portland las-vegas memphis louisville baltimore milwaukee albuquerque tucson mesa "
"sacramento atlanta kansas-city omaha raleigh miami oakland tulsa arlington cleveland wichita "
"bakersfield tampa aurora honolulu anaheim lexington stockton riverside corpus-christi orlando "
"st-louis pittsburgh cincinnati anchorage plano lincoln henderson greensboro newark durham "
"chula-vista toledo fort-wayne jersey-city st-petersburg laredo madison chandler scottsdale "
"reno buffalo gilbert glendale north-las-vegas winston-salem chesapeake norfolk fremont garland "
"irving hialeah richmond boise spokane tacoma san-bernardino modesto fontana oxnard moreno-valley "
"fayetteville huntington-beach salt-lake-city grand-rapids amarillo yonkers aurora-il montgomery "
"akron little-rock augusta columbus-ga shreveport").split()


PAIN = {
 "florist": ["Same-day cutoffs and blackout dates (Valentine's, Mother's Day) that generic date pickers ignore",
             "Card messages and recipient details getting separated from the bouquet at checkout",
             "Delivery zones priced by distance, not by what your drivers actually cover"],
 "bakery": ["Custom cake orders landing on days the kitchen is already full",
            "Pickup dates chosen at checkout that production never sees in time",
            "Daily bake sheets rebuilt by hand from order notes every morning"],
 "butcher": ["Cut-to-order weights that don't match the price charged online",
             "Holiday pre-orders overselling past cooler space",
             "Meat-share members who need skips and swaps without emailing you"],
 "csa-farm": ["Members emailing to skip a week, swap items, or hold a box on vacation",
              "Pack lists and pickup routes rebuilt in spreadsheets every week",
              "Season signups, installments and add-ons scattered across tools"],
 "meat-share": ["Variable pack weights versus flat subscription billing",
                "Members who need to pause or swap cuts without a phone call",
                "Pickup-day check-in with no list of who collected what"],
 "wine-shop": ["Age checks and state shipping rules that vary by destination",
               "Wine club shipments members want to skip, swap or gift",
               "Allocation drops that sell out before your regulars see them"],
 "rental-shop": ["Double-bookings when the same item rents online and at the counter",
                 "Deposits and damage holds tracked outside the order",
                 "Return reminders that go out after the item is already late"],
 "auto-parts": ["Fitment questions eating support time",
                "Core charges and returns that don't reconcile with orders",
                "Wholesale buyers who need terms, not card checkout"],
}
def pain_points(trade, audience):
    return PAIN.get(trade) or [f"Orders arriving for days your shop is already full or closed",
            "Dates and notes typed at checkout that staff re-read by hand",
            "Generic apps that charge per feature and still miss how your trade works"]

CSS = """
:root{--ink:#1d1d1f;--sub:#6e6e73;--bg:#fff;--gray:#f5f5f7;--line:#d2d2d7;--blue:#0071e3;--nav:rgba(251,251,253,.8)}
@media(prefers-color-scheme:dark){:root{--ink:#f5f5f7;--sub:#a1a1a6;--bg:#000;--gray:#161617;--line:#424245;--blue:#2997ff;--nav:rgba(22,22,23,.8)}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"SF Pro Display","SF Pro Text","Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased;line-height:1.5}
nav{position:sticky;top:0;z-index:9;background:var(--nav);backdrop-filter:saturate(180%) blur(20px);-webkit-backdrop-filter:saturate(180%) blur(20px);border-bottom:1px solid var(--line)}
nav .in{max-width:1024px;margin:0 auto;padding:12px 22px;display:flex;justify-content:space-between;align-items:center;font-size:14px}
nav b{font-weight:600;letter-spacing:-.01em}nav a{color:var(--blue);text-decoration:none}
.wrap{max-width:1024px;margin:0 auto;padding:0 22px}
.hero{text-align:center;padding:96px 22px 80px}
.eyebrow{color:var(--blue);font-weight:600;font-size:15px;letter-spacing:.02em;text-transform:uppercase;margin:0 0 14px}
h1{font-size:clamp(40px,7vw,72px);line-height:1.05;letter-spacing:-.025em;font-weight:700;margin:0 auto 20px;max-width:860px}
.lede{font-size:clamp(19px,2.6vw,24px);line-height:1.45;color:var(--sub);max-width:700px;margin:0 auto 32px;letter-spacing:-.01em}
.btn{display:inline-block;background:var(--blue);color:#fff;padding:13px 28px;border-radius:980px;font-size:17px;font-weight:500;text-decoration:none;border:0;cursor:pointer}
.btn:hover{filter:brightness(1.08)}
.price-note{margin-top:16px;color:var(--sub);font-size:15px}
section{padding:88px 0}section.gray{background:var(--gray)}
h2{font-size:clamp(32px,5vw,48px);letter-spacing:-.022em;line-height:1.1;font-weight:700;text-align:center;margin:0 auto 16px;max-width:760px}
.sec-sub{text-align:center;color:var(--sub);font-size:19px;max-width:640px;margin:0 auto 48px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}
.card{background:var(--bg);border-radius:18px;padding:32px}
section:not(.gray) .card{background:var(--gray)}
.card h3{margin:0 0 10px;font-size:21px;letter-spacing:-.015em}
.card p{margin:0;color:var(--sub);font-size:17px;line-height:1.55}
.step-n{font-size:15px;font-weight:600;color:var(--blue);margin:0 0 12px}
.big-price{text-align:center;font-size:clamp(56px,9vw,88px);font-weight:700;letter-spacing:-.03em;margin:0}
.big-price span{font-size:21px;font-weight:500;color:var(--sub);letter-spacing:0}
form{max-width:520px;margin:0 auto;background:var(--bg);border-radius:18px;padding:36px;display:grid;gap:14px}
section:not(.gray) form{background:var(--gray)}
input[type=email],input[type=text]{width:100%;padding:14px 16px;border:1px solid var(--line);border-radius:12px;font-size:17px;background:var(--bg);color:var(--ink);font-family:inherit}
input:focus{outline:3px solid rgba(0,113,227,.35);border-color:var(--blue)}
label.check{display:flex;gap:10px;align-items:flex-start;font-size:15px;color:var(--sub)}
form .btn{width:100%;padding:15px}
.note{margin:0;text-align:center;color:var(--sub);font-size:14px}
.faq{max-width:760px;margin:0 auto}
.faq div{padding:26px 0;border-top:1px solid var(--line)}
.faq h3{margin:0 0 8px;font-size:19px;letter-spacing:-.01em}
.faq p{margin:0;color:var(--sub);font-size:17px;line-height:1.55}
.pills{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;max-width:820px;margin:0 auto;padding:0;list-style:none}
.pills a{display:inline-block;padding:9px 18px;border:1px solid var(--line);border-radius:980px;color:var(--ink);text-decoration:none;font-size:15px}
.pills a:hover{border-color:var(--blue);color:var(--blue)}
footer{background:var(--gray);color:var(--sub);font-size:13px;padding:36px 22px;text-align:center}
footer a{color:var(--sub)}
@media(max-width:640px){.hero{padding:64px 22px 56px}section{padding:64px 0}form{padding:28px 22px}}
"""

def price_for(slug):
    return 19 if int(hashlib.md5(slug.encode()).hexdigest(), 16) % 3 else 29

def page(slug, trade, name, audience, aname, adesc, city):
    url = f"{BASE}/{slug}/"
    price = price_for(slug)
    city_name = city.replace('-', ' ').title() if city else None
    where = f" in {city_name}" if city else ""
    headline = f"{aname} for {audience}{where}, without the chaos."
    desc = f"{adesc.capitalize()} for Shopify {audience}{where}. Set up in minutes."
    faqs = [(f"Does {name} work with my existing Shopify store?",
             "Yes. It installs from the Shopify App Store and works inside your current store, theme and checkout."),
            (f"How much does {name} cost?",
             f"${price}/month flat, billed through Shopify. No per-order fees. Waitlist shops get the first month free."),
            ("When does it launch?",
             "We build the verticals shops actually ask for first. Join the waitlist and you get one email at launch.")]
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    siblings = "".join(f'<li><a href="../{trade}-{a[0]}{("-" + city) if city else ""}/">{a[1]}</a></li>' for a in ANGLES if a[1] != aname)
    pain_html = "".join(f'<div class="card"><p>{html.escape(p)}</p></div>' for p in pain_points(trade, audience))
    faq_html = "".join(f"<div><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>" for q, a in faqs)
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
      f'<meta name="viewport" content="width=device-width,initial-scale=1">'
      f'<title>{name} — {aname} for Shopify {audience}{where}</title>'
      f'<meta name="description" content="{desc}">'
      f'<link rel="canonical" href="{url}">'
      f'<meta property="og:title" content="{name}"><meta property="og:description" content="{desc}">'
      f'<meta property="og:type" content="website"><meta property="og:url" content="{url}">'
      f'<script type="application/ld+json">{json.dumps(ld)}</script>'
      f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>'
      f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GA}")</script>'
      f'<style>{CSS}</style></head><body>'
      f'<nav><div class="in"><b>{name}</b><a href="#waitlist">Join the waitlist</a></div></nav>'
      f'<header class="hero"><p class="eyebrow">{name} for Shopify</p><h1>{headline}</h1>'
      f'<p class="lede">{desc} Built for one trade, not stretched across all of them.</p>'
      f'<a class="btn" href="#waitlist">Get my first month free</a>'
      f'<p class="price-note">${price}/month flat. No per-order fees.</p></header>'
      f'<section class="gray"><div class="wrap"><h2>Sound familiar?</h2>'
      f'<p class="sec-sub">The problems generic apps leave on your counter.</p>'
      f'<div class="cards">{pain_html}</div></div></section>'
      f'<section><div class="wrap"><h2>How it works</h2><p class="sec-sub">Set your rules once. Checkout enforces them.</p>'
      f'<div class="cards">'
      f'<div class="card"><p class="step-n">Step 1</p><h3>Install in minutes</h3><p>From the Shopify App Store. No code, no theme surgery.</p></div>'
      f'<div class="card"><p class="step-n">Step 2</p><h3>Set your rules</h3><p>Dates, caps and cutoffs, the way your shop actually runs.</p></div>'
      f'<div class="card"><p class="step-n">Step 3</p><h3>Stop fixing orders</h3><p>Checkout enforces the rules, so staff stop repairing orders by hand.</p></div>'
      f'</div></div></section>'
      f'<section class="gray"><div class="wrap"><h2>One flat price</h2>'
      f'<p class="big-price">${price}<span>/month</span></p>'
      f'<p class="sec-sub">Everything included. No tiers, no per-order fees. Waitlist shops get the first month free.</p></div></section>'
      f'<section id="waitlist"><div class="wrap"><h2>Join the waitlist</h2>'
      f'<p class="sec-sub">We build the verticals shops actually ask for first.</p>'
      f'<form class="w"><input type="email" name="email" required placeholder="you@yourshop.com" aria-label="Email">'
      f'<input type="text" name="shop" required placeholder="Shop name" aria-label="Shop name">'
      f'<label class="check"><input type="checkbox" name="prepay"> I would prepay ${price} for founding pricing</label>'
      f'<button class="btn">Get my first month free</button><p class="n note">One email when we launch. No spam.</p></form></div></section>'
      f'<section class="gray"><div class="wrap"><h2>Questions</h2><div class="faq">{faq_html}</div></div></section>'
      f'<section><div class="wrap"><h2>More for {audience}{where}</h2>'
      f'<ul class="pills">{siblings}</ul></div></section>'
      f'<footer>{name} · A Denny Made tool · <a href="../">All verticals</a></footer>'
      f'<script>document.querySelector(".w").addEventListener("submit",async e=>{{e.preventDefault();const f=new FormData(e.target);'
      f'try{{const r=await fetch("https://formsubmit.co/ajax/hi.iamdenny@gmail.com",{{method:"POST",headers:{{"Content-Type":"application/json"}},'
      f'body:JSON.stringify({{email:f.get("email"),shop:f.get("shop"),prepay:f.get("prepay")?"yes":"no",page:"{slug}",_subject:"{name} waitlist"}})}});'
      f'if(!r.ok)throw 0;e.target.innerHTML="You are on the list. First month free."}}'
      f'catch(x){{document.querySelector(".n").textContent="Email hi.iamdenny@gmail.com to join."}}}})</script></body></html>')

def main():
    os.makedirs(OUT, exist_ok=True)
    urls, links = [], []
    count = 0
    # wave 1: trade x angle
    combos = []
    for trade, (aslug, aname, adesc) in itertools.product(TRADES, ANGLES):
        combos.append((f"{trade}-{aslug}", trade, aname, adesc, None))
    # wave 2: trade x angle x city
    for trade, (aslug, aname, adesc), city in itertools.product(TRADES, ANGLES, CITIES):
        combos.append((f"{trade}-{aslug}-{city}", trade, aname, adesc, city))
    for slug, trade, aname, adesc, city in combos[START:]:
        if count >= TARGET:
            break
        audience = trade.replace('-', ' ') + 's'
        name = ''.join(w.capitalize() for w in trade.split('-')) + aname.replace(' ', '')
        d = os.path.join(OUT, slug)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'index.html'), 'w') as f:
            f.write(page(slug, trade, name, audience, aname, adesc, city))
        urls.append(f"{BASE}/{slug}/")
        if len(links) < 300: links.append((slug, aname + ' for ' + audience))
        count += 1
    # index
    with open(os.path.join(OUT, 'index.html'), 'w') as f:
        f.write(f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
                f'<title>Denny Vertical Apps — Shopify tools by trade</title>'
                f'<meta name="description" content="{count} vertical Shopify apps in validation.">'
                f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>'
                f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GA}")</script>'
                f'<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head>'
                f'<body><nav><div class="in"><b>Denny Vertical Apps</b></div></nav>'
                f'<header class="hero"><p class="eyebrow">Shopify tools by trade</p>'
                f'<h1>Tools built for one trade at a time.</h1>'
                f'<p class="lede">{count} vertical Shopify apps in validation. Join a waitlist — the ones shops actually want get built first.</p></header>'
                f'<section class="gray"><div class="wrap"><ul class="pills">'
                + ''.join(f'<li><a href="{s}/">{t}</a></li>' for s, t in links)
                + '</ul></div></section><footer>Denny Vertical Apps · A Denny Made project</footer></body></html>')
    # sitemaps split 1000 per file
    parts = []
    for i in range(0, len(urls), 1000):
        name = f'sitemap-{i//1000+1}.xml'
        body = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + '\n'.join(f'<url><loc>{u}</loc></url>' for u in urls[i:i+1000]) + '\n</urlset>')
        with open(os.path.join(OUT, name), 'w') as f:
            f.write(body)
        parts.append(name)
    index = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
             + '\n'.join(f'<sitemap><loc>{BASE}/{p}</loc></sitemap>' for p in parts) + '\n</sitemapindex>')
    with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
        f.write(index)
    with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
        f.write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
    print(f'generated {count} pages')

if __name__ == '__main__':
    main()
