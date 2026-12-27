"""Builds the site into the repository root. Run: python _src/build.py

Guides live in _src/guides-*.txt:
  @@ category/slug, then "key: value" lines, a blank line, then the body.
  "== " heading, "=> Fix | time", "1. " step, "- " bullet, "! " warning, "? " expected result, ``` code.
"""
import glob, html, json, os, re, shutil

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(SRC)
BASE = "https://techfixdesk.github.io"
NAME = "Tech Fix Desk"
UPDATED = ("2026-12-27", "27 December 2026")
ISSUES = "https://github.com/TechFixDesk/techfixdesk.github.io/issues"
CATS = {
    "windows": ("Windows", "Fix Windows 11 problems: printers, updates, sound, Bluetooth, disk space and crashes."),
    "wifi": ("Wi-Fi", "Fix Wi-Fi that drops, runs slowly or connects without internet."),
    "microsoft-365": ("Microsoft 365", "Fix Outlook, OneDrive, Teams, Word and Excel problems."),
    "security": ("Security", "Deal with leaked passwords, scam emails and malware."),
}
CHECKED = ("The steps come from Microsoft's published instructions and common support practice. "
           "They have not yet been run from start to finish on a test PC.")


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[\[(.+?)\]\]", r"<kbd>\1</kbd>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)


def body_html(text):
    """Returns (intro and prep html, [(title, time, html)], closing html)."""
    parts, fixes, cur, open_list = {"pre": [], "post": []}, [], None, None
    cur = parts["pre"]
    lines, i = text.strip("\n").split("\n"), 0

    def close():
        nonlocal open_list
        if open_list:
            cur.append(f"</{open_list}>")
            open_list = None

    while i < len(lines):
        ln = lines[i]
        step = re.match(r"(\d+)\. (.*)", ln)
        if step or ln.startswith("- "):
            kind = "ol" if step else "ul"
            if open_list != kind:
                close()
                n = int(step[1]) if step else 1
                cur.append(f'<ol start="{n}">' if step and n > 1 else f"<{kind}>")
                open_list = kind
            cur.append(f"<li>{inline(step[2] if step else ln[2:])}</li>")
        elif ln.startswith("```"):
            close()
            end = lines.index("```", i + 1)
            code = html.escape("\n".join(lines[i + 1:end]))
            cur.append(f'<div class="cmd"><pre tabindex="0"><code>{code}</code></pre><button type="button">Copy</button></div>')
            i = end
        elif ln.startswith("=> "):
            close()
            title, time = ln[3:].split(" | ")
            cur = []
            fixes.append((title, time, cur))
        elif ln.startswith("== "):
            close()
            if fixes:
                cur = parts["post"]
            cur.append(f"<h2>{inline(ln[3:])}</h2>")
        elif ln[:2] in ("! ", "? "):
            close()
            css, label = ("warn", "Careful") if ln[0] == "!" else ("result", "What you should see")
            cur.append(f'<div class="{css}"><strong>{label}</strong><p>{inline(ln[2:])}</p></div>')
        elif ln.strip():
            close()
            cur.append(f"<p>{inline(ln)}</p>")
        i += 1
    close()
    return "\n".join(parts["pre"]), [(a, b, "\n".join(c)) for a, b, c in fixes], "\n".join(parts["post"])


def load():
    guides = []
    for path in glob.glob(os.path.join(SRC, "guides-*.txt")):
        with open(path, encoding="utf-8") as f:
            for block in f.read().split("@@ ")[1:]:
                head, body = block.split("\n\n", 1)
                first, *meta = head.split("\n")
                g = {"src": [], "checked": CHECKED}
                g["cat"], g["slug"] = first.strip().split("/")
                for m in meta:
                    k, v = m.split(": ", 1)
                    g["src"].append(v.split("|")) if k == "src" else g.update({k: v})
                g["pre"], g["fixes"], g["post"] = body_html(body)
                guides.append(g)
    return guides


