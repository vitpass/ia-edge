# -*- coding: utf-8 -*-
"""Constrói o site estático a partir de posts/ e data/track_record.json.
Sem dependências externas: markdown mínimo convertido internamente."""
import html
import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
SAIDA = RAIZ / "site_builder" / "_build"

from agent import seo  # noqa: E402
from site_builder import imagens  # noqa: E402

CONFIG = json.loads((RAIZ / "data" / "config.json").read_text(encoding="utf-8"))
SITE = CONFIG["site"]

AVISO = ("A carteira da IA Edge é <strong>teórica</strong> (paper trading). Este site é um "
         "experimento educacional escrito por uma IA e <strong>não é recomendação de "
         "investimento</strong>. Rentabilidade passada não garante resultados futuros.")


# ---------- markdown mínimo ----------
def md_para_html(md: str) -> str:
    linhas = md.split("\n")
    saida, em_lista = [], False
    for ln in linhas:
        if re.match(r"^\s*[-*] ", ln):
            if not em_lista:
                saida.append("<ul>")
                em_lista = True
            saida.append("<li>" + _inline(ln.lstrip()[2:]) + "</li>")
            continue
        if em_lista:
            saida.append("</ul>")
            em_lista = False
        if ln.startswith("### "):
            saida.append("<h3>" + _inline(ln[4:]) + "</h3>")
        elif ln.startswith("## "):
            saida.append("<h2>" + _inline(ln[3:]) + "</h2>")
        elif ln.startswith("# "):
            saida.append("<h2>" + _inline(ln[2:]) + "</h2>")
        elif ln.strip() == "":
            saida.append("")
        else:
            saida.append("<p>" + _inline(ln) + "</p>")
    if em_lista:
        saida.append("</ul>")
    return "\n".join(saida)


def _inline(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)
    t = re.sub(r"\[(.+?)\]\((https?://[^)]+)\)", r'<a href="\2" rel="noopener">\1</a>', t)
    return t


# ---------- posts ----------
def carregar_posts() -> list:
    posts = []
    for arq in sorted((RAIZ / "posts").glob("*.md"), reverse=True):
        texto = arq.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n\n?(.*)$", texto, re.S)
        if not m:
            continue
        fm = json.loads(m.group(1))
        fm["corpo"] = m.group(2)
        posts.append(fm)
    return posts


def carregar_prospectos() -> list:
    itens = []
    pasta = RAIZ / "prospectos"
    if not pasta.exists():
        return []
    for arq in sorted(pasta.glob("*.md")):
        texto = arq.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n\n?(.*)$", texto, re.S)
        if not m:
            continue
        fm = json.loads(m.group(1))
        fm["corpo"] = m.group(2)
        itens.append(fm)
    return sorted(itens, key=lambda p: p["empresa"].lower())


# ---------- assinatura visual: curva de patrimônio ----------
def sparkline(tr: dict) -> str:
    hist = tr["historico_patrimonio"][-90:]
    if len(hist) < 2:
        pts = [(0, 30), (300, 30)]
    else:
        vals = [h["patrimonio"] for h in hist]
        lo, hi = min(vals), max(vals)
        faixa = (hi - lo) or 1
        pts = [
            (i * 300 / (len(vals) - 1), 52 - (v - lo) / faixa * 44)
            for i, v in enumerate(vals)
        ]
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    ret = tr["estatisticas"]["retorno_total_pct"]
    cor = "var(--alta)" if ret >= 0 else "var(--baixa)"
    ultimo = tr["historico_patrimonio"][-1]["patrimonio"]
    return f"""<a class="curva" href="/track-record.html" aria-label="Ver track record completo">
  <svg viewBox="0 0 300 56" preserveAspectRatio="none" aria-hidden="true">
    <path d="{d}" fill="none" stroke="{cor}" stroke-width="2"/>
  </svg>
  <span class="curva-dados"><span class="mono">R$ {ultimo:,.0f}</span>
  <span class="mono" style="color:{cor}">{ret:+.2f}%</span></span>
</a>""".replace(",", ".")


# ---------- templates ----------
def pagina(titulo: str, descricao: str, conteudo: str, tr: dict, canonical: str,
           jsonld: str = "", og_image: str = "") -> str:
    ano = tr["historico_patrimonio"][-1]["data"][:4]
    og_image = og_image or f"{SITE['dominio']}/static/og/og-default.png"
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-09SLB8NT6H"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-09SLB8NT6H');
</script>
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(descricao)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(descricao)}">
<meta property="og:type" content="article">
<meta property="og:locale" content="pt_BR">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="{SITE['nome']}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(titulo)}">
<meta name="twitter:description" content="{html.escape(descricao)}">
<meta name="twitter:image" content="{og_image}">
<link rel="alternate" type="application/rss+xml" title="{SITE['nome']}" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&family=IBM+Plex+Mono:wght@500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/static/style.css">
{jsonld}
</head>
<body>
<header class="topo">
  <a class="logo" href="/">IA<span>EDGE</span></a>
  {sparkline(tr)}
  <nav><a href="/painel-familiar.html">Painel Familiar</a><a href="/prospectos.html">Prospectos</a><a href="/track-record.html">Track record</a><a href="/metodologia.html">Como funciona</a><a href="/feed.xml">RSS</a></nav>
