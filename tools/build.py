"""Builds every page of the Erawan Thai Spa site from one set of details.

Edit prices, hours or numbers below, then run:  python tools/build.py
If the site moves to its own domain, change SITE and run again.
"""
import html, json, pathlib
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://obsidianstudiodesigns.github.io/Erawan-Thai-Spa/"
UPDATED = "16 December 2026"

NAME = "Erawan Thai Spa"
PHONE_SHOWN, PHONE_TEL = "083 995 5480", "+27839955480"
WA_NUMBER, WA_SHOWN = "27833751010", "083 375 1010"   # number the previous site's WhatsApp link used
EMAIL = "bookings@erawanthaispa.co.za"
ADDRESS = "90 Linvelt Avenue, Annlin, Pretoria"
MAP = "https://maps.app.goo.gl/JFzBVEKc36bvU8XR6"
FACEBOOK = "https://www.facebook.com/profile.php?id=61552788987369"
STUDIO = "https://obsidianstudiodesigns.co.za/"

# (id, name, photo, photo alt, short description, [(option, price)])
TREATMENTS = [
    ("thai", "Authentic Thai massage", "t-thai", "Woman resting with a frangipani in her hair during a massage",
     "Stretching and firm pressure along the body's energy lines, the way it is done in Thailand. Choose it dry or with warm oil.",
     [("Without oil, 60 min", 280), ("Without oil, 90 min", 350), ("Without oil, 120 min", 450),
      ("With oil, 60 min", 320), ("With oil, 90 min", 400), ("With oil, 120 min", 500)]),
    ("back", "Back, neck and shoulder massage", "t-back", "Therapist pressing a herbal compress and palm into a client's back",
     "Focused work on the places that hold a day at a desk or behind the wheel.",
     [("30 min", 220), ("60 min", 300)]),
    ("compress", "Hot compress massage", "t-compress", "Two hands pressing Thai herbal compresses onto a client's back",
     "Warm bundles of Thai herbs pressed into the muscles to loosen and soothe them.",
     [("60 min", 350), ("90 min", 450)]),
    ("sport", "Sport massage", "t-sport", "Therapist working the calf and foot",
     "Deeper pressure for tight muscles, training strain and recovery after sports injuries.",
     [("60 min", 350), ("90 min", 450), ("120 min", 550)]),
    ("face", "Face massage", "t-face", "Woman smiling with her eyes closed on a massage bed",
     "A slow, gentle hour for the face, brow and scalp.",
     [("60 min", 300)]),
    ("scrub", "Body scrub", "t-scrub", "Rolled towel, herbal compresses and a candle",
     "A full body exfoliation that leaves the skin soft, on its own or followed by a massage.",
     [("Full body, 60 min", 350), ("Full body and massage, 90 min", 460)]),
    ("nails", "Manicure and pedicure", "t-nails", "Hands caring for a foot among lotus flowers",
     "Care for hands and feet, with a foot scrub if you like.",
     [("Manicure", 180), ("Pedicure and foot scrub", 250), ("Manicure and pedicure with foot scrub", 350)]),
    ("heel", "Heel scrub", "t-heel", "Foot dipping into a bowl of water and rose petals",
     "Smooths rough, dry heels.",
     [("Heel scrub", 200)]),
]

# (id, name, hours, includes, [(option, price)])
PACKAGES = [
    ("indulgence", "Beauty Indulgence", "2.5 hours",
     ["Full body scrub", "Full body oil massage", "Facial treatment or foot massage", "Tea or juice and a snack"],
     [("For one", 680), ("For two", 1300)]),
    ("queen", "Erawan Queen", "3 hours",
     ["Full body scrub with milk", "Full body oil massage", "Facial treatment", "Foot massage", "Tea or juice and a snack"],
     [("Per person", 800)]),
]

GALLERY = [
    ("room-twin", "The treatment room with two beds under a thatched roof"),
    ("t-heel", "Foot soak with rose petals"),
    ("room-art", "Thai artwork and woven hangings above a treatment bed"),
    ("t-compress", "Herbal compress massage"),
    ("room-thatch", "Thatched ceiling and brick walls of the spa"),
    ("candles", "Candles beside a rolled towel"),
    ("t-back", "Back massage with herbal compress and oils"),
]

e = html.escape
money = lambda n: f"R{n:,}".replace(",", " ")
wa = lambda text="Good day Erawan Thai Spa, I would like to make a booking.": \
    "https://wa.me/" + WA_NUMBER + "?text=" + __import__("urllib.parse").parse.quote(text)