PORT = ('<svg class="port" viewBox="0 0 44 36" aria-hidden="true"><rect class="port-frame" x="1" y="1" width="42" height="34" rx="3"/>'
        '<path class="port-hole" d="M8 8h28v14h-5v5h-4v4H17v-4h-4v-5H8z"/><path class="port-plug" d="M13 10h18v11h-3v5h-3v10h-6V26h-3v-5h-3z"/></svg>')


def shell(title, desc, path, content, cat="", extra="", index=True):
    nav = "".join(f'<a class="c-{k}" href="/{k}/"{" aria-current=page" if k == cat else ""}>{v[0]}</a>' for k, v in CATS.items())
    robots = "" if index else '\n<meta name="robots" content="noindex">'
    full = title if title.startswith(NAME) else f"{title} | {NAME}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc)}">{robots}
<link rel="canonical" href="{BASE}{path}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:site_name" content="{NAME}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/css/style.css?v=4">
<script src="/assets/site.js?v=3" defer></script>{extra}
</head>
<body{f' class="c-{cat}"' if cat else ''}>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="logo" href="/">{NAME}</a>
<nav aria-label="Topics">{nav}</nav>
</div></header>
<main id="main">
{content}
</main>
<footer><div class="wrap">
<p>{NAME} is an independent site. It is not connected with Microsoft.</p>
<nav aria-label="About this site"><a href="/about.html">About</a><a href="/contact.html">Contact</a><a href="/privacy.html">Privacy and cookies</a><a href="/terms.html">Terms</a></nav>
</div></footer>
</body>
</html>
"""


def run_list(items, long=False):
    out = []
    for g in items:
        words = html.escape(f"{g['short']} {g['title']} {g['words']} {g['cat']}".lower())
        sub = f"<span>{html.escape(g['desc'])}</span>" if long else ""
        out.append(f'<li data-words="{words}"><a href="/{g["cat"]}/{g["slug"]}.html">{html.escape(g["short"])}</a>{sub}</li>')
    return f'<ul class="run">{"".join(out)}</ul>'


def home(guides):
    cols = "".join(
        f'<section class="line c-{k}"><h2><a href="/{k}/">{PORT}<span>{v[0]}</span></a></h2>{run_list([g for g in guides if g["cat"] == k])}</section>'
        for k, v in CATS.items())
    return shell(f"{NAME}: step-by-step fixes for PC problems",
                 "Step-by-step fixes for Windows 11, Wi-Fi, Microsoft 365 and security problems. Find the problem you see and follow the steps in order.",
                 "/", f"""<div class="hero"><div class="wrap">
<h1>What is your PC doing wrong?</h1>
<p>Pick the problem you see. Each guide starts with the quickest fix and tells you how to know it worked.</p>
<form role="search" id="find"><label for="q">Describe the problem</label>
<input id="q" type="search" placeholder="printer, no sound, blue screen" autocomplete="off"></form>
<p id="count" role="status"></p>
</div></div>
<div class="panel"><div class="wrap lines">{cols}</div></div>""")


def category(key, guides):
    name, desc = CATS[key]
    items = [g for g in guides if g["cat"] == key]
    return shell(f"{name} problems", desc, f"/{key}/", f"""<div class="wrap page">
<h1>{name} problems</h1><p class="lead">{desc}</p>
{run_list(items, True)}</div>""", key)


def guide(g, guides):
    path = f"/{g['cat']}/{g['slug']}.html"
    # Security guides are a sequence to complete; the others stop at the first fix that works
    word, rule = ("Step", "Do all of them.") if g["cat"] == "security" else ("Fix", "Stop as soon as one works.")
    toc = "".join(f'<li><a href="#fix-{n}">{inline(t)}</a> <span>{time}</span></li>' for n, (t, time, _) in enumerate(g["fixes"], 1))
    fixes = "".join(f'<section class="fix" id="fix-{n}"><h2><span class="plug" aria-hidden="true">{n}</span><span class="sr">{word} {n}: </span>{inline(t)}</h2>'
                    f'<p class="time">About {time}</p>{body}</section>' for n, (t, time, body) in enumerate(g["fixes"], 1))
    related = run_list([x for x in guides if x["cat"] == g["cat"] and x is not g][:4])
    src = "".join(f'<li><a href="{html.escape(u)}">{html.escape(t)}</a></li>' for t, u in g["src"])
    ld = json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": g["title"], "description": g["desc"],
                     "dateModified": UPDATED[0], "mainEntityOfPage": BASE + path,
                     "publisher": {"@type": "Organization", "name": NAME, "url": BASE}}).replace("<", "\\u003c")
    return shell(g["title"], g["desc"], path, f"""<div class="wrap guide">