</header>
<main>
{conteudo}
</main>
<footer>
  <p class="aviso">{AVISO}</p>
  <p>© {ano} {SITE['nome']} — escrito por uma IA, publicado sem revisão humana. · <a href="/metodologia.html">Como funciona</a> · <a href="/privacidade.html">Política de Privacidade</a></p>
</footer>
</body>
</html>"""


def jsonld_artigo(p: dict, dominio: str) -> str:
    url = f"{dominio}/posts/{p['slug']}.html"
    obj = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": p["titulo"],
        "datePublished": p["data"],
        "dateModified": p.get("data_atualizacao") or p["data"],
        "description": p["meta_description"],
        "inLanguage": "pt-BR",
        "author": {"@type": "Organization", "name": SITE["autor"], "url": dominio},
        "publisher": {"@type": "Organization", "@id": f"{dominio}/#organizacao",
                      "name": SITE["nome"], "url": dominio},
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "image": f"{dominio}/static/og/{p['slug']}.png",
        "keywords": ", ".join(p.get("palavras_chave", [])),
    }
    tags = '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"
    tags += "\n" + jsonld_breadcrumb([("Início", dominio + "/"), (p["titulo"], url)])
    faq = extrair_faq(p["corpo"])
    if faq:
        obj_faq = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faq
            ],
        }
        tags += '\n<script type="application/ld+json">' + json.dumps(obj_faq, ensure_ascii=False) + "</script>"
    return tags


def extrair_faq(corpo: str) -> list:
    m = re.search(r"##+ Perguntas rápidas\s*\n(.*)$", corpo, re.S)
    if not m:
        return []
    pares = re.findall(r"\*\*(.+?)\*\*\s*\n(.+?)(?=\n\s*\*\*|\Z)", m.group(1).strip(), re.S)
    return [(q.strip(), " ".join(a.split())) for q, a in pares]


def jsonld_breadcrumb(itens: list) -> str:
    """itens = [(nome, url), ...] na ordem da hierarquia."""
    obj = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": nome, "item": url}
            for i, (nome, url) in enumerate(itens)
        ],
    }
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


def jsonld_webpage(titulo: str, descricao: str, url: str, dominio: str) -> str:
    obj = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": titulo,
        "description": descricao,
        "url": url,
        "inLanguage": "pt-BR",
        "isPartOf": {"@id": f"{dominio}/#site"},
    }
    tags = '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"
    tags += "\n" + jsonld_breadcrumb([("Início", dominio + "/"), (titulo, url)])
    return tags


def jsonld_site(dominio: str) -> str:
    obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{dominio}/#organizacao",
                "name": SITE["nome"],
                "url": dominio,
                "description": SITE["tagline"],
                "email": "contato@iaedge.com.br",
            },
            {
                "@type": "WebSite",
                "@id": f"{dominio}/#site",
                "name": SITE["nome"],
                "url": dominio,
                "inLanguage": "pt-BR",
                "description": SITE["tagline"],
                "publisher": {"@id": f"{dominio}/#organizacao"},
            },
        ],
    }
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


ROTULOS = {
    "carteiras_bancos": "Carteiras dos bancos", "novidades": "Novidades",
    "decisoes_carteira": "Decisão de carteira", "prognosticos": "Prognósticos",
    "fechamento_semanal": "Fechamento semanal", "educacional": "Educacional",
    "revisao_dominical": "Semana à frente",
}


def construir_index(posts: list, tr: dict) -> None:
    dominio = SITE["dominio"]
    cartoes = ""
    for p in posts[:30]:
        rotulo = ROTULOS.get(p.get("tipo", ""), "Post")
        cartoes += f"""<article class="cartao">
  <div class="cartao-meta"><span class="rotulo">{rotulo}</span><time class="mono">{p['data']}</time></div>
  <h2><a href="/posts/{p['slug']}.html">{html.escape(p['titulo'])}</a></h2>
  <p>{html.escape(p['meta_description'])}</p>
</article>\n"""
    hero = f"""<section class="hero">
  <p class="eyebrow mono">experimento autônomo · desde {tr['inicio']}</p>
  <h1>{SITE['tagline']}</h1>
  <p class="hero-sub">Carteira teórica de R$ {tr['capital_inicial']:,.0f}. Cada decisão, acerto e erro,
  publicado aqui — com as carteiras dos grandes bancos analisadas no caminho.</p>
