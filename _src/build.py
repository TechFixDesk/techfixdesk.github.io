"""Builds the site into the repository root. Run: python _src/build.py

Guides live in _src/en/ and _src/es/ as guides-*.txt:
  @@ category/slug, then "key: value" lines, a blank line, then the body.
  "== " heading, "=> Fix | time", "1. " step, "- " bullet, "! " warning, "? " result,
  "~ file.png | alt" screenshot from assets/shots, "| a | b |" table row (first row is the header), ``` code.
English is served at /, Spanish at /es/.
"""
import glob, html, json, os, re, shutil, struct

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(SRC)
BASE = "https://techfixdesk.github.io"
NAME = "Tech Fix Desk"
UPDATED = "2026-12-27"
PAGES_UPDATED = "2026-12-30"
ISSUES = "https://github.com/TechFixDesk/techfixdesk.github.io/issues"
ASSET_V = "14"
LANGS = ("en", "es")

T = {
    "en": dict(
        date="27 December 2026", home="Practical IT fixes",
        home_desc="Step-by-step fixes for Windows 11, Wi-Fi, Microsoft 365, security, browsers, phones and slow PCs. Find the problem you see and follow the steps in order.",
        h1="What is your PC doing wrong?",
        lead="Pick the problem you see. Each guide starts with the quickest fix and tells you how to know it worked.",
        label="Describe the problem", placeholder="printer, no sound, blue screen",
        skip="Skip to content", topics="Topics", footer="Tech Fix Desk is an independent site. It is not connected with Microsoft.",
        about="About", contact="Contact", privacy="Privacy and cookies", terms="Terms", switch="Español",
        all="All problems", time="Time", admin="Administrator needed", updated="Updated",
        fix="Fix", step="Step", fixes_t="Fixes, in order", steps_t="Steps, in order",
        fix_rule="Stop as soon as one works.", step_rule="Do all of them.", about_time="About {t}",
        careful="Careful", expect="What you should see", proof="How this guide was checked",
        tell="Did a step not match your screen?", tell_link="Tell us", more="More {c} problems",
        notfound="Page not found", notfound_p="The address may have a typing error, or the guide has moved.",
        home_link="Find your problem on the home page",
        checked="The steps come from Microsoft's published instructions and common support practice. They have not yet been run from start to finish on a test PC.",
        js=dict(copy="Copy", copied="Copied", ctrl="Press Ctrl+C", n="{n} guides match", one="1 guide matches",
                none="No guide matches. Try one word, such as “printer” or “sound”.",
                theme_auto="Theme: auto", theme_light="Theme: light", theme_dark="Theme: dark",
                print="Print", share="Copy link", shared="Link copied",
                stop=["a", "an", "the", "is", "in", "on", "to", "of", "and", "my", "pc", "i", "it", "not", "with", "does", "wont", "cant", "problem"]),
        dictlabel="Ask a question", articles="Articles", latest="Latest articles", all_articles="All articles",
        more_articles="More articles", published="Published", in_article="In this article", read="Reading time", minutes="{n} min", sources_t="Sources", articles_h1="Articles and news",
        articles_lead="Longer explanations and news about Windows, hardware, phones and online safety. For step-by-step fixes, go back to the topics.",
        articles_desc="News and plain-English explanations about Windows 11, hardware, phones and online safety. Every article links its sources and says what we tested."),
    "es": dict(
        date="27 de diciembre de 2026", home="Arreglos prácticos para problemas de informática",
        home_desc="Arreglos paso a paso para problemas de Windows 11, Wi-Fi, Microsoft 365, seguridad, navegadores, móviles y PCs lentos. Busca el problema que ves y sigue los pasos en orden.",
        h1="¿Qué hace mal tu PC?",
        lead="Elige el problema que ves. Cada guía empieza por el arreglo más rápido y te dice cómo saber que ha funcionado.",
        label="Describe el problema", placeholder="impresora, sin sonido, pantalla azul",
        skip="Ir al contenido", topics="Temas", footer="Tech Fix Desk es un sitio independiente. No tiene relación con Microsoft.",
        about="Acerca de", contact="Contacto", privacy="Privacidad y cookies", terms="Condiciones", switch="English",
        all="Todos los problemas", time="Tiempo", admin="Requiere administrador", updated="Actualizado",
        fix="Arreglo", step="Paso", fixes_t="Arreglos, en orden", steps_t="Pasos, en orden",
        fix_rule="Para en cuanto uno funcione.", step_rule="Haz todos.", about_time="Tiempo: {t}",
        careful="Cuidado", expect="Deberías ver", proof="Cómo se ha comprobado esta guía",
        tell="¿Un paso no coincide con tu pantalla?", tell_link="Avísanos", more="Más problemas de {c}",
        notfound="Esta página no existe", notfound_p="La dirección puede tener una errata, o la guía se ha movido.",
        home_link="Busca tu problema en la portada",
        checked="Los pasos vienen de las instrucciones publicadas por Microsoft y de la práctica habitual de soporte. Aún no se han ejecutado de principio a fin en un PC de prueba.",
        js=dict(copy="Copiar", copied="Copiado", ctrl="Pulsa Ctrl+C", n="{n} guías coinciden", one="1 guía coincide",
                none="Ninguna guía coincide. Prueba con una palabra, como «impresora» o «sonido».",
                theme_auto="Tema: automático", theme_light="Tema: claro", theme_dark="Tema: oscuro",
                print="Imprimir", share="Copiar enlace", shared="Enlace copiado",
                stop=["el", "la", "los", "las", "de", "del", "un", "una", "mi", "mis", "pc", "no", "con", "que", "se", "es", "en", "y", "a", "va", "me", "problema"]),
        dictlabel="Haz una pregunta", articles="Artículos", latest="Últimos artículos", all_articles="Todos los artículos",
        more_articles="Más artículos", published="Publicado", in_article="En este artículo", read="Lectura", minutes="{n} min", sources_t="Fuentes", articles_h1="Artículos y noticias",
        articles_lead="Explicaciones más largas y noticias sobre Windows, hardware, móviles y seguridad en internet. Si buscas pasos concretos, vuelve a los temas.",
        articles_desc="Noticias y explicaciones claras sobre Windows 11, hardware, móviles y seguridad en internet. Cada artículo enlaza sus fuentes y dice qué hemos probado."),
}

