"""Builds every page of woodswastemn.com from _build/content.json + one design (site.css).
  python3 _build/build.py          → rewrites index.html, the 36 city pages and the 5 service pages
Home = the approved /preview/ design (paths made root-relative, SEO head + structured data from the old homepage).
City / service pages = one shared template; each keeps its own title, meta, canonical, structured data, local write-up and FAQ."""
import json, os, re, html, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "_build", "content.json")))
CSS_V = hashlib.md5(open(os.path.join(ROOT, "site.css"), "rb").read()).hexdigest()[:10]   # changes whenever site.css does → no stale styles
JS_V = hashlib.md5(open(os.path.join(ROOT, "script.js"), "rb").read()).hexdigest()[:10]   # same for script.js
PHONE, TEL, SMS = "(507) 298-1179", "tel:5072981179", "sms:+15072981179"
GOOGLE = "https://share.google/2VDupAN3BZz3mM9Ml"
esc = lambda s: html.escape(str(s), quote=True)

CHECK = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>'
ARROW = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
BUBBLE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>'

SERVICES = [  # slug, card title, card text, icon path
    ("furniture-removal", "Furniture removal", "Couches, sectionals, mattresses, dressers, desks and recliners.",
     '<path d="M4 11V8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v3M3 13a2 2 0 0 1 4 0v2h10v-2a2 2 0 0 1 4 0v5H3zM6 18v2M18 18v2"/>'),
    ("appliance-removal", "Appliance removal", "Fridges, washers, dryers, freezers and water heaters, removed the right way.",
     '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M5 9h14M9 5v1M9 12v3"/>'),
    ("garage-cleanout", "Garage cleanouts", "Years of stuff gone in an afternoon. Floor swept when we leave.",
     '<path d="M3 21V9l9-6 9 6v12M7 21v-8h10v8M7 17h10"/>'),
    ("yard-waste-removal", "Yard waste", "Paused for winter, back in spring.",
     '<path d="M11 20A7 7 0 0 1 4 13c0-6 7-10 16-10-1 9-5 16-9 17zM4 21c4-4 7-7 10-11"/>'),
    ("construction-debris-removal", "Construction debris", "Drywall, lumber, flooring, tile and remodel leftovers.",
     '<path d="M2 20h20M5 20V10l7-6 7 6v10M9 20v-5h6v5"/>'),
]
ESTATE = ("/estate-cleanout", "Estate &amp; move-out cleanouts", "Whole-house, basement and rental turnovers. We donate what’s usable.",
          '<path d="M3 10l9-7 9 7v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1zM9 21v-6h6v6"/>')

# per service: name, what we take (* = extra disposal fee), photo pair, heavy-load note
SVC = {
    "furniture-removal": dict(name="Furniture removal", pair="curb", items=[
        "Couches, sofas &amp; sectionals*", "Recliners &amp; armchairs", "Mattresses &amp; box springs*", "Bed frames &amp; headboards",
        "Dressers &amp; nightstands", "Tables &amp; chairs", "Desks &amp; office furniture", "Bookshelves &amp; entertainment centers",
        "Patio furniture", "Cribs &amp; kids’ furniture"]),
    "appliance-removal": dict(name="Appliance removal", pair="curb", items=[
        "Refrigerators &amp; freezers*", "Washers &amp; dryers", "Dishwashers", "Stoves &amp; ovens", "Microwaves",
        "Water heaters", "Window AC units*", "Dehumidifiers*", "Grills", "Small appliances"]),
    "garage-cleanout": dict(name="Garage cleanouts", pair="garage", items=[
        "Old furniture", "Tools &amp; workbenches", "Lawn mowers &amp; snowblowers", "Bikes &amp; sporting goods",
        "Boxes &amp; storage bins", "Shelving &amp; cabinets", "Old appliances*", "Scrap wood &amp; metal",
        "Tires*", "Holiday decor &amp; toys"]),
    "yard-waste-removal": dict(name="Yard waste removal", pair="yard", season="Heads up: we stop taking yard waste in mid-November due to winter conditions and start again in spring.", heavy="Heavy loads like dirt, rock and concrete can carry a weight surcharge.", items=[
        "Branches &amp; brush", "Leaves &amp; yard bags", "Shrubs &amp; old landscaping", "Fencing &amp; lumber",
        "Playsets &amp; swing sets", "Trampolines", "Firewood &amp; logs", "Landscape timbers &amp; edging"]),
    "construction-debris-removal": dict(name="Construction debris removal", pair="lot", heavy="Heavy loads like concrete, brick and tile can carry a weight surcharge.", items=[
        "Drywall", "Lumber &amp; scrap wood", "Flooring &amp; carpet", "Tile", "Cabinets &amp; countertops",
        "Doors &amp; windows", "Toilets, sinks &amp; tubs", "Trim &amp; molding", "Pallets", "Job-site trash &amp; packaging"]),
}
NEW = json.load(open(os.path.join(ROOT, "_build", "new_services.json")))
NEW_ICONS = {
    "estate-cleanout": '<path d="M3 10l9-7 9 7v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1zM9 21v-6h6v6"/>',
    "basement-cleanout": '<path d="M3 9l9-6 9 6M5 9v12h14V9M9 21v-4h6v4M8 13h8"/>',
    "move-out-cleanout": '<path d="M3 7h11v10H3zM14 10h4l3 3v4h-7M7 20a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM17 20a2 2 0 1 0 0-4 2 2 0 0 0 0 4z"/>',
    "mattress-removal": '<path d="M3 9h18v8H3zM3 13h18M5 17v2M19 17v2M6 9V6h12v3"/>',
    "hot-tub-removal": '<path d="M3 11h18v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zM7 8c0-2 2-2 2-4M12 8c0-2 2-2 2-4M17 8c0-2 2-2 2-4"/>',
    "commercial-junk-removal": '<path d="M4 21V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v16M16 9h3a1 1 0 0 1 1 1v11M8 7h4M8 11h4M8 15h4M2 21h20"/>',
}
for _slug, _n in NEW.items():
    SVC[_slug] = dict(name=_n["name"], pair=_n["pair"], items=_n["items"])
MORE_SERVICES = [(k, v["name"], v["card"], NEW_ICONS[k]) for k, v in NEW.items()]
ALL_SVC_NAMES = {**{k: v["name"] for k, v in SVC.items()}}

PAIRS = {
    "garage": ("garage", "Garage cleanout", "Same day", "A garage piled high with boxes, a recliner and broken furniture", "The same garage floor, cleared"),
    "curb": ("curb", "Bedroom set &amp; furniture", "Curbside haul", "A bedroom set, loveseat and bed frame on a lawn", "The lawn after everything was hauled away"),
    "lot": ("lot", "Business back-lot cleanup", "Commercial", "Pallets, a cabinet and tabletops behind a business", "The same back lot, cleared"),
    "yard": ("yard", "Yard &amp; trampoline removal", "Residential", "Bookshelves, a play table and a trampoline on a lawn", "The same yard, cleared"),
}
# 💸 OFFER shown in the page-top of the homepage, town and service pages (from the Dec 2026 Meta ads). Set to "" to take it off everywhere.
OFFER = "<b>$25 off</b> your first haul of a half load or more."
HOME_TOWNS = "Farmington, Lakeville, Apple Valley, Burnsville, Rosemount, Elko New Market and Credit River"   # travel zone 0 ("Home area")
# page-top icons: Lucide (ISC)
I_PIN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/></svg>'
I_ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>'
I_PHONE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13.832 16.568a1 1 0 0 0 1.213-.303l.355-.465A2 2 0 0 1 17 15h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2A18 18 0 0 1 2 4a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v3a2 2 0 0 1-.8 1.6l-.468.351a1 1 0 0 0-.292 1.233 14 14 0 0 0 6.392 6.384"/></svg>'
I_STAR = '<svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.12 2.12 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.12 2.12 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.12 2.12 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.12 2.12 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.12 2.12 0 0 0 1.597-1.16z"/></svg>'
BAND_PRICE = ("From $199", "Upfront load pricing. A full load is $699.")
BAND_SAME = ("Same-day pickup", "Often available when you reach us in the morning.")
BAND_TRAVEL = ("Free travel", HOME_TOWNS + ".")
RATING, NREV = "4.8", "18"          # Google, 2026-12-10 (Maps listing). Update both when the profile changes.
OLD_REVIEWS = [
    ("KH", "Kjerstin Hedstrom", "Responsive and timely! All my junk was gone less than 24 hours after contacting them. Great job!"),
    ("MD", "Mary DeHate", "Responded quickly, showed up when they said and cheerfully hauled stuff away. Very positive experience."),
    ("BA", "Bryan Anders", "Helped tremendously and priced very fairly. Very pleasant to work with. I would recommend."),
    ("OL", "Olivia", "Easy to contact and the service was quick, easy and affordable. Definitely recommend!!"),
    ("SP", "Shayla P.", "Had them help clean out my garage. Incredibly fast and nice!"),
]


def _trim(t, n=230):
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= n:
        return t
    cut = max(t.rfind(". ", 0, n), t.rfind("! ", 0, n))
    return t[:cut + 1] if cut > 80 else t[:n].rsplit(" ", 1)[0] + "…"


def _load_reviews():
    out = []
    try:
        g = json.load(open(os.path.join(ROOT, "_build", "google_reviews.json")))
        for r in g.get("reviews", []):
            if r.get("rating") == 5 and r.get("text"):
                nm = r["name"].title() if r["name"].islower() else r["name"]
                out.append({"name": nm, "text": _trim(r["text"]), "photo": r.get("photo") or "",
                            "init": "".join(w[0] for w in nm.split()[:2]).upper()})
    except Exception:
        pass
    order = ["Cunto House", "Bob Gremel", "Dan Hornseth", "Melissa Colbert"]
    out.sort(key=lambda r: order.index(r["name"]) if r["name"] in order else 9)
    have = {r["name"] for r in out}
    out += [{"name": n, "text": t, "photo": "", "init": i} for i, n, t in OLD_REVIEWS if n not in have]
    return out


REVIEWS = _load_reviews()


def rev_card(r):
    av = (f'<img class="av" src="{esc(r["photo"])}" alt="" width="38" height="38" loading="lazy" referrerpolicy="no-referrer" '
          f'onerror="this.outerHTML=\'<span class=&quot;av&quot;>{r["init"]}</span>\'">' if r["photo"] else f'<span class="av">{r["init"]}</span>')
    return (f'<div class="rev reveal"><span class="stars">★★★★★</span><q>{esc(r["text"])}</q>'
            f'<div class="who">{av}<div>{esc(r["name"])}<small>Google review</small></div></div></div>')