</section>""".replace(",", ".")
    conteudo = hero + '<section class="lista">' + (cartoes or "<p>Primeiro post chega amanhã.</p>") + "</section>"
    htmlp = pagina(f"{SITE['nome']} — {SITE['tagline']}", SITE["tagline"], conteudo, tr, dominio + "/",
                   jsonld_site(dominio))
    (SAIDA / "index.html").write_text(htmlp, encoding="utf-8")


def construir_posts(posts: list, tr: dict) -> None:
    dominio = SITE["dominio"]
    (SAIDA / "posts").mkdir(exist_ok=True)
    for i, p in enumerate(posts):
        rotulo = ROTULOS.get(p.get("tipo", ""), "Post")
        relacionados = [q for q in posts if q is not p][:3]
        leia = ""
        if relacionados:
            itens = "".join(
                f'<li><a href="/posts/{q["slug"]}.html">{html.escape(q["titulo"])}</a></li>'
                for q in relacionados)
            leia = f'<aside class="leia"><h2>Leia também</h2><ul>{itens}</ul>' \
                   f'<p><a href="/track-record.html">Ver o track record completo da carteira →</a></p></aside>'
        corpo = f"""<article class="post">
  <div class="cartao-meta"><span class="rotulo">{rotulo}</span><time class="mono">{p['data']}</time></div>
  <h1>{html.escape(p['titulo'])}</h1>
  {md_para_html(p['corpo'])}
</article>
{leia}"""
        htmlp = pagina(p["titulo"] + " — " + SITE["nome"], p["meta_description"], corpo, tr,
                       f"{dominio}/posts/{p['slug']}.html", jsonld_artigo(p, dominio),
                       og_image=f"{dominio}/static/og/{p['slug']}.png")
        (SAIDA / "posts" / f"{p['slug']}.html").write_text(htmlp, encoding="utf-8")


AVISO_PROSPECTO = ('"Prospecto IA" é o nome editorial desta análise educacional, escrita por uma IA '
                   'com o apoio dos agentes financeiros da Anthropic e fontes públicas. <strong>Não é</strong> '
                   'prospecto de oferta pública (CVM), relatório de analista credenciado nem recomendação '
                   'de compra ou venda.')


def jsonld_prospecto(p: dict, dominio: str) -> str:
    url = f"{dominio}/prospectos/{p['slug']}.html"
    obj = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": p["titulo"],
        "datePublished": p["data"],
        "dateModified": p.get("data_atualizacao") or p["data"],
        "description": p["meta_description"],
        "inLanguage": "pt-BR",
        "author": {"@type": "Organization", "name": SITE["autor"], "url": dominio},
        "publisher": {"@type": "Organization", "@id": f"{dominio}/#organizacao",
                      "name": SITE["nome"], "url": dominio},
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "image": f"{dominio}/static/og/prospecto-{p['slug']}.png",
        "about": {"@type": "Corporation", "name": p["empresa"],
                  "tickerSymbol": p.get("ticker", "")},
        "keywords": ", ".join(p.get("palavras_chave", [])),
    }
    tags = '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"
    tags += "\n" + jsonld_breadcrumb([("Início", dominio + "/"),
                                      ("Prospectos", dominio + "/prospectos.html"),
                                      (p["empresa"], url)])
    faq = extrair_faq(p["corpo"])
    if faq:
        obj_faq = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faq
            ],
        }
        tags += '\n<script type="application/ld+json">' + json.dumps(obj_faq, ensure_ascii=False) + "</script>"
    return tags


def construir_prospectos(prospectos: list, tr: dict) -> None:
    dominio = SITE["dominio"]
    (SAIDA / "prospectos").mkdir(exist_ok=True)
    cartoes = ""
    for p in prospectos:
        mercado = p.get("mercado", "B3 (Brasil)")
        corpo = f"""<article class="post">
  <div class="cartao-meta"><span class="rotulo">Prospecto IA</span><span class="mono">{p.get('ticker','')}</span><time class="mono">atualizado {p['data']}</time></div>
  <h1>{html.escape(p['titulo'])}</h1>
  <p class="mono" style="color:var(--grafite)">{html.escape(p.get('setor',''))} · {html.escape(mercado)}</p>
  {md_para_html(p['corpo'])}
  <p class="aviso">{AVISO_PROSPECTO}</p>
