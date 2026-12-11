#!/usr/bin/env python3
"""Gera o site da Little Lotus em dist/.

Conteúdo editável:
  content/equipa.json      -> secção Equipa (lista vazia = secção escondida)
  static/assets/equipa/    -> fotografias da equipa
  admin/                   -> painel de edição (Sveltia CMS), em /admin/
  content/posts/*.md       -> artigos do blog (cabeçalho entre --- e ---)

Uso:  python3 build.py            (versão para publicar)
      python3 build.py --preview  (mostra a Equipa com cartões de exemplo)
"""
import json, re, shutil, sys, html
from datetime import date, datetime
import yaml
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
SITE = "https://babyspa-littlelotus.com"
WA = "https://wa.me/351934296636?text=Ol%C3%A1!%20Gostaria%20de%20fazer%20uma%20marca%C3%A7%C3%A3o."
PREVIEW = "--preview" in sys.argv
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]

def esc(t): return html.escape(str(t), quote=True)
def data_pt(d): return f"{d.day} de {MESES[d.month-1]} de {d.year}"

# ---------- conteúdo ----------
def load_team():
    f = ROOT / "content" / "equipa.json"
    data = json.loads(f.read_text("utf-8")) if f.exists() else []
    team = data.get("pessoas", []) if isinstance(data, dict) else data
    team = [t for t in team if t.get("nome")]
    if not team and PREVIEW:
        team = [{"nome": "Nome da profissional", "funcao": "Baby spa e massagem infantil",
                 "texto": "Exemplo: duas ou três frases sobre a formação e a forma de trabalhar.",
                 "exemplo": True},
                {"nome": "Nome da osteopata", "funcao": "Osteopatia pediátrica e adultos",
                 "texto": "Exemplo: formação, cédula profissional e áreas de trabalho.",
                 "exemplo": True}]
    return team

def load_posts():
    posts = []
    for f in sorted((ROOT / "content" / "posts").glob("*.md")):
        raw = f.read_text("utf-8").replace("\r\n", "\n")
        m = re.match(r"^---\n(.*?)\n---\n?(.*)$", raw, re.S)
        if not m:
            print("Aviso: sem cabeçalho, ignorado:", f.name); continue
        meta = yaml.safe_load(m.group(1)) or {}
        meta = {k: v for k, v in meta.items() if v is not None}
        rasc = meta.get("rascunho", False)
        if rasc is True or str(rasc).lower() in ("sim", "yes", "true"):
            continue
        meta["titulo"] = str(meta["titulo"]).strip()
        meta["descricao"] = str(meta.get("descricao", "")).strip()
        meta["slug"] = str(meta.get("slug") or f.stem).strip()
        d = meta["data"]
        if isinstance(d, datetime): d = d.date()
        elif not isinstance(d, date): d = date.fromisoformat(str(d)[:10])
        meta["data"] = d
        meta["html"] = markdown.markdown(m.group(2), extensions=["extra", "sane_lists"])
        words = len(re.sub(r"<[^>]+>", " ", meta["html"]).split())
        meta["leitura"] = max(1, round(words / 200))
        posts.append(meta)
    return sorted(posts, key=lambda p: p["data"], reverse=True)

TEAM, POSTS = load_team(), load_posts()

# ---------- partes comuns ----------
def head(title, desc, url, extra="", og_type="website", image="/assets/sala-baby-spa.jpg"):
    return f"""<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="pt_PT">
<meta property="og:site_name" content="Little Lotus">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{SITE}{image}">
<link rel="icon" href="/assets/logo.jpg">
<link rel="alternate" type="application/rss+xml" title="Blog Little Lotus" href="/blog/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Quicksand:wght@400;500;600;700&family=Caveat:wght@600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
{extra}
</head>
<body>
"""

def header(home):
    p = "" if home else "/"
    links = [("Serviços", f"{p}#servicos"), ("Baby spa", f"{p}#baby-spa")]
    if TEAM: links.append(("Equipa", f"{p}#equipa"))
    links += [("Marcações", f"{p}#marcacoes"), ("Blog", "/blog/"), ("Contactos", f"{p}#contactos")]
    nav = "\n      ".join(f'<a href="{h}">{t}</a>' for t, h in links)
    return f"""<header class="top">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Little Lotus — início"><img src="/assets/logo-wide.jpg" alt="Little Lotus, Baby Spa &amp; Cuidados Integrativos" width="421" height="215"></a>
    <a class="btn call" href="{WA}" target="_blank" rel="noopener">Marcar</a>
    <nav class="nav" aria-label="Principal">
      {nav}
      <a class="btn" href="{WA}" target="_blank" rel="noopener">Marcar</a>
    </nav>
  </div>
</header>
"""

