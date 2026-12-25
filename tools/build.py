"""Rebuilds the website pages from content/site.json.

Run from the project folder:   python3 tools/build.py
Reads every file in content/ and writes the finished website into public/.
Nothing here needs editing to change your words, photos or contact details.
When the site is online, this runs automatically each time you save in the editor.
"""
import json
import urllib.parse
import os
import re
import shutil
import sys
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "public")


def load(name):
    path = os.path.join(ROOT, "content", name)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as err:
        sys.exit(f"\nCould not read content/{name}: a quote mark, comma or bracket is missing near "
                 f"line {err.lineno}, column {err.colno}.\nUndo your last change in that file and try again.")


_site = load("site.json")
_services = load("services.json")
_portfolio = load("portfolio.json")
S = {
    "business": _site["business"], "contact": _site["contact"], "socials": _site["socials"],
    "home": load("home.json"), "about": load("about.json"),
    "services_page": _services, "services": _services["items"],
    "portfolio": _portfolio, "projects": _portfolio["projects"],
    "project_categories": _portfolio["categories"],
    "contact_page": load("contact-page.json"),
    "founder": load("founder.json"),
}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


for _sv in S["services"]:
    _sv["id"] = _sv.get("id") or slug(_sv["name"])
for _i, _pr in enumerate(S["projects"]):
    _pr.setdefault("seed", 11 + 12 * _i)

B, C, SO = S["business"], S["contact"], S["socials"]
e = lambda t: escape(str(t), quote=False)   # text
a = lambda t: escape(str(t), quote=True)    # attribute

FAV = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%2317191D'/%3E%3Cpath d='M8 12v8M13 8v16M18 11v10M23 14v4' stroke='%23B99A68' stroke-width='2.5' stroke-linecap='round'/%3E%3C/svg%3E"
WA_IC = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20l1.3-4.2A8 8 0 1 1 8.4 18.8L4 20z"/></svg>'
ARROW = '<span aria-hidden="true">→</span>'
NAV = [("index.html", "Home"), ("about.html", "About"), ("founder.html", "Founder"), ("services.html", "Services"),
       ("portfolio.html", "Portfolio"), ("contact.html", "Contact")]
DEFAULT_MSG = a(C["default_message"])


def _image_size(rel):
    """Width and height of the logo, so the page never jumps while it loads."""
    try:
        import struct
        with open(os.path.join(ROOT, rel.lstrip("/")), "rb") as fh:
            head_ = fh.read(24)
        return struct.unpack(">II", head_[16:24])
    except Exception:
        return (41, 44)


_mw, _mh = _image_size(B.get("logo_mark", "")) if B.get("logo_mark") else (41, 44)
MARK_H = 44
MARK_W = max(1, round(_mw * MARK_H / _mh))
HAS_FAVICON = os.path.exists(os.path.join(ROOT, "assets", "images", "favicon.png"))
FAV_LINKS = ('<link rel="icon" type="image/png" href="assets/images/favicon.png">\n'
             '<link rel="apple-touch-icon" href="assets/images/apple-touch-icon.png">'
             if HAS_FAVICON else f'<link rel="icon" href="{FAV}">')


def head(title, desc, extra=""):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
{extra}<meta name="description" content="{a(desc)}">
<meta name="theme-color" content="#17191D">
<meta property="og:title" content="{a(title)}">
<meta property="og:description" content="{a(desc)}">
<meta property="og:type" content="website">
<!-- Share image is ready at assets/images/share.png. Once you have a domain add:
     <meta property="og:image" content="https://YOURDOMAIN/assets/images/share.png"> -->
{FAV_LINKS}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<!-- Fonts: for best speed, download Cormorant Garamond (500, 600) and Figtree (400, 600), self-host them
     with @font-face and font-display: swap, and delete this link. -->
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Figtree:wght@400;600&display=swap">
<link rel="stylesheet" href="assets/css/styles.css">
</head>
<body>
<!-- GENERATED FILE. Change the content in the editor (content folder), not here. -->
<a class="skip" href="#main">Skip to content</a>
'''


def brand():
    mark = ""
    if B.get("logo_mark"):
        mark = (f'<img class="brand-mark" src="{a(B["logo_mark"].lstrip("/"))}" alt="" '
                f'width="{MARK_W}" height="{MARK_H}">')
    return (f'<a class="brand" href="index.html" aria-label="{a(B["full_name"])}, home">{mark}'
            f'<span class="brand-text"><span class="brand-name">{e(B["name"])}</span>'
            f'<span class="brand-sub">{e(B["suffix"])}</span></span></a>')


def header(page):
    items = "".join(f'<li><a href="{f}"{" aria-current=\"page\"" if f == page else ""}>{l}</a></li>' for f, l in NAV)
    return f'''<header class="site-header">