def img(name, alt, cls="", eager=False):
    from PIL import Image
    w, h = Image.open(ROOT / "assets/img" / f"{name}.webp").size
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return f'<img src="assets/img/{name}.webp" alt="{e(alt)}" width="{w}" height="{h}" {load}{c}>'

LD = {
    "@context": "https://schema.org", "@type": "DaySpa", "name": NAME,
    "description": "Traditional Thai massage and spa treatments in Annlin, Pretoria.",
    "url": SITE, "image": SITE + "assets/img/og-image.jpg", "logo": SITE + "icon-512.png",
    "telephone": PHONE_TEL, "email": EMAIL, "priceRange": "R180 - R1300", "currenciesAccepted": "ZAR",
    "address": {"@type": "PostalAddress", "streetAddress": "90 Linvelt Avenue, Annlin",
                "addressLocality": "Pretoria", "addressRegion": "Gauteng", "addressCountry": "ZA"},
    "hasMap": MAP, "sameAs": [FACEBOOK],
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": "09:00", "closes": "20:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Sunday", "opens": "09:00", "closes": "18:00"}],
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Treatments", "itemListElement": [
        {"@type": "Offer", "priceCurrency": "ZAR", "price": p,
         "itemOffered": {"@type": "Service", "name": f"{t[1]} ({o})"}} for t in TREATMENTS for o, p in t[5]]},
}

def page(file, title, desc, body, extra_head="", cls="", ld=False, index=True, scripts=("site",)):
    url = SITE + ("" if file == "index.html" else file)
    cur = lambda f: ' aria-current="page"' if f == file else ""
    base = f'<base href="/{SITE.split("/", 3)[3]}">' if file == "404.html" else ""
    links = f'''<a href="treatments.html"{cur("treatments.html")}>Treatments</a>
        <a href="index.html#spa">The spa</a>
        <a href="index.html#visit">Visit</a>'''
    schema = f'<script type="application/ld+json">{json.dumps(LD)}</script>' if ld else ""
    robots = "index, follow, max-image-preview:large" if index else "noindex"
    out = f'''<!doctype html>
<html lang="en-ZA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{base}<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0d0807">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="en_ZA">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}assets/img/og-image.jpg">
<meta property="og:image:secure_url" content="{SITE}assets/img/og-image.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Erawan Thai Spa elephant logo beside candles, herbal compresses and frangipani">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="icon" type="image/png" sizes="96x96" href="favicon-96.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" href="assets/fonts/cormorant-garamond-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/jost-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<script>document.documentElement.classList.add("js")</script>
{extra_head}{schema}
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="top-in">
    <a class="brand" href="index.html" aria-label="{NAME} home">
      <img src="assets/img/elephant-small.webp" alt="" width="128" height="108">
      <span>Erawan Thai Spa</span>
    </a>
    <nav class="nav" aria-label="Main">
        {links}
    </nav>
    <a class="btn btn-gold btn-small" href="book.html"{cur("book.html")}>Book</a>
    <button class="menu" type="button" aria-expanded="false" aria-controls="drawer"><span></span><span></span><em>Menu</em></button>
  </div>
  <nav class="drawer" id="drawer" aria-label="Mobile" hidden>
    {links}
    <a href="book.html">Book a treatment</a>
    <a href="tel:{PHONE_TEL}">Call {PHONE_SHOWN}</a>
  </nav>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap foot-grid">
    <div class="foot-brand">
      <img src="assets/img/elephant-small.webp" alt="" width="128" height="108" loading="lazy">
      <p class="foot-name">Erawan Thai Spa</p>
      <p>Spa and wellness centre in Annlin, Pretoria.</p>
    </div>
    <div>
      <h2>Visit</h2>
      <p><a href="{MAP}" target="_blank" rel="noopener">90 Linvelt Avenue<br>Annlin, Pretoria</a></p>
      <p>Monday to Saturday, 9 am to 8 pm<br>Sunday, 9 am to 6 pm</p>
    </div>
    <div>
      <h2>Contact</h2>
      <p><a href="tel:{PHONE_TEL}">{PHONE_SHOWN}</a><br>
      <a href="{wa()}" target="_blank" rel="noopener">WhatsApp {WA_SHOWN}</a><br>
      <a href="mailto:{EMAIL}">{EMAIL}</a><br>
      <a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a></p>
    </div>
  </div>
  <div class="wrap foot-end">
    <span>&copy; {date.today().year} {NAME}. All rights reserved.</span>
    <span class="foot-legal"><a href="privacy.html">Privacy policy</a><a href="terms.html">Terms and booking policy</a></span>
    <span>Designed by <a href="{STUDIO}" target="_blank" rel="noopener">Obsidian Studio Designs</a></span>
  </div>
</footer>
<a class="wa-float" href="{wa()}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">
  <svg viewBox="0 0 256 256" width="28" height="28" aria-hidden="true"><path fill="currentColor" d="{WA_ICON}"/></svg>
</a>
{"".join(f'<script src="assets/{s}.js" defer></script>' for s in scripts)}
</body>
</html>
'''
    (ROOT / file).write_text(out, encoding="utf-8", newline="\n")