FOOTER = """<footer class="foot">
  <div class="wrap">
    <p class="script">Maternar é a nossa inspiração</p>
    <nav aria-label="Rodapé"><a href="/#servicos">Serviços</a><a href="/#marcacoes">Marcações</a><a href="/blog/">Blog</a><a href="/#contactos">Contactos</a><a href="https://www.instagram.com/littlelotus.babyspa/" target="_blank" rel="noopener">Instagram</a></nav>
    <p>Little Lotus · Baby Spa &amp; Cuidados Integrativos · Rua Estrada Nacional 209, 3780, 4580-439 Lordelo, Paredes · 934 296 636<br>© <span id="yr">2026</span> Little Lotus. Todos os direitos reservados.</p>
  </div>
</footer>
<script>{const y=document.getElementById('yr');if(y)y.textContent=new Date().getFullYear();}</script>
</body>
</html>
"""

BUSINESS = {"@type": "HealthAndBeautyBusiness", "@id": f"{SITE}/#negocio",
            "name": "Little Lotus — Baby Spa & Cuidados Integrativos", "url": f"{SITE}/",
            "image": f"{SITE}/assets/sala-baby-spa.jpg", "logo": f"{SITE}/assets/logo.jpg",
            "telephone": "+351934296636",
            "address": {"@type": "PostalAddress", "streetAddress": "Rua Estrada Nacional 209, 3780",
                        "postalCode": "4580-439", "addressLocality": "Lordelo",
                        "addressRegion": "Paredes", "addressCountry": "PT"},
            "areaServed": ["Lordelo", "Paredes"],
            "sameAs": ["https://www.instagram.com/littlelotus.babyspa/"]}

def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"

# ---------- secções da página inicial ----------
TEAM_CSS = """<style>
.team .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:28px;margin-top:40px}
.person{background:var(--soft);border-radius:28px;padding:28px;text-align:center}
.person .ph{width:150px;height:150px;margin:0 auto 18px;border-radius:50%;background:var(--mist);border:6px solid #fff;box-shadow:0 0 0 2px var(--sky);overflow:hidden;display:grid;place-items:center;color:var(--pet);font-size:44px;font-weight:700}
.person .ph img{width:100%;height:100%;object-fit:cover}
.person h3{font-size:21px}
.person .role{color:var(--pet);font-weight:600;font-size:15px;margin:6px 0 12px}
.person p{color:var(--muted);font-size:15px}
.person .tag{display:inline-block;margin-top:14px;font-size:13px;color:var(--muted);background:#fff;border-radius:99px;padding:4px 12px}
</style>"""

def team_section():
    if not TEAM: return ""
    cards = []
    for t in TEAM:
        ini = "".join(w[0] for w in t["nome"].split()[:2]).upper()
        foto = str(t.get("foto") or "")
        src = foto if foto.startswith("/") else f"/assets/equipa/{foto}"
        ph = (f'<img src="{esc(src)}" alt="{esc(t["nome"])}" loading="lazy">'
              if foto else f'<span aria-hidden="true">{esc(ini)}</span>')
        tag = '<span class="tag">Exemplo — por preencher</span>' if t.get("exemplo") else ""
        cards.append(f"""<article class="person"><div class="ph">{ph}</div><h3>{esc(t["nome"])}</h3>
        <p class="role">{esc(t["funcao"])}</p><p>{esc(t.get("texto",""))}</p>{tag}</article>""")
    return f"""{TEAM_CSS}
<section class="band team" id="equipa" aria-labelledby="t-team">
  <div class="wrap">
    <h2 id="t-team">A equipa</h2>
    <p class="lead" style="margin-top:14px">As profissionais que acompanham cada bebé, cada família e cada adulto que nos visita.</p>
    <div class="grid">
      {"".join(cards)}
    </div>
  </div>
</section>
"""

CARDS_CSS = """<style>
.posts{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:24px;margin-top:36px}
.post{display:flex;flex-direction:column;background:#fff;border-radius:24px;padding:26px;box-shadow:0 0 0 1px var(--mist);text-decoration:none;color:var(--ink);transition:transform .2s,box-shadow .2s}
.post:hover{transform:translateY(-3px);box-shadow:0 0 0 2px var(--sky)}
.post .meta{font-size:14px;color:var(--muted);margin-bottom:10px}
.post h3{font-size:21px;margin-bottom:10px}
.post p{color:var(--muted);font-size:15px;flex:1}
.post .more{margin-top:16px;font-weight:700;color:var(--pet)}
.empty{margin-top:32px;color:var(--muted)}
</style>"""