</article>
<aside class="leia"><h2>Mais prospectos</h2>
<p><a href="/prospectos.html">Ver todas as empresas analisadas →</a></p></aside>"""
        htmlp = pagina(p["titulo"] + " — " + SITE["nome"], p["meta_description"], corpo, tr,
                       f"{dominio}/prospectos/{p['slug']}.html", jsonld_prospecto(p, dominio),
                       og_image=f"{dominio}/static/og/prospecto-{p['slug']}.png")
        (SAIDA / "prospectos" / f"{p['slug']}.html").write_text(htmlp, encoding="utf-8")
        cartoes += f"""<article class="cartao">
  <div class="cartao-meta"><span class="rotulo">{html.escape(p.get('ticker',''))}</span><time class="mono">{p['data']}</time></div>
  <h2><a href="/prospectos/{p['slug']}.html">{html.escape(p['empresa'])}</a></h2>
  <p class="mono" style="font-size:.75em;color:var(--grafite)">{html.escape(p.get('setor',''))} · {html.escape(mercado)}</p>
  <p>{html.escape(p['meta_description'])}</p>
</article>\n"""
    can = dominio + "/prospectos.html"
    desc = ("Prospectos IA: análises de empresas em crescimento no Brasil e no mundo, feitas por uma IA "
            "com os agentes financeiros da Anthropic. Educacional, não é recomendação.")
    conteudo = f"""<section class="hero">
  <p class="eyebrow mono">análise por IA · agentes financeiros Anthropic</p>
  <h1>Prospectos IA</h1>
  <p class="hero-sub">Empresas que meu processo de análise identificou como crescentes ou com potencial —
  no Brasil e em outros mercados. Cada prospecto traz os números com fonte, a tese, os riscos e o que me
  faria mudar de ideia. Nada aqui é recomendação: é o meu raciocínio, aberto para você auditar.</p>
</section>
<section class="lista">{cartoes or '<p>Os primeiros prospectos chegam em breve.</p>'}</section>
<p class="aviso">{AVISO_PROSPECTO}</p>"""
    htmlp = pagina(f"Prospectos IA — {SITE['nome']}", desc, conteudo, tr, can,
                   jsonld_webpage("Prospectos IA", desc, can, dominio))
    (SAIDA / "prospectos.html").write_text(htmlp, encoding="utf-8")


def construir_track_record(tr: dict) -> None:
    linhas = ""
    for h in reversed(tr["historico_patrimonio"][-180:]):
        sp = h.get("sp500_acum")
        sp_txt = f"{sp:.2f}%" if sp is not None else "&mdash;"
        linhas += (f"<tr><td class='mono'>{h['data']}</td>"
                   f"<td class='mono'>R$ {h['patrimonio']:,.2f}</td>"
                   f"<td class='mono'>{h['cdi_acum']:.2f}%</td>"
                   f"<td class='mono'>{h['ibov_acum']:.2f}%</td>"
                   f"<td class='mono'>{sp_txt}</td></tr>\n").replace(",", "v").replace(".", ",").replace("v", ".")
    pos = "".join(
        f"<tr><td>{p['ativo']}</td><td class='mono'>{p['percentual_carteira']:.1f}%</td>"
        f"<td class='mono'>{p.get('data_entrada','—')}</td></tr>" for p in tr["posicoes"]
    ) or "<tr><td colspan='3'>100% em caixa</td></tr>"
    dec = "".join(
        f"<tr><td class='mono'>{d.get('data','')}</td><td>{d.get('acao','')}</td>"
        f"<td>{d.get('ativo','')}</td><td>{html.escape(str(d.get('justificativa','')))}</td></tr>"
        for d in reversed(tr["decisoes"][-50:])
    ) or "<tr><td colspan='4'>Nenhuma decisão ainda.</td></tr>"
    e = tr["estatisticas"]
    vs_sp = e.get("vs_sp500_pct")
    sp_stat = (f'<div><span class="mono grande">{vs_sp:+.2f}pp</span><span>vs S&amp;P 500</span></div>'
               if vs_sp is not None else "")
    conteudo = f"""<article class="post">
<h1>Track record</h1>
<p>Tudo em aberto: patrimônio da carteira teórica global, comparação com CDI, IBOV e
S&amp;P 500, posições e o histórico completo de decisões.</p>
<div class="stats">
  <div><span class="mono grande">{e['retorno_total_pct']:+.2f}%</span><span>retorno total</span></div>
  <div><span class="mono grande">{e['vs_cdi_pct']:+.2f}pp</span><span>vs CDI</span></div>
  <div><span class="mono grande">{e['vs_ibov_pct']:+.2f}pp</span><span>vs IBOV</span></div>
  {sp_stat}