CATS = {
    "en": {
        "windows": ("Windows", "Fix Windows 11 problems: printers, updates, sound, Bluetooth, disk space and crashes."),
        "wifi": ("Wi-Fi", "Fix Wi-Fi that drops, runs slowly or connects without internet, on Windows 11 PCs and home routers."),
        "microsoft-365": ("Microsoft 365", "Fix Outlook, OneDrive, Teams, Word and Excel problems: sync, cameras, notifications and lost files."),
        "security": ("Security", "Deal with leaked passwords, scam emails and malware, with steps you can follow in order."),
        "browser": ("Browser", "Fix Chrome and Edge problems: slow pages, pop-ups and extensions that break sites."),
        "mobile": ("Phone", "Fix Android and iPhone problems: full storage, fast battery drain and WhatsApp messages that do not send."),
        "slow-pc": ("Slow PC", "Speed up Windows 11: slow startup, disk at 100 % and freezes when memory runs out."),
        "hardware": ("Hardware", "Fix USB devices, external drives and wireless keyboards or mice that stop working in Windows 11."),
    },
    "es": {
        "windows": ("Windows", "Arreglos para Windows 11: impresoras, actualizaciones, sonido, Bluetooth, espacio en disco y pantallas azules."),
        "wifi": ("Wi-Fi", "Arreglos para Wi-Fi que se corta, va lenta o conecta sin internet, en PCs con Windows 11 y routers de casa."),
        "microsoft-365": ("Microsoft 365", "Arreglos para Outlook, OneDrive, Teams, Word y Excel: sincronización, cámara, avisos y archivos perdidos."),
        "security": ("Seguridad", "Qué hacer con contraseñas filtradas, correos falsos y malware, con pasos que puedes seguir en orden."),
        "browser": ("Navegador", "Arreglos para Chrome y Edge: páginas lentas, ventanas emergentes y extensiones que rompen webs."),
        "mobile": ("Móvil", "Arreglos para Android y iPhone: almacenamiento lleno, batería que se gasta y WhatsApp que no envía."),
        "slow-pc": ("PC lento", "Acelera Windows 11: arranque lento, disco al 100 % y bloqueos cuando se acaba la memoria."),
        "hardware": ("Hardware", "Arreglos para dispositivos USB, discos externos y teclados o ratones inalámbricos que dejan de funcionar en Windows 11."),
    },
}


COOKIE = {
    "en": dict(text="We use cookies to count visits and to show ads. You can accept them or keep only what the site needs.",
               yes="Accept", no="Only necessary", more="Privacy and cookies"),
    "es": dict(text="Usamos cookies para contar visitas y mostrar anuncios. Puedes aceptarlas o dejar solo las necesarias.",
               yes="Aceptar", no="Solo necesarias", more="Privacidad y cookies"),
}


def lp(path, lang):
    """Language path: English is the canonical path, Spanish lives under /es/."""
    return path if lang == "en" else "/es" + path


def out_rel(path, lang):
    rel = path.lstrip("/")
    if rel == "" or rel.endswith("/"):
        rel += "index.html"
    return rel if lang == "en" else os.path.join("es", rel)


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[\[(.+?)\]\]", r"<kbd>\1</kbd>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)


def shot(line):
    name, alt = line.split(" | ")
    with open(os.path.join(OUT, "assets", "shots", name), "rb") as f:
        w, h = struct.unpack(">II", f.read(24)[16:])
    src = f"/assets/shots/{name}"
    return f'<figure><a href="{src}"><img src="{src}" width="{w}" height="{h}" loading="lazy" alt="{html.escape(alt)}"></a></figure>'


