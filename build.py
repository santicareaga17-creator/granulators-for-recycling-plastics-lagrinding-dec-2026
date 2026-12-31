#!/usr/bin/env python3
"""Builds the Granulators for Recycling Plastics page in site/ from src/. Standard library only:  python3 build.py

src/products.json           the granulator products of the lagrinding.com shop, with their specifications
src/lagrinding-shell.json   header, footer, pop-up forms and closing sections: live lagrinding.com markup, as is
src/granulators-form.html   the "Granulators Request" pop-up of lagrinding.com/granulators-for-recycling-plastic
site/assets/                every image, stylesheet and script the page loads
Edit this file or src/, never site/*/index.html: the next build overwrites it."""
import fractions, hashlib, json, re, html, pathlib, itertools, collections
R = pathlib.Path(__file__).parent
LAG = 'https://lagrinding.com'
A = '/assets/'
THEME = A + 'reused/lagrinding-theme/assets/dist/'       # WordPress theme files, same folder layout as the live site
CAT = LAG + '/product-category/granulators/'
LOCAL = ('/granulators-for-recycling-plastic/',)
e = html.escape
L = json.loads((R/'src/lagrinding-shell.json').read_text())
P = json.loads((R/'src/products.json').read_text())
# same order as the tabs of the live page: knives, screens, tire recycling, then the rest
ORDER = ['Rotor Knives', 'Bed Knives', 'Screens', 'Tire Shredder Knives', 'Pelletizer Knives', 'Crown Shredders', 'Flat Cutters', 'Block Knives']
P.sort(key=lambda p: (ORDER.index(p['category']), p['representative_photo']))      # real photos first
FORM = (R/'src/granulators-form.html').read_text()

def live(s):
    """Point live markup at lagrinding.com, except for the pages rebuilt here."""
    s = re.sub(r'<noscript>.*?</noscript>', '', s, flags=re.S)
    s = re.sub(r'(href|src|action)="(/[^"]*)"', lambda m: m[0] if m[2] in LOCAL or m[2].startswith(A) else f'{m[1]}="{LAG}{m[2]}"', s)
    for p in LOCAL: s = s.replace(f'"{LAG}{p}"', f'"{p}"')
    return re.sub(r'action="[^"]*#wpcf7[^"]*"', 'action="#"', s)

QUOTE = 'href="#granulatorsModal" data-toggle="modal" data-target="#granulatorsModal"'
PICKUP = 'href="#pickupModal" data-toggle="modal" data-target="#pickupModal"'
def quote(label, item, cls='hd-btn', machine='', model=''):
    return f'<a class="{cls}" {QUOTE} role="button" data-item="{e(item)}" data-machine="{e(machine)}" data-model="{e(model)}">{label}</a>'

# ---------------------------------------------------------------- products
def featured(ps):
    """Rotate through categories so the first rows show the range."""
    g = collections.OrderedDict()
    for p in ps: g.setdefault(p['category'], []).append(p)
    return [p for row in itertools.zip_longest(*g.values()) for p in row if p]

def specs(p):
    """Technical data exactly as the shop lists it; lengths and widths are inches."""
    size = ' × '.join(p[k] + '″' for k in ('length', 'width') if p[k])
    models = ', '.join(m.removeprefix('S ') if p['machine'] == 'Triple S' else m for m in p['models'])      # the shop writes "S 48" for Triple S 48
    rows = [('Fits', models and f"{p['machine']} {models}"), ('Hole size', p['hole'].replace('"', '″')), ('Size (L × W)', size),
            ('Material', ', '.join(p['material'])), ('Edge', p['bevel']), ('Replaces OEM#', ', '.join(p['oem_sku']))]
    return ''.join(f'<div><dt>{k}</dt><dd>{e(v)}</dd></div>' for k, v in rows if v)

def card(p):
    name = p['name'][len(p['machine']):].strip()
    return f'''<article class="hd-p" data-c="{e(p['category'])}" data-b="{e(p['machine'])}" data-t="{e('|'.join(p['type']))}" data-o="{e('|'.join(p['models']))}" data-h="{e(p['machine'])}" data-i="{e('|'.join(p['industry']))}" data-n="{e(p['name'].lower())}">
<span class="hd-p__badge">{e(p['category'])}</span>
<a class="hd-p__img" href="{e(p['url'])}" tabindex="-1" aria-hidden="true"><img src="{e(p['image'])}" alt="" loading="lazy" decoding="async"></a>
{'<small class="hd-p__rep">Representative photo</small>' if p['representative_photo'] else ''}<h3><a href="{e(p['url'])}"><b>{e(p['machine'])}</b> {e(name)}</a></h3>
<p class="hd-p__sku">Model# {e(p['sku'])}</p>
<dl class="hd-specs">{specs(p)}</dl>
<a class="hd-btn hd-btn--shop" href="{e(p['url'])}" aria-label="Shop now: {e(p['name'])}">Shop Now</a>
{quote('Request a Quote', f"{p['name']} (Model# {p['sku']})", machine=p['machine'], model=', '.join(p['models']))}
</article>'''
assert all(p['name'].startswith(p['machine']) for p in P)