# WhatsApp glyph from the Phosphor icon set (MIT licence)
WA_ICON = (ROOT / "tools/whatsapp-path.txt").read_text().strip()

# ---------- shared blocks ----------
def booking_block(heading="h2"):
    opts = "".join(
        f'<optgroup label="{e(t[1])}">' + "".join(
            f'<option value="{e(t[1])}: {e(o)}, {money(p)}" data-id="{t[0]}" data-min="{minutes(o)}">{e(o)} ({money(p)})</option>'
            for o, p in t[5]) + "</optgroup>" for t in TREATMENTS)
    opts += '<optgroup label="Packages">' + "".join(
        f'<option value="{e(k[1])}: {e(o)}, {money(p)}" data-id="{k[0]}" data-min="{int(float(k[2].split()[0]) * 60)}">{e(k[1])}, {e(o.lower())} ({money(p)})</option>'
        for k in PACKAGES for o, p in k[4]) + "</optgroup>"
    return f'''<section class="book" id="book">
  <div class="wrap book-grid">
    <div class="book-side">
      <{heading}>Book your time</{heading}>
      <p>Choose a treatment and a time that suits you, then send it on WhatsApp or by email. We reply to confirm; your booking is set once we do.</p>
      {img("candles", "Candles beside a rolled towel")}
      <p class="book-direct">Rather talk? Call <a href="tel:{PHONE_TEL}">{PHONE_SHOWN}</a>.</p>
    </div>
    <form class="form" id="booking" action="https://formsubmit.co/{EMAIL}" method="post" data-wa="{WA_NUMBER}" data-email="{EMAIL}">
      <label class="full">Treatment
        <select name="treatment" required><option value="">Choose a treatment</option>{opts}</select>
      </label>
      <label>Date <input type="date" name="date" required></label>
      <label>Time <select name="time" required><option value="">Choose a date first</option></select></label>
      <label>Your name <input type="text" name="name" autocomplete="name" required maxlength="80"></label>
      <label>Phone number <input type="tel" name="phone" autocomplete="tel" required maxlength="20" pattern="[0-9+ ()\\-]{{9,}}" title="At least 9 digits"></label>
      <label>Email <small>needed for email bookings</small> <input type="email" name="email" autocomplete="email" maxlength="120"></label>
      <label>Number of people <select name="people"><option>1</option><option>2</option></select></label>
      <label class="full">Anything we should know? <small>optional</small>
        <textarea name="notes" rows="3" maxlength="600" placeholder="Areas that are sore, injuries, pregnancy, allergies"></textarea></label>
      <label class="hp" aria-hidden="true">Leave this empty <input type="text" name="_honey" tabindex="-1" autocomplete="off"></label>
      <input type="hidden" name="_subject" value="Booking request from the website">
      <label class="full check"><input type="checkbox" name="consent" required> <span>I agree that my details may be used to arrange this booking, as set out in the <a href="privacy.html">privacy policy</a>.</span></label>
      <div class="full actions">
        <button class="btn btn-gold" type="submit" value="whatsapp">Send on WhatsApp</button>
        <button class="btn btn-line" type="submit" value="email">Send by email</button>
      </div>
      <p class="full status" role="status" aria-live="polite"></p>
      <noscript><p class="full">Please WhatsApp {WA_SHOWN} or email {EMAIL} to book.</p></noscript>
    </form>
  </div>
</section>'''

def minutes(option):
    import re
    m = re.search(r"(\d+) min", option)
    if m: return int(m.group(1))
    return 90 if "with foot scrub" in option else 60 if "Pedicure" in option else 45