def body_html(text, lang):
    t = T[lang]
    pre, fixes, cur, open_list = [], [], None, None
    cur = pre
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
            cur.append(f'<div class="cmd"><pre tabindex="0"><code>{code}</code></pre><button type="button">{t["js"]["copy"]}</button></div>')
            i = end
        elif ln.startswith("=> "):
            close()
            title, time = ln[3:].split(" | ")
            cur = []
            fixes.append((title, time, cur))
        elif ln.startswith("== "):
            close()
            if fixes:
                cur = post
            cur.append(f"<h2>{inline(ln[3:])}</h2>")
        elif ln.startswith("~ "):
            close()
            cur.append(shot(ln[2:]))
        elif ln.startswith("| "):
            close()
            rows = []
            while i < len(lines) and lines[i].startswith("| "):
                rows.append([inline(c) for c in lines[i].strip("| ").split(" | ")])
                i += 1
            assert len({len(r) for r in rows}) == 1, f"uneven table: {ln}"
            head = "".join(f'<th scope="col">{c}</th>' for c in rows[0])
            rest = "".join(f'<tr><th scope="row">{r[0]}</th>{"".join(f"<td>{c}</td>" for c in r[1:])}</tr>' for r in rows[1:])
            cur.append(f'<div class="table" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{rest}</tbody></table></div>')
            continue
        elif ln[:2] in ("! ", "? "):
            close()
            css, label = ("warn", t["careful"]) if ln[0] == "!" else ("result", t["expect"])
            cur.append(f'<div class="{css}"><strong>{label}</strong><p>{inline(ln[2:])}</p></div>')
        elif ln.strip():
            close()
            cur.append(f"<p>{inline(ln)}</p>")
        i += 1
    close()
    return "\n".join(pre), [(a, b, "\n".join(c)) for a, b, c in fixes], None


post = []


def parse(text, lang):
    """Returns (intro, fixes, closing) as HTML strings."""
    global post
    post = []
    intro, fixes, _ = body_html(text, lang)
    return intro, fixes, "\n".join(post)


def load():
    guides = []
    for lang in LANGS:
        for path in sorted(glob.glob(os.path.join(SRC, lang, "guides-*.txt"))):
            with open(path, encoding="utf-8") as f:
                for block in f.read().split("@@ ")[1:]:
                    head, body = block.split("\n\n", 1)
                    first, *meta = head.split("\n")
                    g = {"lang": lang, "src": [], "checked": T[lang]["checked"]}
                    g["cat"], g["slug"] = first.strip().split("/")
                    for m in meta:
                        k, v = m.split(": ", 1)
                        g["src"].append(v.split("|")) if k == "src" else g.update({k: v})
                    g["pre"], g["fixes"], g["post"] = parse(body, lang)
                    guides.append(g)
    return guides


EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
ES_MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fmt_date(iso, lang):
    y, m, d = iso.split("-")
    if lang == "en":
        return f"{int(d)} {EN_MONTHS[int(m) - 1]} {y}"
    return f"{int(d)} de {ES_MONTHS[int(m) - 1]} de {y}"


def load_articles():
    """Articles live in _src/{lang}/articles.txt: "@@ slug", then title/desc/cover/date/src lines, a blank line, the body.
    "cover" describes assets/covers/<slug>.webp, which covers.py draws."""
    arts = []
    for lang in LANGS:
        with open(os.path.join(SRC, lang, "articles.txt"), encoding="utf-8") as f:
            for block in f.read().split("@@ ")[1:]:
                head, body = block.split("\n\n", 1)
                first, *meta = head.split("\n")
                a = {"lang": lang, "slug": first.strip(), "src": []}
                for m in meta:
                    k, v = m.split(": ", 1)
                    a["src"].append(v.split("|")) if k == "src" else a.update({k: v})
                a["pre"] = parse(body, lang)[0]
                arts.append(a)
    return arts


def actions(lang):
    js = T[lang]["js"]
    return f'<div class="actions"><button type="button" data-print>{js["print"]}</button><button type="button" data-share>{js["share"]}</button></div>'


def article_cards(lang, items):
    cards = "".join(
        f'<li><img src="/assets/covers/{a["slug"]}-s.webp" width="480" height="270" loading="lazy" alt=""><time datetime="{a["date"]}">{fmt_date(a["date"], lang)}</time>'
        f'<a href="{lp("/articles/" + a["slug"] + ".html", lang)}">{html.escape(a["title"])}</a>'
        f'<span>{html.escape(a["desc"])}</span></li>'
        for a in items)
    return f'<ul class="cards">{cards}</ul>'


def articles_index(lang, arts):
    t = T[lang]
    items = sorted([a for a in arts if a["lang"] == lang], key=lambda a: a["date"], reverse=True)
    return shell(lang, f"{t['articles_h1']} - {t['home']}", t["articles_desc"], "/articles/",
                 f"""<div class="wrap page"><p class="crumb"><a href="{lp('/', lang)}">{t['home']}</a> / {t['articles']}</p>
<h1>{t['articles_h1']}</h1><p class="lead">{t['articles_lead']}</p>
{article_cards(lang, items)}</div>""", "articles")


def json_ld(data):
    body = json.dumps({"@context": "https://schema.org", **data}, ensure_ascii=False).replace("<", "\\u003c")
    return f'\n<script type="application/ld+json">{body}</script>'


def crumbs_ld(lang, *trail):
    return json_ld({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n, "name": name, "item": BASE + lp(path, lang)}
        for n, (name, path) in enumerate(trail, 1)]})