SHOP = {p['category']: p['category_url'] for p in P}       # category -> its page in the live shop
GROUPS = {'Categories': ('c', lambda p: [p['category']]), 'Compatible Machine': ('h', lambda p: [p['machine']]), 'Compatible Machine Models': ('o', lambda p: p['models']),
          'Industry': ('i', lambda p: p['industry']), 'Brand': ('b', lambda p: [p['machine']]), 'Product Type': ('t', lambda p: p['type'])}
def side(ps, head, href, groups, shut):
    """Left rail, same look and order as the shop filter. The box filters this page; a category name opens it in the shop."""
    out = ''
    for g in groups:
        k, vals = GROUPS[g]
        c = collections.Counter(v for p in ps for v in set(vals(p)) if v)
        name = lambda v: f'<a href="{e(SHOP[v])}">{e(v)}</a>' if k == 'c' else e(v)
        key = lambda v: [int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)', v)]
        li = ''.join(f'<li><label><input type="checkbox" data-k="{k}" value="{e(v)}"{f' aria-label="Filter by {e(v)}"' if k == 'c' else ''}><span>{name(v)}{f" <i>({c[v]})</i>" if c[v] < len(P) else ""}</span></label></li>' for v in sorted(c, key=key))
        out += f'<details{'' if g in shut else ' open'}><summary>{g}</summary><ul{' class="is-long"' if len(c) > 40 else ''}>{li}</ul></details>'
    return f'''<button class="hd-side__open" type="button" aria-controls="side" aria-expanded="false"><i class="fas fa-sliders-h" aria-hidden="true"></i> Categories &amp; Filters</button>
<aside class="hd-side" id="side" aria-label="Categories and filters"><button class="hd-side__close" type="button" aria-label="Close filters">×</button>
<p class="hd-side__head"><a href="{e(href)}">All {head}</a></p>{out}</aside>'''

# the product list in three sections; the left filters work on all of them
SECTIONS = [('knives', 'All Granulator Knives', ('Rotor Knives', 'Bed Knives', 'Pelletizer Knives', 'Block Knives'), 24),
            ('screens', 'All Screens', ('Screens',), 8),
            ('shredders', 'All Shredders', ('Tire Shredder Knives', 'Crown Shredders', 'Flat Cutters'), 8)]
assert sorted(c for _, _, cs, _ in SECTIONS for c in cs) == sorted(ORDER)       # every category is in exactly one section
def section(k, title, cats, step):
    ps = featured([p for p in P if p['category'] in cats])
    return f'''<section class="hd-list" id="all-{k}" data-step="{step}" aria-labelledby="all-{k}-title">
<h2 id="all-{k}-title" class="hd-h">{title}</h2>
<div class="hd-bar"><p class="hd-count" role="status"><b>{len(ps)}</b> results</p>
<label class="hd-sort">Sort by <select aria-label="Sort {k}"><option value="">Featured</option><option value="az">Name A–Z</option><option value="za">Name Z–A</option></select></label></div>
<div class="hd-grid">{''.join(map(card, ps))}</div>
<button class="hd-more" type="button" hidden>Show more {k}</button>
</section>'''
def listing():
    return f'''<div class="hd-lists" id="products"><div class="hd-chips"></div>
{''.join(section(*x) for x in SECTIONS)}
<p class="hd-none" hidden>No products match these filters. {quote('Request a Quote', 'Granulator knives or screens', 'hd-link')} and we will find the part for you.</p></div>'''

def photo(cat, machine='', prefer=''):
    ps = [p for p in P if p['category'] == cat and machine in p['machine'] and not p['representative_photo']]
    return next((p['image'] for p in ps if prefer and prefer in p['image']), ps[0]['image'])

# ---------------------------------------------------------------- shared blocks
def hero(title, bg, lead, desc, primary):
    return f'''<section class="tc-hero hd-hero gr-hero" aria-labelledby="tc-hero-title"><div class="tc-hero__stage">
<picture><source media="(max-width:575px)" srcset="{bg}-mobile.webp"><source media="(max-width:991px)" srcset="{bg}-tablet.webp"><img class="tc-hero__background" src="{bg}-desktop.webp" alt="" fetchpriority="high" decoding="async"></picture><div class="tc-hero__overlay" aria-hidden="true"></div>
<div class="tc-hero__container"><div class="tc-hero__content">
<div class="tc-hero__actions" aria-label="Customer actions">
<a class="tc-hero__action" {QUOTE}><span>Request</span><strong>Quote</strong></a>
<a class="tc-hero__action" {PICKUP}><span>Schedule</span><strong>Pickup</strong></a>
<a class="tc-hero__action" href="https://pci.jotform.com/form/261734971116661" target="_blank" rel="noopener noreferrer"><span>Have a card on file?</span><strong>Pay My Bill</strong></a>
<a class="tc-hero__action tc-hero__action--credit" href="https://form.jotform.com/240656874741465" target="_blank" rel="noopener noreferrer"><strong>Credit Application</strong></a></div>
<h1 class="tc-hero__title" id="tc-hero-title">{title}</h1><p class="tc-hero__lead">{lead}</p><p class="tc-hero__description">{desc}</p>
<div class="tc-hero__buttons"><a class="tc-hero__button tc-hero__button--primary" href="#products">{primary}</a><a class="tc-hero__button tc-hero__button--secondary" href="{LAG}/contact/">Contact Us</a></div>
</div></div></div></section>'''