TIERS = [(0.2, "Minimum", "up to ~3 cu yd", "1–2 big items, like a couch or a mattress set", "$199"),
         (0.25, "1/4 load", "~4 cu yd", "A few pieces of furniture or a small pile", "$259"),
         (0.5, "1/2 load", "~7.5 cu yd", "A room’s worth or a light garage cleanout", "$399"),
         (0.75, "3/4 load", "~11 cu yd", "A basement or a half-full garage", "$539"),
         (1.0, "Full load", "~15 cu yd", "A packed 1-car garage. Packed 2-car garages and whole houses usually take 2+ loads", "$699")]
TIER_GUIDE = "As a guide: about $259 for a quarter load, $399 for a half, $539 for three-quarters and $699 for a full 15-yard load. Past a full load, each extra cubic yard is around $40."
# 🚚 TRAVEL ZONES (11-20, his call): route miles from _build/route_miles.json (OSRM road routes U-Haul Lakeville → town → Recycle
# Minnesota → U-Haul). Fee = cost at $1.40/mi (U-Haul $1.09 + gas) + paid drive time, waived as the load grows.
ZONES = [  # name, max route miles, fee small (<½), ½ load, ¾ load, full+
    ("Home area", 27, 0, 0, 0, 0), ("Zone 2", 40, 89, 59, 39, 0), ("Zone 3", 56.5, 139, 99, 69, 49),
    ("Zone 4", 68, 169, 129, 99, 79), ("Zone 5", 999, 229, 179, 149, 119)]   # 11-20: far zones keep a fee even on full loads (drive cost is the same)
ZONE_COLORS = ["#127a58", "#7cc4a4", "#f2c14e", "#ef8a3c", "#d64545"]
ROUTES = {r["slug"]: r for r in json.load(open(os.path.join(ROOT, "_build", "route_miles.json")))}


def zone_of(slug):
    m = ROUTES.get(slug, {}).get("miles")
    if m is None:
        return 0
    return next(i for i, z in enumerate(ZONES) if m < z[1])


def travel_line(slug, city):
    i = zone_of(slug); z = ZONES[i]
    if i == 0:
        return f"{city} is in our home area: no travel fee on any job."
    full = "free on a full load" if not z[5] else f"${z[5]} on a full load"
    return (f"{city} is in our {z[0]}. Travel fee: ${z[2]} on small jobs, ${z[3]} on a half load, ${z[4]} on a three-quarter load, "
            f"and {full}.")


ADDON = "Most extra-fee items (mattresses, box springs, couches, Freon appliances, tires, TVs) are a $50–$70 add-on each on top of the load price."
FEE_NOTE = ADDON + " You always get the full price before we start."
NO_HAZ = "We don’t take paint, chemicals or other hazardous waste."
HEAVY = "Heavy materials like concrete, brick, dirt, rock, shingles and tile are priced by weight, not truck space, so they’re quoted per job."
HAZ_CLEAN = "Hoarder, animal-waste, mold and other hazardous cleanouts cost extra, quoted per job once we see photos."


def truck(frac):
    w = 70 * frac; x0 = 80 - w
    lines = "".join(f'<line x1="{x}" y1="9" x2="{x}" y2="45" stroke="#fff" stroke-opacity=".35" stroke-width="1.5"/>' for x in (24, 42, 60) if x > x0)
    return ('<svg class="truck" viewBox="0 0 124 66" aria-hidden="true"><rect x="4" y="6" width="78" height="42" rx="4" fill="#fff" stroke="#121212" stroke-width="3"/>'
            f'<rect x="{x0:.1f}" y="9" width="{w:.1f}" height="36" rx="2" fill="#127a58"/>{lines}'
            '<path d="M84 18h18l12 14v16H84z" fill="#121212"/><path d="M89 22h11l8 9H89z" fill="#cfe9dd"/><rect x="2" y="47" width="114" height="5" rx="2" fill="#121212"/>'
            '<circle cx="24" cy="55" r="8" fill="#121212"/><circle cx="24" cy="55" r="3" fill="#fff"/><circle cx="98" cy="55" r="8" fill="#121212"/><circle cx="98" cy="55" r="3" fill="#fff"/></svg>')


def _fit(cands, n):
    for c in cands:
        if len(c) <= n:
            return c
    return cands[-1][:n]


def seo(slug, p):
    """→ (title ≤ 60, description ≤ 155) written to win the click: price, same-day, stars, one action."""
    if p["kind"] == "partner":
        return ("Junk Removal for Realtors & Property Managers | Wood’s Waste"[:60] if len("Junk Removal for Realtors & Property Managers | Wood’s Waste") <= 60
                else "Realtor & Property Manager Junk Removal | Wood’s Waste",
                "Junk removal partner for south metro realtors & property managers. 10% off whole-house cleanouts, priority scheduling, before/after photos.")
    if p["kind"] == "home":
        t = _fit(["Same-Day Junk Removal, South Metro MN | Wood’s Waste", "Junk Removal South Metro MN | Wood’s Waste"], 60)
        d = f"Local, owner-run junk removal in Farmington, Lakeville, Apple Valley & the south metro. Check availability online. Same-day pickup, {RATING}★ on Google."
    elif p["kind"] == "city":
        c = p["place"]
        t = _fit([f"Junk Removal {c}, MN | Same-Day Pickup | Wood’s Waste", f"Junk Removal {c}, MN | Same-Day | Wood’s Waste",
                  f"Junk Removal {c}, MN | Wood’s Waste", f"Junk Removal {c}, MN"], 60)
        d = _fit([f"Same-day junk removal in {c}, MN. Furniture, appliances, garage & estate cleanouts. We do all the lifting. {RATING}★ on Google. Book online.",
                  f"Same-day junk removal in {c}, MN. Furniture, appliances & cleanouts. We do all the lifting. {RATING}★ on Google. Book online.",
                  f"Same-day junk removal in {c}, MN. We do all the lifting. {RATING}★ on Google. Check availability online."], 155)
    else:
        short = html.unescape(p.get("short") or OLD_SHORT.get(slug) or SVC[slug]["name"])
        sent = html.unescape(SVC[slug]["name"])
        t = _fit([f"{short} Twin Cities, MN | Same-Day | Wood’s Waste", f"{short} Twin Cities | Wood’s Waste",
                  f"{short} MN | Wood’s Waste", f"{short} MN"], 60)
        what = SVC_DESC.get(slug, "")
        d = _fit([f"{sent} across the south metro. {what} Same-day pickup, we do all the lifting. {RATING}★ on Google. Book online.",
                  f"{sent} across the south metro. {what} Same-day pickup, we do all the lifting. {RATING}★ on Google.",
                  f"{sent} across the south metro. Same-day pickup, we do all the lifting. {RATING}★ on Google. Book online."], 155)
    return t, d


OLD_SHORT = {"furniture-removal": "Furniture Removal", "appliance-removal": "Appliance Removal", "garage-cleanout": "Garage Cleanout",
             "yard-waste-removal": "Yard Waste Removal", "construction-debris-removal": "Construction Debris Removal"}
SVC_DESC = {"furniture-removal": "Couches, mattresses, dressers & more.", "appliance-removal": "Fridges, washers, dryers & more.",
            "garage-cleanout": "Whole garages cleared, floor swept.", "yard-waste-removal": "Paused for winter, back in spring.",
            "construction-debris-removal": "Drywall, lumber, flooring & tile.", "estate-cleanout": "Whole homes cleared, usable items donated.",
            "basement-cleanout": "We carry it all up the stairs.", "move-out-cleanout": "Rental turnovers & leftover stuff.",
            "mattress-removal": "Mattresses, box springs & frames.", "hot-tub-removal": "Cut up, hauled off, cleaned up.",
            "commercial-junk-removal": "Office furniture, fixtures & pallets."}


def apply_seo(slug, p):
    t, d = seo(slug, p)
    p["title"] = t
    og = t.replace(" | Wood’s Waste", "") + " | Wood’s Waste" if "Wood’s Waste" not in t else t
    keep = [m for m in p["metas"] if not re.search(r'name="description"|property="og:(title|description)"|name="twitter:(title|description)"', m)]
    p["metas"] = [f'<meta name="description" content="{esc(d)}">'] + keep + [
        f'<meta property="og:title" content="{esc(og)}">', f'<meta property="og:description" content="{esc(d)}">',
        f'<meta name="twitter:title" content="{esc(og)}">', f'<meta name="twitter:description" content="{esc(d)}">']
    p["metas"] = [m for m in p["metas"] if 'name="theme-color"' not in m] + ['<meta name="theme-color" content="#ffffff">']


def head(p, slug):
    metas = "\n".join(p["metas"])
    lds = [d for d in p["ld"]]
    for d in lds:
        if isinstance(d, dict) and isinstance(d.get("aggregateRating"), dict):
            d["aggregateRating"].update(ratingValue=RATING, reviewCount=NREV)
    if p.get("faq_final"):
        lds.append({"@context": "https://schema.org", "@type": "FAQPage",
                    "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq_final"]]})
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>' for d in lds)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(p["title"])}</title>
{metas}
<link rel="icon" href="/favicon.ico">
<link rel="preload" href="/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/playfair-display-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site.css?v={CSS_V}">
{ld}
</head>
<body>'''


def topbar(local=True):
    a = "" if local else "/"
    return f'''
<header class="top" id="nav">
  <div class="wrap">
    <a href="/" class="brand" aria-label="Wood's Waste home"><img src="/logo.PNG" alt="Wood's Waste" width="141" height="30"></a>
    <nav class="nav-links" id="navLinks">
      <a href="/#services">Services</a><a href="/#work">Our work</a><a href="#pricing">Pricing</a><a href="#reviews">Reviews</a><a href="#areas">Areas</a><a href="#faq">FAQ</a>
    </nav>
    <div class="top-cta"><a class="top-phone" href="{TEL}">{PHONE}</a><a class="btn btn-green" href="#quote">Free quote</a></div>
    <button class="ham" id="hamburger" aria-label="Menu"><span></span><span></span><span></span></button>
  </div>
</header>
<main id="top">'''


TEAM_PHOTO = '''<figure class="hx-photo">
      <picture>
        <source type="image/webp" srcset="/img/team-hero.webp">
        <img src="/img/team-hero.jpg" width="1195" height="625" alt="Griffin and Gavin, the brothers who own Wood’s Waste, in Wood’s Waste shirts" fetchpriority="high">
      </picture>
    </figure>'''


def hero(kicker, h1_html, lede, pair=None, band=None, offer=None):
    """Page top: kicker, Playfair headline, the brothers' photo (or a before/after pair) sitting on a black band."""
    offer = OFFER if offer is None else offer
    band = band or [BAND_PRICE, BAND_SAME, BAND_TRAVEL]
    if pair:
        k = PAIRS[pair][0]
        photo = f'''<figure class="hx-photo hx-pair" aria-label="A real job: before and after">
      <div><img src="/img/jobs/{k}-before.jpg" alt="{PAIRS[pair][3]}" fetchpriority="high"><span class="hx-tag">Before</span></div>
      <div><img src="/img/jobs/{k}-after.jpg" alt="{PAIRS[pair][4]}"><span class="hx-tag">After</span></div>
    </figure>'''
    else:
        photo = TEAM_PHOTO
    items = "".join(f"<div><b>{t}</b><span>{d}</span></div>" for t, d in band)
    return f'''