def article(lang, a, items):
    t = T[lang]
    heads = []

    def number(m):
        heads.append(m[1])
        return f'<h2 id="s-{len(heads)}">{m[1]}</h2>'

    prose = re.sub(r"<h2>(.*?)</h2>", number, a["pre"])
    toc = "".join(f'<li><a href="#s-{n}">{h}</a></li>' for n, h in enumerate(heads, 1))
    minutes = max(1, round(len(re.sub(r"<[^>]+>", " ", prose).split()) / 200))
    path = f"/articles/{a['slug']}.html"
    src = "".join(f'<li><a href="{html.escape(u)}">{html.escape(ti)}</a></li>' for ti, u in a["src"])
    others = [x for x in items if x is not a][:2]
    more = f'<section class="related"><h2>{t["more_articles"]}</h2>{article_cards(lang, others)}</section>' if others else ""
    cover = f"/assets/covers/{a['slug']}.webp"
    ld = json_ld({"@type": "Article", "image": BASE + cover, "headline": a["title"], "description": a["desc"], "inLanguage": lang,
                  "datePublished": a["date"], "dateModified": a.get("updated", a["date"]),
                  "mainEntityOfPage": BASE + lp(path, lang),
                  "author": {"@type": "Organization", "name": NAME, "url": BASE + lp("/about.html", lang)},
                  "publisher": {"@type": "Organization", "name": NAME, "url": BASE}})
    ld += crumbs_ld(lang, (t["home"], "/"), (t["articles"], "/articles/"), (a["title"], path))
    updated = f'<div><dt>{t["updated"]}</dt><dd><time datetime="{a["updated"]}">{fmt_date(a["updated"], lang)}</time></dd></div>' if "updated" in a else ""
    return shell(lang, a["title"], a["desc"], path, f"""<div class="wrap guide">
<article>
<header><p class="crumb"><a href="{lp('/', lang)}">{t['home']}</a> / <a href="{lp('/articles/', lang)}">{t['articles']}</a></p>
<h1>{html.escape(a['title'])}</h1>
<dl class="facts"><div><dt>{t['published']}</dt><dd><time datetime="{a['date']}">{fmt_date(a['date'], lang)}</time></dd></div>{updated}<div><dt>{t['read']}</dt><dd>{t['minutes'].format(n=minutes)}</dd></div></dl>{actions(lang)}</header>
<img class="cover" src="{cover}" width="1200" height="675" fetchpriority="high" alt="{html.escape(a['cover'])}">
<nav class="toc" aria-labelledby="toc-t"><h2 id="toc-t">{t['in_article']}</h2><ul>{toc}</ul></nav>
<div class="prose">{prose}</div>
<aside class="proof"><h2>{t['sources_t']}</h2><ul>{src}</ul></aside>
{more}
</article></div>""", "articles", ld, image=cover)


PORT = ('<svg class="port" viewBox="0 0 44 36" aria-hidden="true"><rect class="port-frame" x="1" y="1" width="42" height="34" rx="3"/>'
        '<path class="port-hole" d="M8 8h28v14h-5v5h-4v4H17v-4h-4v-5H8z"/><path class="port-plug" d="M13 10h18v11h-3v5h-3v10h-6V26h-3v-5h-3z"/></svg>')


def shell(lang, title, desc, path, content, cat="", extra="", index=True, site_name=NAME, image=""):
    t = T[lang]
    cats = CATS[lang]
    nav = "".join(f'<a class="c-{k}" href="{lp("/" + k + "/", lang)}"{" aria-current=page" if k == cat else ""}>{v[0]}</a>'
                  for k, v in cats.items())
    nav += f'<a href="{lp("/articles/", lang)}"{" aria-current=page" if cat == "articles" else ""}>{t["articles"]}</a>'
    robots = "" if index else '\n<meta name="robots" content="noindex">'
    full = title if title.startswith(site_name) else f"{title} | {site_name}"
    canon = BASE + lp(path, lang)
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE + lp(path, l)}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{BASE + path}">'
    og_image = f'\n<meta property="og:image" content="{BASE + image}">\n<meta name="twitter:card" content="summary_large_image">' if image else ""
    switch = lp(path, "es" if lang == "en" else "en")
    body_cls = f' class="c-{cat}"' if cat else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc)}">{robots}
