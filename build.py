#!/usr/bin/env python3
"""Build the Dr. Nathan Tichenor site from src/ into two outputs.

docs/     the real multi-page site (one folder per page, clean URLs); GitHub Pages serves it
preview/  one page with every site page as a hash-routed view, for the Claude preview

Edit content in src/pages/*.html and styles in src/site.css, then run: python3 build.py
"""
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
SITE_URL = "https://drntichenor.com"

# Web3Forms access key for the contact form. It is designed to sit in public page
# code; it only identifies which inbox receives the form. Kept in src/form-key.txt.
KEY_FILE = SRC / "form-key.txt"
FORM_KEY = KEY_FILE.read_text().strip() if KEY_FILE.exists() else ""

PAGES = [
    # slug, nav label, <title>, meta description
    ("home", None, "Dr. Nathan Tichenor | Engineer and leader",
     "Dr. Nathan Tichenor is Chief Research Officer of the Bush Combat Development Complex, an aerospace engineer at Texas A&M University and the founder of Impact Leadership Co."),
    ("about", "About", "About | Dr. Nathan Tichenor",
     "Background, research field and leadership principles of Dr. Nathan Tichenor."),
    ("speaking", "Speaking", "Speaking | Dr. Nathan Tichenor",
     "Keynotes and workshops by Dr. Nathan Tichenor for technical people who lead."),
    ("media-kit", "Media kit", "Media kit | Dr. Nathan Tichenor",
     "Bios, a host introduction, headshots and logos for Dr. Nathan Tichenor."),
    ("contact", "Contact", "Contact | Dr. Nathan Tichenor",
     "Send a speaking, media or introduction request to Dr. Nathan Tichenor."),
]

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Rajdhani:wght@500;600;700&amp;display=swap" rel="stylesheet">')

MARK_PATHS = (
    '<path d="M288.68,1000 L1053.51,1000 L1342.19,500 L1053.51,0 L1030.06,40.62 L1295.28,500 L1030.06,959.38 L312.13,959.38 L46.91,500 L312.13,40.62 L288.68,0 L0,500 Z" fill="var(--mark-main,#FFFFFF)"/>'
    '<path d="M949.77,85.94 L999.39,0 L342.8,0 L392.42,85.94 L624.22,85.94 L624.22,896.88 L717.97,896.88 L717.97,85.94 Z" fill="var(--mark-t,#FF8200)"/>'
    '<path d="M327.34,310.82 L327.34,734.5 L421.09,896.88 L421.09,300.35 L577.34,499.57 L577.34,347.66 L421.09,148.44 Z M1014.84,734.5 L1014.84,310.82 L921.09,148.44 L921.09,744.96 L764.84,545.75 L764.84,697.66 L921.09,896.88 Z" fill="var(--mark-main,#FFFFFF)"/>'
)

SPRITE = f'''<svg class="sprite" aria-hidden="true" focusable="false">
  <symbol id="tn-mark" viewBox="0 0 1342.2 1000">{MARK_PATHS}</symbol>
  <symbol id="portrait-ph" viewBox="0 0 1342 1000">
    <polygon points="289,8 1053,8 1337,500 1053,992 289,992 5,500" fill="var(--ph-fill,rgba(169,190,214,.14))" stroke="var(--ph-stroke,#A9BED6)" stroke-width="10"/>
    <polygon points="330,80 1012,80 1254,500 1012,920 330,920 88,500" fill="var(--ph-core,rgba(19,40,72,.55))"/>
    <circle cx="671" cy="410" r="120" fill="var(--ph-figure,rgba(169,190,214,.35))"/>
    <path d="M431 800c0-150 105-240 240-240s240 90 240 240z" fill="var(--ph-figure,rgba(169,190,214,.35))"/>
  </symbol>
</svg>'''

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1600"><rect width="1600" height="1600" rx="220" fill="#1B365D"/>'
           '<g transform="translate(129 300)">' + MARK_PATHS.replace("var(--mark-main,#FFFFFF)", "#FFFFFF").replace("var(--mark-t,#FF8200)", "#FF8200") + '</g></svg>')

FOOTER = '''<footer class="site-foot">
  <div class="wrap">
    <svg class="mark" viewBox="0 0 1342.2 1000" aria-hidden="true"><use href="#tn-mark"/></svg>
    <div>
      <p class="line">Set the standard. Lead to serve.</p>
      <p class="fine">&copy; 2026 Dr. Nathan Tichenor. Views expressed here are my own and do not represent Texas A&amp;M University, The Texas A&amp;M University System or the Bush Combat Development Complex. <span class="draft" style="margin-left:4px">Draft disclaimer</span></p>
    </div>
    <nav aria-label="Footer"><a href="@@about">About</a><a href="@@speaking">Speaking</a><a href="@@media-kit">Media kit</a><a href="@@contact">Contact</a><a href="https://www.linkedin.com/in/drntichenor">LinkedIn</a><a href="https://www.instagram.com/drntichenor/">Instagram</a></nav>
  </div>
</footer>'''