<section class="hx{' hx--pair' if pair else ''}" aria-labelledby="hx-title">
  <div class="wrap hx-grid">
    <div class="hx-head">
      <p class="hx-kicker">{I_PIN}{kicker}</p>
      <h1 id="hx-title">{h1_html}</h1>
    </div>
    {photo}
    <div class="hx-act">
      <p class="hx-sub">{lede}</p>
      {f'<p class="hx-offer">{offer}</p>' if offer else ''}
      <div class="hx-ctas">
        <a class="btn btn-green" href="#quote">Get a free quote {I_ARROW}</a>
        <a class="btn hx-call" href="{TEL}">{I_PHONE}{PHONE}</a>
      </div>
      <a class="hx-rate" href="#reviews">{I_STAR}<span><b>[[RATING]]</b> on Google · [[NREV]] reviews</span></a>
    </div>
  </div>
</section>

<section class="hx-band" aria-label="Pricing, scheduling and travel">
  <div class="wrap">{items}</div>
</section>'''


def travel_item(slug, city):
    """Band item for a town page: its travel fee, straight from ZONES."""
    i = zone_of(slug); z = ZONES[i]
    if i == 0:
        return ("Free travel", f"{city} is in our home area, so there’s no travel fee on any job.")
    full = "free on a full load" if not z[5] else f"${z[5]} on a full load"
    return (f"Travel to {city}", f"${z[2]} on small jobs, ${z[3]} on a half load, ${z[4]} on a three-quarter load, {full}.")


def services(title, lede, skip=None):
    cards = []
    for slug, t, d, ic in SERVICES:
        if slug == skip:
            continue
        cards.append(f'<a class="svc reveal" href="/{slug}"><div class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ic}</svg></div><h3>{t}</h3><p>{d}</p><span class="more">Learn more →</span></a>')
    h, t, d, ic = ESTATE
    cards.append(f'<a class="svc reveal" href="{h}"><div class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ic}</svg></div><h3>{t}</h3><p>{d}</p><span class="more">Learn more →</span></a>')
    more = "".join(f'<a href="/{k}">{n}</a>' for k, n, _, _ in MORE_SERVICES if k not in (skip, "estate-cleanout"))
    return f'''
<section class="sec" id="services">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">What we haul</span><h2>{title}</h2><p class="lede">{lede}</p></div>
    <div class="svc-grid">{"".join(cards)}</div>
    <div class="areas svc-more reveal"><span>Also:</span>{more}</div>
  </div>
</section>'''


def work(pairs):
    cards = []
    for p in pairs:
        k, cap, sub, ab, aa = PAIRS[p]
        cards.append(f'''<div class="ba reveal"><div class="ba-pair">
        <figure><img loading="lazy" src="/img/jobs/{k}-before.jpg" alt="{ab}"><span class="tag">Before</span></figure>
        <figure><img loading="lazy" src="/img/jobs/{k}-after.jpg" alt="{aa}"><span class="tag after">After</span></figure>
      </div><div class="ba-cap">{cap} <span>{sub}</span></div></div>''')
    return f'''
<section class="sec sec-sand" id="work">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">Real jobs</span><h2>Before &amp; after</h2><p class="lede">No stock photos. These are jobs we did, start to finish.</p></div>
    <div class="ba-grid">{"".join(cards)}</div>
  </div>
</section>'''


def _travel_html():
    towns = {}
    for slug, n, _ in ALL_AREAS:
        towns.setdefault(zone_of(slug), []).append((slug, n))
    rows = "".join(
        f'<tr><th><span class="zdot" style="background:{ZONE_COLORS[i]}"></span>{z[0]}<small>{", ".join(n for _, n in towns.get(i, []))}</small></th>'
        + ("".join("<td>Free</td>" for _ in range(4)) if i == 0 else f"<td>${z[2]}</td><td>${z[3]}</td><td>${z[4]}</td><td>{'Free' if not z[5] else '$' + str(z[5])}</td>") + "</tr>"
        for i, z in enumerate(ZONES))
    return f'''<details class="travel reveal" id="travel"><summary><div class="travel-head"><h3>Travel fees</h3><p>Free in our home area: {HOME_TOWNS}. Farther out there’s a fee for drive time, and it gets smaller as the load gets bigger. Tap to see every town.</p></div></summary>
      <div class="travel-scroll"><table><thead><tr><th>Where</th><th>Small job</th><th>½ load</th><th>¾ load</th><th>Full load</th></tr></thead><tbody>{rows}</tbody></table></div>
      <p class="take-note" style="margin-top:12px">Our truck and the dump are in Lakeville. <a href="/#zone-map">See the zone map →</a></p></details>'''


def pricing(extra=""):
    TRAVEL_HTML = _travel_html()
    cards = "".join(f'<div class="tier reveal">{truck(f)}<div class="tier-name">{n}</div><div class="tier-yd">{yd}</div><p>{ex}</p><div class="tier-price"><small>from*</small>{pr}</div></div>'
                    for f, n, yd, ex, pr in TIERS)
    return f'''
<section class="sec sec-sand" id="pricing">
  <div class="wrap">
    <div class="sec-head center reveal"><span class="eyebrow">Simple pricing</span><h2>Pay only for the space your stuff takes</h2>
      <p class="lede center">Loading, haul-away and disposal are all included. Text a photo and we’ll tell you exactly where you land before we come out.</p></div>
    <div class="tiers">{cards}</div>
    <div class="addons reveal">
      <div class="addons-head"><h3>*What can add to the price</h3><p>Load prices are starting points. You always get the full price before we start.</p></div>
      <div class="addon-grid">
        <div class="addon addon-main"><div class="addon-top"><span class="addon-name">Extra-fee items</span><span class="addon-price">+$50–$70<small> each</small></span></div>
          <p>The dump charges extra for these, so most are a $50–$70 add-on each on top of your load price.</p>
          <ul class="chips"><li>Mattresses</li><li>Box springs</li><li>Couches &amp; sectionals</li><li>Fridges &amp; freezers</li><li>AC units</li><li>Tires</li><li>TVs &amp; electronics</li></ul></div>
        <div class="addon"><div class="addon-top"><span class="addon-name">Heavy materials</span><span class="addon-tag">By weight</span></div><p>Concrete, brick, dirt, rock, shingles and tile are priced by weight, not truck space, so they’re quoted per job.</p></div>
        <div class="addon"><div class="addon-top"><span class="addon-name">Hazardous cleanouts</span><span class="addon-tag">Quoted per job</span></div><p>Hoarder, animal-waste, mold and other hazardous cleanouts cost extra. We quote once we see photos.</p></div>
        <div class="addon addon-no"><div class="addon-top"><span class="addon-name">We don’t take</span></div><p>Paint, chemicals or other hazardous waste.</p></div>
      </div>
    </div>
    {TRAVEL_HTML}
    <div class="tier-foot reveal">
      <ul><li>{CHECK}Price set before we start, no surprises</li><li>{CHECK}Bigger than a full load? Around $40 per extra cubic yard</li></ul>
      <div class="hero-ctas"><a class="btn btn-green" href="#quote">Get my exact price</a><a class="btn btn-line sms-link" href="{SMS}">Text a photo</a></div>
    </div>
  </div>
</section>'''


STEPS = '''
<section class="sec" id="how">
  <div class="wrap">
    <div class="sec-head center reveal"><span class="eyebrow">How it works</span><h2>Three steps to a clean space</h2></div>
    <div class="steps">
      <div class="step reveal"><div class="n">1</div><h3>Text us a photo</h3><p>Or fill out the quick form. Tell us what’s going and where you are.</p></div>
      <div class="step reveal"><div class="n">2</div><h3>Get a price</h3><p>We text you an upfront price, usually the same day. No obligation.</p></div>
      <div class="step reveal"><div class="n">3</div><h3>We haul it all</h3><p>We show up on time, do all the lifting, and sweep up before we leave.</p></div>
    </div>
  </div>
</section>'''


def reviews(slug, n=3):
    photo = [r for r in REVIEWS if r["photo"]]
    k = int(hashlib.md5(slug.encode()).hexdigest(), 16)
    pick = [photo[(k + i) % len(photo)] for i in range(min(n, len(photo)))] if photo else []
    rest = [r for r in REVIEWS if r not in pick]
    pick += rest[k % max(1, len(rest)):][: n - len(pick)] or rest[: n - len(pick)]
    cards = "".join(rev_card(r) for r in pick[:n])
    return f'''
<section class="sec" id="reviews">
  <div class="wrap">
    <div class="rev-top reveal"><div><span class="eyebrow">Reviews</span><h2 style="margin-top:12px">Neighbors love the results</h2></div>
      <div class="rev-score"><b>5.0</b><div><span class="stars">★★★★★</span><small>13 reviews on Google</small></div></div></div>
    <div class="rev-grid">{cards}</div>
    <p style="margin-top:26px" class="reveal"><a class="btn btn-line" href="{GOOGLE}" target="_blank" rel="noopener">Read all reviews on Google →</a></p>
  </div>
</section>'''


def faq(title, items):
    det = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in items)
    return f'''
<section class="sec" id="faq">
  <div class="wrap">
    <div class="sec-head center reveal"><span class="eyebrow">FAQ</span><h2>{title}</h2></div>
    <div class="faq">{det}</div>
  </div>