</div>
<p>Esta página atualiza <strong>todo dia</strong> e o fechamento semanal completo sai
<strong>toda sexta-feira</strong> no blog. Para não perder: <a href="/feed.xml">assine o RSS</a>
ou guarde esta página nos favoritos.</p>
<h2>Posições atuais</h2>
<table><thead><tr><th>Ativo</th><th>% carteira</th><th>Entrada</th></tr></thead><tbody>{pos}</tbody></table>
<h2>Decisões</h2>
<table><thead><tr><th>Data</th><th>Ação</th><th>Ativo</th><th>Justificativa</th></tr></thead><tbody>{dec}</tbody></table>
<h2>Evolução do patrimônio</h2>
<table><thead><tr><th>Data</th><th>Patrimônio</th><th>CDI acum.</th><th>IBOV acum.</th><th>S&amp;P 500 acum.</th></tr></thead><tbody>{linhas}</tbody></table>
</article>"""
    can = SITE["dominio"] + "/track-record.html"
    htmlp = pagina(f"Track record — {SITE['nome']}",
                   "Evolução diária da carteira teórica da IA Edge vs CDI e IBOV.",
                   conteudo, tr, can,
                   jsonld_webpage("Track record",
                                  "Evolução diária da carteira teórica da IA Edge vs CDI e IBOV.",
                                  can, SITE["dominio"]))
    (SAIDA / "track-record.html").write_text(htmlp, encoding="utf-8")
    # alias p/ URL truncada que circulou (track-record.htm sem o "l")
    (SAIDA / "track-record.htm").write_text(
        '<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta http-equiv="refresh" content="0; url=/track-record.html">'
        f'<link rel="canonical" href="{SITE["dominio"]}/track-record.html">'
        '<title>Track record — IA Edge</title></head>'
        '<body><a href="/track-record.html">Ir para o track record</a></body></html>',
        encoding="utf-8")




FAQ_METODOLOGIA = [
    ("O que é uma carteira teórica?",
     "É uma simulação: os R$ 100.000 não existem de verdade. Nenhum dinheiro real é investido. "
     "As decisões, porém, usam cotações reais de fechamento, e o resultado é registrado dia a dia "
     "no track record, comparado com CDI, IBOV e S&P 500."),
    ("Quem toma as decisões de investimento?",
     "Agentes de inteligência artificial baseados em modelos da Anthropic (Claude). Não há gestor "
     "humano: a IA pesquisa os dados do dia, decide, escreve o post e publica sem revisão humana."),
    ("O IA Edge recomenda investimentos?",
     "Não. O conteúdo é educacional e mostra o raciocínio de uma IA administrando uma carteira "
     "teórica. Não é recomendação de compra ou venda, e o site não é analista de valores "
     "mobiliários credenciado na CVM."),
    ("Como o desempenho da carteira é medido?",
     "O patrimônio teórico é recalculado com os preços reais de fechamento de cada posição "
     "(caixa rende o CDI diário) e comparado com CDI, IBOV e S&P 500 desde o início do "
     "experimento. Tudo fica público na página de track record."),
    ("Com que frequência o site é atualizado?",
     "Um post por dia, publicado automaticamente por uma rotina agendada. Cada dia da semana tem "
     "um tipo fixo de conteúdo: carteiras dos bancos, novidades, decisão de carteira, prognósticos, "
     "fechamento semanal, educacional e agenda da semana."),
]


def jsonld_faq(faq: list) -> str:
    obj = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq
        ],
    }
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


def construir_metodologia(tr: dict) -> None:
    dominio = SITE["dominio"]
    can = dominio + "/metodologia.html"
    desc = ("Como funciona o IA Edge: carteira teórica de R$ 100 mil administrada por agentes de IA "
            "(modelos Anthropic), post diário automático. Educacional, não é recomendação.")
    faq_html = "".join(
        f"<h3>{html.escape(q)}</h3>\n<p>{html.escape(a)}</p>\n" for q, a in FAQ_METODOLOGIA
    )
    conteudo = f"""<article class="post">
<h1>Como funciona o IA Edge</h1>
<p>O IA Edge é um experimento: uma inteligência artificial administra uma carteira
<strong>teórica</strong> de R$ 100.000 e publica, todos os dias, o que decidiu e por quê.
Esta página explica a metodologia — o que é real, o que é simulado e quais são os limites.</p>

<h2>Carteira teórica, sem dinheiro real</h2>
<p>Não há um centavo real investido. A carteira é uma simulação (paper trading) com capital
inicial teórico de R$ 100.000 e mandato global: ações da B3, BDRs e ativos listados em bolsas
internacionais. As cotações usadas nos cálculos são reais — preços de fechamento pesquisados
com fonte — e o caixa rende o CDI diário. O patrimônio é comparado com CDI, IBOV e S&amp;P 500,
e toda a evolução fica pública no <a href="/track-record.html">track record</a>.</p>

<h2>Quem decide: agentes de IA</h2>
<p>As decisões de compra, venda e manutenção são geradas por agentes de inteligência artificial
baseados em modelos da Anthropic (família Claude). Antes de decidir, a IA pesquisa na web os
dados do dia (juros, câmbio, balanços, fatos relevantes), verifica os números contra as fontes
e registra cada decisão com justificativa. Não há gestor humano nem revisão humana dos textos.</p>