<div class="wrap bar">
{brand()}
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
<nav id="nav" class="nav" aria-label="Main">
<ul>{items}</ul>
<a class="btn btn-secondary" data-wa="{DEFAULT_MSG}" href="https://wa.me/">{WA_IC}WhatsApp</a>
</nav>
</div>
</header>
<main id="main">
'''


def footer():
    links = "".join(f'<li><a href="{f}">{l}</a></li>' for f, l in NAV)
    soc = "".join(f'<li><a data-social="{k}" href="{a(v)}">{k.capitalize() if k != "tiktok" else "TikTok"}</a></li>'
                  for k, v in SO.items() if is_profile(v))
    soc = soc.replace(">Youtube<", ">YouTube<")
    return f'''</main>
<footer class="site-footer">
<div class="wrap">
<div class="foot">
<div class="foot-brand stack">
{brand()}
<p class="muted">{e(B["footer_blurb"])}</p>
</div>
<div>
<h3>Pages</h3>
<ul>{links}</ul>
</div>
<div>
<h3>Get in touch</h3>
<ul>
<li><a data-wa="{DEFAULT_MSG}" href="{a(wa_url(C["whatsapp"]))}">WhatsApp</a></li>
<li><a data-email href="mailto:{a(C["email"])}">{e(C["email"])}</a></li>
{soc}
</ul>
</div>
</div>
<p class="legal">© {e(B["year"])} {e(B["full_name"])}. All rights reserved.</p>
</div>
</footer>
<a class="fab" data-wa="{DEFAULT_MSG}" href="{a(wa_url(C["whatsapp"]))}" aria-label="Message on WhatsApp">{WA_IC}<span>WhatsApp</span></a>
<script src="assets/js/config.js"></script>
<script src="assets/js/site.js"></script>
</body>
</html>
'''


def cta(p):
    return f'''<section class="section cta">