EXPRESS = f'''<section class="hd-express" aria-label="Express delivery"><img src="/assets/home-banners/express-delivery/granulator-screen.webp" alt="Granulator screen" width="343" height="700">
<div class="hd-express__text"><p class="hd-express__big"><span>Express Delivery</span><svg viewBox="0 0 24 40" aria-hidden="true"><path d="M16 0 1 23h9L7 40 23 15h-9z"/></svg><b>2-Day</b></p>
<p class="hd-express__where">In California, Nevada, and Arizona</p><p class="hd-express__fine">Subject to availability. <a href="{LAG}/terms-and-conditions/">Terms &amp; restrictions apply.</a></p></div>
<a class="hd-express__btn" href="#products">Shop Now</a></section>'''

def frame(img, alt=''):
    return f'<span class="hd-frame"><img src="{e(img)}" alt="{e(alt)}" loading="lazy" decoding="async"></span>'
def pager(cls, cards, label): return f'<div class="hd-car" data-car><div class="hd-row {cls}" tabindex="0" role="group" aria-label="{label}">{cards}</div><div class="hd-pager"><button type="button" aria-label="Previous">‹</button><span></span><button type="button" aria-label="Next">›</button></div></div>'

def oem(cells, title='<b>OEM</b> Compatible'):
    """Machine makers as bold text only: brand logos may not be used."""
    return f'<div class="hd-oem"><p>{title}</p>{"".join(cells)}</div>'