</section>'''


ALL_AREAS = [("farmington", "Farmington", 1), ("lakeville", "Lakeville", 1), ("apple-valley", "Apple Valley", 1), ("burnsville", "Burnsville", 1),
             ("rosemount", "Rosemount", 1), ("eagan", "Eagan", 0), ("hastings", "Hastings", 0), ("prior-lake", "Prior Lake", 0), ("savage", "Savage", 0),
             ("inver-grove-heights", "Inver Grove Heights", 0), ("northfield", "Northfield", 0), ("cottage-grove", "Cottage Grove", 0), ("woodbury", "Woodbury", 0),
             ("bloomington", "Bloomington", 0), ("richfield", "Richfield", 0), ("edina", "Edina", 0), ("eden-prairie", "Eden Prairie", 0), ("shakopee", "Shakopee", 0),
             ("south-st-paul", "South St. Paul", 0), ("west-st-paul", "West St. Paul", 0), ("mendota-heights", "Mendota Heights", 0), ("newport", "Newport", 0),
             ("st-paul", "St. Paul", 0), ("minneapolis", "Minneapolis", 0), ("minnetonka", "Minnetonka", 0), ("chanhassen", "Chanhassen", 0), ("chaska", "Chaska", 0),
             ("victoria", "Victoria", 0), ("waconia", "Waconia", 0), ("plymouth", "Plymouth", 0), ("maple-grove", "Maple Grove", 0), ("brooklyn-park", "Brooklyn Park", 0),
             ("coon-rapids", "Coon Rapids", 0), ("blaine", "Blaine", 0), ("fridley", "Fridley", 0), ("maplewood", "Maplewood", 0),
             ("elko-new-market", "Elko New Market", 0), ("credit-river", "Credit River", 0), ("hampton", "Hampton", 0), ("dundas", "Dundas", 0),
             ("cannon-falls", "Cannon Falls", 0), ("new-prague", "New Prague", 0), ("jordan", "Jordan", 0),
             ("hopkins", "Hopkins", 0), ("st-louis-park", "St. Louis Park", 0), ("golden-valley", "Golden Valley", 0), ("roseville", "Roseville", 0),
             ("wayzata", "Wayzata", 0)]
ALL_AREAS.sort(key=lambda a: ROUTES.get(a[0], {}).get("miles", 999))      # nearest first


def areas(title, lede, chips):
    chip = lambda s, n: '<a%s href="/%s">%s</a>' % (' class="core"' if zone_of(s) == 0 else "", s, n)
    home = [c for c in chips if zone_of(c[0]) == 0]; rest = [c for c in chips if zone_of(c[0]) != 0]
    a = "".join(chip(s, n) for s, n, _ in home)
    if rest:
        a += (f'<details class="areas-more"><summary>See all {len(chips)} towns</summary>'
              f'<div class="areas">{"".join(chip(s, n) for s, n, _ in rest)}</div></details>')
    return f'''
<section class="sec" id="areas">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">Service area</span><h2>{title}</h2><p class="lede">{lede}</p></div>
    <div class="areas reveal">{a}</div>
  </div>
</section>'''


def quote(where="", offer=True):   # offer=False where the page has no $25-off (seasonal service, realtors)
    deal = " · <b>$25 off</b> your first half load or more" if offer else ""
    return f'''
<section class="sec sec-sand" id="quote">
  <div class="wrap quote">
    <div class="quote-side">
      <div class="quote-head"><span class="eyebrow">Free quote</span>
      <h2 style="margin-top:12px">Get your price today</h2>
      <p class="lede" style="margin-top:14px">Tell us what needs to go{where} and add a photo if you can. We’ll text you a price, usually the same day.</p>
      <div class="qproof"><img src="/img/team-hero.jpg" width="84" height="44" alt=""><div><span class="qp-rate"><svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.12 2.12 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.12 2.12 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.12 2.12 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.12 2.12 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.12 2.12 0 0 0 1.597-1.16z"/></svg><span><b>{RATING}</b> on Google <span class="nw">· {NREV}&nbsp;reviews</span></span></span><small>Exact price by text{deal}</small></div></div></div>
      <div class="quote-more"><ul><li>{CHECK}No obligation, no pressure</li><li>{CHECK}Exact price set before we start, no surprises</li><li>{CHECK}Same-day pickup often available</li></ul>
      <div class="alt"><b>Faster by text?</b><p>Snap a few photos and send them straight to Griffin.</p>
        <div class="row"><a class="btn btn-green sms-link" href="{SMS}">Text {PHONE}</a><a class="btn btn-line" href="{TEL}">Call</a></div></div></div>
    </div>
    <div class="form-card" id="form">
      <form id="bookingForm" class="quote-form">
        <div class="field"><label for="bItems">What needs to go?</label><textarea class="input" id="bItems" required rows="3" placeholder="e.g. couch, 2 mattresses, garage cleanout..."></textarea></div>
        <div class="field">
          <div class="field-head"><label>Photos</label><span class="opt">Optional, but gets you a faster price</span></div>
          <div class="drop" id="dropZone" onclick="document.getElementById('fileInput').click()" ondragover="event.preventDefault();this.classList.add('over')" ondragleave="this.classList.remove('over')" ondrop="event.preventDefault();this.classList.remove('over');handleFiles(event.dataTransfer.files)">
            <div class="drop-ic">＋</div><p>Tap to add photos</p><p class="drop-sub">JPG, PNG or HEIC · up to 10</p>
          </div>
          <input type="file" id="fileInput" multiple accept="image/*,.pdf,.heic,.heif" hidden onchange="handleFiles(this.files)">
          <div class="file-list" id="fileList"></div>
        </div>
        <div class="field"><label for="bAddress">Town or ZIP</label><input class="input" type="text" id="bAddress" required autocomplete="postal-code" placeholder="Farmington or 55024"></div>
        <div class="field"><div class="field-head"><label for="bWhen">When do you want it gone?</label><span class="opt">Optional</span></div><select class="input" id="bWhen"><option value="">Choose one...</option><option>As soon as possible</option><option>This week</option><option>Next week</option><option>In the next month</option><option>Not sure yet, just want a price</option></select></div>
        <div class="row2">
          <div class="field"><label for="bName">Full name</label><input class="input" type="text" id="bName" required autocomplete="name" placeholder="Jane Smith"></div>
          <div class="field"><label for="bPhone">Phone number</label><input class="input" type="tel" id="bPhone" required autocomplete="tel" placeholder="(507) 555-0100"></div>
        </div>
        <button type="submit" class="btn btn-green btn-block" id="submitBtn">Get my free quote →</button>
        <div class="form-status" id="formStatus"></div>
        <p class="fine">We’ll only use your number to text you about this quote.</p>
      </form>
    </div>
  </div>
</section>'''


def band(sub="Text a photo now and get a price today."):
    return f'''
<section class="sec band-sec">
  <div class="wrap"><div class="band reveal">
    <div><h2>Ready to get your space back?</h2><p>{sub}</p></div>
    <div class="hero-ctas"><a class="btn btn-ink sms-link" href="{SMS}">Text a photo</a><a class="btn btn-line" href="{TEL}">Call {PHONE}</a></div>
  </div></div>
</section>
</main>'''


FOOT_SVC = ('<div><h4>Services</h4><a href="/garage-cleanout">Garage cleanouts</a><a href="/estate-cleanout">Estate cleanouts</a>'
            '<a href="/basement-cleanout">Basement cleanouts</a><a href="/furniture-removal">Furniture removal</a><a href="/appliance-removal">Appliance removal</a>'
            '<a href="/mattress-removal">Mattress removal</a><a href="/hot-tub-removal">Hot tub removal</a><a href="/move-out-cleanout">Move-out cleanouts</a>'
            '<a href="/commercial-junk-removal">Office &amp; commercial</a><a href="/yard-waste-removal">Yard waste</a><a href="/construction-debris-removal">Construction debris</a></div>')
FOOT = f'''
<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div><img class="foot-logo" src="/logo.PNG" alt="Wood's Waste"><p>Local, owner-operated junk removal out of Farmington, MN. Same-day pickup across the south metro.</p></div>
      FOOT_SVC_SLOT
      <div><h4>Top areas</h4><a href="/farmington">Farmington</a><a href="/lakeville">Lakeville</a><a href="/apple-valley">Apple Valley</a><a href="/burnsville">Burnsville</a><a href="/#areas">All areas</a></div>
      <div><h4>Contact</h4><a href="{TEL}">{PHONE}</a><a class="sms-link" href="{SMS}">Text us a photo</a><a href="#quote">Free quote form</a><a href="{GOOGLE}" target="_blank" rel="noopener">Google reviews</a></div>
    </div>
    <div class="foot-bottom"><span>© <span id="year">2026</span> Wood’s Waste · Farmington, MN</span><span><a href="/realtors" style="color:inherit">For realtors &amp; property managers</a> · <a href="/pro" style="color:inherit">For junk-removal operators</a> · <a href="/privacy" style="color:inherit">Privacy</a></span></div>
  </div>
</footer>
<script src="/script.js?v={JS_V}"></script>
<script>
  (function () {{
    var ios = /iPad|iPhone|iPod/.test(navigator.userAgent);
    var href = 'sms:+15072981179' + (ios ? '&' : '?') + 'body=' + encodeURIComponent('Hi! Junk removal quote, photos attached:');
    document.querySelectorAll('.sms-link').forEach(function (a) {{ a.href = href; }});
  }})();
</script>
</body>
</html>
'''


# 12-16 clean redesign: no dollar amounts anywhere on town/service pages. Cost questions get a plain answer, the price comes by text.
PRICE_ANS = ("It depends on how much room your stuff takes up in our truck. Add photos when you check availability, or text them to us, and we "
             "text you the exact price before we head out. No obligation. Items the dump charges extra for, like mattresses, couches and Freon appliances, "
             "are included in your quote.")
HEAVY_NP = "Heavy materials like concrete, brick, dirt, rock, shingles and tile are priced by weight, so they’re quoted per job."


def travel_np(slug, city):
    return (f"{city} is in our home area, so there’s no travel charge." if zone_of(slug) == 0
            else f"{city} is a bit farther from our base, so your quote includes a small travel charge.")


def fix_faq(slug, p, city=None):
    out = []
    for q, a in p["faq"]:
        ql = q.lower()
        if ("cost" in ql or "price" in ql) and p["kind"] == "city":
            a = f"{PRICE_ANS} {travel_np(slug, city)} {HEAVY_NP} {HAZ_CLEAN}"
        elif ("cost" in ql or "price" in ql) and p["kind"] == "service":
            a = f"{PRICE_ANS} {HEAVY_NP} {HAZ_CLEAN}"
        elif q.startswith("What items do you take"):
            a = f"Almost everything: furniture, appliances, mattresses, electronics, construction debris, yard waste (spring to mid-November), garage contents and general clutter. {NO_HAZ} {HAZ_CLEAN}"
        a = a.replace("appliances, paint cans, scrap wood", "appliances, scrap wood")
        a = re.sub(r",? (usually|most are) an? \$50–\$70 add-on each,? included in your quote", ", and that’s included in your quote", a)
        out.append((q, a))
    return out


COUNTY = {**{c: "Dakota" for c in ("farmington", "lakeville", "apple-valley", "burnsville", "rosemount", "eagan", "hastings", "inver-grove-heights",
                                     "south-st-paul", "west-st-paul", "mendota-heights")},
          **{c: "Scott" for c in ("prior-lake", "savage", "shakopee")},
          **{c: "Hennepin" for c in ("bloomington", "richfield", "edina", "eden-prairie", "minneapolis", "minnetonka", "plymouth", "maple-grove", "brooklyn-park")},
          **{c: "Carver" for c in ("chanhassen", "chaska", "victoria", "waconia")},
          **{c: "Washington" for c in ("woodbury", "cottage-grove", "newport")},
          **{c: "Ramsey" for c in ("st-paul", "maplewood")},
          **{c: "Anoka" for c in ("coon-rapids", "blaine", "fridley")}, "northfield": "Rice",
          "elko-new-market": "Scott", "credit-river": "Scott", "jordan": "Scott", "new-prague": "Scott", "hampton": "Dakota",
          "cannon-falls": "Goodhue", "dundas": "Rice", "st-louis-park": "Hennepin", "hopkins": "Hennepin", "golden-valley": "Hennepin",
          "roseville": "Ramsey", "wayzata": "Hennepin"}
ALSO = {"farmington": "Empire and Castle Rock", "hampton": "Vermillion and Coates", "cannon-falls": "Randolph", "northfield": "Webster and Dundas"}
HOME_LL = (44.6403, -93.1438)


def miles_from_home(p):
    import math
    m = next((re.search(r'content="([-\d.]+);([-\d.]+)"', x) for x in p["metas"] if "geo.position" in x), None)
    if not m:
        return None
    la, lo = float(m.group(1)), float(m.group(2))
    r = 3958.8; f1, f2 = math.radians(HOME_LL[0]), math.radians(la)
    dl, dn = math.radians(la - HOME_LL[0]), math.radians(lo - HOME_LL[1])
    a = math.sin(dl / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(dn / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)))


POPULAR = [("garage-cleanout", "Garage cleanouts", "Clear the garage in an afternoon"), ("furniture-removal", "Furniture removal", "Couches, beds, dressers and more"),
           ("estate-cleanout", "Estate cleanouts", "Whole homes, handled with care"), ("basement-cleanout", "Basement cleanouts", "We carry it up the stairs"),
           ("appliance-removal", "Appliance removal", "Fridges, washers and dryers"), ("move-out-cleanout", "Move-out cleanouts", "Rentals ready to turn over"),
           ("mattress-removal", "Mattress removal", "From any room, any floor"), ("hot-tub-removal", "Hot tub removal", "Cut up and hauled off"),
           ("yard-waste-removal", "Yard waste removal", "Paused for winter, back in spring"), ("construction-debris-removal", "Construction debris", "Remodel leftovers gone"),
           ("commercial-junk-removal", "Office &amp; commercial", "Offices, retail and back lots")]


def city_extras(slug, p, city):
    county = COUNTY.get(slug)
    mi = miles_from_home(p)
    dist = ("Farmington is our home base, so we’re usually minutes away." if slug == "farmington"
            else f"{city} is about {mi} miles from our home base in Farmington, so we’re in the area {'most weeks' if zone_of(slug) <= 1 else 'regularly'}." if mi else "")
    cards = "".join(f'<a class="pop reveal" href="/{k}"><b>{n} in {esc(city)}</b><span>{d}</span></a>' for k, n, d in POPULAR)
    facts = [dist,
             f"{city} is in {county} County. We don’t take paint, chemicals or other hazardous waste; {county} County’s household hazardous waste program takes those." if county else "",
             travel_line(slug, city),
             f"We also serve nearby {ALSO[slug]}." if slug in ALSO else "",
             "Same-day and next-day pickups are often available. Text a photo in the morning for the fastest price."]
    facts_html = "".join(f"<li>{CHECK}{esc(x)}</li>" for x in facts if x)
    sec = f'''