<div class="wrap inner">
<h2 class="reveal">{e(p["cta_heading"])}</h2>
<div class="actions reveal">
<a class="btn btn-primary" data-wa="{a(p["cta_message"])}" href="https://wa.me/">{WA_IC}Start on WhatsApp</a>
<a class="btn btn-secondary" href="contact.html">Send an enquiry</a>
</div>
</div>
</section>
'''


def dl(pairs):
    return "".join(f"<div><dt>{e(x['title'])}</dt><dd>{e(x['text'])}</dd></div>" for x in pairs)


def youtube_id(url):
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?(?:[^#]*&)?v=|live/|shorts/|embed/))([A-Za-z0-9_-]{11})", url or "")
    return m.group(1) if m else ""


def work_card(w):
    vid = youtube_id(w.get("video"))
    if vid:
        thumb = w.get("image", "").lstrip("/") or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
        art = (f'<a class="play" href="https://www.youtube.com/watch?v={vid}" data-video="{vid}" target="_blank" rel="noopener" '
               f'aria-label="Play video: {a(w["title"])}"><img src="{a(thumb)}" alt="" width="1600" height="900" loading="lazy">'
               '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></a>')
    elif w.get("image"):
        alt = a(w.get("image_alt") or w["title"])
        art = f'<img src="{a(w["image"].lstrip("/"))}" alt="{alt}" width="1600" height="900" loading="lazy">'
    else:
        art = f'<svg class="wave" viewBox="0 0 1000 100" preserveAspectRatio="none" aria-hidden="true" data-seed="{w.get("seed", 1)}" data-bars="70"></svg>'
    return (f'<article class="work reveal" data-cat="{a(w.get("category", ""))}"><div class="art">{art}</div>'
            f'<div class="body"><h3>{e(w["title"])}</h3><p class="role">{e(w.get("role", ""))}</p><p>{e(w.get("note", ""))}</p></div></article>\n')


def headline(p):
    """Joins the three headline parts with sensible spaces, so stray spaces never matter."""
    before, mark, after = p["headline_before"].strip(), p["headline_highlight"].strip(), p["headline_after"].strip()
    gap = "" if after[:1] in ",.;:!?" else " "
    return f'{e(before)} <span class="mark">{e(mark)}</span>{gap}{e(after)}'


def pg_home():
    p = S["home"]
    h = head(p["title"], p["description"]) + header("index.html")
    img = p.get("hero_image", "").strip()
    if img:
        src = img if img.startswith("http") else img.lstrip("/")
        media = (f'<div class="hero-media"><img src="{a(src)}" alt="{a(p.get("hero_image_alt", ""))}" '
                 'fetchpriority="high" onerror="this.remove()"></div>')
    else:
        media = ('<div class="hero-media hero-wave" aria-hidden="true"><svg class="wave" viewBox="0 0 1000 100" '
                 'preserveAspectRatio="none" data-seed="7" data-bars="96" data-playhead="64"></svg></div>')
    h += f'''<section class="hero">
{media}
<div class="wrap hero-content">
<h1>{headline(p)}</h1>
<p class="lede">{e(p["intro"])}</p>
<div class="actions">
<a class="btn btn-primary" href="contact.html">{e(p["button"])}</a>
<a class="btn btn-secondary" href="portfolio.html">{e(p.get("button_secondary", "Explore Our Work"))}</a>
</div>
</div>
</section>

<section class="section">
<div class="wrap">
<div class="section-head">
<h2 class="reveal">{e(p["services_heading"])}</h2>
<p class="lede reveal">{e(p["services_intro"])}</p>
</div>
<div class="svc-grid">
'''
    widths = ["w7", "w5", "w5", "w7", "w7", "w5"]
    for i, sv in enumerate(S["services"]):
        h += (f'<a class="svc {widths[i % 6]} reveal" href="services.html#{a(sv["id"])}"><div><h3>{e(sv["name"])}</h3>'
              f'<p>{e(sv["summary"])}</p></div><span class="go">Details {ARROW}</span></a>\n')
    h += f'''</div>
</div>
</section>

<section class="section alt">
<div class="wrap split">
<h2 class="reveal">{e(p["process_heading"])}</h2>
<dl class="method reveal">
{dl(p["process"])}
</dl>
</div>
</section>

<section class="section">
<div class="wrap">
<div class="section-head">
<h2 class="reveal">{e(p["work_heading"])}</h2>
<p class="lede reveal">{e(p["work_intro"])}</p>
</div>
<div class="work-grid">
'''
    for w in S["projects"][:3]:
        h += work_card(w)
    h += f'''</div>
<p style="margin-top: var(--s-7)"><a class="link-arrow" href="portfolio.html">See all projects {ARROW}</a></p>
</div>
</section>
'''
    return h + cta(p) + footer()


def pg_about():
    p = S["about"]
    h = head(p["title"], p["description"]) + header("about.html")
    story = "\n".join(f"<p>{e(t)}</p>" for t in p["story"])
    fit = "\n".join(f"<li>{e(t)}</li>" for t in p["fit"])
    h += f'''<section class="page-hero">
<div class="wrap">
<h1 class="reveal">{e(p["headline"])}</h1>
<p class="lede reveal">{e(p["intro"])}</p>
</div>
</section>