def topnav(current):
    links = []
    for slug, label, _, _ in PAGES:
        if label is None:
            continue
        cur = ' aria-current="page"' if slug == current else ""
        links.append(f'<a href="@@{slug}"{cur}>{label}</a>')
    return ('<div class="wrap topnav">\n'
            '  <a href="@@home" aria-label="Dr. Nathan Tichenor, home"><svg class="mark" viewBox="0 0 1342.2 1000" role="img" aria-label="TN hexagon mark"><use href="#tn-mark"/></svg></a>\n'
            f'  <nav aria-label="Main">{"".join(links)}</nav>\n'
            '</div>')


def page_parts(slug):
    text = (SRC / "pages" / f"{slug}.html").read_text()
    # <!--include:name--> pulls in src/partials/name.html, so shared blocks live in one place
    text = re.sub(r"<!--include:([a-z-]+)-->", lambda m: (SRC / "partials" / f"{m.group(1)}.html").read_text().strip(), text)
    head, body = text.split("<!--body-->")
    return head.strip(), body.strip()


def chrome(slug):
    head, body = page_parts(slug)
    return f'<header class="masthead">\n{topnav(slug)}\n{head}\n</header>\n<main>\n{body}\n</main>'


def variants(html, mode):
    """Keep the blocks meant for this output and drop the rest. Notes to Nathan
    (Draft tags, placeholder captions) show only in the preview, never on the live site."""
    keep, drop = ("live-only", "preview-only") if mode == "dist" else ("preview-only", "live-only")
    html = re.sub(rf"<!--{drop}-->.*?<!--/{drop}-->", "", html, flags=re.S)
    html = html.replace(f"<!--{keep}-->", "").replace(f"<!--/{keep}-->", "")
    if mode == "dist":
        html = re.sub(r'\s*<span class="draft"[^>]*>.*?</span>', "", html, flags=re.S)
    return html


def form_tokens(html, mode):
    """Contact form: live on the real site, display-only in the preview."""
    if mode == "dist":
        if "@@formkey" in html and not FORM_KEY:
            print("WARNING: no form key in src/form-key.txt; the contact form will not deliver.")
        return (html.replace("@@formlive", " data-live").replace("@@formkey", FORM_KEY)
                    .replace("@@formnote", ""))
    return (html.replace("@@formlive", "").replace("@@formkey", "")
                .replace("@@formnote", "Preview only. The form sends on the live site."))


def link(html, mode, rel=""):
    """Turn @@slug link tokens into real links. dist links are relative, so the
    site works both at drntichenor.com and under a test address with a subfolder."""
    def sub(m):
        slug, anchor = m.group(1), m.group(2) or ""
        if mode == "dist":
            return f'href="{rel or "./"}{anchor}"' if slug == "home" else f'href="{rel}{slug}/{anchor}"'
        return f'href="#{slug}"'  # the preview uses the hash for the page itself, so in-page anchors are dropped
    html = html.replace('href="@@vcard"', f'href="{rel}nathan-tichenor.vcf"')  # the contact card file
    html = html.replace("@@a/", f"{rel}assets/" if mode == "dist" else "assets/")  # photos in src/assets
    return re.sub(r'href="@@([a-z-]+)(#[a-z-]+)?"', sub, html)