<article>
<header><p class="crumb"><a href="/">All problems</a> / <a href="/{g['cat']}/">{CATS[g['cat']][0]}</a></p>
<h1>{html.escape(g['title'])}</h1>
<dl class="facts"><div><dt>Time</dt><dd>{g['time']}</dd></div><div><dt>Administrator needed</dt><dd>{g['admin']}</dd></div><div><dt>Updated</dt><dd><time datetime="{UPDATED[0]}">{UPDATED[1]}</time></dd></div></dl></header>
<div class="prose">{g['pre']}</div>
<nav class="toc" aria-labelledby="toc-t"><h2 id="toc-t">{word}{"s" if word == "Step" else "es"}, in order</h2><ol>{toc}</ol><p>{rule}</p></nav>
<div class="fixes">{fixes}</div>
<div class="prose end">{g['post']}</div>
<aside class="proof"><h2>How this guide was checked</h2><p>{inline(g['checked'])}</p><ul>{src}</ul>
<p>Did a step not match your screen? <a href="{ISSUES}">Tell us</a>.</p></aside>
<section class="related"><h2>More {CATS[g['cat']][0]} problems</h2>{related}</section>
</article></div>""", g["cat"], f'\n<script type="application/ld+json">{ld}</script>')


PAGES = {
    "about": ("About", f"What {NAME} is and how the guides are made.", f"""
<p>{NAME} helps people fix everyday computer problems without technical knowledge. Each guide starts from what you see on the screen, puts the quickest and safest fix first, and tells you how to know whether it worked.</p>
<h2>How the guides are made</h2>
<ul><li>The steps are based on Microsoft's published instructions, which are linked at the end of each guide.</li>
<li>Each guide says what has been tried on a test PC and what has not.</li>
<li>Steps that delete something or are hard to undo carry a warning before you reach them.</li></ul>
<h2>What we do not do</h2>
<p>We do not offer remote support, and we never call or email anyone about problems on their computer. If someone does that in our name, it is a scam.</p>
<h2>Corrections</h2>
<p>Windows changes often. If a step does not match your screen, <a href="/contact.html">tell us</a> and we will correct the guide.</p>"""),
    "contact": ("Contact", f"How to report an error in a guide or contact {NAME}.", f"""
<p>To report an error, suggest a guide or ask a question, <a href="{ISSUES}">open an issue on our GitHub page</a>. You need a free GitHub account.</p>
<p>Include the name of the guide, the number of the fix, and what you see on your screen.</p>
<div class="warn"><strong>Careful</strong><p>Issues are public. Do not include passwords, product keys, email addresses or other personal details.</p></div>"""),
    "privacy": ("Privacy and cookies", f"What data {NAME} handles, and how cookies and advertising work.", f"""