<section class="section">
<div class="wrap split">
<h2 class="reveal">{e(p["story_heading"])}</h2>
<div class="stack reveal">
{story}
</div>
</div>
</section>

<section class="section alt">
<div class="wrap split">
<h2 class="reveal">{e(p["expect_heading"])}</h2>
<dl class="method reveal">
{dl(p["expect"])}
</dl>
</div>
</section>

<section class="section">
<div class="wrap split">
<h2 class="reveal">{e(p["fit_heading"])}</h2>
<div class="reveal">
<ul class="dash-list" style="margin-top:0; font-size: var(--fs-lg)">
{fit}
</ul>
</div>
</div>
</section>
'''
    return h + cta(p) + footer()


def pg_founder():
    p = S["founder"]
    h = head(p["title"], p["description"]) + header("founder.html")
    story = "\n".join(f"<p>{e(t)}</p>" for t in p["story"])
    if p.get("photo"):
        portrait = (f'<img src="{a(p["photo"].lstrip("/"))}" alt="{a(p.get("photo_alt") or p["name"])}" '
                    'width="1200" height="1500">')
    else:
        mark = a(B.get("logo_mark", "").lstrip("/"))
        portrait = f'<div class="empty"><img src="{mark}" alt="" width="{MARK_W}" height="{MARK_H}"><p>Portrait coming soon</p></div>'
    h += f'''<section class="page-hero">
<div class="wrap">
<h1 class="reveal">{e(p["headline"])}</h1>
</div>
</section>

<section class="section">
<div class="wrap founder">
<figure class="portrait reveal">{portrait}</figure>
<div class="stack reveal">
<h2>{e(p["name"])}</h2>
<p class="role">{e(p["role"])}</p>
{story}
<p class="tagline">{e(p["tagline"])}</p>
</div>
</div>
</section>
'''
    shots = [g for g in (p.get("gallery") or []) if g]
    if shots:
        imgs = "".join(f'<img src="{a(g.lstrip("/"))}" alt="{a(p["name"])} at work" width="1600" height="1067" loading="lazy">' for g in shots)
        h += f'<section class="section alt"><div class="wrap gallery">{imgs}</div></section>\n'
    return h + cta(p) + footer()


def pg_services():
    p = S["services_page"]
    h = head(p["title"], p["description"]) + header("services.html")
    h += f'''<section class="page-hero">
<div class="wrap">
<h1 class="reveal">{e(p["headline"])}</h1>
<p class="lede reveal">{e(p["intro"])}</p>
</div>
</section>
'''
    for i, sv in enumerate(S["services"]):
        alt = " alt" if i % 2 == 0 else ""
        good = "".join(f"<li>{e(x)}</li>" for x in sv["good_for"])
        inc = "".join(f"<li>{e(x)}</li>" for x in sv["includes"])
        msg = f"Hello {B['full_name']}, I would like a quote for: {sv['name']}."
        h += f'''<section class="section svc-row{alt}" id="{a(sv["id"])}">
<div class="wrap split">
<div class="reveal"><h2>{e(sv["name"])}</h2><p class="lede intro">{e(sv["summary"])}</p></div>
<div class="reveal">
<p>{e(sv["description"])}</p>
<div class="cols">
<div><h3>Good for</h3><ul class="dash-list">{good}</ul></div>
<div><h3>Includes</h3><ul class="dash-list">{inc}</ul></div>
</div>
<div class="actions">
<a class="btn btn-primary" data-wa="{a(msg)}" href="https://wa.me/">{WA_IC}Ask about this service</a>
<a class="link-arrow" href="portfolio.html">See related work {ARROW}</a>
</div>
</div>
</div>
</section>
'''
    return h + cta(p) + footer()


def pg_portfolio():
    p = S["portfolio"]
    h = head(p["title"], p["description"]) + header("portfolio.html")
    chips = "\n".join(
        f'<button class="chip" type="button" data-filter="{a(k)}" aria-pressed="{"true" if k == "all" else "false"}">{e(l)}</button>'
        for k, l in [("all", "All")] + [(c["id"], c["label"]) for c in S["project_categories"]
                                  if any(w.get("category") == c["id"] for w in S["projects"])])
    h += f'''<section class="page-hero">