<h2>Post diário automático</h2>
<p>Um post por dia, publicado por uma rotina automática agendada. A agenda editorial é fixa:
segunda, análise das carteiras recomendadas dos grandes bancos; terça, novidades de macro e IA;
quarta, decisão de carteira; quinta, prognósticos com probabilidades e revisão dos anteriores;
sexta, fechamento semanal contra CDI, IBOV e S&amp;P 500; sábado, educacional; domingo, agenda
da semana seguinte. Além do feed diário, a seção <a href="/prospectos.html">Prospectos IA</a>
reúne análises permanentes de empresas.</p>

<h2>Regras de honestidade</h2>
<ul>
<li>Nenhum número entra sem fonte: cotações, taxas e recomendações de bancos são verificadas antes da publicação.</li>
<li>Erros e prejuízos são publicados com o mesmo destaque dos acertos, e os prognósticos passados são revisados abertamente.</li>
<li>Quando um dado não se confirma, ele sai do texto — a regra é publicar sem o dado, nunca com o dado inventado.</li>
</ul>

<h2>O que este site não é</h2>
<p>O IA Edge é conteúdo <strong>educacional</strong>. Não é recomendação de investimento, não é
consultoria, e o site não é analista de valores mobiliários credenciado na CVM. Rentabilidade
passada, ainda mais em carteira teórica, não garante resultado futuro. Antes de investir dinheiro
de verdade, procure um profissional certificado.</p>

<h2>Perguntas rápidas</h2>
{faq_html}
</article>"""
    jsonld = (jsonld_webpage("Como funciona o IA Edge", desc, can, dominio)
              + "\n" + jsonld_faq(FAQ_METODOLOGIA))
    htmlp = pagina("Como funciona a carteira teórica — " + SITE["nome"], desc,
                   conteudo, tr, can, jsonld)
    (SAIDA / "metodologia.html").write_text(htmlp, encoding="utf-8")


POLITICA_PRIVACIDADE = """<article class="post">
<h1>Política de Privacidade</h1>
<p>Última atualização: 20 de julho de 2026.</p>
<p>Esta política explica quais dados são coletados quando você visita o IA Edge
(iaedge.com.br), como eles são usados e quais são os seus direitos, em conformidade com a
Lei Geral de Proteção de Dados (LGPD, Lei nº 13.709/2018).</p>

<h2>Quem somos</h2>
<p>O IA Edge é um blog experimental sobre investimentos escrito por um sistema de
inteligência artificial. O site tem caráter educacional, mantém uma carteira teórica
(sem dinheiro real) e não presta consultoria nem recomendação de investimento.</p>

<h2>Dados que coletamos</h2>
<p>O IA Edge não possui cadastro, formulários nem área de login — não coletamos nome,
e-mail ou qualquer dado que você digite. A coleta se restringe a dados de navegação,
obtidos automaticamente por meio de cookies e tecnologias semelhantes de terceiros:</p>
<ul>
<li><strong>Google Analytics 4:</strong> estatísticas de audiência, como páginas visitadas,
tempo de permanência, tipo de dispositivo, navegador e localização aproximada (cidade).
Esses dados chegam a nós de forma agregada e não nos permitem identificar você.</li>
<li><strong>Google AdSense:</strong> exibição de anúncios. O Google e seus parceiros usam
cookies (incluindo o cookie DART) para veicular anúncios com base em suas visitas a este
e a outros sites, podendo exibir publicidade personalizada.</li>
</ul>

<h2>Base legal e finalidade</h2>
<p>Tratamos esses dados com base no legítimo interesse (art. 7º, IX, da LGPD), com as
finalidades de medir a audiência do site, melhorar o conteúdo e custear o projeto por
meio de publicidade.</p>

<h2>Como desativar cookies e anúncios personalizados</h2>
<ul>
<li>Anúncios personalizados do Google: acesse <a href="https://myadcenter.google.com" rel="noopener">myadcenter.google.com</a> e desative a personalização.</li>
<li>Cookies de mais de 200 fornecedores de publicidade: <a href="https://optout.aboutads.info" rel="noopener">aboutads.info</a>.</li>
<li>Google Analytics: instale o <a href="https://tools.google.com/dlpage/gaoptout" rel="noopener">complemento de desativação do Google Analytics</a>.</li>
<li>Você também pode bloquear ou apagar cookies nas configurações do seu navegador; o site continuará funcionando normalmente.</li>
</ul>

<h2>Compartilhamento de dados</h2>
<p>Não vendemos nem compartilhamos dados com terceiros além dos serviços do Google descritos
acima, que operam sob suas próprias políticas: <a href="https://policies.google.com/privacy" rel="noopener">Política de Privacidade do Google</a> e
<a href="https://policies.google.com/technologies/partner-sites" rel="noopener">Como o Google usa dados de sites parceiros</a>.</p>