def visit_block():
    return f'''<section class="visit" id="visit">
  <div class="wrap visit-grid">
    <div>
      <h2>Find us in Annlin</h2>
      <p>Our spa is small and private, so please book before you come.</p>
      <dl class="hours">
        <div><dt>Monday to Saturday</dt><dd>9 am to 8 pm</dd></div>
        <div><dt>Sunday</dt><dd>9 am to 6 pm</dd></div>
      </dl>
      <p><a class="btn btn-line" href="{MAP}" target="_blank" rel="noopener">Get directions</a></p>
    </div>
    <div class="map" data-src="https://www.google.com/maps?q=90+Linvelt+Ave,+Annlin,+Pretoria&amp;output=embed">
      <p>{ADDRESS}</p>
      <button class="btn btn-line" type="button">Show the map</button>
      <small>The map is loaded from Google, which may set cookies.</small>
    </div>
  </div>
</section>'''

# ---------- home ----------
def home():
    rows = "".join(f'''<li>
        <a href="treatments.html#{t[0]}" data-img="{i}">
          <img src="assets/img/{t[2]}.webp" alt="" loading="lazy" width="96" height="96">
          <span class="t-name">{e(t[1])}</span>
          <span class="t-from">{"from " if len(t[5]) > 1 else ""}{money(min(p for _, p in t[5]))}</span>
        </a>
      </li>''' for i, t in enumerate(TREATMENTS))
    stage = "".join(f'<figure{" class=on" if i == 0 else ""}>{img(t[2], t[3])}<figcaption>{e(t[4])}</figcaption></figure>'
                    for i, t in enumerate(TREATMENTS))
    packs = "".join(f'''<article class="pack">
        <h3>{e(k[1])}</h3>
        <p class="pack-time">{k[2]}</p>
        <ul>{"".join(f"<li>{e(x)}</li>" for x in k[3])}</ul>
        <p class="pack-price">{"".join(f"<span>{e(o)} <b>{money(p)}</b></span>" for o, p in k[4])}</p>
        <a class="btn btn-line" href="book.html?treatment={k[0]}">Book {e(k[1])}</a>
      </article>''' for k in PACKAGES)
    shots = "".join(f'<button type="button" class="shot s{i}" data-full="assets/img/{n}.webp">{img(n, a)}</button>'
                    for i, (n, a) in enumerate(GALLERY))
    body = f'''<section class="hero">
  <div class="scene" id="scene">
    <picture>
      <source media="(max-aspect-ratio: 17/20)" srcset="assets/img/hero-tall.webp">
      <img src="assets/img/hero-wide.webp" alt="Candles, Thai herbal compresses and frangipani flowers in a brass bowl on a teak table" width="2048" height="1143" fetchpriority="high">
    </picture>
    <canvas class="fx" aria-hidden="true"></canvas>
    <canvas class="petals" aria-hidden="true"></canvas>
  </div>
  <div class="hero-copy wrap">
    <h1>Traditional Thai massage in Annlin</h1>
    <p>A cosy, private spa in Pretoria, where you are welcomed with the warmth of true Thai tradition.</p>
    <div class="actions">
      <a class="btn btn-gold" href="#book">Book a treatment</a>
      <a class="btn btn-line" href="treatments.html">See prices</a>
    </div>
  </div>
</section>

<section class="about" id="about">
  <div class="wrap about-grid">
    <figure class="about-photo reveal">{img("room-twin", "Our treatment room with two beds dressed in Thai cloth")}</figure>
    <div class="about-copy">
      <img class="about-mark reveal" src="assets/img/elephant.webp" alt="" width="640" height="540" loading="lazy">
      <h2>Named for the sacred elephant</h2>
      <p>Erawan is the sacred elephant of Thai tradition, a figure of water, clouds and rainbows. We believe your body is just as sacred, and that it deserves to be cared for.</p>
      <p>With 10 years of experience, we offer treatments to suit what you need, from a quiet hour of rest to help with muscle pain, stiffness and recovery from sports injuries. We have plans for a bigger venue. Until then, we welcome you to our cosy and private spa.</p>
      <p class="conduct">We treat every client with the utmost respect and expect the same in return. No explicit services are offered, and no such requests will be entertained.</p>
    </div>
  </div>
</section>

<section class="menu-home" id="treatments">
  <div class="wrap">
    <h2>Treatments</h2>
    <div class="index">
      <ul class="index-list">{rows}</ul>
      <div class="index-stage" aria-hidden="true">{stage}</div>
    </div>
    <p><a class="btn btn-line" href="treatments.html">Full price list</a></p>
  </div>
</section>

<section class="packs" id="packages">
  <div class="packs-photo">{img("couple", "A couple relaxing side by side during a spa treatment")}</div>
  <div class="wrap">
    <h2>Longer visits, for one or two</h2>
    <div class="packs-grid">{packs}</div>
  </div>
</section>

<section class="gallery" id="spa">
  <div class="wrap">
    <h2>Inside the spa</h2>
    <div class="shots">{shots}</div>
  </div>
</section>
<dialog class="light" aria-label="Photo">
  <button type="button" class="light-close" aria-label="Close">&times;</button>
  <button type="button" class="light-prev" aria-label="Previous photo">&#8249;</button>
  <img alt="">
  <button type="button" class="light-next" aria-label="Next photo">&#8250;</button>
</dialog>

{booking_block()}
{visit_block()}'''
    page("index.html", "Erawan Thai Spa | Traditional Thai Massage in Annlin, Pretoria",
         "Authentic Thai massage, hot compress, body scrubs and spa packages in Annlin, Pretoria. Book on WhatsApp or by email.",
         body, ld=True, cls="home", scripts=("hero", "site"),
         extra_head='<link rel="preload" as="image" href="assets/img/hero-wide.webp" media="(min-aspect-ratio: 17/20)">\n'
                    '<link rel="preload" as="image" href="assets/img/hero-tall.webp" media="(max-aspect-ratio: 17/20)">\n')