def post_card(p):
    return f"""<a class="post" href="/blog/{esc(p['slug'])}/">
  <span class="meta"><time datetime="{p['data'].isoformat()}">{data_pt(p['data'])}</time> · {p['leitura']} min de leitura</span>
  <h3>{esc(p['titulo'])}</h3><p>{esc(p['descricao'])}</p><span class="more">Ler artigo →</span></a>"""

def blog_teaser():
    if not POSTS: return ""
    return f"""{CARDS_CSS}
<section class="band" id="blog" aria-labelledby="t-blog" style="padding-top:0">
  <div class="wrap">
    <h2 id="t-blog">Do nosso blog</h2>
    <div class="posts">{"".join(post_card(p) for p in POSTS[:3])}</div>
    <p style="margin-top:28px"><a class="btn ghost" href="/blog/">Ver todos os artigos</a></p>
  </div>
</section>
"""

# ---------- páginas ----------
def build_home():
    main = (ROOT / "src" / "home-main.html").read_text("utf-8")
    main = main.replace("<!--TEAM-->", team_section()).replace("<!--BLOG-->", blog_teaser())
    main = main.replace('src="assets/', 'src="/assets/')
    ld = jsonld({"@context": "https://schema.org", **BUSINESS})
    page = head("Little Lotus · Baby Spa em Lordelo, Paredes",
                "Baby spa e cuidados integrativos em Lordelo, Paredes. Hidroterapia e massagem infantil, osteopatia, consulta de amamentação, terapia ocupacional, massagem e depilação a laser. Atendimento por marcação.",
                "/", ld) + header(True) + main + "\n" + FOOTER
    (DIST / "index.html").write_text(page, "utf-8")

ART_CSS = """<style>
.crumbs{font-size:14px;color:var(--muted);margin-bottom:18px}.crumbs a{color:var(--muted)}
.art{max-width:720px;margin:0 auto}
.art header h1{font-size:clamp(32px,4.4vw,46px);margin-bottom:16px}
.art .meta{color:var(--muted);font-size:15px;margin-bottom:8px}
.prose{font-size:18px;line-height:1.75;margin-top:36px}
.prose h2{font-size:28px;margin:44px 0 14px}.prose h3{font-size:21px;margin:30px 0 10px}
.prose p,.prose ul,.prose ol{margin:0 0 18px}.prose li{margin-bottom:8px}
.prose strong{color:var(--pet)}
.prose blockquote{margin:28px 0;padding:18px 24px;background:var(--soft);border-radius:18px;color:var(--pet)}
.prose img{max-width:100%;height:auto;border-radius:20px}
.cta{margin-top:48px;background:var(--pet);color:#fff;border-radius:28px;padding:32px;display:flex;flex-wrap:wrap;gap:18px 28px;align-items:center;justify-content:space-between}
.cta h2{color:#fff;font-size:26px}.cta p{color:var(--mist)}
.cta .btn{background:#fff;color:var(--pet)}.cta .btn:hover{background:var(--mist)}
.more-posts{max-width:1180px;margin:0 auto}
.cover{display:block;width:100%;height:auto;max-height:520px;object-fit:cover;border-radius:28px;margin-top:32px}
</style>"""