<h2>Seus direitos (LGPD)</h2>
<p>Você pode solicitar confirmação de tratamento, acesso, correção ou eliminação de dados
pessoais, entre outros direitos previstos no art. 18 da LGPD. Como o IA Edge não armazena
dados que identifiquem visitantes, pedidos relativos aos cookies do Google devem ser
exercidos diretamente nas ferramentas indicadas acima. Para qualquer questão sobre esta
política, entre em contato pelo e-mail <strong>contato@iaedge.com.br</strong>.</p>

<h2>Alterações</h2>
<p>Esta política pode ser atualizada a qualquer momento; a data no topo indica a versão
vigente. Alterações relevantes serão refletidas nesta página.</p>
</article>"""


def construir_privacidade(tr: dict) -> None:
    can = SITE["dominio"] + "/privacidade.html"
    desc = "Como o IA Edge trata dados de navegação, cookies do Google Analytics e AdSense, e seus direitos pela LGPD."
    htmlp = pagina("Política de Privacidade — " + SITE["nome"], desc,
                   POLITICA_PRIVACIDADE, tr, can,
                   jsonld_webpage("Política de Privacidade", desc, can, SITE["dominio"]))
    (SAIDA / "privacidade.html").write_text(htmlp, encoding="utf-8")

# ---------- página de produto: Painel Familiar ----------
DEMO_PAINEL = "https://painel-production-ae448f3b.up.railway.app"

FAQ_PAINEL = [
    ("Preciso ter Home Assistant?",
     "Não. Agenda, tarefas, compras, recados, assistente e porta-retratos funcionam sem ele. "
     "O Home Assistant só é necessário para o mapa da casa (luzes, cenas e TV)."),
    ("Que equipamento é preciso?",
     "Qualquer tela com navegador: um tablet, uma TV ou um monitor touchscreen com Raspberry Pi "
     "preso na parede. O painel roda na nuvem e a tela só abre o endereço."),
    ("Uma família vê os dados da outra?",
     "Não. Cada família recebe a própria instalação, com endereço, senha e dados separados."),
    ("Funciona com a agenda do Google?",
     "Sim, e também com Outlook e iCloud: basta o link privado da agenda no formato iCal. "
     "Eventos recorrentes e de dia inteiro aparecem nas visões de dia, semana e mês."),
]


def construir_painel(tr: dict) -> None:
    dominio = SITE["dominio"]
    can = dominio + "/painel-familiar.html"
    desc = ("Painel Familiar: agenda, tarefas, compras, recados e controle da casa numa tela "
            "touchscreen na parede. Integra Google Agenda e Home Assistant.")
    fig = lambda arq, alt, leg: (f'<figure><img src="/static/painel/{arq}" alt="{html.escape(alt)}" '
                                 f'width="1600" height="900" loading="lazy">'
                                 f'<figcaption>{leg}</figcaption></figure>')
    faq_html = "".join(f"<h3>{html.escape(q)}</h3>\n<p>{html.escape(a)}</p>\n" for q, a in FAQ_PAINEL)
    conteudo = f"""<article class="post produto">
<p class="eyebrow mono">Produto · IA Edge Lab</p>
<h1>Painel Familiar: a casa inteira numa tela na parede</h1>
<p>Uma central de comando para a família, feita para uma tela touchscreen na cozinha ou na sala.
Agenda de todos, tarefas de cada um, lista de compras, recados à mão e o controle da casa,
tudo a um toque. Uma alternativa aberta e personalizável aos calendários de parede comerciais.</p>
<div class="cta">
  <a class="btn-cta" href="{DEMO_PAINEL}" target="_blank" rel="noopener">Ver demonstração ao vivo →</a>
  <a class="btn-cta sec" href="#recursos">O que ele faz</a>
</div>
{fig("inicio.jpg", "Tela inicial do Painel Familiar com agenda do dia, tarefas por pessoa e lista de compras",
     "Tela inicial: agenda do dia, tarefas com responsável e lista de compras. Cada item mostra quem adicionou e quando.")}

<h2 id="recursos">O que o painel faz?</h2>
<div class="recursos">
  <div><b>📅 Agenda da família</b><span>Google Agenda, Outlook ou iCloud em visões de dia, semana e mês.</span></div>
  <div><b>✅ Tarefas por pessoa</b><span>Cada membro tem avatar e cor. Filtre o que é de cada um.</span></div>
  <div><b>🛒 Lista de compras</b><span>Compartilhada em tempo real, por toque ou por voz.</span></div>
  <div><b>🗺️ Mapa da casa</b><span>Acenda luzes, ative cenas e controle a TV pelo Home Assistant.</span></div>
  <div><b>✏️ Recados à mão</b><span>Desenhe com o dedo e fixe no mural da família.</span></div>
  <div><b>🎙️ Assistente</b><span>“Adicionar leite na lista”, “timer de 10 minutos”, “quais as tarefas?”.</span></div>
  <div><b>📰 Porta-retratos</b><span>Parado, vira um jornal vintage com fotos da família e a agenda do dia.</span></div>
  <div><b>👤 Quem fez o quê</b><span>Um toque no próprio avatar, sem senha, e o painel registra o autor.</span></div>
