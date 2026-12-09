#!/usr/bin/env python3
"""Gera o site estático em docs/ (PT na raiz, ES/EN/FR em subpastas).

Fotos: basta pôr ficheiros .jpg/.jpeg/.png/.webp na pasta fotos/ e voltar a gerar.
Todas entram em "Trabalhos realizados", por ordem do nome. São redimensionadas,
rodadas conforme o EXIF e gravadas sem metadados (sem GPS).
No GitHub isto corre sozinho (.github/workflows/build.yml) a cada envio.
"""
import os, sys, json, html, shutil
from urllib.parse import quote
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "site"))
from i18n import T
from legendas import legenda
from privacidade import P, ATUALIZADO

FOTOS = os.path.join(ROOT, "fotos")
DOCS = os.path.join(ROOT, "docs")
IMG_OUT = os.path.join(DOCS, "img", "w")
LANGS = ["pt", "es", "en", "fr"]
DOMAIN = "welderassembly.com"
SITE_URL = f"https://{DOMAIN}"

CONTACT = {
    "phone": "+351 969 803 764",
    "wa": "351969803764",
    "email": "contact@welderassembly.com",
}

# Fotos usadas nas zonas fixas (nome do ficheiro em fotos/). Se faltar, usa a 1.ª.
SLOTS = {
    "hero": "028.jpg",
    "svc": ["087.jpg", "037.jpg", "300.jpg", "464.jpg"],
    "about": "030.jpg",
}
VISIBLE = 12  # fotos mostradas antes de "Ver mais"
EXT = (".jpg", ".jpeg", ".png", ".webp")


def optimize(name):
    """Cria versão grande (1600px) e miniatura (640px) em docs/img/w/."""
    src = os.path.join(FOTOS, name)
    stem = os.path.splitext(name)[0]
    out = {"l": f"img/w/{stem}.jpg", "t": f"img/w/{stem}_t.jpg", "n": name}
    big, thumb = os.path.join(DOCS, out["l"]), os.path.join(DOCS, out["t"])
    if not (os.path.exists(big) and os.path.exists(thumb)
            and os.path.getmtime(big) >= os.path.getmtime(src)):
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        for path, px, q in ((big, 1600, 80), (thumb, 640, 74)):
            c = im.copy(); c.thumbnail((px, px), Image.LANCZOS)
            c.save(path, "JPEG", quality=q, optimize=True, progressive=True)
    with Image.open(thumb) as t:
        out["w"], out["h"] = t.size
    return out


def esc(s):
    return html.escape(s, quote=True)


def lang_url(l, slug=""):
    """Caminho a partir da raiz: /, /es/, /privacidade/, /es/privacidad/ ..."""
    base = "/" if l == "pt" else f"/{l}/"
    return base + (slug + "/" if slug else "")


def wa_link(lang):
    return f'https://wa.me/{CONTACT["wa"]}?text={quote(T[lang]["wa_text"])}'


ICONS = [
    # soldadura, serralharia, manutenção, coberturas
    '<path d="M4 20l6-6M9 9l6 6M14 4l6 6-5 5-6-6z"/><path d="M3 21l2-2"/><circle cx="18" cy="18" r="1"/><path d="M18 13v1M22 18h-1M21 21l-.7-.7"/>',
    '<path d="M3 21V9l9-6 9 6v12"/><path d="M3 9h18M8 21V13h8v8M8 13l8 8M16 13l-8 8"/>',
    '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
    '<path d="M2 12l10-8 10 8"/><path d="M5 10v10h14V10"/><path d="M9 20v-6h6v6"/>',
]
SEC_ICONS = [
    '<path d="M2 21V10l6 4V10l6 4V4h4l2 17z"/>',
    '<path d="M3 21h18M5 21V8l7-5 7 5v13"/><path d="M9 21v-6h6v6"/>',
    '<circle cx="12" cy="5" r="2"/><path d="M12 7v14M5 13a7 7 0 0 0 14 0M8 10h8"/>',
    '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
]