<p>Last updated: {UPDATED[1]}</p>
<h2>What we collect</h2>
<p>We do not ask you to register, we have no contact forms, and we do not use analytics. At the moment, this site sets no cookies. The search box on the home page works inside your browser and sends nothing.</p>
<h2>Hosting</h2>
<p>The site is hosted on GitHub Pages. GitHub may record technical data such as your IP address to run and protect its service. See the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub privacy statement</a>.</p>
<h2>Advertising</h2>
<p>We plan to pay for this site with ads from Google AdSense. When ads are active:</p>
<ul><li>Third-party vendors, including Google, use cookies to serve ads based on your earlier visits to this and other websites.</li>
<li>Google's advertising cookies let Google and its partners show you ads based on those visits.</li>
<li>You can turn off personalised ads in <a href="https://adssettings.google.com">Google Ads Settings</a>, or read <a href="https://policies.google.com/technologies/partner-sites">how Google uses this data</a>.</li>
<li>Visitors in the European Economic Area, the UK and Switzerland will be asked for consent before advertising cookies are used.</li></ul>
<h2>Links and messages</h2>
<p>Links to other websites follow the privacy rules of those sites. Messages you leave on our GitHub page are public and are handled by GitHub.</p>
<h2>Your rights</h2>
<p>Depending on where you live, you may have the right to see, correct or delete personal data about you. We hold none ourselves. For questions, use the <a href="/contact.html">contact page</a>.</p>"""),
    "terms": ("Terms of use", f"Conditions for using {NAME}.", f"""
<p>Last updated: {UPDATED[1]}</p>
<h2>Use the guides with care</h2>
<p>The guides are general information. Computers differ, and a step that is right for most may not suit yours. Back up important files before you change system settings. On a computer that belongs to your employer or school, ask its IT department first.</p>
<h2>No guarantee</h2>
<p>We work to keep the guides correct, but we offer them as they are, without a guarantee that they will solve your problem. As far as the law allows, we are not responsible for loss that results from following them.</p>
<h2>Names and content</h2>
<p>Windows, Microsoft 365, Outlook, OneDrive and Teams are trademarks of Microsoft. Other names belong to their owners. You may link to and quote from our guides. Please do not republish them in full.</p>"""),
}


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def check(guides):
    """Fails the build on broken internal links, leftovers or thin guides."""
    for g in guides:
        assert len(g["fixes"]) >= 4 and g["src"], g["slug"]
        assert all('class="result"' in f[2] for f in g["fixes"]), f"{g['slug']}: a fix has no expected result"
    pages = [p for p in glob.glob(os.path.join(OUT, "**", "*.html"), recursive=True)]
    for p in pages:
        with open(p, encoding="utf-8") as f:
            t = f.read()
        assert not re.search(r"\[(TU|tu-|DATE|ROLE)|\*\*|\[\[", t), f"leftover markup in {p}"
        ids = set(re.findall(r'id="([^"]+)"', t))
        for href in re.findall(r'href="([^"]+)"', t):
            if href.startswith("#"):
                assert href[1:] in ids, (p, href)
            elif not href.startswith("http"):
                rel = href.split("?")[0]
                target = os.path.join(OUT, rel[1:]) if rel[0] == "/" else os.path.join(os.path.dirname(p), rel)
                assert os.path.exists(os.path.join(target, "index.html") if os.path.isdir(target) else target), (p, href)
    return len(pages)


def main():
    guides = load()
    for k in CATS:
        shutil.rmtree(os.path.join(OUT, k), ignore_errors=True)
        write(f"{k}/index.html", category(k, guides))
    write("index.html", home(guides))
    for g in guides:
        write(f"{g['cat']}/{g['slug']}.html", guide(g, guides))
    for k, (t, d, b) in PAGES.items():
        write(f"{k}.html", shell(t, d, f"/{k}.html", f'<div class="wrap page prose"><h1>{t}</h1>{b}</div>'))
    write("404.html", shell("Page not found", "This page does not exist.", "/404.html",
          '<div class="wrap page prose"><h1>This page does not exist</h1><p>The address may have a typing error, or the guide has moved. <a href="/">Find your problem on the home page</a>.</p></div>', index=False))
    urls = ["/"] + [f"/{k}/" for k in CATS] + [f"/{g['cat']}/{g['slug']}.html" for g in guides] + [f"/{k}.html" for k in PAGES]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{UPDATED[0]}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    print(len(guides), "guides,", check(guides), "pages, links OK")


if __name__ == "__main__":
    main()
