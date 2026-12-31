#!/usr/bin/env python3
"""Generate vertical landing pages at scale. Runs in GitHub Actions so
thousands of pages ship with a single push (no per-file approvals)."""
import os, itertools, sys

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

def page(slug, name, audience, headline, desc, price):
    url = f"{BASE}/{slug}/"
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
      f'<meta name="viewport" content="width=device-width,initial-scale=1">'
      f'<title>{name} — for Shopify {audience}</title>'
      f'<meta name="description" content="{desc}">'
      f'<link rel="canonical" href="{url}">'
      f'<meta property="og:title" content="{name}"><meta property="og:description" content="{desc}">'
      f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>'
      f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GA}")</script>'
      f'<style>body{{font-family:Georgia,serif;background:#faf7f2;color:#26201a;max-width:820px;margin:0 auto;padding:64px 24px}}'
      f'h1{{font-size:clamp(34px,6vw,58px);font-weight:500;line-height:1.08}}p{{font-size:20px;line-height:1.6}}'
      f'form{{background:#fff;border:1px solid #eadfd2;border-radius:16px;padding:28px;display:grid;gap:14px}}'
      f'input{{padding:12px;border:1px solid #d8c8b6;border-radius:10px;font-size:16px;width:100%}}'
      f'button{{background:#a34a24;color:#fff;border:0;padding:15px;border-radius:999px;font-size:16px;font-weight:600}}</style></head><body>'
      f'<h1>{headline}</h1><p>{desc} No plan tiers locking the good parts away.</p>'
      f'<p style="font-size:44px">${price}/month flat</p><p>Waitlist shops get the first month free.</p>'
      f'<form class="w"><input type="email" name="email" required placeholder="you@yourshop.com">'
      f'<input type="text" name="shop" required placeholder="Shop name">'
      f'<label><input type="checkbox" name="prepay" style="width:auto"> I would prepay ${price} for founding pricing</label>'
      f'<button>Get my first month free</button><p class="n">One email when we launch. No spam.</p></form>'
      f'<p><a href="../">All verticals</a></p>'
      f'<script>document.querySelector(".w").addEventListener("submit",async e=>{{e.preventDefault();const f=new FormData(e.target);'
      f'try{{const r=await fetch("https://formsubmit.co/ajax/hi.iamdenny@gmail.com",{{method:"POST",headers:{{"Content-Type":"application/json"}},'
      f'body:JSON.stringify({{email:f.get("email"),shop:f.get("shop"),prepay:f.get("prepay")?"yes":"no",_subject:"{name} waitlist"}})}});'
      f'if(!r.ok)throw 0;e.target.innerHTML="You are on the list. First month free."}}'
      f'catch(x){{document.querySelector(".n").textContent="Email hi.iamdenny@gmail.com to join."}}}})</script></body></html>')

def main():
    os.makedirs(OUT, exist_ok=True)
    urls = []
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
        price = 19 if count % 3 else 29
        if city:
            city_name = city.replace('-', ' ').title()
            headline = f"{aname} for {audience} in {city_name}, without the chaos."
            desc = f"{adesc.capitalize()} for Shopify {audience} in {city_name}. Set up in minutes."
        else:
            headline = f"{aname} for {audience}, without the chaos."
            desc = f"{adesc.capitalize()} for Shopify {audience}. Set up in minutes."
        d = os.path.join(OUT, slug)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'index.html'), 'w') as f:
            f.write(page(slug, name, audience, headline, desc, price))
        urls.append(f"{BASE}/{slug}/")
        count += 1
    # index
    with open(os.path.join(OUT, 'index.html'), 'w') as f:
        f.write(f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
                f'<title>Denny Vertical Apps — Shopify tools by trade</title>'
                f'<meta name="description" content="{count} vertical Shopify apps in validation.">'
                f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>'
                f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GA}")</script>'
                f'<style>body{{font-family:Georgia,serif;background:#faf7f2;color:#26201a;max-width:820px;margin:0 auto;padding:48px 24px}}</style></head>'
                f'<body><h1>Tools built for one trade at a time</h1>'
                f'<p>{count} vertical Shopify apps in validation. Join a waitlist — the ones shops actually want get built first.</p></body></html>')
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