def svg(p, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'


def page(lang, photos, slot):
    t = T[lang]
    pre = "" if lang == "pt" else "../"
    url = SITE_URL + ("/" if lang == "pt" else f"/{lang}/")
    alts = "\n".join(
        f'<link rel="alternate" hreflang="{T[l]["html_lang"]}" href="{SITE_URL}{"/" if l=="pt" else "/"+l+"/"}">'
        for l in LANGS) + f'\n<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">'
    langsw = "".join(
        f'<a href="{pre}{"" if l=="pt" else l+"/"}" lang="{T[l]["html_lang"]}"'
        f'{" aria-current=\"true\"" if l==lang else ""}>{l.upper()}</a>' for l in LANGS)
    ids = ["servicos", "trabalhos", "setores", "empresa", "contacto"]
    nav = "".join(f'<a href="#{i}">{esc(n)}</a>' for i, n in zip(ids, t["nav"]))

    def img(p, cls="", sizes="100vw", eager=False):
        return (f'<img src="{pre}{p["l"]}" srcset="{pre}{p["t"]} 640w, {pre}{p["l"]} 1600w" sizes="{sizes}" '
                f'alt="" class="{cls}" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async">')

    svcs = "".join(
        f'<article class="svc">{img(slot["svc"][i], "svc-img", "(max-width:700px) 100vw, 25vw")}'
        f'<div class="svc-b">{svg(ICONS[i])}<h3>{esc(h)}</h3><p>{esc(p)}</p></div></article>'
        for i, (h, p) in enumerate(t["svc"]))
    why = "".join(f'<div class="why"><span class="num">0{i+1}</span><h3>{esc(h)}</h3><p>{esc(p)}</p></div>'
                  for i, (h, p) in enumerate(t["why"]))
    gal = "".join(
        f'<a class="g{" hide" if i >= VISIBLE else ""}" href="{pre}{p["l"]}" data-i="{i}">'
        f'<img src="{pre}{p["t"]}" width="{p["w"]}" height="{p["h"]}" alt="{esc(legenda(p["n"], lang))}" loading="lazy" decoding="async"></a>'
        for i, p in enumerate(photos))
    more = f'<button class="btn ghost" id="more">{esc(t["more"])} ({len(photos)-VISIBLE})</button>' if len(photos) > VISIBLE else ""
    secs = "".join(f'<div class="sec">{svg(SEC_ICONS[i])}<span>{esc(s)}</span></div>' for i, s in enumerate(t["sec"]))
    proc = "".join(f'<li><b>{i+1}</b><h3>{esc(h)}</h3><p>{esc(p)}</p></li>' for i, (h, p) in enumerate(t["proc"]))
    wa = wa_link(lang)
    priv = pre + lang_url(lang, t["priv_slug"]).lstrip("/")
    ld = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": "Welder Assembly",
          "url": SITE_URL, "email": CONTACT["email"], "telephone": CONTACT["phone"],
          "image": SITE_URL + "/" + slot["hero"]["l"], "description": t["desc"],
          "areaServed": ["PT", "ES", "FR", "BE", "NL", "DE", "LU", "CH"]}

    return f"""<!doctype html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(t['title'])}</title>
<meta name="description" content="{esc(t['desc'])}">
<link rel="canonical" href="{url}">
{alts}
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(t['title'])}">
<meta property="og:description" content="{esc(t['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}/{slot['hero']['l']}">
<meta name="theme-color" content="#0f1114">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{pre}fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pre}style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top" id="top">
  <div class="wrap bar">
    <a class="logo" href="{pre}{'' if lang=='pt' else lang+'/'}" aria-label="Welder Assembly">{LOGO}</a>
    <nav class="nav" id="nav">{nav}<a class="btn sm" href="#contacto">{esc(t['cta'])}</a></nav>
    <div class="langs">{langsw}</div>
    <button class="burger" id="burger" aria-label="Menu" aria-controls="nav" aria-expanded="false"><span></span><span></span><span></span></button>
  </div>
</header>

<main>
<section class="hero">
  {img(slot['hero'], 'hero-img', '100vw', True)}
  <div class="hero-shade"></div>
  <div class="wrap hero-in">
    <p class="kicker">{esc(t['hero_kicker'])}</p>
    <h1>{esc(t['hero_h1'])}</h1>
    <p class="lead">{esc(t['hero_p'])}</p>
    <div class="btns"><a class="btn" href="#contacto">{esc(t['cta'])}</a><a class="btn wa-btn" href="{wa}" target="_blank" rel="noopener">{WA_ICON}{esc(t['wa_btn'])}</a><a class="btn ghost" href="#trabalhos">{esc(t['hero_btn2'])}</a></div>
  </div>
</section>

<section id="servicos" class="band">
  <div class="wrap">
    <p class="kicker">{esc(t['svc_kicker'])}</p><h2>{esc(t['svc_h2'])}</h2>
    <div class="svcs">{svcs}</div>
  </div>
</section>

<section class="band dark2">
  <div class="wrap"><h2>{esc(t['why_h2'])}</h2><div class="whys">{why}</div></div>
</section>

<section id="trabalhos" class="band">
  <div class="wrap">
    <p class="kicker">{esc(t['work_kicker'])}</p><h2>{esc(t['work_h2'])}</h2>
    <p class="sub">{esc(t['work_p'])}</p>
    <div class="gal" id="gal">{gal}</div>
    <div class="center">{more}</div>
  </div>
</section>

<section id="setores" class="band dark2">
  <div class="wrap">
    <p class="kicker">{esc(t['sec_kicker'])}</p><h2>{esc(t['sec_h2'])}</h2>
    <div class="secs">{secs}</div>
    <h2 class="mt">{esc(t['proc_h2'])}</h2>
    <ol class="proc">{proc}</ol>
  </div>
</section>

<section id="empresa" class="band">
  <div class="wrap about">
    {img(slot['about'], 'about-img', '(max-width:800px) 100vw, 50vw')}
    <div><p class="kicker">{esc(t['about_kicker'])}</p><h2>{esc(t['about_h2'])}</h2><p class="sub">{esc(t['about_p'])}</p>
    <a class="btn" href="#contacto">{esc(t['cta'])}</a></div>
  </div>
</section>

<section id="contacto" class="band dark2">
  <div class="wrap contact">
    <div>
      <p class="kicker">{esc(t['contact_kicker'])}</p><h2>{esc(t['contact_h2'])}</h2><p class="sub">{esc(t['contact_p'])}</p>
      <ul class="cinfo">
        <li><a href="{wa}" target="_blank" rel="noopener"><b>{esc(t['whats'])}</b>{CONTACT['phone']}</a></li>
        <li><a href="tel:{CONTACT['phone'].replace(' ','')}"><b>{esc(t['phone'])}</b>{CONTACT['phone']}</a></li>
        <li><a href="mailto:{CONTACT['email']}"><b>{esc(t['email'])}</b>{CONTACT['email']}</a></li>
      </ul>
      <div class="team"><p class="kicker">{esc(t['team_h'])}</p>
        <div class="person"><img src="{pre}team/filipe-lima.jpg" width="213" height="266" alt="Filipe Lima" loading="lazy">
        <div><h3>Filipe Lima</h3><p>{esc(t['role_ops'])}</p></div></div>
        <div class="person"><img src="{pre}team/denis-wilson-melo.jpg" width="298" height="372" alt="Denis Wilson Melo" loading="lazy">
        <div><h3>Denis Wilson Melo</h3><p>{esc(t['role_adm'])}</p></div></div>
        <p class="team-note">{esc(t['team_p'])}</p>
      </div>
    </div>
    <form class="form" id="form" data-to="{CONTACT['email']}" data-wa="{CONTACT['wa']}" data-subject="{esc(t['mail_subject'])}"
      data-head="{esc(t['f_head'])}" data-ln="{esc(t['f_name'])}" data-le="{esc(t['f_email'])}" data-lp="{esc(t['f_phone'])}">
      <label>{esc(t['f_name'])}<input name="n" required autocomplete="name"></label>
      <label>{esc(t['f_email'])}<input name="e" type="email" required autocomplete="email"></label>
      <label>{esc(t['f_phone'])}<input name="p" type="tel" autocomplete="tel"></label>
      <label>{esc(t['f_msg'])}<textarea name="m" rows="5" required></textarea></label>
      <div class="btns"><button class="btn wa-btn" type="submit" name="via" value="wa">{WA_ICON}{esc(t['f_send_wa'])}</button>
      <button class="btn ghost" type="submit" name="via" value="mail">{esc(t['f_send_mail'])}</button></div>
      <p class="fnote">{esc(t['f_note'])} <a href="{priv}">{esc(t['priv'])}</a>.</p>
    </form>
  </div>
</section>
</main>

<footer class="foot">
  <div class="wrap fbar"><span class="logo">{LOGO}</span><span>{esc(t['footer'])}</span><span><a href="{priv}">{esc(t['priv'])}</a> · © <span id="y">2026</span> Welder Assembly · {DOMAIN}</span></div>
</footer>

<a class="wa" href="{wa}" target="_blank" rel="noopener" aria-label="WhatsApp">{WA_ICON}</a>

<div class="lb" id="lb" hidden role="dialog" aria-modal="true">
  <button class="lb-x" aria-label="{esc(t['close'])}">×</button>
  <button class="lb-p" aria-label="{esc(t['prev'])}">‹</button>
  <img alt="">
  <button class="lb-n" aria-label="{esc(t['next'])}">›</button>
</div>
<script src="{pre}main.js" defer></script>
</body>
</html>
"""