<section class="sec sec-sand" id="popular">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">Popular in {esc(city)}</span><h2>Junk removal services in {esc(city)}</h2>
      <p class="lede">Send photos and we text you the exact price before we head out.</p></div>
    <div class="pop-grid">{cards}</div>
  </div>
</section>'''
    extra_faq = []
    if mi and slug != "farmington":
        often = "most weeks, and same-day pickup is often available" if zone_of(slug) <= 1 else "regularly. Tell us your timeline and we’ll fit you in"
        extra_faq.append((f"How far is {city} from Wood’s Waste?", f"About {mi} miles from our home base in Farmington. We serve {city} {often}."))
    extra_faq.append((f"Do you do estate, basement and move-out cleanouts in {city}?",
                      f"Yes. We handle whole-house estate cleanouts, basement cleanouts and rental move-outs in {city}, priced by volume with the full price up front."))
    return sec, extra_faq


def build_city(slug, p):
    city = p["place"] or slug.replace("-", " ").title()
    pop_sec, extra_faq = city_extras(slug, p, city)
    p["faq_final"] = fix_faq(slug, p, city) + extra_faq
    intro, why = p["intro"], p["why"]
    paras = "".join(f"<p>{esc(x)}</p>" for x in intro["paras"])
    why_p = "".join(f"<p>{esc(x)}</p>" for x in (why or {}).get("paras", []))
    local = f'''
<section class="sec" id="local">
  <div class="wrap about">
    <div class="reveal"><span class="eyebrow">{esc(city)}, MN</span><h2 style="margin-top:12px">{esc(intro["h2"])}</h2>{paras}</div>
    <div class="local-card reveal"><h3>Why {esc(city)} chooses us</h3>{why_p}
      <ul><li>{CHECK}Owner-operated out of Farmington</li><li>{CHECK}Exact price by text before we head out</li><li>{CHECK}We donate &amp; recycle what we can</li></ul>
      <a class="btn btn-green" href="/book">Check availability</a></div>
  </div>
</section>'''
    o = p.get("options")   # optional per-town "your options for big items" block (content.json)
    opts_html = "" if not o else f'''
<section class="sec" id="options">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">{esc(city)} disposal options</span><h2>{esc(o["h2"])}</h2><p class="lede">{esc(o["lede"])}</p></div>
    <div class="svc-grid">{"".join(f'<div class="local-card reveal"><h3>{esc(t)}</h3><p>{esc(x)}</p></div>' for t, x in o["items"])}</div>
    <p class="lede" style="margin-top:18px;font-size:14px">{esc(o["note"])}</p>
  </div>
</section>'''
    near = [(h.strip("/").replace(".html", ""), n, 0) for n, h in p["nearby"]]
    near.append(("#areas-all", "", 0))
    near = [x for x in near if x[1]]
    chips = "".join(f'<a href="/{s}">{n}</a>' for s, n, _ in near) + '<a class="core" href="/#areas">All service areas →</a>'
    near_html = f'''
<section class="sec" id="areas">
  <div class="wrap">
    <div class="sec-head reveal"><span class="eyebrow">Service area</span><h2>Also serving towns near {esc(city)}</h2><p class="lede">Based in Farmington and out across the south metro every week.</p></div>
    <div class="areas reveal">{chips}</div>
  </div>
</section>'''
    h1 = f"<span>Junk removal in</span> <span>{esc(city)}, MN.</span> <em>Gone today.</em>"
    lede = f"Local, owner-run junk removal for {esc(city)}. Furniture, appliances, garages and full cleanouts. We do all the lifting."
    # 12-16 clean: no price band, pricing section, travel table or town-chip section. Nearby towns move to the footer.
    return (head(p, slug) + header_clean() + hero_clean(h1, lede, "garage", f"{esc(city)} and the south metro") + local
            + opts_html + pop_sec
            + work(["curb", "yard"]) + reviews(slug)
            + faq(f"Junk removal in {esc(city)}: common questions", p["faq_final"])
            + cta_clean() + foot_clean(near[:12], "Nearby towns"))


AREA_NAMES = [n for _, n, _ in ALL_AREAS] if "ALL_AREAS" in globals() else []


def service_ld(slug, p):
    s = SVC[slug]
    nm = html.unescape(p.get("short") or s["name"])
    areas_ = [{"@type": "City", "name": n} for _, n, _ in ALL_AREAS]
    return {"@context": "https://schema.org", "@type": "Service", "name": nm, "serviceType": nm,
            "provider": {"@type": "LocalBusiness", "@id": "https://woodswastemn.com/#business", "name": "Wood’s Waste", "telephone": "+1-507-298-1179"},
            "areaServed": areas_, "url": f"https://woodswastemn.com/{slug}",
            "description": seo(slug, p)[1]}


def new_service_content(slug):
    n = NEW[slug]
    base = C["garage-cleanout"]
    lb = json.loads(json.dumps(base["ld"][0])); lb["url"] = f"https://woodswastemn.com/{slug}"
    lb["description"] = f"{html.unescape(n['short'])} across the Twin Cities south metro. Same-day, owner-operated by Griffin and Gavin out of Farmington, MN."
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://woodswastemn.com/"},
        {"@type": "ListItem", "position": 2, "name": html.unescape(n["short"]), "item": f"https://woodswastemn.com/{slug}"}]}
    metas = [m.replace("garage-cleanout", slug) for m in base["metas"] if 'name="keywords"' not in m]
    kw = html.unescape(n["short"]).lower()
    metas.insert(0, f'<meta name="keywords" content="{kw} MN, {kw} Twin Cities, {kw} Lakeville, {kw} Apple Valley, {kw} Farmington, same day {kw}">')
    return {"kind": "service", "title": "", "metas": metas, "ld": [lb, {"@type": "Service"}, crumbs], "h1": html.unescape(n["h1"]),
            "faq": [tuple(x) for x in n["faq"]], "intro": {"h2": n["intro_h2"], "eyebrow": "", "paras": n["intro"]}, "why": None,
            "nearby": [], "place": "Farmington", "short": n["short"]}


def build_service(slug, p):
    s = SVC[slug]
    p["ld"] = [service_ld(slug, p) if (isinstance(d, dict) and d.get("@type") == "Service") else d for d in p["ld"]]
    p["faq_final"] = fix_faq(slug, p)
    intro = p["intro"]
    paras = "".join(f"<p>{esc(x)}</p>" for x in intro["paras"])
    items = "".join(f'<li>{CHECK}{i.replace("*", "")}{"<sup>*</sup>" if i.endswith("*") else ""}</li>' for i in s["items"])
    has_fee = any(i.endswith("*") for i in s["items"])
    take = f'''
<section class="sec" id="local">
  <div class="wrap about">
    <div class="reveal"><span class="eyebrow">{s["name"]}</span><h2 style="margin-top:12px">{esc(intro["h2"])}</h2>{paras}</div>
    <div class="local-card reveal"><h3>What we take</h3>
      {f'<p class="take-note"><b>{s["season"]}</b></p>' if s.get("season") else ""}<ul class="take">{items}</ul>
      <p class="take-note">{"<sup>*</sup>The dump charges extra for these, and that’s included in your quote. " if has_fee else ""}{NO_HAZ} {HAZ_CLEAN}</p>
      <a class="btn btn-green" href="/book">Check availability</a></div>
  </div>