def build_post(p, others):
    url = f"/blog/{p['slug']}/"
    ld = jsonld({"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "headline": p["titulo"], "description": p["descricao"],
         "datePublished": p["data"].isoformat(), "dateModified": p.get("atualizado", p["data"].isoformat()),
         "inLanguage": "pt-PT", "mainEntityOfPage": f"{SITE}{url}",
         "image": f"{SITE}{p.get('imagem') or '/assets/sala-baby-spa.jpg'}",
         "author": {"@type": "Organization", "name": p.get("autor", "Equipa Little Lotus")},
         "publisher": {"@id": f"{SITE}/#negocio"}},
        BUSINESS,
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"},
            {"@type": "ListItem", "position": 3, "name": p["titulo"], "item": f"{SITE}{url}"}]}]})
    rel = "".join(post_card(o) for o in others[:3])
    rel_html = f"""{CARDS_CSS}<section class="band" style="padding-top:0"><div class="wrap more-posts"><h2 style="font-size:28px">Outros artigos</h2><div class="posts">{rel}</div></div></section>""" if others else ""
    body = f"""{ART_CSS}
<main class="band">
  <div class="wrap">
    <article class="art">
      <nav class="crumbs" aria-label="Caminho"><a href="/">Início</a> › <a href="/blog/">Blog</a></nav>
      <header>
        <h1>{esc(p['titulo'])}</h1>
        <p class="meta">{esc(p.get('autor','Equipa Little Lotus'))} · <time datetime="{p['data'].isoformat()}">{data_pt(p['data'])}</time> · {p['leitura']} min de leitura</p>
        <p class="lead">{esc(p['descricao'])}</p>
      </header>
      {f'<img class="cover" src="{esc(p["imagem"])}" alt="{esc(p.get("imagem_alt") or p["titulo"])}">' if p.get("imagem") else ""}
      <div class="prose">{p['html']}</div>
      <aside class="cta"><div><h2>Quer marcar?</h2><p>Atendimento por marcação, em Lordelo, Paredes.</p></div>
        <a class="btn" href="{WA}" target="_blank" rel="noopener">Marcar pelo WhatsApp</a></aside>
    </article>
  </div>
</main>
{rel_html}
"""
    out = DIST / "blog" / p["slug"]; out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(
        head(f"{p['titulo']} · Little Lotus", p["descricao"], url, ld, "article", p.get("imagem") or "/assets/sala-baby-spa.jpg") + header(False) + body + FOOTER, "utf-8")

def build_blog_index():
    lst = "".join(post_card(p) for p in POSTS) or '<p class="empty">Em breve, os primeiros artigos.</p>'
    body = f"""{CARDS_CSS}
<main class="band">
  <div class="wrap">
    <h1 style="font-size:clamp(34px,4.6vw,50px)">Blog</h1>
    <p class="lead" style="margin-top:14px">Artigos e novidades da Little Lotus sobre cuidados a bebés, famílias e adultos, em Lordelo e Paredes.</p>
    <div class="posts">{lst}</div>
  </div>
</main>
"""
    ld = jsonld({"@context": "https://schema.org", "@type": "Blog", "name": "Blog Little Lotus",
                 "url": f"{SITE}/blog/", "inLanguage": "pt-PT", "publisher": BUSINESS})
    out = DIST / "blog"; out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(
        head("Blog · Little Lotus, Baby Spa em Lordelo, Paredes",
             "Artigos da Little Lotus sobre baby spa, cuidados a bebés e famílias e bem-estar dos adultos, em Lordelo e Paredes.",
             "/blog/", ld) + header(False) + body + FOOTER, "utf-8")

def build_feeds():
    urls = [("/", None), ("/blog/", POSTS[0]["data"] if POSTS else None)] + \
           [(f"/blog/{p['slug']}/", p["data"]) for p in POSTS]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        sm.append(f"  <url><loc>{SITE}{u}</loc>" + (f"<lastmod>{d.isoformat()}</lastmod>" if d else "") + "</url>")
    sm.append("</urlset>")
    (DIST / "sitemap.xml").write_text("\n".join(sm) + "\n", "utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {SITE}/sitemap.xml\n", "utf-8")
    items = "".join(f"""<item><title>{esc(p['titulo'])}</title><link>{SITE}/blog/{p['slug']}/</link><guid>{SITE}/blog/{p['slug']}/</guid><pubDate>{p['data'].strftime('%a, %d %b %Y')} 09:00:00 +0000</pubDate><description>{esc(p['descricao'])}</description></item>""" for p in POSTS)
    (DIST / "blog" / "feed.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Blog Little Lotus</title><link>{SITE}/blog/</link><description>Artigos da Little Lotus</description><language>pt-PT</language>{items}</channel></rss>""", "utf-8")

def main():
    if DIST.exists(): shutil.rmtree(DIST)
    shutil.copytree(ROOT / "static", DIST)
    shutil.copy(ROOT / "src" / "base.css", DIST / "assets" / "site.css")
    if (ROOT / "admin").exists(): shutil.copytree(ROOT / "admin", DIST / "admin")
    build_home(); build_blog_index()
    for i, p in enumerate(POSTS): build_post(p, POSTS[:i] + POSTS[i+1:])
    build_feeds()
    print(f"OK: {len(TEAM)} pessoas na equipa, {len(POSTS)} artigos -> {DIST}")

main()