WA_ICON = '''<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .5l-.3.5-.4.5c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.7-.1l.9-1.1c.2-.3.4-.2.7-.1l2 1c.3.1.5.2.5.3.1.2.1.7-.1 1.2z"/></svg>'''

LOGO = ('<svg viewBox="0 0 220 40" class="logo-svg" role="img" aria-label="Welder Assembly">'
        '<path d="M4 6h8l5 20 6-20h6l6 20 5-20h8l-9 30h-7l-6-19-6 19h-7z" fill="var(--spark)"/>'
        '<text x="58" y="20" class="l1">WELDER</text><text x="58" y="36" class="l2">ASSEMBLY</text></svg>')


def privacy_page(lang):
    t, pp = T[lang], P[lang]
    pre = "../" if lang == "pt" else "../../"
    url = SITE_URL + lang_url(lang, t["priv_slug"])
    home = pre + lang_url(lang).lstrip("/")
    alts = "\n".join(f'<link rel="alternate" hreflang="{T[l]["html_lang"]}" href="{SITE_URL}{lang_url(l, T[l]["priv_slug"])}">'
                     for l in LANGS)
    langsw = "".join(
        f'<a href="{pre}{lang_url(l, T[l]["priv_slug"]).lstrip("/")}" lang="{T[l]["html_lang"]}"'
        f'{" aria-current=\"true\"" if l==lang else ""}>{l.upper()}</a>' for l in LANGS)
    fill = lambda x: esc(x.format(email=CONTACT["email"], phone=CONTACT["phone"]))
    body = "".join(f"<h2>{esc(h)}</h2>" + "".join(f"<p>{fill(x)}</p>" for x in ps) for h, ps in pp["s"])
    title = f"{t['priv']} | Welder Assembly"
    return f"""<!doctype html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(pp['intro'][:155])}">
<link rel="canonical" href="{url}">
{alts}
<meta name="theme-color" content="#0f1114">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{pre}fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pre}style.css">
</head>
<body>
<header class="top solid">
  <div class="wrap bar lbar">
    <a class="logo" href="{home}" aria-label="Welder Assembly">{LOGO}</a>
    <div class="langs">{langsw}</div>
    <a class="btn sm ghost" href="{home}">{esc(t['back'])}</a>
  </div>
</header>
<main class="wrap legal">
  <h1>{esc(t['priv'])}</h1>
  <p class="upd">{esc(pp['upd'])}: {esc(ATUALIZADO[lang])}</p>
  <p class="lead">{esc(pp['intro'])}</p>
  {body}
</main>
<footer class="foot">
  <div class="wrap fbar"><span class="logo">{LOGO}</span><span>{esc(t['footer'])}</span><span>© 2026 Welder Assembly · {DOMAIN}</span></div>
</footer>
<a class="wa" href="{wa_link(lang)}" target="_blank" rel="noopener" aria-label="WhatsApp">{WA_ICON}</a>
</body>
</html>
"""