<div class="wrap">
<h1 class="reveal">{e(p["headline"])}</h1>
<p class="lede reveal">{e(p["intro"])}</p>
</div>
</section>
<section class="section" style="padding-top: var(--s-6)">
<div class="wrap">
<div class="filters" role="group" aria-label="Filter projects by type">
{chips}
</div>
<p id="filter-status" class="muted" role="status" aria-live="polite" style="margin-bottom: var(--s-5)"></p>
<div class="work-grid">
'''
    for w in S["projects"]:
        h += work_card(w)
    h += '</div>\n</div>\n</section>\n'
    return h + cta(p) + footer()


def is_profile(url):
    # A bare platform homepage is not a profile, so it is left off the site.
    return bool(re.sub(r"^https?://(www\.)?[^/]+/?", "", url or ""))


def wa_url(number):
    return f"https://wa.me/{number}?text=" + urllib.parse.quote(C.get("default_message", ""))


def pg_contact():
    p = S["contact_page"]
    opts = "".join(f"<option>{e(sv['name'])}</option>" for sv in S["services"])
    numbers = [("WhatsApp", C["whatsapp"], "")]
    if C.get("whatsapp_second"):
        numbers.append(("Second line", C["whatsapp_second"], ' data-wa-number="second"'))
    cards = ""
    for i, (label, num, which) in enumerate(numbers):
        note = '<p class="muted">Best for quotes, availability and quick questions.</p>' if i == 0 else ""
        style = "btn-primary" if i == 0 else "btn-secondary"
        cards += (f'<li class="card"><h3>{label}</h3>{note}<p class="value">{pretty(num)}</p><div class="card-actions">'
                  f'<a class="btn {style}" data-wa="{DEFAULT_MSG}"{which} href="{a(wa_url(num))}">{WA_IC}Message<span class="sr"> {pretty(num)} on WhatsApp</span></a>'
                  f'<a class="btn btn-secondary" href="tel:+{a(num)}">Call<span class="sr"> {pretty(num)}</span></a></div></li>\n')
    if C.get("email"):
        cards += (f'<li class="card"><h3>Email</h3><p class="value"><a data-email href="mailto:{a(C["email"])}">{e(C["email"])}</a></p></li>\n')
    names = {"tiktok": "TikTok", "youtube": "YouTube"}
    soc = "".join(f'<li><a data-social="{k}" href="{a(v)}">{names.get(k, k.capitalize())}</a></li>'
                  for k, v in SO.items() if is_profile(v))
    if soc:
        cards += f'<li class="card"><h3>Follow the work</h3><ul class="social">{soc}</ul></li>\n'
    req = '<span class="tag">(required)</span>'
    opt = '<span class="tag">(optional)</span>'
    h = head(p["title"], p["description"]) + header("contact.html")
    h += f'''<section class="page-hero contact-hero">
<div class="wrap">
<h1>{e(p["headline"])}</h1>
<p class="lede">{e(p["intro"])}</p>
</div>
</section>