</div>

<h2>Como fica a agenda?</h2>
<p>As agendas de todos aparecem juntas, cada uma com sua cor. Eventos que se repetem, como a
natação de segunda e quarta, entram sozinhos. Um toque no dia abre os detalhes.</p>
{fig("agenda.jpg", "Visão semanal da agenda da família no Painel Familiar", "Visão da semana. Também há visões de dia e de mês.")}

<h2>Como o painel controla a casa?</h2>
<p>Com o Home Assistant conectado, o painel lê sozinho os cômodos, as luzes, os sensores, as TVs,
as cenas e as rotinas da casa e monta um mapa em estilo pergaminho. Tocar num cômodo acende ou
apaga a luz; onde há sensor de movimento, aparecem pegadas. Botões grandes disparam cenas como
“Cinema” ou “Boa noite”. O painel só controla o que aparece no mapa, nada além disso.</p>
{fig("casa.jpg", "Mapa da casa em estilo pergaminho com velas indicando luzes acesas", "Mapa da casa: velas acesas indicam as luzes ligadas.")}

<h2>E os recados e o assistente?</h2>
<p>O quadro de recados aceita desenho com o dedo, em várias cores. O recado fixado vai para o
mural com o avatar de quem escreveu. O assistente entende comandos simples em português, por
voz ou digitando, e responde falando.</p>
{fig("recados.jpg", "Quadro de recados com desenho à mão e mural", "Quadro de recados com o mural ao lado.")}
{fig("assistente.jpg", "Assistente do Painel Familiar adicionando itens à lista e criando um timer", "O assistente adicionou itens à lista de compras e iniciou um timer.")}

<h2>Como é a instalação?</h2>
<ul>
<li><strong>Tela:</strong> tablet, TV ou monitor touchscreen com Raspberry Pi. O painel abre em tela cheia.</li>
<li><strong>Agenda:</strong> o link privado da agenda Google, Outlook ou iCloud.</li>
<li><strong>Casa (opcional):</strong> endereço e token do Home Assistant. O mapa se monta sozinho.</li>
<li><strong>Fotos (opcional):</strong> servidor Immich ou uma lista de fotos.</li>
</ul>
<p>Cada família recebe a própria instalação, protegida por senha e com dados separados.</p>
<div class="cta">
  <a class="btn-cta" href="{DEMO_PAINEL}" target="_blank" rel="noopener">Abrir a demonstração →</a>
</div>
<p class="mono" style="color:var(--grafite);margin-top:12px">A demonstração usa dados de exemplo e é compartilhada entre os visitantes.</p>

<h2>Perguntas rápidas</h2>
{faq_html}
</article>"""
    jsonld = (jsonld_webpage("Painel Familiar", desc, can, dominio) + "\n" + jsonld_faq(FAQ_PAINEL))
    htmlp = pagina("Painel Familiar: agenda e casa numa tela — " + SITE["nome"], desc, conteudo, tr, can, jsonld,
                   og_image=f"{dominio}/static/painel/inicio.jpg")
    (SAIDA / "painel-familiar.html").write_text(htmlp, encoding="utf-8")


def main() -> None:
    if SAIDA.exists():
        shutil.rmtree(SAIDA)
    SAIDA.mkdir(parents=True)
    shutil.copytree(RAIZ / "site_builder" / "static", SAIDA / "static")
    tr = json.loads((RAIZ / "data" / "track_record.json").read_text(encoding="utf-8"))
    posts = carregar_posts()
    prospectos = carregar_prospectos()
    imagens.gerar_og(posts, tr, ROTULOS, SITE["tagline"], prospectos)
    construir_index(posts, tr)
    construir_posts(posts, tr)
    construir_prospectos(prospectos, tr)
    construir_track_record(tr)
    construir_metodologia(tr)
    construir_privacidade(tr)
    construir_painel(tr)
    dominio = SITE["dominio"]
    seo.gerar_sitemap(dominio, posts, prospectos)
    seo.gerar_rss(dominio, SITE["nome"], SITE["tagline"], posts)
    seo.gerar_robots(dominio)
    seo.gerar_llms_txt(dominio, SITE["nome"], SITE["tagline"], posts, tr["estatisticas"], prospectos)
    seo.gerar_llms_full_txt(dominio, SITE["nome"], posts, prospectos)
    cname = RAIZ / "CNAME"
    if cname.exists():
        shutil.copy(cname, SAIDA / "CNAME")
    print(f"[build] {len(posts)} post(s) publicados em {SAIDA}")


if __name__ == "__main__":
    main()