def main():
    os.makedirs(IMG_OUT, exist_ok=True)
    names = sorted(f for f in os.listdir(FOTOS) if f.lower().endswith(EXT)) if os.path.isdir(FOTOS) else []
    if not names:
        print("Sem fotos em fotos/ - nada a gerar"); return
    photos = {n: optimize(n) for n in names}
    # remove imagens geradas de fotos que já não existem
    keep = {os.path.basename(p[k]) for p in photos.values() for k in ("l", "t")}
    for f in os.listdir(IMG_OUT):
        if f not in keep:
            os.remove(os.path.join(IMG_OUT, f))
    first = photos[names[0]]
    get = lambda n: photos.get(n, first)
    slot = {"hero": get(SLOTS["hero"]), "svc": [get(n) for n in SLOTS["svc"]], "about": get(SLOTS["about"])}
    gallery = [photos[n] for n in names]
    for lang in LANGS:
        d = DOCS if lang == "pt" else os.path.join(DOCS, lang)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(page(lang, gallery, slot))
        pd = os.path.join(d, T[lang]["priv_slug"])
        os.makedirs(pd, exist_ok=True)
        with open(os.path.join(pd, "index.html"), "w", encoding="utf-8") as f:
            f.write(privacy_page(lang))
    for sub in ("team", "fonts"):
        shutil.copytree(os.path.join(ROOT, "site", sub), os.path.join(DOCS, sub), dirs_exist_ok=True)
    for f in ("style.css", "main.js", "favicon.svg"):
        shutil.copy(os.path.join(ROOT, "site", f), os.path.join(DOCS, f))
    with open(os.path.join(DOCS, "CNAME"), "w") as f:
        f.write(DOMAIN + "\n")
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    urls = "".join(f"<url><loc>{SITE_URL}{lang_url(l, slug)}</loc></url>"
                   for l in LANGS for slug in ("", T[l]["priv_slug"]))
    with open(os.path.join(DOCS, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    with open(os.path.join(DOCS, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"OK: {len(names)} fotos, {len(LANGS)} línguas -> docs/")


if __name__ == "__main__":
    main()