def off(pct, qty): return f'<li><b>{pct}% <br>OFF</b><span>When you buy <strong>{qty}</strong> or more</span></li>'
def visit(img, bg, who, street, city, tel, phone, home):
    return f'''<article class="hd-deal hd-deal--visit" style="background:{bg}"><div class="hd-deal__text"><img src="/assets/icons-and-ui/support/flag-us.png" alt="" width="480" height="328"><h2><a href="{home}" aria-label="Visit us: {who}">Visit us!</a></h2>
<p><a href="{home}"><b>{who}</b></a><br>{street}<br>{city}<br><a href="tel:+1{tel.replace('-', '')}">{tel}</a></p><a class="hd-cta" href="{LAG}/hours-and-directions/" aria-label="{who}: hours and directions">Hours &amp; Directions</a></div>
<picture>{phone and f'<source media="(max-width:500px)" srcset="{A}home-banners/promo-carousel/{phone}">'}<img class="hd-deal__photo" src="{A}home-banners/promo-carousel/{img}" alt="{who} building" loading="lazy"></picture></article>'''
# the two industries of the shop filter: the card opens that industry in the shop, See products filters the list below
INDUSTRIES = [('Plastic', 'plastic', 'plastic', 'Injection molding, blow molding, thermoforming and extruding'), ('Recycling and Waste management', 'recycling', 'recycling-and-waste-management', 'Granulators, shredders, pelletizers and tire recycling')]
assert {n for n, *_ in INDUSTRIES} == {i for p in P for i in p['industry']}
INDUSTRY = '<section class="hd-panel gr-ind" aria-labelledby="industry-title"><h2 class="hd-h" id="industry-title">Shop by industry</h2>' + pager('gr-ind__row', ''.join(f'<article><a href="https://lagrinding.com/shop/?swoof=1&amp;pa_main-industry={slug}"><img src="{A}products/industry-cards/{f}.webp" alt="" width="960" height="640" loading="lazy"><b>{n}</b><small>{t}</small><span>Shop Now</span></a><a class="gr-see" href="#products" data-set="i:{n}" aria-label="See {n} products on this page">See products <i class="fas fa-chevron-down" aria-hidden="true"></i></a></article>' for n, f, slug, t in INDUSTRIES), 'Industries') + '</section>'
TECH_PAGE = 'https://la-grinding-technical-data.vercel.app/product-category/granulators/technical-data/'
def tech_banner(h, title, text, img): return f'<div class="hd-ask hd-ask--tech"><div><{h}>{title}</{h}><p>{text}</p></div><a class="td-pill" href="{TECH_PAGE}">See Technical Data</a><img src="{A}home-banners/technical-data/{img}.webp" alt="" loading="lazy"></div>'
PROMO = f'''<section class="hd-promo" aria-label="Delivery and bulk orders">{pager('hd-row--1', f'''<article class="hd-deal hd-deal--bulk"><div class="hd-deal__text"><img src="/assets/logos/la-grinding-and-arizona-grinding-white.webp" alt="L.A. Grinding and Arizona Grinding"><h2>Order in bulk.</h2><p>Granulator, pelletizer and shredder knives &amp; screens for recycling and plastics operations.</p><a class="hd-cta" href="#products">Shop All Knives &amp; Screens</a></div>
<div class="hd-deal__bulk"><div class="hd-deal__bolts">{''.join(f'<img src="{A}home-banners/promo-carousel/flat-cutter-{side}.webp" alt="{'Flat cutters' if i == 0 else ''}" loading="lazy">' for i, side in enumerate(['front', 'back', 'front', 'back', 'back', 'front', 'back', 'front']))}</div>
<h3>Bulk Discounts Available</h3><ul>{off(5, 50)}{off(10, 100)}</ul></div></article>
<article class="hd-deal"><div class="hd-deal__text"><h2>Order now, get it faster</h2>
<p>Get 2-day express delivery on select granulator knives and screens in California, Nevada, and Arizona. Subject to availability. <a href="{LAG}/terms-and-conditions/">Terms &amp; restrictions apply.</a></p><a class="hd-cta" href="#products">Shop Now</a></div>
<img class="hd-deal__photo" src="/assets/home-banners/promo-carousel/express-delivery-knives.webp" alt="Knives sharpened by L.A. Grinding"></article>{visit('visit-us-burbank-desktop.webp', '#02264a', 'L.A. Grinding', '305 N. Victory Blvd.', 'Burbank, CA 91502', '818-846-9134', 'visit-us-burbank-mobile.webp', LAG + '/')}{visit('visit-us-phoenix-desktop.webp', '#01214d', 'Arizona Grinding', '319 W. Lone Cactus, Unit #D', 'Phoenix, AZ 85027', '623-780-9134', 'visit-us-phoenix-mobile.webp', LAG + '/arizona-grinding/')}''', 'Offers')}
<div class="hd-ask"><div><h2>Not sure which part fits?</h2><p>Send us the part number or a photo and our product specialists will quote it.</p></div><a {QUOTE} data-item="Help finding a part">Request a Quote</a><img src="/assets/home-banners/help-banners/not-sure-which-part-fits.webp" alt="" loading="lazy"></div>{tech_banner('h2', 'Granulator Knives &amp; Screens Technical Data', 'Specifications and ID sheets for knives and screens', 'machine-operator')}</section>'''

# Real Google reviews (read Dec 30, 2026). None of them mentions granulators or plastics, so these are about knives and sharpening in general.
# shortcut: excerpts and dates are typed in, use the Trustindex widget when this moves to lagrinding.com
GOOGLE = 'https://www.google.com/search?q=LA+Grinding+Co+California#lrd=0x80c2955ec7d6b935:0xba9ab8d6cb3a3330,1'
REVIEWS = [('Dean J', 'a month ago', 'Very knowledgeable staff. They were able to help me get the correct knives for my bandit chipper that I ordered incorrectly. Fast shipping and fair prices. …'),
           ('Derek Klaas', '5 years ago', 'This place is great. My family hardware store has been sending the blades for our frame shop here to be sharpened for years. …'),
           ('Tim Hermes', '7 years ago', 'Sent planer knives last week got them back in less than a week! Thx for the quick turn around. Great job. Good price too.')]
STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 1.8 3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.9l-6.4 3.5L7 14.3l-5.3-5 7.2-.9z"/></svg>'
def review(who, when, text):
    return f'''<article class="hd-rev"><img src="/assets/icons-and-ui/support/google-g.svg" alt="Google" width="20" height="20" loading="lazy"><b>{e(who)}</b><small>{when}</small>
<span class="hd-rev__stars" role="img" aria-label="5 out of 5 stars">{STAR * 5}</span><p>{e(text)}</p><a href="{GOOGLE}" target="_blank" rel="noopener noreferrer" aria-label="Read the full review by {e(who)} on Google">Read more</a></article>'''
def reviews():
    return f'''<section class="hd-panel hd-reviews"><h2 class="hd-h">Reviews from customers</h2><p>See what customers are saying about L.A. Grinding knives, granulators, screens and sharpening.</p>{pager('hd-row--3', ''.join(review(*x) for x in REVIEWS), 'Customer reviews')}
<a class="hd-reviews__cta" href="{GOOGLE}" target="_blank" rel="noopener noreferrer">Leave a Google Review <span aria-hidden="true">→</span></a></section>'''