</section>'''
    h1 = "<span>" + esc(p["h1"].rstrip(".")) + ".</span> " + ("<em>Back in spring.</em>" if s.get("season") else "<em>Gone today.</em>")
    lede = f"{s['name']} across Farmington, Lakeville, Apple Valley and the south metro. We do all the lifting, usually the same day."
    if s.get("season"): lede += " " + s["season"].replace("Heads up: we", "We")
    # 12-16 clean: no price band, pricing section or town-chip section
    return (head(p, slug) + header_clean() + hero_clean(h1, lede, s["pair"]) + take
            + work([s["pair"]] + [x for x in ("garage", "curb", "lot", "yard") if x != s["pair"]][:1]) + reviews(slug)
            + faq(f"{s['name']}: common questions", p["faq_final"])
            + services("We haul everything else too", "One visit covers the whole job.", skip=slug)
            + cta_clean() + foot_clean())


def zone_map_html():
    pts = []
    for slug, n, _ in ALL_AREAS:
        ll = next((re.search(r'content="([-\d.]+);([-\d.]+)"', x) for x in C[slug]["metas"] if "geo.position" in x), None)
        if not ll:
            continue
        i = zone_of(slug); z = ZONES[i]
        fee = "No travel fee" if i == 0 else f"Travel: ${z[2]} small · ${z[3]} half · ${z[4]} ¾ · " + ("free full load" if not z[5] else f"${z[5]} full load")
        pts.append({"n": n, "s": slug, "la": float(ll.group(1)), "lo": float(ll.group(2)), "z": i, "zn": z[0], "f": fee})
    legend = "".join(f'<span><i style="background:{ZONE_COLORS[i]}"></i>{z[0]}{"" if i == 0 else f" · ${z[5] or 0}–${z[2]}"}</span>' for i, z in enumerate(ZONES))
    return f'''<div class="zmap-wrap reveal" id="zone-map"><div id="zmap" class="zmap" role="img" aria-label="Map of Wood’s Waste travel zones"></div>
      <div class="zlegend">{legend}<span><i class="base"></i>Truck &amp; dump (Lakeville)</span></div></div>