def build_dist():
    out = ROOT / "docs"  # GitHub Pages serves this folder
    shutil.rmtree(out, ignore_errors=True)
    (out / "css").mkdir(parents=True)
    (out / "js").mkdir()
    shutil.copy(SRC / "site.css", out / "css" / "site.css")
    shutil.copy(SRC / "site.js", out / "js" / "site.js")
    shutil.copytree(SRC / "assets", out / "assets")
    (out / "favicon.svg").write_text(FAVICON)
    (out / ".nojekyll").write_text("")
    (out / "CNAME").write_text("drntichenor.com\n")  # tells GitHub Pages the custom domain
    for slug, _, title, desc in PAGES:
        path = "/" if slug == "home" else f"/{slug}/"
        rel = "" if slug == "home" else "../"
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE_URL}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE_URL}{path}">
<link rel="icon" href="{rel}favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="{rel}css/site.css">
</head>
<body>
{SPRITE}
{chrome(slug)}
{FOOTER}
<script src="{rel}js/site.js" defer></script>
</body>
</html>
'''
        target = out / "index.html" if slug == "home" else out / slug / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(variants(form_tokens(link(html, "dist", rel), "dist"), "dist"))


def build_extras():
    out = ROOT / "docs"
    body = ('<header class="masthead">\n' + topnav("") + '\n<div class="wrap pagehead">\n'
            '  <p class="eyebrow">Page not found</p>\n  <h1>That page is not here.</h1>\n'
            '  <p class="sub">The link may be old or mistyped.</p>\n'
            '  <div class="btn-row"><a class="btn btn-primary" href="@@home">Go to the home page</a></div>\n'
            '</div>\n</header>')
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | Dr. Nathan Tichenor</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="/css/site.css">
</head>
<body>
{SPRITE}
{body}
{FOOTER}
</body>
</html>
'''
    (out / "404.html").write_text(variants(link(html, "dist", "/"), "dist"))
    vcard = [
        "BEGIN:VCARD", "VERSION:3.0",
        "N:Tichenor;Nathan;;Dr.;", "FN:Dr. Nathan Tichenor",
        "ORG:Texas A&M University;Aerospace Engineering",
        "TITLE:Research Associate Professor\\, Aerospace Engineering | Chief Research Officer\\, Bush Combat Development Complex",
        "TEL;TYPE=WORK,VOICE:+1-979-317-1303",
        "EMAIL;TYPE=INTERNET,WORK,PREF:ntichenor@tamu.edu",
        "EMAIL;TYPE=INTERNET,WORK:ntichenor@tamus.edu",
        "EMAIL;TYPE=INTERNET:nathan@drntichenor.com",
        "URL:https://drntichenor.com",
        "URL:https://www.linkedin.com/in/drntichenor",
        "NOTE:Texas A&M: ntichenor@tamu.edu. BCDC: ntichenor@tamus.edu. Speaking and media: nathan@drntichenor.com.",
        "END:VCARD", "",
    ]
    (out / "nathan-tichenor.vcf").write_bytes("\r\n".join(vcard).encode("utf-8"))
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    urls = "".join(f"  <url><loc>{SITE_URL}{'/' if slug == 'home' else '/' + slug + '/'}</loc></url>\n" for slug, *_ in PAGES)
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")


HOT = (SRC / "claude-hot.js").read_text().strip() if (SRC / "claude-hot.js").exists() else ""

ROUTER = '''<script>
// Preview only: show the site page named in the address hash, or Home.
(function () {
  var views = Array.prototype.slice.call(document.querySelectorAll('[data-view]'));
  function show() {
    var name = location.hash.slice(1);
    var match = views.filter(function (v) { return v.getAttribute('data-view') === name; })[0] || views[0];
    views.forEach(function (v) { v.hidden = v !== match; });
    window.scrollTo({ top: 0, behavior: 'instant' });
  }
  addEventListener('hashchange', show);
  show();
})();
</script>'''


def build_preview():
    out = ROOT / "preview"
    shutil.rmtree(out, ignore_errors=True)
    (out / "css").mkdir(parents=True)
    (out / "js").mkdir()
    shutil.copy(SRC / "site.css", out / "css" / "site.css")
    shutil.copy(SRC / "site.js", out / "js" / "site.js")
    shutil.copytree(SRC / "assets", out / "assets")
    views = []
    for i, (slug, _, _, _) in enumerate(PAGES):
        hidden = "" if i == 0 else " hidden"
        views.append(f'<div data-view="{slug}"{hidden}>\n{chrome(slug)}\n</div>')
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dr. Nathan Tichenor website preview</title>
<meta name="claude:search" content="Draft preview of the five-page personal website for Dr. Nathan Tichenor, engineer and leader. Pages for home, about, speaking, media kit and contact open from the navigation at the top. Navy, ice and orange with a faint hexagon texture. A personal brand site for speaking and media inquiries, with bios to copy and a contact form.">
{FONTS}
<link rel="stylesheet" href="css/site.css">
</head>
<body>
<div class="previewbar"><div class="wrap"><span>Private preview. Not live. Use the navigation to move between the five pages.</span><span>Draft and To add tags mark copy for you to confirm or supply.</span></div></div>
{SPRITE}
{chr(10).join(views)}
{FOOTER}
<script src="js/site.js"></script>
{ROUTER}
{HOT}
</body>
</html>
'''
    (out / "index.html").write_text(variants(form_tokens(link(html, "preview"), "preview"), "preview"))


if __name__ == "__main__":
    build_dist()
    build_extras()
    build_preview()
    print("built docs/ and preview/")