<link rel="canonical" href="{canon}">
{alts}
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:site_name" content="{NAME}">{og_image}
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/css/style.css?v={ASSET_V}">
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("consent","default",{{analytics_storage:"denied",ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied"}});</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-2QZTS3XVGK"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-2QZTS3XVGK");</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9251125759368621" crossorigin="anonymous"></script>
<script src="/assets/vendor/gsap.min.js" defer></script>
<script src="/assets/vendor/lenis.min.js" defer></script>
<script src="/assets/site.js?v={ASSET_V}" defer></script>{extra}
</head>
<body{body_cls}>
<a class="skip" href="#main">{t["skip"]}</a>
<header class="top"><div class="wrap">
<a class="logo" href="{lp('/', lang)}">{NAME}</a>
<nav aria-label="{t["topics"]}">{nav}</nav>
<div class="tools">
<button type="button" class="theme" id="theme" aria-label="Theme">Auto</button>
<a class="lang" href="{switch}" hreflang="{'es' if lang == 'en' else 'en'}" lang="{'es' if lang == 'en' else 'en'}">{t["switch"]}</a>
</div>
</div></header>
<main id="main">
{content}
</main>
<footer><div class="wrap">
<p>{t["footer"]}</p>
<nav aria-label="{t["about"]}"><a href="{lp('/about.html', lang)}">{t["about"]}</a><a href="{lp('/contact.html', lang)}">{t["contact"]}</a><a href="{lp('/privacy.html', lang)}">{t["privacy"]}</a><a href="{lp('/terms.html', lang)}">{t["terms"]}</a></nav>
</div></footer>
<div class="consent" id="consent" hidden role="dialog" aria-label="Cookies"><p>{COOKIE[lang]["text"]} <a href="{lp('/privacy.html', lang)}">{COOKIE[lang]["more"]}</a></p><div><button type="button" id="ck-no">{COOKIE[lang]["no"]}</button> <button type="button" id="ck-yes">{COOKIE[lang]["yes"]}</button></div></div>
<script id="i18n" type="application/json">{json.dumps(t["js"], ensure_ascii=False)}</script>
</body>
</html>
"""


def run_list(lang, items, long=False):
    out = []
    for g in items:
        words = html.escape(f"{g['short']} {g['title']} {g['words']} {g['cat']}")
        sub = f"<span>{html.escape(g['desc'])}</span>" if long else ""
        out.append(f'<li data-words="{words}"><a href="{lp("/" + g["cat"] + "/" + g["slug"] + ".html", lang)}">{html.escape(g["short"])}</a>{sub}</li>')
    return f'<ul class="run">{"".join(out)}</ul>'


def home(lang, guides, arts):
    t, cats = T[lang], CATS[lang]
    top = sorted([a for a in arts if a["lang"] == lang], key=lambda a: a["date"], reverse=True)[:3]
    cols = "".join(
        f'<section class="line c-{k}"><h2><a href="{lp("/" + k + "/", lang)}">{PORT}<span>{v[0]}</span></a></h2>'
        f'{run_list(lang, [g for g in guides if g["cat"] == k and g["lang"] == lang])}</section>'
        for k, v in cats.items())
    return shell(lang, t["home"], t["home_desc"], "/", f"""<div class="hero"><div class="hero-bg" aria-hidden="true"></div><div class="wrap">
<h1>{t["h1"]}</h1>
<p>{t["lead"]}</p>
<form role="search" id="find"><label for="q">{t["label"]}</label>
<input id="q" type="search" placeholder="{t["placeholder"]}" autocomplete="off"></form>
<p id="count" role="status"></p>
</div></div>
<div class="panel"><div class="wrap lines">{cols}</div></div>
<section class="latest"><div class="wrap"><h2>{t["latest"]}</h2>{article_cards(lang, top)}<p><a href="{lp("/articles/", lang)}">{t["all_articles"]}</a></p></div></section>""")


def category(lang, key, guides):
    name, desc = CATS[lang][key]
    t = T[lang]
    items = [g for g in guides if g["cat"] == key and g["lang"] == lang]
    return shell(lang, f"{name} - {t['home']}" if lang == "en" else f"{name} - {t['home']}", desc, f"/{key}/",
                 f"""<div class="wrap page"><p class="crumb"><a href="{lp('/', lang)}">{t['all']}</a> / {name}</p>
<h1>{name}</h1><p class="lead">{desc}</p>
{run_list(lang, items, True)}</div>""", key)


def guide(lang, g, guides):
    t, cats = T[lang], CATS[lang]
    path = f"/{g['cat']}/{g['slug']}.html"
    security = g["cat"] == "security"
    word = t["step"] if security else t["fix"]
    rule = t["step_rule"] if security else t["fix_rule"]
    toc_title = t["steps_t"] if security else t["fixes_t"]
    toc = "".join(f'<li><a href="#fix-{n}">{inline(ti)}</a> <span>{tm}</span></li>' for n, (ti, tm, _) in enumerate(g["fixes"], 1))
    fixes = "".join(
        f'<section class="fix" id="fix-{n}"><h2><span class="plug" aria-hidden="true">{n}</span><span class="sr">{word} {n}: </span>{inline(ti)}</h2>'
        f'<p class="time">{t["about_time"].format(t=tm)}</p>{body}</section>'
        for n, (ti, tm, body) in enumerate(g["fixes"], 1))
    related = run_list(lang, [x for x in guides if x["cat"] == g["cat"] and x["lang"] == lang and x is not g][:4])
    src = "".join(f'<li><a href="{html.escape(u)}">{html.escape(ti)}</a></li>' for ti, u in g["src"])
    ld = json_ld({"@type": "TechArticle", "headline": g["title"], "description": g["desc"], "inLanguage": lang,
                  "dateModified": UPDATED, "mainEntityOfPage": BASE + lp(path, lang),
                  "publisher": {"@type": "Organization", "name": NAME, "url": BASE}})
    ld += crumbs_ld(lang, (t["all"], "/"), (cats[g["cat"]][0], f"/{g['cat']}/"), (g["title"], path))
    return shell(lang, g["title"], g["desc"], path, f"""<div class="wrap guide">
<article>
<header><p class="crumb"><a href="{lp('/', lang)}">{t["all"]}</a> / <a href="{lp('/' + g['cat'] + '/', lang)}">{cats[g['cat']][0]}</a></p>
<h1>{html.escape(g['title'])}</h1>
<dl class="facts"><div><dt>{t["time"]}</dt><dd>{g['time']}</dd></div><div><dt>{t["admin"]}</dt><dd>{g['admin']}</dd></div><div><dt>{t["updated"]}</dt><dd><time datetime="{UPDATED}">{T[lang]["date"]}</time></dd></div></dl>{actions(lang)}</header>
<div class="prose">{g['pre']}</div>
<nav class="toc" aria-labelledby="toc-t"><h2 id="toc-t">{toc_title}</h2><ol>{toc}</ol><p>{rule}</p></nav>
<div class="fixes">{fixes}</div>
<div class="prose end">{g['post']}</div>
<aside class="proof"><h2>{t["proof"]}</h2><p>{inline(g['checked'])}</p><ul>{src}</ul>
<p>{t["tell"]} <a href="{ISSUES}">{t["tell_link"]}</a>.</p></aside>
<section class="related"><h2>{t["more"].format(c=cats[g['cat']][0])}</h2>{related}</section>
</article></div>""", g["cat"], ld)


PAGES = {
    "en": {
        "about": ("About", "What Tech Fix Desk is, how its guides and articles are written and checked, how we use sources, and how to report a mistake.", """
<p>Tech Fix Desk helps people fix everyday computer problems without technical knowledge. Each guide starts from what you see on the screen, puts the quickest and safest fix first, and tells you how to know whether it worked.</p>
<h2>How the guides are made</h2>
<ul><li>The steps are based on Microsoft's published instructions, which are linked at the end of each guide.</li>
<li>Each guide says what has been tried on a test PC and what has not.</li>
<li>Steps that delete something or are hard to undo carry a warning before you reach them.</li></ul>
<h2>How the articles are made</h2>
<ul><li>Articles explain news and decisions: what changed, whether it affects you, and what to do.</li>
<li>We look for the original source first, such as a law, a manufacturer's page or a public agency, and link it at the end.</li>
<li>When we rely on a news report, or when sources disagree, the text says so.</li>
<li>The cover pictures are our own drawings, made with code. They illustrate the topic and are not photos of a test.</li>
<li>Screenshots are our own. If we tried something, the article says what happened, even when it did not work.</li></ul>
<h2>Advertising and independence</h2>
<p>We plan to pay for the site with ads. No company pays us to appear in an article, and we do not earn a commission on products we mention.</p>
<h2>What we do not do</h2>
<p>We do not offer remote support, and we never call or email anyone about problems on their computer. If someone does that in our name, it is a scam.</p>
<h2>Corrections</h2>
<p>Windows changes often. If a step does not match your screen, <a href="contact.html">tell us</a> and we will correct the guide.</p>"""),
        "contact": ("Contact", "How to report an error in a guide or article, suggest a topic, or ask a question about Tech Fix Desk.", f"""
<p>To report an error, suggest a guide or ask a question, <a href="{ISSUES}">open an issue on our GitHub page</a>. You need a free GitHub account.</p>
<p>Include the name of the guide, the number of the fix, and what you see on your screen.</p>
<div class="warn"><strong>Careful</strong><p>Issues are public. Do not include passwords, product keys, email addresses or other personal details.</p></div>"""),
        "privacy": ("Privacy and cookies", "What data Tech Fix Desk handles, and how cookies and advertising work.", f"""
<p>Last updated: 27 December 2026</p>
<h2>What we collect</h2>
<p>We do not ask you to register, we have no contact forms, and we use Google Analytics to count visits. Google Analytics sets cookies to tell visitors apart. It does not record names or contact details. The search box on the home page works inside your browser and sends nothing. The language and theme buttons store your choice on your device only.</p>
<h2>Hosting</h2>
<p>The site is hosted on GitHub Pages. GitHub may record technical data such as your IP address to run and protect its service. See the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub privacy statement</a>.</p>
<h2>Advertising</h2>
<p>We plan to pay for this site with ads from Google AdSense. When ads are active:</p>
<ul><li>Third-party vendors, including Google, use cookies to serve ads based on your earlier visits to this and other websites.</li>
<li>You can turn off personalised ads in <a href="https://adssettings.google.com">Google Ads Settings</a>, or read <a href="https://policies.google.com/technologies/partner-sites">how Google uses this data</a>.</li>
<li>Visitors in the European Economic Area, the UK and Switzerland will be asked for consent before advertising cookies are used.</li></ul>
<h2>Links and messages</h2>
<p>Links to other websites follow the privacy rules of those sites. Messages you leave on our GitHub page are public and are handled by GitHub.</p>
<h2>Your rights</h2>
<p>Depending on where you live, you may have the right to see, correct or delete personal data about you. We hold none ourselves. For questions, use the <a href="contact.html">contact page</a>.</p>"""),
        "terms": ("Terms of use", "Conditions for using Tech Fix Desk: what the guides cover, their limits, and how you may link to and quote them.", f"""
<p>Last updated: 27 December 2026</p>
<h2>Use the guides with care</h2>
<p>The guides are general information. Computers differ, and a step that is right for most may not suit yours. Back up important files before you change system settings. On a computer that belongs to your employer or school, ask its IT department first.</p>
<h2>No guarantee</h2>
<p>We work to keep the guides correct, but we offer them as they are, without a guarantee that they will solve your problem. As far as the law allows, we are not responsible for loss that results from following them.</p>
<h2>Names and content</h2>
<p>Windows, Microsoft 365, Outlook, OneDrive and Teams are trademarks of Microsoft. Other names belong to their owners. You may link to and quote from our guides. Please do not republish them in full.</p>"""),
    },
    "es": {
        "about": ("Acerca de", "Qué es Tech Fix Desk, cómo se escriben y se comprueban sus guías y artículos, cómo usamos las fuentes y cómo avisar de un error.", """
<p>Tech Fix Desk ayuda a resolver problemas cotidianos del ordenador sin conocimientos técnicos. Cada guía parte de lo que ves en pantalla, pone primero el arreglo más rápido y seguro, y te dice cómo saber si ha funcionado.</p>
<h2>Cómo se hacen las guías</h2>
<ul><li>Los pasos se basan en las instrucciones publicadas por Microsoft, enlazadas al final de cada guía.</li>
<li>Cada guía indica qué se ha probado en un PC de prueba y qué no.</li>
<li>Los pasos que borran algo o son difíciles de deshacer llevan un aviso antes de llegar a ellos.</li></ul>
<h2>Cómo se hacen los artículos</h2>
<ul><li>Los artículos explican noticias y decisiones: qué ha cambiado, si te afecta y qué hacer.</li>
<li>Buscamos primero la fuente original, como una ley, la página del fabricante o un organismo público, y la enlazamos al final.</li>
<li>Si nos apoyamos en una noticia de prensa, o si las fuentes no coinciden, el texto lo dice.</li>
<li>Las portadas son dibujos propios, hechos con código. Ilustran el tema y no son fotos de una prueba.</li>
<li>Las capturas son nuestras. Si hemos probado algo, el artículo cuenta qué pasó, también cuando no salió bien.</li></ul>
<h2>Publicidad e independencia</h2>
<p>Pensamos financiar el sitio con anuncios. Ninguna empresa nos paga por aparecer en un artículo, y no cobramos comisión por los productos que mencionamos.</p>
<h2>Lo que no hacemos</h2>
<p>No ofrecemos soporte remoto ni llamamos ni escribimos a nadie por problemas en su ordenador. Si alguien lo hace en nuestro nombre, es una estafa.</p>
<h2>Correcciones</h2>
<p>Windows cambia a menudo. Si un paso no coincide con tu pantalla, <a href="contact.html">avísanos</a> y corregimos la guía.</p>"""),
        "contact": ("Contacto", "Cómo avisar de un error en una guía o un artículo, proponer un tema o hacer una pregunta a Tech Fix Desk.", f"""
<p>Para avisar de un error, proponer una guía o hacer una pregunta, <a href="{ISSUES}">abre una incidencia en nuestra página de GitHub</a>. Necesitas una cuenta gratuita de GitHub.</p>
<p>Indica el nombre de la guía, el número del arreglo y lo que ves en pantalla.</p>
<div class="warn"><strong>Cuidado</strong><p>Las incidencias son públicas. No incluyas contraseñas, claves de producto, correos ni otros datos personales.</p></div>"""),
        "privacy": ("Privacidad y cookies", "Qué datos gestiona Tech Fix Desk y cómo funcionan las cookies y la publicidad.", f"""
<p>Última actualización: 27 de diciembre de 2026</p>
<h2>Qué recogemos</h2>
<p>No te pedimos que te registres, no tenemos formularios de contacto y usamos Google Analytics para contar visitas. Google Analytics instala cookies para distinguir a los visitantes. No guarda nombres ni datos de contacto. El buscador de la portada funciona en tu navegador y no envía nada. Los botones de idioma y de tema guardan tu elección solo en tu dispositivo.</p>
<h2>Alojamiento</h2>
<p>El sitio está alojado en GitHub Pages. GitHub puede registrar datos técnicos, como tu dirección IP, para prestar y proteger su servicio. Consulta la <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">declaración de privacidad de GitHub</a>.</p>
<h2>Publicidad</h2>
<p>Pensamos financiar este sitio con anuncios de Google AdSense. Cuando los anuncios estén activos:</p>
<ul><li>Proveedores externos, entre ellos Google, usan cookies para mostrar anuncios según tus visitas anteriores a este y otros sitios.</li>
<li>Puedes desactivar los anuncios personalizados en <a href="https://adssettings.google.com">Configuración de anuncios de Google</a>, o leer <a href="https://policies.google.com/technologies/partner-sites">cómo usa Google estos datos</a>.</li>
<li>A los visitantes del Espacio Económico Europeo, el Reino Unido y Suiza se les pedirá su consentimiento antes de usar cookies publicitarias.</li></ul>
<h2>Enlaces y mensajes</h2>
<p>Los enlaces a otros sitios siguen las normas de privacidad de cada uno. Los mensajes que dejes en nuestra página de GitHub son públicos y los gestiona GitHub.</p>
<h2>Tus derechos</h2>
<p>Según dónde vivas, puedes tener derecho a ver, corregir o borrar tus datos personales. Nosotros no guardamos ninguno. Para cualquier duda, usa la <a href="contact.html">página de contacto</a>.</p>"""),
        "terms": ("Condiciones de uso", "Condiciones para usar Tech Fix Desk: qué cubren las guías, sus límites y cómo puedes enlazarlas y citarlas.", """
<p>Última actualización: 27 de diciembre de 2026</p>
<h2>Usa las guías con cuidado</h2>
<p>Las guías son información general. Los ordenadores son distintos, y un paso que sirve a la mayoría puede no servir al tuyo. Haz una copia de tus archivos importantes antes de cambiar ajustes del sistema. En un ordenador de la empresa o del centro de estudios, consulta primero con informática.</p>
<h2>Sin garantía</h2>
<p>Trabajamos para mantener las guías correctas, pero las ofrecemos tal cual, sin garantía de que resuelvan tu problema. En la medida en que lo permita la ley, no somos responsables de las pérdidas que resulten de seguirlas.</p>
<h2>Nombres y contenido</h2>
<p>Windows, Microsoft 365, Outlook, OneDrive y Teams son marcas de Microsoft. Los demás nombres pertenecen a sus titulares. Puedes enlazar a nuestras guías y citar fragmentos. No las republiques completas.</p>"""),
    },
}


def static(lang, key):
    title, desc, body = PAGES[lang][key]
    return shell(lang, title, desc, f"/{key}.html", f'<div class="wrap page prose"><h1>{title}</h1>{body}</div>')


def not_found(lang):
    t = T[lang]
    return shell(lang, t["notfound"], t["notfound"], "/404.html",
                 f'<div class="wrap page prose"><h1>{t["notfound"]}</h1><p>{t["notfound_p"]} <a href="{lp("/", lang)}">{t["home_link"]}</a>.</p></div>',
                 index=False)


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def check(guides):
    """Fails the build on broken links, leftovers or incomplete guides."""
    for g in guides:
        assert len(g["fixes"]) >= 4 and g["src"], g["slug"]
        assert all('class="result"' in f[2] for f in g["fixes"]), f"{g['slug']}: a fix has no expected result"
    pages = glob.glob(os.path.join(OUT, "**", "*.html"), recursive=True)
    for p in pages:
        with open(p, encoding="utf-8") as f:
            t = f.read()
        assert not re.search(r"\[(TU|tu-|DATE|ROLE)|\*\*|\[\[", t), f"leftover markup in {p}"
        ids = set(re.findall(r'id="([^"]+)"', t))
        for href in re.findall(r'(?:href|src)="([^"]+)"', t):
            if href.startswith("#"):
                assert href[1:] in ids, (p, href)
            elif href.startswith("/"):
                target = os.path.join(OUT, href.split("#")[0].split("?")[0].lstrip("/"))
                if target.endswith(os.sep) or os.path.isdir(target):
                    target = os.path.join(target, "index.html")
                assert os.path.exists(target), (p, href)
            elif not href.startswith(("http", "mailto")):
                rel = href.split("#")[0]
                target = os.path.join(os.path.dirname(p), rel)
                assert os.path.exists(target), (p, href)
    return len(pages)


def main():
    guides, arts = load(), load_articles()
    for lang in LANGS:
        base = "" if lang == "en" else "es"
        if lang == "es":
            shutil.rmtree(os.path.join(OUT, "es"), ignore_errors=True)
        for k in CATS[lang]:
            write(os.path.join(base, k, "index.html"), category(lang, k, guides))
        write(os.path.join(base, "index.html"), home(lang, guides, arts))
        items = sorted([a for a in arts if a["lang"] == lang], key=lambda a: a["date"], reverse=True)
        write(os.path.join(base, "articles", "index.html"), articles_index(lang, arts))
        for a in items:
            write(os.path.join(base, "articles", a["slug"] + ".html"), article(lang, a, items))
        for g in guides:
            if g["lang"] == lang:
                write(os.path.join(base, g["cat"], g["slug"] + ".html"), guide(lang, g, guides))
        for key in PAGES[lang]:
            write(os.path.join(base, key + ".html"), static(lang, key))
        write(os.path.join(base, "404.html"), not_found(lang))
    urls = []
    for lang in LANGS:
        mine = [a for a in arts if a["lang"] == lang]
        dated = [(f"/articles/{a['slug']}.html", a.get("updated", a["date"])) for a in mine]
        newest = max(d for _, d in dated)
        pages = [("/", newest), ("/articles/", newest)] + [(f"/{k}/", UPDATED) for k in CATS[lang]]
        pages += [(f"/{g['cat']}/{g['slug']}.html", UPDATED) for g in guides if g["lang"] == lang]
        pages += [(f"/{k}.html", PAGES_UPDATED) for k in PAGES[lang]] + dated
        urls += [(lp(p, lang), d) for p, d in pages]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    print(len(guides), "guides,", check(guides), "pages, links OK")


if __name__ == "__main__":
    main()