<script>
(function () {{
  var PTS = {json.dumps(pts)}, COL = {json.dumps(ZONE_COLORS)}, BASE = [44.6422924, -93.2158361];
  var el = document.getElementById('zmap'); if (!el) return;
  function draw() {{
    var m = L.map(el, {{ scrollWheelZoom: false, attributionControl: true }});
    L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{ maxZoom: 14,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' }}).addTo(m);
    var b = [];
    PTS.forEach(function (p) {{
      var c = L.circleMarker([p.la, p.lo], {{ radius: 9, color: '#fff', weight: 2, fillColor: COL[p.z], fillOpacity: .95 }}).addTo(m);
      c.bindPopup('<b>' + p.n + '</b><br>' + p.zn + '<br>' + p.f + '<br><a href="/' + p.s + '">' + p.n + ' junk removal →</a>');
      c.bindTooltip(p.n, {{ direction: 'top', offset: [0, -8] }}); b.push([p.la, p.lo]);
    }});
    L.circleMarker(BASE, {{ radius: 7, color: '#121212', weight: 3, fillColor: '#fff', fillOpacity: 1 }}).addTo(m).bindTooltip('Our truck &amp; the dump, Lakeville');
    m.fitBounds(b, {{ padding: [18, 18] }});
  }}
  function load() {{
    var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css'; document.head.appendChild(css);
    var js = document.createElement('script'); js.src = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js'; js.onload = draw; document.head.appendChild(js);
  }}
  if ('IntersectionObserver' in window) {{
    var io = new IntersectionObserver(function (e) {{ if (e[0].isIntersecting) {{ io.disconnect(); load(); }} }}, {{ rootMargin: '400px' }}); io.observe(el);
  }} else load();
}})();
</script>'''


# ── 12-16 CLEAN REDESIGN (homepage + /book). His call: "they have a check availability feature … dont do pricing or locations on the
# website and they look a lot cleaner". The homepage shows no prices, zones or town chips; town pages are still built (Google ranks them)
# and are linked only from the footer. The main action on the homepage is "Check availability" → /book?zip=…
BOOK_ZIPS = json.load(open(os.path.join(ROOT, "_build", "zips.json")))   # ZIP → nearest served town slug (ZIP centroid ≤7 mi from a town we have a page for; zippopotam.us, 12-16)


def header_clean(book=False):
    nav = '' if book else ('<nav class="nav-links" id="navLinks"><a href="/#services">Services</a><a href="/#how">How it works</a>'
                           '<a href="/#reviews">Reviews</a><a href="/#faq">FAQ</a></nav>')
    cta = '' if book else '<a class="btn btn-green" href="/book">Check availability</a>'
    ham = '' if book else '<button class="ham" id="hamburger" aria-label="Menu"><span></span><span></span><span></span></button>'
    cls = "top top-book" if book else "top"
    return f'''
<header class="{cls}" id="nav">
  <div class="wrap">
    <a href="/" class="brand" aria-label="Wood's Waste home"><img src="/logo.PNG" alt="Wood's Waste" width="141" height="30"></a>
    {nav}
    <div class="top-cta"><a class="top-phone" href="{TEL}">{PHONE}</a>{cta}</div>
    {ham}
  </div>
</header>'''


def zipform(fid="zf"):
    """ZIP box + Check availability. Works without JavaScript too: a plain GET to /book?zip=…"""
    return f'''<form class="zf" action="/book" method="get" id="{fid}">
        <label class="zf-in"><span class="sr">ZIP code</span>{I_PIN}<input name="zip" inputmode="numeric" autocomplete="postal-code" pattern="[0-9]{{5}}" maxlength="5" placeholder="Enter your ZIP code" required></label>
        <button class="btn btn-green" type="submit">Check availability</button>
      </form>'''


SMS_JS = '''<script>
  (function () {
    var ios = /iPad|iPhone|iPod/.test(navigator.userAgent);
    var href = 'sms:+15072981179' + (ios ? '&' : '?') + 'body=' + encodeURIComponent('Hi! Junk removal quote, photos attached:');
    document.querySelectorAll('.sms-link').forEach(function (a) { a.href = href; });
  })();
</script>'''


def foot_clean(near=None, title="Service area"):
    near = near or [a for a in ALL_AREAS if zone_of(a[0]) <= 1][:10]
    towns = "".join(f'<a href="/{s}">{n}</a>' for s, n, _ in near)
    return f'''
<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div><img class="foot-logo" src="/logo.PNG" alt="Wood's Waste"><p>Local, owner-operated junk removal out of Farmington, MN.</p>
        <p style="margin-top:16px"><a class="btn btn-green" href="/book">Check availability</a></p></div>
      {FOOT_SVC}
      <div><h4>{title}</h4>{towns}</div>
      <div><h4>Contact</h4><a href="{TEL}">{PHONE}</a><a class="sms-link" href="{SMS}">Text us a photo</a><a href="{GOOGLE}" target="_blank" rel="noopener">Google reviews</a></div>
    </div>
    <div class="foot-bottom"><span>© <span id="year">2026</span> Wood’s Waste · Farmington, MN</span><span><a href="/realtors" style="color:inherit">For realtors &amp; property managers</a> · <a href="/privacy" style="color:inherit">Privacy</a></span></div>
  </div>
</footer>
<script src="/script.js?v={JS_V}"></script>
''' + SMS_JS


HERO_REVIEW = "“They arrived within just two hours of contacting them… they even cleaned up the area after loading everything.”"   # Google review (Cunto House), 12-19 hero


def hero_clean(h1_html, lede, pair="garage", area="Farmington, Lakeville, Apple Valley &amp; the south metro"):
    """12-19 hero (homepage, town and service pages): headline, one line, ZIP box, "rather text" line, rating, owners, service area.
    Right side = a real before/after job with a Google review on top. The three steps sit as a strip right under it (id="how")."""
    k = PAIRS[pair][0]
    return f'''
<main id="top">
<section class="ch" aria-labelledby="ch-title">
  <div class="wrap ch-grid">
    <div class="ch-copy">
      <h1 id="ch-title">{h1_html}</h1>
      <p class="ch-sub">{lede}</p>
      {zipform("zf")}
      <p class="ch-alt">Rather text? <a class="sms-link" href="{SMS}">Send us a photo of the junk</a> and we’ll text back a price.</p>
      <ul class="ch-proof"><li><a href="#reviews"><span class="stars" aria-hidden="true">★★★★★</span> <b>[[RATING]]</b> on Google · [[NREV]] reviews</a></li></ul>
      <p class="ch-owners"><span class="ch-av" aria-hidden="true"><i></i><i></i></span>Owner-run. Griffin &amp; Gavin show up.</p>
      <p class="ch-area">{I_PIN}Serving {area}</p>
    </div>
    <div class="ch-job">
      <figure class="ch-pair" aria-label="A real job: before and after">
        <div><img src="/img/jobs/{k}-before.jpg" alt="{PAIRS[pair][3]}" fetchpriority="high"><span class="tag">Before</span></div>
        <div><img src="/img/jobs/{k}-after.jpg" alt="{PAIRS[pair][4]}"><span class="tag after">After</span></div>
      </figure>
      <div class="ch-rev"><span class="stars" aria-hidden="true">★★★★★</span><p>{HERO_REVIEW}</p><span class="ch-rev-src">Google review</span></div>
    </div>
  </div>
</section>
<section class="hsteps" id="how" aria-label="How it works">
  <div class="wrap hsteps-in">
    <div class="hstep"><div class="n">1</div><div><h3>Send a photo</h3><p>Book a time online or text us a picture of what’s going.</p></div></div>
    <div class="hstep"><div class="n">2</div><div><h3>Get your price by text</h3><p>The exact price, before we head out. No surprises at the door.</p></div></div>
    <div class="hstep"><div class="n">3</div><div><h3>Point, and it’s gone</h3><p>We lift, load and sweep up. Usable stuff gets donated.</p></div></div>
  </div>
</section>'''


def cta_clean(title="Ready to get your space back?"):
    return f'''
<section class="cta" id="quote" aria-labelledby="cta-title">
  <div class="wrap cta-in reveal">
    <h2 id="cta-title">{title}</h2>
    {zipform("zf2")}
    <p class="cta-alt">Rather text? Send a photo to <a class="sms-link" href="{SMS}">{PHONE}</a>.</p>
  </div>
</section>
</main>'''


def build_home(p):
    src = open(os.path.join(ROOT, "_build", "home.html")).read()
    body = src[src.index("<body>") + len("<body>"):]
    hero = hero_clean("<span>Two brothers</span> <span>from Farmington.</span> <em>We’ll haul it.</em>",
                      "Furniture, appliances, garages and full cleanouts. Send a photo, get your exact price by text before we head out, then just point.")
    body = (body.replace("[[HEADER]]", header_clean()).replace("[[HERO]]", hero).replace("[[ZIPFORM]]", zipform("zf")).replace("[[ZIPFORM2]]", zipform("zf2"))
                .replace("[[REVIEWS]]", "".join(rev_card(r) for r in REVIEWS[:3])).replace("[[FOOT]]", foot_clean()))
    faq_items = [(html.unescape(re.sub(r"<[^>]+>", "", q)), html.unescape(re.sub(r"<[^>]+>", "", a)))
                 for q, a in re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", body, re.S)]
    p["faq_final"] = faq_items
    lb = p["ld"][0]
    lb.pop("hasOfferCatalog", None)       # 12-16: no prices on the page, so none in the structured data either
    lb.pop("priceRange", None)
    # structured data: no breadcrumb on the homepage (it pointed at sections that don't exist), no site search (there isn't one)
    p["ld"] = [d for d in p["ld"] if not (isinstance(d, dict) and d.get("@type") == "BreadcrumbList")]
    for d in p["ld"]:
        if isinstance(d, dict) and d.get("@type") == "WebSite":
            d.pop("potentialAction", None)
    lb["description"] = ("Owner-operated junk removal out of Farmington, MN, serving the Twin Cities south metro: furniture, appliances, "
                         "garage, basement and estate cleanouts, and construction debris. Same-day pickup often available.")
    return head(p, "index") + body


def build_book():
    """/book: the check-availability flow. ZIP → day + arrival window → what's going → name and phone. Sends the same payload as the
    quote form (Apps Script), with date = YYYY-MM-DD and time = the window start, so windows booked here come back from ?date= as taken."""
    p = {"title": "Check Availability | Wood’s Waste Junk Removal", "ld": [], "faq_final": [], "metas": [
        '<meta name="description" content="Pick a day and arrival window for junk removal with Wood’s Waste. We text you the price from your photos and confirm the time before we head out.">',
        '<link rel="canonical" href="https://woodswastemn.com/book">', '<meta name="robots" content="noindex, follow">',
        '<meta property="og:title" content="Check Availability | Wood’s Waste">', '<meta name="theme-color" content="#ffffff">']}
    towns = {s: n for s, n, _ in ALL_AREAS}
    zips = {z: towns.get(s, s) for z, s in BOOK_ZIPS["zips"].items()}
    body = f'''{header_clean(book=True)}
<main id="top" class="bk-main">
  <div class="wrap bk-grid">
    <div class="bk-card" id="bookFlow">
      <div class="bk-prog" aria-hidden="true"><span id="bkBar"></span></div>
      <p class="bk-count" id="bkCount">Step 1 of 4</p>
      <p class="bk-where" id="bkWhere" hidden>{I_PIN}<span id="bkWhereT"></span> <button type="button" id="bkChange">Change</button></p>

      <section class="bk-step" data-s="1">
        <h1>Where’s the pickup?</h1>
        <p class="bk-help">Enter the ZIP code where the junk is.</p>
        <label class="zf-in bk-zip"><span class="sr">ZIP code</span>{I_PIN}<input id="bkZip" inputmode="numeric" autocomplete="postal-code" maxlength="5" placeholder="ZIP code"></label>
        <p class="bk-msg" id="bkZipMsg" role="status"></p>
        <div class="bk-nav"><button type="button" class="btn btn-green" data-next>Continue</button></div>
      </section>

      <section class="bk-step" data-s="2" hidden>
        <h2>Pick a day</h2>
        <div class="bk-days" id="bkDays" role="radiogroup" aria-label="Day"></div>
        <h3 class="bk-sub">Arrival window</h3>
        <div class="bk-wins" id="bkWins" role="radiogroup" aria-label="Arrival window"><p class="bk-help">Pick a day first.</p></div>
        <p class="bk-msg" id="bkWhenMsg" role="status"></p>
        <div class="bk-nav"><button type="button" class="btn btn-line" data-back>Back</button><button type="button" class="btn btn-green" data-next>Continue</button></div>
      </section>

      <section class="bk-step" data-s="3" hidden>
        <h2>What needs to go?</h2>
        <p class="bk-help">We price every job from photos before pickup day, so we know what size truck to bring. A few wide shots are perfect.</p>
        <div class="field"><label for="bkItems">A quick list is fine</label><textarea class="input" id="bkItems" rows="3" placeholder="e.g. couch, 2 mattresses, half the garage"></textarea></div>
        <div class="field">
          <div class="field-head"><label>Photos</label><span class="opt">The fastest way to get your price</span></div>
          <div class="drop" id="dropZone" onclick="document.getElementById('fileInput').click()" ondragover="event.preventDefault();this.classList.add('over')" ondragleave="this.classList.remove('over')" ondrop="event.preventDefault();this.classList.remove('over');handleFiles(event.dataTransfer.files)">
            <div class="drop-ic">＋</div><p>Tap to add photos</p>
          </div>
          <input type="file" id="fileInput" multiple accept="image/*,.heic,.heif" hidden onchange="handleFiles(this.files)">
          <div class="file-list" id="fileList"></div>
        </div>
        <p class="bk-msg" id="bkItemsMsg" role="status"></p>
        <div class="bk-nav"><button type="button" class="btn btn-line" data-back>Back</button><button type="button" class="btn btn-green" data-next>Continue</button></div>
      </section>

      <section class="bk-step" data-s="4" hidden>
        <h2>Where should we text you?</h2>
        <div class="row2">
          <div class="field"><label for="bkName">Name</label><input class="input" id="bkName" autocomplete="name" placeholder="Jane Smith"></div>
          <div class="field"><label for="bkPhone">Mobile number</label><input class="input" type="tel" id="bkPhone" autocomplete="tel" placeholder="(507) 555-0100"></div>
        </div>
        <div class="field"><div class="field-head"><label for="bkStreet">Street address</label><span class="opt">Optional</span></div><input class="input" id="bkStreet" autocomplete="street-address" placeholder="123 Main St"></div>
        <p class="bk-msg" id="bkSendMsg" role="status"></p>
        <div class="bk-nav"><button type="button" class="btn btn-line" data-back>Back</button><button type="button" class="btn btn-green" id="bkSend">Request this time</button></div>
        <p class="fine">We’ll only use your number to text you about this pickup.</p>
      </section>

      <section class="bk-step bk-done" data-s="5" hidden>
        <div class="form-done-ic">✓</div>
        <h2 id="bkDoneH">Request sent</h2>
        <p id="bkDoneP"></p>
        <p class="bk-help">Need to change something? <a href="{TEL}">Call</a> or <a class="sms-link" href="{SMS}">text {PHONE}</a>.</p>
      </section>
    </div>

    <aside class="bk-side">
      <div class="bk-sum">
        <h3>Your pickup</h3>
        <dl><dt>Where</dt><dd id="sumWhere">–</dd><dt>When</dt><dd id="sumWhen">–</dd></dl>
      </div>
      <ul class="bk-trust">
        <li>{CHECK}No obligation. You get your exact price before we head out</li>
        <li>{CHECK}We do all the lifting, loading and cleanup</li>
        <li>{CHECK}Two local brothers, not a call center</li>
      </ul>
      <p class="bk-help">Rather talk? <a href="{TEL}">{PHONE}</a></p>
    </aside>
  </div>
</main>
<script>window.WW_ZIPS = {json.dumps(zips, separators=(",", ":"))};</script>
<script src="/script.js?v={JS_V}"></script>
''' + SMS_JS + '''
</body>
</html>
'''
    return head(p, "book") + body


def build_privacy():
    """Plain-language privacy page (the quote form, calls/texts, Meta lead forms, ad tools)."""
    p = {"title": "Privacy Policy | Wood’s Waste", "ld": [], "faq_final": [], "metas": [
        '<meta name="description" content="How Wood’s Waste handles the information you send when you ask for a junk removal quote.">',
        '<link rel="canonical" href="https://woodswastemn.com/privacy">',
        '<meta property="og:title" content="Privacy Policy | Wood’s Waste">', '<meta name="theme-color" content="#ffffff">']}
    body = f'''
<section class="sec">
  <div class="wrap legal">
    <span class="eyebrow">Wood’s Waste · Farmington, MN</span>
    <h1>Privacy policy</h1>
    <p class="updated">Last updated December 10, 2026</p>
    <p>Wood’s Waste is a junk removal business run by Griffin and Gavin out of Farmington, Minnesota. This page explains what information we collect when you ask us for a quote, how we use it, and the choices you have.</p>

    <h2>What we collect</h2>
    <ul>
      <li><b>Quote form on this website:</b> your name, phone number, town or ZIP code, what needs to be removed, when you want it done, any photos you choose to add, plus the page you sent it from and how you reached our site (for example a Google search or one of our ads).</li>
      <li><b>Calls and texts:</b> your phone number and whatever you send us, like photos of the job.</li>
      <li><b>Facebook and Instagram lead forms:</b> the details you enter in the form, such as your name, phone number, town and the size of the job. Meta passes these to us.</li>
      <li><b>Basic website data:</b> like any website, the services that deliver this site (our host, GitHub Pages, and the map on our home page, which loads from OpenStreetMap and Cloudflare) can see your IP address and browser type when you visit.</li>
    </ul>

    <h2>How we use it</h2>
    <p>We use your information to give you a price, schedule and do the job, call or text you about it, and send a receipt. We don’t sell or rent your information to anyone.</p>

    <h2>Who we share it with</h2>
    <p>Only the services we use to run the business: Google (quote form submissions are sent to our Google account), Meta (for Facebook and Instagram lead forms), and our phone carrier. We also share information if the law requires it.</p>

    <h2>Analytics and advertising tools</h2>
    <p>We use Google Analytics to see how people find and use this site, such as which pages they visit and whether they send a quote request, call or text. It uses cookies and doesn’t give us your name or contact details. We may also use advertising tools from Meta and Google, such as the Meta Pixel, to measure which ads lead to calls, texts and quote requests, and to show our ads to people who have visited this site. These tools can use cookies. You can control ad personalization in your Facebook, Instagram and Google ad settings, and you can block or delete cookies in your browser.</p>

    <h2>How long we keep it</h2>
    <p>We keep quote and job details for as long as we need them to do the work, keep business and tax records, and answer questions about past jobs.</p>

    <h2>Your choices</h2>
    <p>You can ask us to show you, correct or delete the information we have about you. Call or text <a href="{TEL}">{PHONE}</a> or email <a href="mailto:woodswastemn@gmail.com">woodswastemn@gmail.com</a>.</p>

    <h2>Children</h2>
    <p>Our services are for adults. We don’t knowingly collect information from children under 13.</p>

    <h2>Changes</h2>
    <p>If we change this policy, we’ll update this page and the date at the top.</p>
  </div>
</section>
</main>'''
    return head(p, "privacy") + topbar() + body + FOOT


PARTNER_FAQ = [
    ("How does the 10% agent discount work?", "When you or your client texts us photos, mention you’re an agent (or have them mention your name). 10% comes off any whole-house cleanout for your clients."),
    ("Who pays, me or my client?", "Whoever you prefer. Tell us who’s paying and we’ll send the receipt there."),
    ("Does someone need to be at the property?", "No. A lockbox or door code works. We text you before and after photos when the job is done."),
    ("How fast can you get there?", "Listings and turnovers jump our schedule. We’re usually out within 2 days, often sooner."),
    ("Do you offer a rate for regular turnovers?", "Yes. Property managers with regular turnovers get a flat per-unit rate, so you’re not getting a new quote every time."),
    ("Is there anything you can’t take?", "We don’t take paint, chemicals or other hazardous waste. Everything else in a typical house or unit, we haul."),
    ("Do you handle hoarder or unsanitary cleanouts?", "Yes. Hoarder, animal-waste, mold and other hazardous cleanouts cost extra, quoted per job once we see photos."),
]


def partner_content():
    base = C["garage-cleanout"]
    lb = json.loads(json.dumps(base["ld"][0])); lb["url"] = "https://woodswastemn.com/realtors"
    lb["description"] = "Junk removal partner for south metro realtors and property managers: whole-house cleanouts, rental turnovers, priority scheduling and before/after photos."
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://woodswastemn.com/"},
        {"@type": "ListItem", "position": 2, "name": "Realtors & property managers", "item": "https://woodswastemn.com/realtors"}]}
    svc = {"@context": "https://schema.org", "@type": "Service", "name": "Junk removal for realtors and property managers", "serviceType": "Junk removal",
           "provider": {"@type": "LocalBusiness", "@id": "https://woodswastemn.com/#business", "name": "Wood’s Waste", "telephone": "+1-507-298-1179"},
           "areaServed": [{"@type": "City", "name": n} for _, n, _ in ALL_AREAS], "url": "https://woodswastemn.com/realtors",
           "audience": {"@type": "BusinessAudience", "audienceType": "Real estate agents and property managers"},
           "offers": {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": "199", "highPrice": "779", "offerCount": "5"}}
    metas = [m.replace("garage-cleanout", "realtors") for m in base["metas"] if 'name="keywords"' not in m]
    metas.insert(0, '<meta name="keywords" content="junk removal for realtors, estate cleanout realtor MN, rental turnover junk removal, property manager junk removal Twin Cities, pre-listing cleanout Lakeville">')
    return {"kind": "partner", "title": "", "metas": metas, "ld": [lb, svc, crumbs], "h1": "", "faq": PARTNER_FAQ,
            "intro": None, "why": None, "nearby": [], "place": "Farmington"}


def build_partner(slug, p):
    p["faq_final"] = list(PARTNER_FAQ)
    agent = ["Listings jump our schedule, usually out within 2 days", "Before &amp; after photos texted to you", "Lockbox is fine, no need to be there",
             "Pre-listing, estate and move-out cleanouts"]
    pm = ["Flat per-unit rate for regular turnovers", "Turnovers get priority, usually within 2 days", "Before &amp; after photos for your records",
          "Evictions, abandoned furniture, dumped items", "A receipt for every job"]
    li = lambda xs: "".join(f"<li>{CHECK}{x}</li>" for x in xs)
    offers = f'''
<section class="sec" id="offers">
  <div class="wrap">
    <div class="sec-head center reveal"><span class="eyebrow">Partner program</span><h2>Built for listings and turnovers</h2>
      <p class="lede center">We’re Griffin and Gavin, brothers who run Wood’s Waste out of Farmington. We get houses and units empty, hauled off and swept, so they’re ready for photos or the next tenant.</p></div>
    <div class="offer-grid">
      <div class="offer reveal" id="agents"><span class="offer-who">For real estate agents</span><div class="offer-big">10% off</div>
        <p class="offer-what">any whole-house cleanout for your clients</p><p class="offer-sub">On a typical house that’s $300 to $500 back in your seller’s pocket.</p>
        <ul>{li(agent)}</ul><a class="btn btn-green sms-link" href="{SMS}">Text Griffin photos</a></div>
      <div class="offer reveal" id="pm"><span class="offer-who">For property managers</span><div class="offer-big">10% off</div>
        <p class="offer-what">your first unit cleanout</p><p class="offer-sub">Got regular turnovers? We’ll set a flat per-unit rate so you’re not getting a new quote every time.</p>
        <ul>{li(pm)}</ul><a class="btn btn-green sms-link" href="{SMS}">Text Griffin photos</a></div>
    </div>
  </div>
</section>'''
    steps = '''
<section class="sec" id="how">
  <div class="wrap">
    <div class="sec-head center reveal"><span class="eyebrow">How it works</span><h2>Three texts and the house is empty</h2></div>
    <div class="steps">
      <div class="step reveal"><div class="n">1</div><h3>Text photos + address</h3><p>Add the lockbox or door code and your deadline.</p></div>
      <div class="step reveal"><div class="n">2</div><h3>Get a firm price</h3><p>Usually the same day, so you can pass it to your client or owner.</p></div>
      <div class="step reveal"><div class="n">3</div><h3>We clear it, you get photos</h3><p>Hauled, swept and photographed. Receipt goes to whoever’s paying.</p></div>
    </div>
  </div>
</section>'''
    h1 = "Your listings and turnovers,<br><em>cleared fast.</em>"
    lede = "Junk removal partner for south metro realtors and property managers. Whole-house cleanouts, move-out leftovers and rental turnovers, with priority scheduling and before/after photos."
    return (head(p, slug) + header_clean() + '\n<main id="top">' + hero("For realtors &amp; property managers", h1, lede, "curb", offer="<b>10% off</b> whole-house cleanouts for agents’ clients, and first unit cleanouts for property managers.", band=[BAND_SAME, ("Priority scheduling", "Listings and turnovers get the next open slot."), ("Before &amp; after photos", "For your listing file or move-out records.")]) + offers
            + work(["curb", "lot"]) + steps + reviews(slug)
            + faq("Questions from agents and property managers", p["faq_final"]) + quote(offer=False) + "\n</main>" + foot_clean())


NEW_CITIES = json.load(open(os.path.join(ROOT, "_build", "new_cities.json")))
NEARBY_ADD = {"lakeville": ["elko-new-market"], "prior-lake": ["credit-river"], "farmington": ["hampton"], "northfield": ["dundas"],
              "hastings": ["cannon-falls"], "shakopee": ["jordan"], "savage": ["credit-river"],
              "minneapolis": ["st-louis-park", "golden-valley"], "edina": ["st-louis-park", "hopkins"], "minnetonka": ["hopkins", "wayzata"],
              "st-paul": ["roseville"], "maplewood": ["roseville"], "plymouth": ["wayzata", "golden-valley"]}


CITY_TEMPLATE = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "city_template.json"))).items() if k in ("why", "faq")}


def new_city_content(slug, d):
    base = {**C["lakeville"], **CITY_TEMPLATE}; place = d["place"]; r = ROUTES[slug]   # template why/FAQ, not Lakeville's own copy
    def sub(x):
        return x.replace("lakeville", slug).replace("Lakeville", place)
    metas = [sub(m) for m in base["metas"] if 'name="keywords"' not in m and "geo.position" not in m]
    metas.insert(0, f'<meta name="keywords" content="junk removal {place} MN, furniture removal {place}, garage cleanout {place}, appliance removal {place}, same day junk removal {place}">')
    metas.append(f'<meta name="geo.position" content="{r["lat"]};{r["lng"]}">')
    lb = json.loads(sub(json.dumps(base["ld"][0])))
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://woodswastemn.com/"},
        {"@type": "ListItem", "position": 2, "name": f"Junk Removal {place}", "item": f"https://woodswastemn.com/{slug}"}]}
    names = {s_: n for s_, n, _ in ALL_AREAS}
    return {"kind": "city", "title": "", "metas": metas, "ld": [lb, crumbs], "h1": f"Junk removal in {place}, MN.",
            "faq": [(sub(q), sub(a)) for q, a in base["faq"]], "intro": {"h2": d["h2"], "eyebrow": "", "paras": d["paras"]},
            "why": {"h2": "", "paras": [sub(x) for x in (base["why"] or {}).get("paras", [])]},
            "nearby": [(names[n], "/" + n) for n in d["near"] if n in names], "place": place}


def sitemap(slugs):
    import datetime
    today = datetime.date.today().isoformat()
    def pri(s):
        return "1.0" if s == "index" else ("0.3" if s == "privacy" else ("0.9" if C[s]["kind"] in ("service", "partner") else "0.8"))
    urls = "".join(f"  <url>\n    <loc>https://woodswastemn.com/{'' if s == 'index' else s}</loc>\n    <lastmod>{today}</lastmod>\n    <priority>{pri(s)}</priority>\n  </url>\n" for s in slugs)
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')


def main():
    n = 0
    for slug in NEW:
        C[slug] = new_service_content(slug)
    C["realtors"] = partner_content()
    for slug_, d_ in NEW_CITIES.items():
        C[slug_] = new_city_content(slug_, d_)
    names_ = {s_: n for s_, n, _ in ALL_AREAS}
    for a_, adds in NEARBY_ADD.items():
        have_ = {h for _, h in C[a_]["nearby"]}
        C[a_]["nearby"] += [(names_[x], "/" + x) for x in adds if "/" + x not in have_]
    for slug, p in C.items():
        if p["kind"] in ("city", "service", "home", "partner"):
            apply_seo(slug, p)
    built = []
    for slug, p in C.items():
        if p["kind"] == "city":
            out = build_city(slug, p)
        elif p["kind"] == "service":
            out = build_service(slug, p)
        elif p["kind"] == "partner":
            out = build_partner(slug, p)
        elif slug == "index":
            out = build_home(p)
        else:
            continue
        out = out.replace("FOOT_SVC_SLOT", FOOT_SVC)
        out = out.replace("before we start", "before we head out")   # 12-16: they price from photos before pickup (the truck is rented per job)
        for a, b in (("5.0 on Google", f"{RATING} on Google"), ("<b>5.0 stars</b>", f"<b>{RATING} stars</b>"), ("13 Google reviews", f"{NREV} Google reviews"),
                     ("13 reviews on Google", f"{NREV} reviews on Google"), ('<div class="rev-score"><b>5.0</b>', f'<div class="rev-score"><b>{RATING}</b>'),
                     ("[[RATING]]", RATING), ("[[NREV]]", NREV)):
            out = out.replace(a, b)
        out = out.replace('<script src="/script.js"></script>', f'<script src="/script.js?v={JS_V}"></script>')
        out = out.replace('<svg viewBox="0 0 24 24"', '<svg width="24" height="24" viewBox="0 0 24 24"')        # intrinsic size: never huge, even without CSS
        out = out.replace('<svg class="truck" viewBox="0 0 124 66"', '<svg class="truck" width="150" height="80" viewBox="0 0 124 66"')
        open(os.path.join(ROOT, slug + ".html"), "w").write(out)
        n += 1; built.append(slug)
    open(os.path.join(ROOT, "book.html"), "w").write(build_book().replace('<svg viewBox="0 0 24 24"', '<svg width="24" height="24" viewBox="0 0 24 24"')); n += 1
    priv = build_privacy().replace("FOOT_SVC_SLOT", FOOT_SVC).replace('<svg viewBox="0 0 24 24"', '<svg width="24" height="24" viewBox="0 0 24 24"')
    open(os.path.join(ROOT, "privacy.html"), "w").write(priv); n += 1
    sitemap(["index"] + [s for s in built if C[s]["kind"] in ("service", "partner")] + [s for s in built if C[s]["kind"] == "city"] + ["privacy"])
    print("built", n, "pages + sitemap")


if __name__ == "__main__":
    main()