# ---------- other pages ----------
def treatments():
    blocks = "".join(f'''<article class="menu-item" id="{t[0]}">
      <figure class="reveal">{img(t[2], t[3])}</figure>
      <div>
        <h2>{e(t[1])}</h2>
        <p>{e(t[4])}</p>
        <dl class="prices">{"".join(f"<div><dt>{e(o)}</dt><dd>{money(p)}</dd></div>" for o, p in t[5])}</dl>
        <a class="btn btn-line" href="book.html?treatment={t[0]}">Book this</a>
      </div>
    </article>''' for t in TREATMENTS)
    packs = "".join(f'''<article class="pack" id="{k[0]}">
        <h3>{e(k[1])}</h3>
        <p class="pack-time">{k[2]}</p>
        <ul>{"".join(f"<li>{e(x)}</li>" for x in k[3])}</ul>
        <p class="pack-price">{"".join(f"<span>{e(o)} <b>{money(p)}</b></span>" for o, p in k[4])}</p>
        <a class="btn btn-gold" href="book.html?treatment={k[0]}">Book {e(k[1])}</a>
      </article>''' for k in PACKAGES)
    body = f'''<section class="page-head wrap">
  <h1>Treatments and prices</h1>
  <p>Every price in one place. All amounts are in South African Rand.</p>
</section>
<div class="wrap menu-full">{blocks}</div>
<section class="packs packs-plain" id="packages">
  <div class="wrap">
    <h2>Packages</h2>
    <div class="packs-grid">{packs}</div>
  </div>
</section>'''
    page("treatments.html", "Treatments and prices | Erawan Thai Spa, Pretoria",
         "Price list for Thai massage, back and neck massage, hot compress, sport massage, scrubs, manicure, pedicure and packages in Annlin, Pretoria.",
         body, ld=True)

def book():
    page("book.html", "Book a treatment | Erawan Thai Spa, Annlin",
         "Book your Thai massage or spa package in Annlin, Pretoria, on WhatsApp or by email.",
         booking_block("h1") + visit_block(), cls="sub")

def legal(file, title, desc, content):
    page(file, f"{title} | {NAME}", desc,
         f'<article class="legal wrap"><h1>{title}</h1><p class="updated">Last updated {UPDATED}</p>{content}</article>')