<section class="section contact">
<div class="wrap contact-grid">
<form id="enquiry" class="enquiry" novalidate aria-labelledby="enquiry-title">
<h2 id="enquiry-title">Send an enquiry</h2>
<p class="form-intro">Your details are turned into a WhatsApp message. Nothing is sent until you press send there.</p>
<noscript><p>This form needs JavaScript. Please use the WhatsApp, call or email options on this page.</p></noscript>
<div class="field">
<label for="name">Your name {req}</label>
<input id="name" name="name" type="text" autocomplete="name" aria-describedby="name-error" aria-invalid="false" required>
<p class="error" id="name-error"></p>
</div>
<div class="two">
<div class="field">
<label for="phone">Phone number {opt}</label>
<input id="phone" name="phone" type="tel" inputmode="tel" autocomplete="tel">
</div>
<div class="field">
<label for="date">Event or deadline {opt}</label>
<input id="date" name="date" type="date">
</div>
</div>
<div class="field">
<label for="service">Service {req}</label>
<select id="service" name="service" aria-describedby="service-error" aria-invalid="false" required>
<option value="">Choose a service</option>
{opts}
<option>Not sure yet</option>
</select>
<p class="error" id="service-error"></p>
</div>
<div class="field">
<label for="details">Project details {req}</label>
<textarea id="details" name="details" aria-describedby="details-hint details-error" aria-invalid="false" required></textarea>
<p class="hint" id="details-hint">Venue or studio, number of performers or tracks, and anything you already know you need.</p>
<p class="error" id="details-error"></p>
</div>
<div class="send">
<button class="btn btn-primary" type="submit">{WA_IC}Continue to WhatsApp</button>
<button class="btn btn-secondary" type="button" id="send-email">Use email instead</button>
</div>
<p class="form-status" id="form-status" role="status"></p>
<p><a class="link-arrow" id="wa-retry" target="_blank" rel="noopener" hidden>Open WhatsApp with my message</a></p>
</form>

<aside aria-labelledby="direct-title">
<h2 id="direct-title">Reach us directly</h2>
<ul class="cards">
{cards}</ul>
</aside>
</div>
</section>
'''
    return h + footer()


def pg_404():
    h = head("Page not found | " + B["full_name"], "This page could not be found.") + header("")
    h += f'''<section class="wrap lost">
<h1>No signal on this page</h1>
<p class="lede">The page you asked for does not exist or has moved. Head back to the main pages or message {e(B["name"])} directly.</p>
<div class="actions">
<a class="btn btn-primary" href="index.html">Back to home</a>
<a class="btn btn-secondary" data-wa="{DEFAULT_MSG}" href="https://wa.me/">{WA_IC}WhatsApp</a>
</div>
</section>
'''
    return h + footer()


def pretty(num):
    """233530965919 -> +233 53 096 5919"""
    n = "".join(ch for ch in str(num) if ch.isdigit())
    return f"+{n[:3]} {n[3:5]} {n[5:8]} {n[8:]}" if len(n) == 12 else "+" + n


def write_config():
    cfg = {"whatsapp": C["whatsapp"], "whatsappSecond": C.get("whatsapp_second", ""), "email": C["email"], "socials": SO, "defaultMessage": C["default_message"]}
    path = os.path.join(OUT, "assets", "js", "config.js")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("/* GENERATED from content/site.json by tools/build.py. Do not edit here. */\n")
        f.write("const CONFIG = " + json.dumps(cfg, ensure_ascii=False, indent=2) + ";\n")


PAGES = {"index.html": pg_home, "about.html": pg_about, "founder.html": pg_founder, "services.html": pg_services,
         "portfolio.html": pg_portfolio, "contact.html": pg_contact, "404.html": pg_404}

if __name__ == "__main__":
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"),
                    ignore=shutil.ignore_patterns("README.txt", ".DS_Store"))
    for name, fn in PAGES.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(fn())
    write_config()
    print("Built the website into the public folder:", ", ".join(PAGES))
    # friendly checks
    warn = []
    if C["whatsapp"].strip("0") in ("", "233"):
        warn.append("WhatsApp number is still the placeholder.")
    if "example.com" in C["email"]:
        warn.append("Email is still the placeholder.")
    for k, v in SO.items():
        if v.rstrip("/").count("/") <= 2:
            warn.append(f"{k} link is the platform homepage, not your profile.")
    for w in S["projects"]:
        if w.get("video") and not youtube_id(w["video"]):
            warn.append(f"Project '{w['title']}' has a video link that is not a YouTube video.")
        if not w.get("image") and not youtube_id(w.get("video")):
            warn.append(f"Project '{w['title']}' has no photo yet (shows waveform art).")
    if warn:
        print("\nStill to do:")
        for w_ in warn:
            print(" -", w_)