# changes with the files, so phones never keep an old design
VER = hashlib.md5(b''.join((R/'site/assets'/f).read_bytes() for f in ('css/granulators.css', 'js/granulators.js'))).hexdigest()[:8]

def page(slug, title, desc, body):
    font = 'https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@0,500;0,600;0,700;0,800;0,900;1,700;1,800&family=Barlow:wght@400;500;600;700;900&display=swap'
    vol = L['volume'].replace('href="#"', 'href="@"')
    for h in (QUOTE, f'href="{CAT}"', 'href="https://form.jotform.com/240656874741465" target="_blank" rel="noopener noreferrer"'): vol = vol.replace('href="@"', h, 1)
    out = f'''<!DOCTYPE html>
<html lang="en-US"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><meta name="robots" content="noindex">
<link rel="icon" href="{A}icons-and-ui/flaticons/favicon-100x100.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{font}"><link rel="stylesheet" href="{THEME}css/child-theme.css"><link rel="stylesheet" href="{THEME}css/tree-care-landing.css"><link rel="stylesheet" href="{THEME}css/fontawesome.css"><link rel="stylesheet" href="{A}css/granulators.css?v={VER}"></head>
<body class="wp-custom-logo tree-care-landing-body theme-understrap">{L['gear']}
{live(L['top'])}
<main id="content" tabindex="-1">{body}{live(vol)}{CONTACT}{live(L['locations'])}{live(L['gallery'])}{FAQ}</div></div></div></div></main>
{live(L['bottom'])}
{live(FORM)}
<script>window.wordpress_public_path="{A}reused/lagrinding-theme"</script>
<script src="{THEME}js/jquery.min.js"></script><script src="{THEME}js/child-theme.js"></script><script src="{THEME}js/lag-site-header.js"></script><script src="{A}js/granulators.js?v={VER}"></script>
</body></html>'''
    d = R/'site'/slug; d.mkdir(parents=True, exist_ok=True); (d/'index.html').write_text(out)
    print(slug, len(out)//1024, 'KB')

# ---------------------------------------------------------------- sections of this page
CONTACT = f'''<section class="contact-bottom-section gr-contact"><div class="container"><h3>Have a question? Contact us today!</h3>
<div class="gr-contact__links"><a href="{LAG}/contact/" class="btn-site">Send us a Message <i class="fas fa-caret-right" aria-hidden="true"></i></a>
<a {QUOTE} class="btn-site">Granulators Request <i class="fas fa-caret-right" aria-hidden="true"></i></a></div></div></section>'''

# word for word from lagrinding.com/granulators-for-recycling-plastic
QA = json.loads((R/'src/faq.json').read_text())
QI = ['puzzle-piece', 'th', 'tools', 'exclamation-triangle', 'layer-group', 'drafting-compass', 'shapes', 'wrench', 'hourglass-half', 'cut', 'shield-alt', 'award']       # one flat icon per question, same order as faq.json
assert len(QI) == len(QA)
FAQ = f'''<section class="gr-faq" id="faq" aria-labelledby="faq-title"><p class="gr-faqs">FAQs</p><h2 class="hd-h" id="faq-title">Granulator Blades, Pelletizer Blades &amp; Screens FAQ</h2>
{''.join(f'<details{" open" if i == 0 else ""}><summary><i class="fas fa-{ic}" aria-hidden="true"></i><span>{e(x["q"])}</span></summary><div>{"".join(f"<p>{e(t)}</p>" for t in x["a"].split(chr(10)))}</div></details>' for i, (x, ic) in enumerate(zip(QA, QI)))}<button class="hd-more" type="button" aria-controls="faq" hidden>Show more</button></section>'''

mc = collections.Counter(p['machine'] for p in P)
kc = collections.Counter(p['category'] for p in P)
STRIP = ['Cumberland', 'Foremost', 'Nelmor', 'Rapid', 'Herbold', 'Conair', 'Ball & Jewell', 'Wortex']
assert all(mc[b] for b in STRIP)
strip = oem([f'<a href="#products" data-set="h:{e(b)}">{e(b)}</a>' for b in STRIP])
brands = ''.join(f'<a class="hd-c" href="#products" data-set="h:{e(b)}">{frame(photo(c, b))}<strong>{e(b)}</strong><small>{mc[b]} products</small></a>'
    for b, c in [('Cumberland', 'Screens'), ('Foremost', 'Rotor Knives'), ('Nelmor', 'Bed Knives'), ('Rapid', 'Flat Cutters'), ('Herbold', 'Rotor Knives')])

n = lambda *cats: sum(kc[c] for c in cats)
def uniq(k, *cats):
    vals = [v for p in P if p['category'] in cats for v in (p[k] if isinstance(p[k], list) else [p[k]]) if v]
    return list(dict.fromkeys(v for v, _ in collections.Counter(vals).most_common()))
def inches(*cats):
    v = sorted({p['length'] for p in P if p['category'] in cats and p['length']}, key=float)
    return f'{v[0]}″ to {v[-1]}″' if len(v) > 1 else f'{v[0]}″'
def size(h):    # 1-1/2" or 10mm as inches, only to sort them
    if h.endswith('mm'): return float(h[:-2]) / 25.4
    return float(sum(fractions.Fraction(t) for t in h.rstrip('"').split('-')))
HOLES = sorted(uniq('hole', 'Screens'), key=size)
hole = lambda h: h.replace('"', '″').replace('-', '\u2011')       # 1-1/2″ never breaks in two lines

# title, categories it shows below (None = opens the quote form), photo, text, its technical data
CARDS = [
 ('Granulator Knives', ['Rotor Knives', 'Bed Knives'], photo('Rotor Knives', prefer='GK071202'), f'{n("Rotor Knives", "Bed Knives")} rotor and bed knives in D2 tool steel', 'granulator-knives'),
 ('Granulator Screens', ['Screens'], photo('Screens', prefer='GA171294'), f'{n("Screens")} screens, holes from {hole(HOLES[0])} to {hole(HOLES[-1])}', 'granulator-screens'),
 ('Tire Recycling', ['Tire Shredder Knives'], photo('Tire Shredder Knives'), 'Vascowear knives for tire recycling machines', 'tire-recycling'),
 ('Shop Granulators', CAT, A + 'products/category-cards/granulator-knives.jpg', 'See all products in the lagrinding.com shop', ''),
 ('Pelletizer Knives', ['Pelletizer Knives'], photo('Pelletizer Knives', prefer='GK071726'), f'{n("Pelletizer Knives")} knives in high speed steel, stainless steel, D2 and ASP 2053', 'pelletizer-knives'),
 ('Shredder Knives', ['Crown Shredders', 'Flat Cutters'], photo('Crown Shredders', prefer='GK071468'), f'{n("Crown Shredders", "Flat Cutters")} crown shredders and flat cutters in D2 tool steel', 'shredder-knives'),
 ('Sharpening', LAG + '/sharpening/', A + 'products/category-cards/sharpening.jpg', 'We keep OEM tolerances and angles, and return your knives in matching sets', ''),
 ('Custom Knives & Screens', None, A + 'products/category-cards/custom-knives.jpg', 'Made from your sample or technical drawing', '')]
def ocard(t, to, img, d, tab):
    body = f'{frame(img)}<strong>{e(t)}</strong><small>{e(d)}</small>'
    main = quote(body, t, 'hd-c__go') if to is None else f'<a href="{to}">{body}</a>' if isinstance(to, str) else f'<a href="#products" data-set="c:{e("|".join(to))}">{body}</a>'
    tech = f'<a class="hd-tech" href="#technical" data-tab="{tab}" aria-label="{e(t)} technical data">Technical Data</a>' if tab else ''
    return f'<article class="hd-c hd-c--q">{main}{tech}{quote("Request a Quote", t)}</article>'
cards = ''.join(ocard(*c) for c in CARDS)
kinds = ''.join(f'<a class="hd-c hd-c--s" href="#products" data-set="c:{e(k)}">{frame(photo(k))}<strong>{e(k)}</strong><small>{c} products</small></a>' for k, c in kc.items())

# ---- technical data: one product family at a time, with its text, drawings and models; numbers are counted from the shop
UP = LAG + '/wp-content/uploads/2022/07/'
KN, PE, SH, TI = ['Rotor Knives', 'Bed Knives', 'Block Knives'], ['Pelletizer Knives'], ['Crown Shredders', 'Flat Cutters'], ['Tire Shredder Knives']
EDGES = ', '.join(b for b in uniq('bevel', *KN) if b != 'Single Bevel- 2 Edge')       # same edge typed two ways in the shop
mat = lambda *c: ', '.join(uniq('material', *c))
# button label, file, drawing, alt, width, height
SHEETS = {'single': ('Single &amp; No Flange Screens', 'Screen_ID_-_Single_and_No_Flange.pdf', 'screen-drawing-single-and-no-flange', 'Screen drawing: no flange and single flange options', 1200, 1238),
          'double': ('Bar &amp; Double Flange Screens', 'Screen_ID_Bar_and_Double_Flange.pdf', 'screen-drawing-bar-and-double-flange', 'Screen drawing: double flange and bar flange options', 1200, 1138),
          'fly': ('Fly Knives', 'Fly_Knife_ID.jpg', 'granulator-knife-drawing', 'Fly knife drawing: size, bevel options and hole options', 1200, 1024),
          'pelletizer': ('Pelletizer Knives', 'Pelletizer_ID.pdf', 'pelletizer-knife-drawing', 'Pelletizer knife drawing: double bevel, single bevel and tapered ends', 1200, 1135),
          'shredder': ('Shredder Knives', 'Shredder_ID.pdf', 'shredder-knife-drawing', 'Shredder knife drawing: concaved crown, raised crown and flat cutter', 1200, 1110)}
# text word for word from lagrinding.com
FAMILIES = [
 ('Granulator Screens', ['Screens'], ['Screens are available in standard carbon tool steel and in Hardox wear-resistant steel. Hardox is preferred when processing abrasive materials or running long shifts with minimal downtime.',
   'We can reverse engineer granulator screens based on a physical sample or drawing, with custom hole diameters, spacing, and sheet thicknesses.'],
  [('Material', mat('Screens')), ('Hole sizes', ', '.join(map(hole, HOLES))), ('Flanges', 'No flange, single, double, bar')], ['single', 'double']),
 ('Granulator Knives', KN, ['Los Angeles Grinding offers high quality, high performance granulator knives manufactured to the exact tolerances and machined to specific OEM specifications.',
   'All our granulator knives are made from D-2 12% chrome material which is going to deliver durability and edge strength for longer wear and extended life in a variety of plastics applications.'],
  [('Material', mat(*KN)), ('Length', inches(*KN)), ('Edges', EDGES), ('Holes', 'Counterbored, countersunk, through, slotted')], ['fly']),
 ('Pelletizer Knives', PE, [], [('Material', mat(*PE)), ('Length', inches(*PE)), ('Shapes', 'Double bevel, single bevel, single bevel with tapered ends')], ['pelletizer']),
 ('Shredder Knives', SH, [], [('Material', mat(*SH)), ('Length', inches(*SH)), ('Shapes', 'Concaved crown, raised crown, flat cutter'), ('Holes', 'Counterbored or tapped')], ['shredder']),
 ('Tire Recycling', TI, ['L.A. Grinding can supply high quality replacement knives for tire recycling machines. Depending on your application we have knives available in D2, M2, Modified A8 and Vasco Wear. Knives manufactured by L.A. Grinding will meet or exceed OEM specifications.',
   'L.A. Grinding can also regrind your used tire shredder knives with a quick turnaround to the OEM specs, holding tolerances within .002″.'],
  [('Material', 'D2, M2, Modified A8 and Vasco Wear'), ('Regrind tolerance', 'Within .002″')], [])]
assert sorted(c for _, cs, *_ in FAMILIES for c in cs) == sorted(kc)       # every category is in exactly one family
anchor = lambda name: re.sub('[^a-z0-9]+', '-', name.lower())
def data(p):
    models = ', '.join(m.removeprefix('S ') if p['machine'] == 'Triple S' else m for m in p['models'])
    return {'Fits': f"{p['machine']} {models}".strip(), 'Hole size': p['hole'].replace('"', '″'), 'Size (L × W)': ' × '.join(p[k] + '″' for k in ('length', 'width') if p[k]),
            'Material': ', '.join(p['material']), 'Edge': p['bevel'], 'Replaces OEM#': ', '.join(p['oem_sku'])}
def models(cats, name):
    ps = [p for p in P if p['category'] in cats]
    ds = [{'Model#': p['sku'], **data(p)} for p in ps]
    cols = [k for k in ds[0] if any(d[k] for d in ds)]
    cell = lambda p, k, v: f'<th scope="row"><a href="{e(p["url"])}">{e(v)}</a></th>' if k == 'Model#' else f'<td data-l="{k}">{e(v) or "–"}</td>'
    rows = ''.join(f'<tr>{"".join(cell(p, k, d[k]) for k in cols)}</tr>' for p, d in zip(ps, ds))
    return f'''<p class="td-count" role="status"></p><table class="td-table"><caption class="sr-only">{name}: technical data by model number</caption><thead><tr>{''.join(f'<th scope="col">{k}</th>' for k in cols)}</tr></thead><tbody>{rows}</tbody></table>
<button class="hd-more" type="button" hidden>Show more</button>'''
def drawing(k):
    label, f, img, alt, w, h = SHEETS[k]
    return f'<figure><img src="{A}technical/{img}.webp" alt="{alt}" width="{w}" height="{h}" loading="lazy"><a class="td-link" href="{UP}{f}" target="_blank" rel="noopener"><i class="far fa-file-{"pdf" if f.endswith("pdf") else "image"}" aria-hidden="true"></i> {label} ID Sheet</a></figure>'
def family(name, cats, text, rows, sheets):
    k = anchor(name)
    draw = f'<div class="td-draw">{"".join(map(drawing, sheets))}</div>' if sheets else f'<div class="td-draw td-draw--tires"><figure><img src="{photo(cats[0])}" alt="Tire shredder knife" loading="lazy"></figure><img src="{A}products/industry-cards/tires.webp" alt="Used tires ready for recycling" width="1100" height="400" loading="lazy"></div>'
    return f'''<section class="td-fam" aria-labelledby="f-{k}"><div class="td-fam__top"><div><h3 id="f-{k}">{name}</h3>{''.join(f'<p>{e(t)}</p>' for t in text)}
<dl>{''.join(f'<div><dt>{a}</dt><dd>{e(v)}</dd></div>' for a, v in rows)}</dl><div class="td-fam__btns"><button class="td-open" type="button" aria-expanded="false" aria-controls="r-{k}"><span>View models</span> <i>{n(*cats)}</i></button>{quote('Request a Quote', name, 'td-pill')}<a class="td-pill td-pill--line" {PICKUP} role="button">Schedule Pickup</a></div></div>{draw}</div><div id="r-{k}" hidden>{models(cats, name)}</div></section>'''
nav = ''.join(f'<button type="button" data-fam="{anchor(f[0])}"><img src="{A}products/pieces/{anchor(f[0])}.png" alt=""><span>{f[0]}</span></button>' for f in FAMILIES)
technical = f'''<section class="gr-technical" id="technical" aria-labelledby="technical-title"><h2 class="hd-h" id="technical-title">Technical Data</h2>{tech_banner('h3', 'See all Granulator Knives &amp; Screens Technical Data', 'Every model, drawing and ID sheet on one page', 'warehouse')}<div class="hd-panel"><div class="td"><div class="td-nav" role="group" aria-label="Technical data by product">{nav}</div>
<div class="td-step"><b role="status"></b><span></span><button type="button" aria-label="Previous"><i class="fas fa-chevron-left" aria-hidden="true"></i></button><button type="button" aria-label="Next"><i class="fas fa-chevron-right" aria-hidden="true"></i></button></div>
<div class="td-slides">{''.join(family(*f) for f in FAMILIES)}</div>
<p class="td-ask">Not sure which part fits? {quote('Request a Quote', 'Help finding a part', 'td-pill')}</p></div></div></section>'''

# every maker of the shop filter plus the ones only the live page names; those open the quote form
ONLY_PAGE = ['Alsteele', 'Baima', 'Buss-Condux', 'Eldan-Rasper', 'P.G.', 'Polymer', 'Predator', 'Process Control', 'Sprout Waldron']
def maker(m):
    slug = re.sub('[^a-z0-9]+', '-', m.lower())     # same slugs as the shop's machine filter
    if mc[m]: return f'<li><a href="https://lagrinding.com/shop/?swoof=1&amp;product_cat=granulators&amp;pa_main-machine-make={slug}">{e(m)}<small>Shop</small></a></li>'
    return f'<li><a {QUOTE} data-item="{e(m)} knives" data-machine="{e(m)}">{e(m)}<small>Get a Quote</small></a></li>'
machines = f'''<section class="hd-knives" aria-labelledby="machines"><div class="hd-knives__in"><div><h2 class="tc-technical__title" id="machines">Find Your Machine</h2>
<p>Replacement knives and screens made to match OEM hole patterns, thicknesses and geometries. Choose your machine, or send us its name and model.</p>
<div class="tc-technical__links"><a class="tc-technical__link" {QUOTE} data-item="Granulator knives">Get A Quote <span class="tc-technical__link-arrow" aria-hidden="true">›</span></a>
<a class="tc-technical__link" href="{CAT}">See Granulators Catalog <span class="tc-technical__link-arrow" aria-hidden="true">›</span></a></div></div>
<ul>{''.join(map(maker, sorted([*mc, *ONLY_PAGE], key=str.lower)))}</ul></div></section>'''

page('granulators-for-recycling-plastic', 'Granulators for Recycling Plastics | L.A. Grinding', 'Granulator, pelletizer and shredder knives and granulator screens for the recycling and plastics industry from L.A. Grinding.',
 hero('Granulators for Recycling Plastics', A + 'home-banners/hero/granulators', 'L.A. Grinding offers a full range of granulator, pelletizer, shredder knives and granulator screens.',
  'Injection and Plastic blow molders, Thermoforming and Plastic Recycling operations have benefitted from our consistency and dependable service. Our sharpening will maintain OEM tolerances, angles and return knives in matching sets which help minimize maintenance installation time. Delivery service available in most areas of CA, AZ, NV.', 'Shop Now')
 + f'''<div class="hd-page"><div class="hd-wrap">{EXPRESS}{strip}<h2 class="hd-title">Shop Granulators</h2><div class="hd-cols">{side(P, 'Granulators', CAT, list(GROUPS), ['Compatible Machine Models', 'Brand', 'Product Type'])}<div class="hd-main">{PROMO}{INDUSTRY}<div class="hd-panel">
<h2 class="hd-h">Shop Parts by Brand</h2><div class="hd-row hd-row--5">{brands}</div>
<h2 class="hd-h">Knives, Screens &amp; Services</h2>{pager('hd-row--4', cards, 'Knives, screens and services')}
<h2 class="hd-h">Shop by Category</h2>{pager('hd-row--6', kinds, 'Shop by category')}</div>
{reviews()}
{listing()}{technical}{machines}''')