def policies():
    who = f'''<p>{NAME}<br>{ADDRESS}<br>Phone <a href="tel:{PHONE_TEL}">{PHONE_SHOWN}</a>, WhatsApp <a href="{wa()}">{WA_SHOWN}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>'''
    legal("privacy.html", "Privacy policy", "How Erawan Thai Spa handles your personal information under POPIA.", f'''
<p>This policy explains how {NAME} ("we", "us") handles personal information when you use this website or contact us, in line with the Protection of Personal Information Act 4 of 2013 (POPIA).</p>
<h2>Who we are</h2>{who}
<h2>What we collect</h2>
<p>This website has no accounts and takes no online payments. We receive personal information only when you contact us or send a booking request: your name, phone number, email address, the treatment, date and time you want, how many people are coming, and anything you add in the notes. Notes about injuries, pregnancy or allergies are health information. Share only what helps us treat you safely.</p>
<h2>How your booking reaches us</h2>
<ul>
<li><b>WhatsApp:</b> the form writes a message on your own device. Nothing reaches us unless you press send in WhatsApp. WhatsApp's own privacy policy applies to the chat.</li>
<li><b>Email:</b> the form is delivered to our inbox by FormSubmit (formsubmit.co), a form forwarding service that processes it on servers outside South Africa. If that service is unavailable, the form opens your own email app instead.</li>
</ul>
<h2>Why we use it</h2>
<p>To arrange, confirm and carry out your booking, to treat you safely, to answer your questions, and to meet our legal obligations. By sending a request you consent to this. We do not sell your information or add you to marketing lists without your permission.</p>
<h2>Who else sees it</h2>
<p>Only our own staff and the services needed to pass on your message or host this website (GitHub Pages, which may log visitors' IP addresses for security). We disclose information if the law requires it.</p>
<h2>How long we keep it</h2>
<p>Only as long as we need it for your booking and our records, after which it is deleted.</p>
<h2>Cookies and the map</h2>
<p>We set no tracking or advertising cookies and use no analytics. The Google map loads only when you press "Show the map", and Google may then set cookies.</p>
<h2>Your rights</h2>
<p>You may ask what we hold about you, ask us to correct or delete it, or object to our use of it. Email <a href="mailto:{EMAIL}">{EMAIL}</a>. If you are not satisfied with our answer, you may complain to the <a href="https://inforegulator.org.za/" target="_blank" rel="noopener">Information Regulator (South Africa)</a>.</p>''')
    legal("terms.html", "Terms and booking policy", "Booking, conduct and website terms for Erawan Thai Spa in Pretoria.", f'''
<p>These terms apply to bookings with {NAME} and to the use of this website.</p>
<h2>Bookings</h2>
<p>A request sent from this website, by WhatsApp or by email is not a booking until we confirm it. If you need to change or cancel, please tell us as early as you can so that someone else can have the time. If you arrive late, your treatment may be shortened so that the next client is not kept waiting.</p>
<h2>Prices and payment</h2>
<p>Prices are in South African Rand and may change. The price confirmed with your booking is the price you pay. This website takes no payments.</p>
<h2>Respect and conduct</h2>
<p>We offer professional spa treatments only. <b>No explicit or sexual services are offered, and no such requests will be entertained.</b> We may refuse or end a treatment, and still charge for it, if anyone behaves inappropriately or abusively.</p>
<h2>Your health</h2>
<p>Please tell us before your treatment about injuries, recent surgery, pregnancy, heart or blood pressure conditions, skin conditions or allergies. Massage is not a substitute for medical care. If in doubt, ask your doctor first. We may decline or adapt a treatment for your safety.</p>
<h2>Belongings</h2>
<p>Please look after your valuables. To the extent the law allows, we are not responsible for items lost at the premises.</p>
<h2>This website</h2>
<p>We take care to keep the information here correct, but it may change without notice. Some images are illustrative. The content belongs to {NAME} and may not be copied without permission. Nothing in these terms limits your rights under the Consumer Protection Act 68 of 2008. South African law applies.</p>
<h2>Contact</h2>{who}''')
    page("404.html", f"Page not found | {NAME}", "That page could not be found.",
         '<section class="page-head wrap lost"><h1>This page is not here</h1><p>The link may be old. The home page has everything.</p><p><a class="btn btn-gold" href="index.html">Go to the home page</a></p></section>',
         index=False)

def extras():
    w = lambda n, t: (ROOT / n).write_text(t, encoding="utf-8", newline="\n")
    pages = ["", "treatments.html", "book.html", "privacy.html", "terms.html"]
    w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{date.today()}</lastmod></url>\n" for p in pages) + "</urlset>\n")
    w("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
    w("site.webmanifest", json.dumps({
        "name": NAME, "short_name": "Erawan", "start_url": "./", "display": "standalone",
        "background_color": "#0d0807", "theme_color": "#0d0807",
        "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=2) + "\n")
    w(".nojekyll", "")

home(); treatments(); book(); policies(); extras()
print("Built.")
