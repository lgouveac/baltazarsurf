#!/usr/bin/env python3
"""Gera as edições da revista "O espaço do shaper" (/oficina, /oficina-2 e /oficina-3).

O cabeçalho (metas) e o script de virar página são lidos do próprio HTML
atual; o CSS e as páginas saem daqui. Rodar da raiz do repositório:
    python3 scripts/revista.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CSS = r"""
:root { --line: 1px; --bg: #0d0e0e; --fg: #f3f1ec; --body: #dcd9d2; --mute: #a29f99; --paper: #f1ede4; --desk: #000; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { height: 100%; }
body { background: var(--desk); color: var(--fg); font-family: 'Work Sans', sans-serif; -webkit-font-smoothing: antialiased; overflow: hidden; }
.serif { font-family: 'Newsreader', serif; font-optical-sizing: auto; letter-spacing: -0.02em; }
.label { font-size: 10px; text-transform: uppercase; letter-spacing: .22em; }

/* revista em tela cheia */
.stage { position: fixed; inset: 0; touch-action: none; -webkit-user-select: none; user-select: none; padding: env(safe-area-inset-top, 0px) env(safe-area-inset-right, 0px) env(safe-area-inset-bottom, 0px) env(safe-area-inset-left, 0px); }
.book-wrap, .book { width: 100%; height: 100%; }
.stf__parent { transition: transform .7s cubic-bezier(.3,.7,.2,1); }
.closed-front .stf__parent { transform: translateX(-25%); }
.closed-back .stf__parent { transform: translateX(25%); }

.curl { position: fixed; right: env(safe-area-inset-right, 0px); bottom: env(safe-area-inset-bottom, 0px); width: 54px; height: 54px; z-index: 4; pointer-events: none;
  background: linear-gradient(135deg, transparent 50%, rgba(255,255,255,.25) 50%, #d9d5cc 58%, #8f8b84 100%);
  box-shadow: -3px -3px 10px rgba(0,0,0,.4); transform-origin: 100% 100%; animation: curl 2.4s ease-in-out infinite; transition: opacity .4s; }
@keyframes curl { 0%, 100% { transform: scale(.75); } 50% { transform: scale(1.15); } }
.curl.off { opacity: 0; }
.swipe { position: fixed; left: 50%; top: 50%; transform: translate(-50%, -50%); z-index: 6; pointer-events: none; display: flex; flex-direction: column; align-items: center; gap: 10px; transition: opacity .6s; }
.swipe svg { width: 46px; height: 46px; animation: hand 1.8s ease-in-out infinite; filter: drop-shadow(0 2px 6px rgba(0,0,0,.6)); }
.swipe span { color: #fff; font-size: 10px; letter-spacing: .24em; text-transform: uppercase; text-shadow: 0 1px 8px rgba(0,0,0,.9); }
@keyframes hand { 0% { transform: translateX(34px); opacity: 0; } 20% { opacity: 1; } 70% { transform: translateX(-34px); opacity: 1; } 100% { transform: translateX(-34px); opacity: 0; } }
.swipe.off { opacity: 0; }
.edge { position: fixed; top: 50%; transform: translateY(-50%); z-index: 4; pointer-events: none; display: none; width: 18px; height: 52px; align-items: center; justify-content: center;
  color: #fff; background: rgba(255,255,255,.18); font-size: 17px; line-height: 1; transition: opacity .3s; }
.edge.prev { left: env(safe-area-inset-left, 0px); }
.edge.next { right: env(safe-area-inset-right, 0px); }
.toque .edge { display: flex; }
.edge.off { opacity: 0; }
@media (prefers-reduced-motion: reduce) { .curl, .swipe svg { animation: none; } .stf__parent { transition: none; } }

/* páginas pretas; 1u = 1% da largura, encolhe se a página for mais baixa que 3:4 */
.page { background: var(--bg); color: var(--fg); overflow: hidden; container-type: size; }
.page * { --u: min(1cqw, 0.75cqh); }
.page::before { content: ''; position: absolute; inset: 0; pointer-events: none; z-index: 0; opacity: .5;
  background: radial-gradient(120% 90% at 50% 40%, transparent 55%, rgba(0,0,0,.7)); }
.page.even-shadow::after, .page.odd-shadow::after { content: ''; position: absolute; top: 0; bottom: 0; width: 10%; pointer-events: none; z-index: 8; }
.page.even-shadow::after { right: 0; background: linear-gradient(to left, rgba(0,0,0,.55), transparent); }
.page.odd-shadow::after { left: 0; background: linear-gradient(to right, rgba(0,0,0,.55), transparent); }

.page-in { position: absolute; inset: 0; z-index: 2; padding: calc(10 * var(--u)) calc(8 * var(--u)) calc(12 * var(--u)); display: flex; flex-direction: column; }
.page .folio { position: absolute; z-index: 6; bottom: calc(4.5 * var(--u)); left: calc(8 * var(--u)); right: calc(8 * var(--u)); display: flex; justify-content: space-between; font-size: max(9px, calc(2.2 * var(--u))); letter-spacing: .2em; text-transform: uppercase; color: var(--mute); }
.page .eyebrow { font-size: max(10px, calc(2.4 * var(--u))); letter-spacing: .24em; text-transform: uppercase; color: var(--mute); }
.page h1 { font-size: calc(13 * var(--u)); line-height: .95; font-weight: 400; }
.page h2 { font-size: calc(9.6 * var(--u)); line-height: 1; font-weight: 400; margin-top: calc(3 * var(--u)); color: var(--fg); }
.page p { font-size: calc(3.5 * var(--u)); line-height: 1.55; color: var(--body); margin-top: calc(3.5 * var(--u)); text-wrap: pretty; }
.page p.lede { font-family: 'Newsreader', serif; font-size: calc(5.2 * var(--u)); line-height: 1.3; color: var(--fg); }
.dropcap::first-letter { font-family: 'Newsreader', serif; float: left; font-size: calc(15 * var(--u)); line-height: .8; padding: calc(1.2 * var(--u)) calc(2 * var(--u)) 0 0; color: var(--fg); }

/* desenhos da marca espalhados (os pretos são invertidos pra branco) */
.stamp { position: absolute; z-index: var(--z, 1); left: var(--x, auto); right: var(--rx, auto); top: var(--y, auto); bottom: var(--by, auto);
  width: calc(var(--w) * var(--u)); height: auto; transform: rotate(var(--r, 0deg)); opacity: var(--o, 1); pointer-events: none; }
.stamp.inv { filter: invert(1); }

/* colagem: fotos impressas, com borda de papel, fita e leve rotação */
.collage { position: absolute; z-index: 2; inset: calc(7 * var(--u)) calc(6 * var(--u)) calc(11 * var(--u)); display: flex; flex-direction: column; gap: calc(4 * var(--u)); }
.area { position: relative; flex: 1 1 0; min-height: 0; }
.ph { position: absolute; z-index: var(--z, 1); left: var(--x, auto); right: var(--rx, auto); top: var(--y, auto); bottom: var(--by, auto);
  width: calc(var(--w) * var(--u) * var(--k, 1)); transform: rotate(var(--r, 0deg)); background: #fff; padding: var(--line);
  box-shadow: 0 calc(1.2 * var(--u)) calc(3.5 * var(--u)) rgba(0,0,0,.75); }
.ph img { display: block; width: 100%; height: auto; }
.ph.bw img { filter: grayscale(1) contrast(1.08); }
.ph.tape::before { content: ''; position: absolute; z-index: 2; top: calc(-2.2 * var(--u)); left: 50%; width: calc(15 * var(--u)); height: calc(4.4 * var(--u));
  transform: translateX(-50%) rotate(calc(var(--r, 0deg) * -1.4 + 2deg)); background: rgba(232,224,200,.62); box-shadow: 0 1px 2px rgba(0,0,0,.25); }
.ctext { position: relative; z-index: 5; flex: none; background: var(--bg); padding-top: calc(2 * var(--u)); margin-top: calc(-2 * var(--u)); }
.ctext .eyebrow { display: block; }
.page .ctext p { margin-top: calc(1.6 * var(--u)); font-size: max(14px, calc(3.4 * var(--u))); line-height: 1.45; color: var(--body); }
.page .ctext p.big { font-family: 'Newsreader', serif; font-size: max(17px, calc(4.6 * var(--u))); line-height: 1.25; color: var(--fg); }

/* foto inteira, no formato original (sem corte), com filete branco; legenda numa faixa embaixo */
.full { position: absolute; z-index: 2; inset: 0; display: flex; flex-direction: column; }
.fit { position: relative; flex: 1 1 0; min-height: 0; min-width: 0; }
.fit > img { position: absolute; inset: var(--pad, 0); margin: auto; max-width: calc(100% - 2 * var(--pad, 0px)); max-height: calc(100% - 2 * var(--pad, 0px)); width: auto; height: auto; box-sizing: border-box; border: var(--line) solid #fff; display: block; }
.fit.bw > img, .fit > img.bw { filter: grayscale(1) contrast(1.08); }
.full > .fit { --pad: calc(6 * var(--u)); }
.full .band { flex: none; position: relative; padding: 0 calc(8 * var(--u)) calc(11 * var(--u)); background: var(--bg); }
.page .full .band p { margin: 0; font-size: max(14px, calc(3.4 * var(--u))); line-height: 1.45; color: var(--body); }
.page .full .band p b { color: var(--fg); font-weight: 500; }
.page .feature .band h2 { font-size: calc(11 * var(--u)); margin-top: calc(1.5 * var(--u)); }
.page .feature .band p { margin-top: calc(2.5 * var(--u)); }
.inset { position: absolute; z-index: 4; right: calc(6 * var(--u)); bottom: calc(2 * var(--u)); width: calc(var(--w) * var(--u)); background: #fff; padding: var(--line);
  transform: rotate(var(--r, 3deg)); box-shadow: 0 calc(1.2 * var(--u)) calc(3.5 * var(--u)) rgba(0,0,0,.75); }
.inset img { display: block; width: 100%; height: auto; }

/* grade de fotos, cada uma inteira */
.full .grid { flex: 1 1 0; min-height: 0; display: grid; gap: calc(3 * var(--u)); padding: calc(6 * var(--u)) calc(6 * var(--u)) calc(4 * var(--u)); grid-template-columns: repeat(var(--c), minmax(0, 1fr)); grid-auto-rows: minmax(0, 1fr); }
.full .grid .fit.wide { grid-column: span 2; }

/* texto em duas colunas quando a página é larga */
.cols { columns: 2; column-gap: calc(5 * var(--u)); margin-top: calc(2 * var(--u)); }
.cols p { break-inside: avoid; }
.cols p:first-child { margin-top: 0; }

/* capa: logo em cima, foto inteira no meio, título embaixo */
.cover-in { position: absolute; z-index: 2; inset: 0; display: flex; flex-direction: column; padding: calc(7 * var(--u)) calc(7 * var(--u)) calc(8 * var(--u)); }
.cover .fit { --pad: 0px; margin: calc(5 * var(--u)) 0; }
.cover .mast { display: flex; justify-content: space-between; align-items: flex-start; }
.cover .mast img { width: calc(30 * var(--u)); height: auto; }
.cover .mast .label { font-size: max(9px, calc(2.3 * var(--u))); text-align: right; line-height: 1.7; color: rgba(255,255,255,.92); }
.cover .head .label { font-size: max(9px, calc(2.5 * var(--u))); color: rgba(255,255,255,.85); }
.cover .head h1 { font-size: calc(14 * var(--u)); color: #fff; margin-top: calc(2 * var(--u)); }
.cover .head p { color: rgba(255,255,255,.92); font-family: 'Newsreader', serif; font-size: calc(4.6 * var(--u)); line-height: 1.3; max-width: 90%; margin-top: calc(2 * var(--u)); }
.back .page-in { align-items: center; justify-content: center; text-align: center; }
.back .page-in > img { width: calc(52 * var(--u)); height: auto; }
.back .page-in > img.back-tiger { width: calc(30 * var(--u)); margin-top: calc(10 * var(--u)); opacity: .9; }
.back p { color: var(--body); font-size: max(13px, calc(3 * var(--u))); }
.back a { color: var(--fg); }

.toc { list-style: none; margin-top: calc(6 * var(--u)); }
.toc li { display: flex; gap: calc(4 * var(--u)); align-items: baseline; padding: calc(2.6 * var(--u)) 0; border-top: 1px solid rgba(255,255,255,.16); cursor: pointer; }
.toc li span:first-child { font-size: calc(2.6 * var(--u)); color: var(--mute); letter-spacing: .15em; width: calc(7 * var(--u)); }
.toc li span:last-child { font-family: 'Newsreader', serif; font-size: calc(5.4 * var(--u)); }

.tools { margin-top: calc(5 * var(--u)); display: grid; gap: calc(4 * var(--u)); }
.tools div { display: grid; grid-template-columns: calc(22 * var(--u)) 1fr; gap: calc(3 * var(--u)); align-items: baseline; }
.tools b { font-family: 'Newsreader', serif; font-weight: 400; font-size: calc(6 * var(--u)); color: var(--fg); }
.tools span { font-size: calc(3.4 * var(--u)); line-height: 1.5; color: var(--body); }

.quote { justify-content: center; }
.quote blockquote { font-family: 'Newsreader', serif; font-size: calc(8.4 * var(--u)); line-height: 1.12; color: var(--fg); }
.quote cite { margin-top: calc(6 * var(--u)); font-style: normal; font-size: max(10px, calc(2.6 * var(--u))); letter-spacing: .22em; text-transform: uppercase; color: var(--mute); }

.steps { margin-top: calc(5 * var(--u)); counter-reset: s; list-style: none; }
.steps li { counter-increment: s; display: grid; grid-template-columns: calc(9 * var(--u)) 1fr; padding: calc(3 * var(--u)) 0; border-top: 1px solid rgba(255,255,255,.16); font-size: calc(3.4 * var(--u)); line-height: 1.45; color: var(--body); }
.steps li::before { content: '0' counter(s); font-family: 'Newsreader', serif; font-size: calc(5 * var(--u)); line-height: 1; color: var(--fg); }
.cta-row { margin-top: auto; display: flex; flex-wrap: wrap; gap: calc(3 * var(--u)); position: relative; z-index: 3; }
.cta { display: inline-block; background: var(--fg); color: var(--bg); text-decoration: none; padding: calc(3.6 * var(--u)) calc(6 * var(--u)); font-size: max(10px, calc(2.6 * var(--u))); letter-spacing: .24em; text-transform: uppercase; }
.cta.ghost { background: transparent; color: var(--fg); box-shadow: inset 0 0 0 1px var(--fg); }

/* página alta (celular em pé) */
@container (max-aspect-ratio: 7/10) {
  .page * { --u: min(1.2cqw, 0.75cqh); }
  .page-in { justify-content: safe center; padding-left: calc(8.5 * var(--u)); padding-right: calc(8.5 * var(--u)); }
  .page p { font-size: max(15px, calc(3.6 * var(--u))); }
  .page p.lede { font-size: max(18px, calc(5.2 * var(--u))); }
  .tools span, .steps li { font-size: max(14px, calc(3.4 * var(--u))); }
  .toc li span:last-child { font-size: max(19px, calc(5.4 * var(--u))); }
  .tools { gap: calc(3.4 * var(--u)); margin-top: calc(4 * var(--u)); }
  .page .tools b { font-size: calc(5.2 * var(--u)); }
  .page .tools span { font-size: max(13.5px, calc(3.3 * var(--u))); line-height: 1.4; }
  .tools div { grid-template-columns: 1fr; gap: calc(1 * var(--u)); }
  .cols { columns: 1; }
  .full .grid.stack { grid-template-columns: minmax(0, 1fr); }
  .full .grid.stack .fit.wide { grid-column: auto; }
  .cols p:first-child { margin-top: calc(3.5 * var(--u)); }
}
/* celular bem alto: fotos da colagem maiores pra ocupar a página */
@container (max-aspect-ratio: 11/20) { .page * { --k: 1.22; }
  .full .grid.prop { grid-template-rows: none !important; grid-auto-rows: auto; align-content: center; }
  .full .grid.prop .fit { aspect-ratio: var(--ar); } }
/* celular baixo: os desenhos grandes saem das páginas de texto pra não cobrir o texto */
@container (max-aspect-ratio: 7/10) and (max-height: 760px) { .stamp.tx { display: none; } }
"""

B = '/images/brand/'


def stamp(src, w, x=None, rx=None, y=None, by=None, r=0, o=1, inv=False, z=1):
    st = [f'--w:{w}', f'--r:{r}deg', f'--o:{o}', f'--z:{z}']
    for k, v in (('--x', x), ('--rx', rx), ('--y', y), ('--by', by)):
        if v is not None:
            st.append(f'{k}:{v}')
    cls = 'stamp inv' if inv else 'stamp'
    return f'<img class="{cls}" src="{B}{src}" alt="" style="{";".join(st)}"/>'


def ph(src, alt, w, x=None, rx=None, y=None, by=None, r=0, a='3/4', bw=False, tape=False, z=1, pb=1.2):
    st = [f'--w:{w}', f'--r:{r}deg', f'--a:{a}', f'--z:{z}', f'--pb:{pb}']
    for k, v in (('--x', x), ('--rx', rx), ('--y', y), ('--by', by)):
        if v is not None:
            st.append(f'{k}:{v}')
    cls = 'ph' + (' bw' if bw else '') + (' tape' if tape else '')
    return f'<figure class="{cls}" style="{";".join(st)}"><img src="{src}" alt="{alt}" loading="lazy"/></figure>'


def side(i):
    return 'even-shadow' if i % 2 == 0 else 'odd-shadow'


def folio(i, left):
    return f'<div class="folio"><span>{left}</span><span>{i:02d}</span></div>'


def cover(img, alt, ed, kicker, title, sub):
    return f'''<div class="page cover" data-density="hard"><div class="cover-in">
  <div class="mast"><img src="{B}logo-oval-white.png" alt="Baltazar Customs"/><span class="label">{ed}<br/>Recreio · Rio de Janeiro</span></div>
  <div class="fit"><img src="{img}" alt="{alt}"/></div>
  <div class="head"><span class="label">{kicker}</span><h1 class="serif">{title}</h1><p>{sub}</p></div>
</div></div>'''


def text_page(i, left, inner, deco=''):
    deco = deco.replace('class="stamp', 'class="stamp tx')
    return f'<div class="page {side(i)}">{deco}<div class="page-in">\n{inner}\n</div>{folio(i, left)}</div>'


def collage_page(i, left, photos, eyebrow, text, big=False, deco=''):
    eb = f'<span class="eyebrow">{eyebrow}</span>' if eyebrow else ''
    cls = ' class="big"' if big else ''
    return f'''<div class="page {side(i)}">{deco}
  <div class="collage"><div class="area">
    {chr(10).join("    " + p for p in photos).strip()}
  </div><div class="ctext">{eb}<p{cls}>{text}</p></div></div>
  {folio(i, left)}
</div>'''


def full_page(i, left, img, alt, caption, bw=False):
    return f'''<div class="page {side(i)}">
  <div class="full"><div class="fit{" bw" if bw else ""}"><img src="{img}" alt="{alt}" loading="lazy"/></div>
  <div class="band"><p>{caption}</p></div></div>
  {folio(i, left)}
</div>'''


def bleed_page(i, img, alt, caption, bw=False, right=False, pos=None):
    return full_page(i, 'Baltazar Customs', img, alt, caption, bw)


def feature_page(i, left, img, alt, eyebrow, title, caption, inset=None, bw=False):
    ins = ''
    if inset:
        src, ialt, w, a, r = inset
        ins = f'<figure class="inset" style="--w:{w};--r:{r}deg"><img src="{src}" alt="{ialt}" loading="lazy"/></figure>'
    return f'''<div class="page {side(i)}">
  <div class="full feature"><div class="fit{" bw" if bw else ""}"><img src="{img}" alt="{alt}" loading="lazy"/>{ins}</div>
  <div class="band"><span class="eyebrow">{eyebrow}</span><h2 class="serif">{title}</h2><p>{caption}</p></div></div>
  {folio(i, left)}
</div>'''


def grid_page(i, left, imgs, cols, caption, stack=False, rows=None):
    def ar(src):
        from PIL import Image
        w, h = Image.open(ROOT / src.lstrip('/')).size
        return f'{w}/{h}'
    cells = ''.join(f'<div class="fit{" wide" if "wide" in cls else ""}" style="--ar:{ar(src)}"><img class="{cls.replace("wide", "").strip()}" src="{src}" alt="{alt}" loading="lazy"/></div>' for src, alt, cls in imgs)
    return f'''<div class="page {side(i)}">
  <div class="full"><div class="grid{" stack" if stack else ""}{" prop" if rows else ""}" style="--c:{cols}{f';grid-template-rows:{rows}' if rows else ''}">{cells}</div>
  <div class="band"><p>{caption}</p></div></div>
  {folio(i, left)}
</div>'''


def back(links):
    ls = ''.join(f'<p><a href="{h}">{t}</a></p>' for h, t in links)
    return f'''<div class="page back" data-density="hard"><div class="page-in">
  <img src="{B}logo-oval-white.png" alt="Baltazar Customs"/>
  <p style="margin-top:6cqw">Recreio dos Bandeirantes, Rio de Janeiro<br/>Entrega em todo o Brasil e exterior</p>
  {ls}
  <img class="back-tiger" src="{B}tiger-white.png" alt=""/>
</div></div>'''


def steps_page(i, left, eyebrow, title, other_href, other_label):
    inner = f'''<span class="eyebrow">{eyebrow}</span>
<h2 class="serif">{title}</h2>
<ol class="steps">
  <li>Escolhe na coleção um modelo que te pegou.</li>
  <li>Passa altura, peso, nível e a onda que você surfa.</li>
  <li>O César shapeia a sua na mão, nas suas medidas, do bloco à laminação.</li>
</ol>
<div class="cta-row"><a class="cta" href="/#pedido">Fazer meu pedido</a><a class="cta ghost" href="{other_href}">{other_label}</a></div>'''
    return text_page(i, left, inner)


O = '/images/oficina/'
A = '/images/atelie/'
L1, L2 = 'O espaço do shaper', 'Baltazar Customs'


def edicao1():
    p = []
    p.append(cover(O + 'sala-de-shape.jpg', 'A sala de shape do ateliê, com cavaletes e paredes verdes',
                   'Edição nº 01', 'A revista do ateliê', 'O espaço do shaper',
                   'A gente passou pra dar um oi e acabou ficando.'))
    p.append(text_page(2, L2, '''<span class="eyebrow">Nesta edição</span>
<h2 class="serif">Primeira visita. Zero pauta, muita resenha.</h2>
<ul class="toc">
  <li data-go="2"><span>01</span><span>A visita</span></li>
  <li data-go="3"><span>02</span><span>A sala</span></li>
  <li data-go="4"><span>03</span><span>A bancada</span></li>
  <li data-go="8"><span>04</span><span>Quem é o César</span></li>
  <li data-go="10"><span>05</span><span>Na água</span></li>
  <li data-go="12"><span>06</span><span>A sua prancha</span></li>
</ul>''', stamp('surfer-white.png', 40, rx='5%', by='9%', r=-4, o=.9)))
    p.append(text_page(3, L1, '''<span class="eyebrow">01 · A visita</span>
<h2 class="serif">Era só um oi.</h2>
<p class="lede">O plano era entrar na sala de shape do César, no Recreio, olhar umas pranchas e vazar.</p>
<p class="dropcap">Spoiler, ninguém vazou. O César abriu a porta e foi mostrando onde uma prancha nasce. Um cavalete, lâmpada na altura do bloco e duas mãos que sabem o que estão fazendo. A resenha foi esticando, e essa edição é o que sobrou dela.</p>''',
                       stamp('motif-kanji.png', 70, rx='-8%', by='4%', r=0, o=.08, inv=True)))
    p.append(feature_page(4, L2, O + 'cavaletes.jpg', 'Bloco de espuma nos cavaletes da sala de shape',
                          '02 · A sala', 'Luz baixa.',
                          'As lâmpadas ficam na altura do bloco, de propósito. É pela sombra que o César lê cada curva, igual surfista lendo a série.',
                          inset=(O + 'bloco-no-cavalete.jpg', 'Bloco no cavalete, com pranchas na parede', 30, '3/4', 4)))
    p.append(text_page(5, L1, '''<span class="eyebrow">03 · A bancada</span>
<h2 class="serif">O kit.</h2>
<div class="tools">
  <div><b>Moldes</b><span>Onde tudo começa. Molde em cima do bloco, lápis na mão, contorno riscado.</span></div>
  <div><b>Plaina</b><span>Tira espuma em passadas finas. Uma a mais e já era.</span></div>
  <div><b>Régua</b><span>Mede, confere, mede de novo.</span></div>
  <div><b>Lixa</b><span>A borda é acertada no tato. É a mão que diz quando está bom.</span></div>
  <div><b>Resina</b><span>Fecha a conta na laminação. Daqui, direto pra água.</span></div>
</div>'''))
    p.append(collage_page(6, L2, [
        ph(O + 'moldes.jpg', 'Moldes de outline sobre a bancada', 38, x='0', y='0', r=-4, tape=True),
        ph(O + 'regua.jpg', 'Régua de acrílico com as medidas', 34, rx='2%', y='4%', r=3, z=2),
        ph(O + 'lixas.jpg', 'Pilha de lixas e blocos de lixar', 35, x='5%', y='47%', r=3, z=3),
        ph(O + 'moldes-detalhe.jpg', 'Moldes de madeira e acrílico pendurados', 36, rx='0', y='52%', r=-3, z=2, tape=True),
    ], '', 'Se tá gasto, é porque funciona.', big=True))
    p.append(grid_page(7, L1, [
        (O + 'outline-parede-2.jpg', 'Outline de prancha desenhado a lápis na parede', 'wide'),
        (O + 'parede-desenhos.jpg', 'Rabiscos a lápis na parede do ateliê', ''),
        (O + 'outline-parede-1.jpg', 'Rabiscos e outlines a lápis na parede do ateliê', ''),
    ], 2, 'A parede é o caderno de rascunho. Uns viraram prancha, outros ficaram na vontade.'))
    p.append(grid_page(8, L2, [
        ('/images/baltazar/baltz-001.jpeg', 'Prancha Baltazar no muro de concreto', 'bw'),
        ('/images/baltazar/baltz-004.jpeg', 'Prancha com arte azul no muro de concreto', 'bw'),
        ('/images/IMG_6883.jpeg', 'Prancha verde-petróleo no muro de concreto', 'bw'),
        ('/images/baltazar/baltz-009.jpeg', 'Prancha preta no muro de concreto', 'bw'),
    ], 2, 'Algumas que já foram pra água. Nenhuma igual à outra.'))
    p.append(text_page(9, L1, '''<span class="eyebrow">04 · Quem é o César</span>
<h2 class="serif">Aí veio a trajetória.</h2>
<div class="cols"><p>O César foi surfista profissional. Rodou campeonato e competiu em Pipeline, no Havaí. É, aquela Pipeline.</p>
<p>Depois, a virada que ninguém esperava. Chef de cozinha em Nova York e em Bali, num restaurante de sushi.</p>
<p>Parece aleatório. Não é. Peixe cru e bloco de espuma pedem a mesma coisa, mão firme, paciência e zero pressa. E quem já remou numa onda de Pipeline sabe muito bem o que uma prancha precisa aguentar.</p></div>''',
                       stamp('motif-kanji.png', 34, rx='6%', by='9%', o=.14, inv=True)))
    p.append(feature_page(10, L2, O + 'arte-no-bloco.jpg', 'Arte sendo posicionada no bloco antes da laminação',
                          'A arte', 'Antes da resina.',
                          'A arte vai no bloco antes da laminação, escolhida junto com quem encomendou. Depois que a resina fecha, não tem volta.',
                          inset=(O + 'arte-cruz.jpg', 'Detalhe da cruz Baltazar Customs na laminação colorida', 28, '3/4', -4)))
    p.append(bleed_page(11, '/images/surf/g/surf-6888.jpg', 'César Baltazar surfando na Indonésia',
                        '<b>05 · Na água.</b> Indonésia. A prancha? Ele mesmo fez.', bw=True, right=True))
    p.append(text_page(12, L2, '''<div class="quote" style="display:flex;flex-direction:column;flex:1">
<blockquote>“Uma prancha deve ser tanto uma obra de arte na parede quanto uma ferramenta na água.”</blockquote>
<cite>César Baltazar</cite>
</div>''', stamp('tiger-white.png', 54, rx='4%', by='8%', r=-3, o=.95)))
    p.append(steps_page(13, L1, '06 · A sua prancha', 'Sua vez.', '/oficina-2', 'Ler a edição nº 02'))
    p.append(back([('/oficina-2', 'Próxima edição: Mão na massa'), ('/', 'baltazarcustomssurfboards.com')]))
    return p


M1, M2 = 'Mão na massa', 'Baltazar Customs'


def edicao2():
    p = []
    p.append(cover(A + 'cesar-shapeando.jpg', 'César Baltazar shapeando um bloco na sala de shape',
                   'Edição nº 02', 'O espaço do shaper', 'Mão na massa',
                   'Segunda visita. Menos papo, mais pó de espuma.'))
    p.append(text_page(2, M2, '''<span class="eyebrow">Nesta edição</span>
<h2 class="serif">Dessa vez a gente ficou quieto e assistiu.</h2>
<ul class="toc">
  <li data-go="2"><span>01</span><span>O bloco</span></li>
  <li data-go="5"><span>02</span><span>Plaina e lixa</span></li>
  <li data-go="6"><span>03</span><span>A bancada</span></li>
  <li data-go="8"><span>04</span><span>A arte</span></li>
  <li data-go="11"><span>05</span><span>Prontas</span></li>
  <li data-go="13"><span>06</span><span>Na água</span></li>
</ul>''', stamp('surfer-white.png', 40, rx='5%', by='9%', r=-4, o=.9)))
    p.append(text_page(3, M1, '''<span class="eyebrow">01 · O bloco</span>
<h2 class="serif">Na primeira visita, a gente trocou ideia. Na segunda, foi mão na massa.</h2>
<p class="lede">O César pôs o bloco no cavalete e mandou ver.</p>
<p class="dropcap">Quase não abriu a boca. Parava, olhava a prancha de lado contra a luz, passava a mão na borda e voltava. Prancha feita na mão aparece devagar, e metade do trampo é só olhar. A gente ficou no canto, fingindo que não estava ali.</p>''',
                       stamp('motif-kanji.png', 70, rx='-8%', by='4%', o=.08, inv=True)))
    p.append(bleed_page(4, A + 'cesar-lixando.jpg', 'César Baltazar de máscara lixando a borda de um bloco',
                        'Pó de espuma pra todo lado. Sem máscara não dá.'))
    p.append(bleed_page(5, A + 'mao-na-borda.jpg', 'Mão do César conferindo a borda da prancha enquanto lixa',
                        'Uma mão lixa, a outra sente a borda.', right=True))
    p.append(text_page(6, M2, '''<span class="eyebrow">02 · Plaina e lixa</span>
<h2 class="serif">Primeiro tira, depois acerta.</h2>
<div class="cols"><p>A plaina faz o trabalho pesado, tirando espuma em passadas finas até o formato aparecer. Uma passada a mais e a prancha vira palito, por isso ele mede e confere o tempo todo.</p>
<p>Depois é lixa, olho e tato. O César passa os dedos pela borda, sente onde sobra e lixa mais um pouco. Repete até a curva ficar do jeito dele. É nesse vai e volta que a prancha ganha personalidade.</p></div>''',
                       stamp('motif-logo.png', 30, rx='7%', by='9%', r=-6, o=.35, inv=True)))
    p.append(collage_page(7, M1, [
        ph(A + 'bancada-ferramentas.jpg', 'Plainas de mão, régua e ferramentas na bancada', 38, x='0', y='0', r=-4, tape=True),
        ph(A + 'regua-shapers.jpg', 'Régua de acrílico na bancada', 34, rx='2%', y='4%', r=3, z=2),
        ph(A + 'blocos-de-lixa.jpg', 'Blocos de lixa empilhados', 35, x='5%', y='47%', r=3, z=3),
        ph(A + 'molde-bancada.jpg', 'Molde de madeira sobre a bancada', 26, rx='3%', y='44%', r=-3, z=2, tape=True),
    ], '03 · A bancada', 'Tudo ao alcance da mão.'))
    p.append(grid_page(8, M2, [
        (A + 'moldes-parede.jpg', 'Moldes de outline encostados na parede', ''),
        (A + 'parede-rabiscos.jpg', 'Medidas anotadas a lápis na parede', ''),
    ], 2, 'As contas da próxima prancha ficam ali na parede, a lápis mesmo.'))
    p.append(text_page(9, M1, '''<span class="eyebrow">04 · A arte</span>
<h2 class="serif">Por último, a cara da prancha.</h2>
<p>A arte entra antes da laminação, aplicada no bloco na mão. Pode ser um desenho que o cliente trouxe, o tigre da casa ou o Carbon Trash.</p>
<p>O Carbon Trash pega retalho de carbono que ia pro lixo e espalha na resina, na mão. Cada retalho cai de um jeito, então não existem duas iguais.</p>''',
                       stamp('tiger-white.png', 46, rx='5%', by='9%', r=-3, o=.9)))
    p.append(feature_page(10, M2, A + 'arte-tigre.jpg', 'Arte do tigre Baltazar Customs na prancha',
                          'A arte', 'O tigre.',
                          'O tigre da Baltazar.'))
    p.append(full_page(11, M1, A + 'cesar-arte-prancha.jpg', 'César ajeitando uma prancha com arte de traço preto na parede',
                       'Parede ou mar? Quem decide é o dono.'))
    p.append(grid_page(12, M2, [
        (A + 'pranchas-prontas.jpg', 'Três pranchas Baltazar prontas na parede verde', ''),
        (A + 'rack-pranchas.jpg', 'Rack de pranchas no ateliê', 'bw'),
        (A + 'prancha-parede.jpg', 'Prancha encostada no canto da sala de shape', ''),
        (A + 'sala-de-shape.jpg', 'O César na sala de shape, com pranchas na parede', ''),
    ], 2, '<b>05 · Prontas.</b> Ou quase. Só falta cair na água.'))
    p.append(bleed_page(13, A + 'cesar-bracos.jpg', 'César Baltazar na sala de shape, de braços pra cima',
                        'O César no lugar dele.', bw=True))
    S = '/images/surf/'
    p.append(grid_page(14, M2, [
        (S + 'g/hugo-carmo-1.jpg', 'Hugo Carmo surfando', 'wide'),
        (S + 'g/hugo-carmo-2.jpg', 'Hugo Carmo surfando', ''),
        (S + 'g/hugo-carmo-3.jpg', 'Hugo Carmo surfando', ''),
        (S + 'g/lucas-carmo-1.jpg', 'Lucas Carmo surfando um tubo', ''),
        (S + 'g/lucas-carmo-2.jpg', 'Lucas Carmo surfando um tubo', ''),
    ], 2, '<b>06 · Na água.</b> Hugo Carmo e Lucas Carmo. É aqui que a prancha mostra se ficou boa.', rows='2.56fr 1.28fr 1fr'))
    p.append(steps_page(15, M1, 'A sua prancha', 'Próxima? A sua.', '/oficina', 'Ler a edição nº 01'))
    p.append(back([('/oficina-3', 'Próxima edição: Resina'), ('/oficina', 'Edição anterior: O espaço do shaper'), ('/', 'baltazarcustomssurfboards.com')]))
    return p


R = '/images/resina/'
R1, R2 = 'Resina', 'Baltazar Customs'


def edicao3():
    p = []
    p.append(cover(R + 'laminando-2.jpg', 'César Baltazar de máscara e luva laminando a borda de uma prancha',
                   'Edição nº 03', 'O espaço do shaper', 'Resina',
                   'Terceira visita. Cheiro de resina e luva amarela.'))
    p.append(text_page(2, R2, """<span class="eyebrow">Nesta edição</span>
<h2 class="serif">O dia em que a prancha ganha casca.</h2>
<ul class="toc">
  <li data-go="2"><span>01</span><span>O plano</span></li>
  <li data-go="5"><span>02</span><span>O tecido</span></li>
  <li data-go="8"><span>03</span><span>A resina</span></li>
  <li data-go="12"><span>04</span><span>O chão</span></li>
  <li data-go="14"><span>05</span><span>Esperando a vez</span></li>
  <li data-go="16"><span>06</span><span>A sua prancha</span></li>
</ul>""", stamp('surfer-white.png', 40, rx='5%', by='9%', r=-4, o=.9)))
    p.append(text_page(3, R1, """<span class="eyebrow">01 · O plano</span>
<h2 class="serif">Antes da resina, o papel.</h2>
<p class="lede">Shape pronto não é prancha pronta. Falta a casca.</p>
<p class="dropcap">É na laminação que o bloco de espuma recebe o tecido de fibra e a resina, e vira prancha de verdade. Antes de abrir a lata, o César prende na parede o desenho de cada uma, com deck, fundo, cor e onde vai cada arte. Depois que a resina fecha, não dá pra voltar atrás.</p>""",
                       stamp('motif-kanji.png', 70, rx='-8%', by='4%', o=.08, inv=True)))
    p.append(feature_page(4, R2, R + 'parede-referencias.jpg', 'César conferindo os desenhos das pranchas presos na parede',
                          '01 · O plano', 'Tudo na parede.',
                          'Deck de um lado, fundo do outro, preso com fita verde. O César confere o desenho antes de qualquer gota de resina.'))
    p.append(full_page(5, R1, R + 'pronta-pra-laminar.jpg', 'Prancha branca com a arte aplicada e as caixas de quilha tampadas, nos cavaletes',
                       'Shape pronto, arte no lugar e as caixas de quilha tampadas com fita. Agora é com a resina.'))
    p.append(text_page(6, R2, """<span class="eyebrow">02 · O tecido</span>
<h2 class="serif">Primeiro o pano.</h2>
<div class="cols"><p>A fibra de vidro chega em rolo. O César estende o tecido por cima do bloco, do bico à rabeta, e corta com sobra pra dobrar na borda depois.</p>
<p>A arte fica por baixo. Com o tecido seco em cima, ela some um pouco. Quando a resina entra, o tecido fica transparente e a arte aparece de novo.</p></div>""",
                       stamp('motif-logo.png', 30, rx='7%', by='9%', r=-6, o=.35, inv=True)))
    p.append(grid_page(7, R1, [
        (R + 'tecido-1.jpg', 'Rolo de fibra de vidro sendo estendido sobre a prancha com a arte', ''),
        (R + 'tecido-2.jpg', 'César alisando a arte com o rodo antes do tecido', ''),
    ], 2, 'Rolo aberto em cima da prancha e o rodo deixando tudo liso, sem bolha.', stack=True))
    p.append(bleed_page(8, R + 'tecido-cobrindo.jpg', 'Tecido de fibra de vidro cobrindo a prancha inteira, sobrando nas bordas',
                        'Tecido estendido de ponta a ponta, sobrando nas bordas.'))
    p.append(text_page(9, R2, """<span class="eyebrow">03 · A resina</span>
<h2 class="serif">Luva, máscara e mão rápida.</h2>
<p class="lede">Com a resina não dá pra parar no meio.</p>
<p>Ela começa a endurecer rápido, então o César não perde tempo: espalha, puxa o excesso com o rodo, dobra a sobra do tecido na borda e já passa pro outro lado. A máscara com filtro não é enfeite, porque o cheiro é forte.</p>""",
                       stamp('tiger-white.png', 46, rx='5%', by='9%', r=-3, o=.9)))
    p.append(feature_page(10, R1, R + 'laminando-1.jpg', 'César de máscara laminando a prancha sobre o cavalete',
                          '03 · A resina', 'Puxa e dobra.',
                          'A sobra do tecido vai sendo dobrada na borda enquanto a resina ainda está mole.',
                          inset=(R + 'resina-verde.jpg', 'Resina escorrida e endurecida em cima de um cavalete', 28, '3/4', 4)))
    p.append(full_page(11, R2, R + 'rodo.jpg', 'César puxando a resina com o rodo amarelo na prancha',
                       'O rodo espalha a resina e tira o excesso. Resina sobrando é peso a mais na prancha.'))
    p.append(grid_page(12, R1, [
        (R + 'cavaletes-resina.jpg', 'Cavaletes de laminação cobertos de resina escorrida', ''),
        (R + 'laminando-2.jpg', 'César dobrando o tecido na borda da prancha', ''),
    ], 2, 'Os cavaletes guardam cada prancha que já passou por ali, uma camada de resina em cima da outra.', stack=True))
    p.append(text_page(13, R2, """<span class="eyebrow">04 · O chão</span>
<h2 class="serif">Ninguém pintou.</h2>
<p class="lede">Cada prancha deixa umas gotas da cor dela no chão.</p>
<p>Junta anos disso e o piso da sala de laminação vira isso aqui: azul de uma, vermelho de outra, pó de espuma e fiapo de fibra por cima de tudo.</p>""",
                       stamp('motif-kanji.png', 34, rx='6%', by='9%', o=.14, inv=True)))
    p.append(grid_page(14, R1, [
        (R + 'chao-1.jpg', 'Piso da sala de laminação coberto de respingos de resina azul e rosa', 'wide'),
        (R + 'chao-2.jpg', 'Respingos de resina vermelha e azul sobre papel', ''),
        (R + 'chao-3.jpg', 'Respingos de resina azul, rosa e vermelha no chão', ''),
    ], 2, '<b>04 · O chão.</b> Foi pingando.'))
    p.append(grid_page(15, R2, [
        (R + 'canto-fibra.jpg', 'Canto da sala com rolos de fibra de vidro, mangueiras e um tambor', ''),
        (R + 'rack-parede.jpg', 'Rack na parede com pranchas coloridas', ''),
    ], 2, '<b>05 · Esperando a vez.</b> Rolos de fibra de um lado, pranchas no rack do outro.'))
    p.append(full_page(16, R1, R + 'tecido-3.jpg', 'Prancha nos cavaletes com o tecido enrolado, na frente do rack de pranchas',
                       'Uma no cavalete, as outras no rack. A fila anda.'))
    p.append(steps_page(17, R2, '06 · A sua prancha', 'A próxima casca pode ser a sua.', '/oficina-2', 'Ler a edição nº 02'))
    p.append(back([('/oficina-2', 'Edição anterior: Mão na massa'), ('/oficina', 'Edição nº 01: O espaço do shaper'), ('/', 'baltazarcustomssurfboards.com')]))
    return p


def build(path, pages):
    f = ROOT / path
    s = f.read_text()
    head = s[:s.index('<style>')]
    tail = s[s.index('<div id="curl"'):]
    head = head.replace('<meta name="theme-color" content="#e9e7e2"/>', '<meta name="theme-color" content="#000000"/>')
    body = '\n\n'.join(pages)
    html = (head + '<style>' + CSS + '</style>\n</head>\n<body>\n\n<main class="stage">\n  <div class="book-wrap">\n    <div id="book" class="book">\n\n'
            + body + '\n\n    </div>\n  </div>\n</main>\n\n' + tail)
    f.write_text(html)


build('oficina.html', edicao1())
build('oficina-2.html', edicao2())
build('oficina-3.html', edicao3())
print('ok')
