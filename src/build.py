# -*- coding: utf-8 -*-
"""Builds the Otaru Akaiwa static site."""
import os, json, html, shutil, re
from data import ZONES, PAGES, TIMELINE, GLOSSARY, PARKING
from extras import EXTRA_CSS, SEARCH_JS, MAP_JS
from protection import annotate, PRO_LABEL, PRO_COLOR, PRO_ORDER
from topoui import TOPO_CSS, TOPO_JS, topo_block
import pwa
import json as _json0

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC  = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(ROOT, "docs")           # published site (GitHub Pages)
IMG  = os.path.join(OUT, "img")             # page scans: committed, never regenerated
TOPO_BUILD = os.path.join(ROOT, "build", "topo")

FREE_SCALE = ["5a","5b","5c","6a","6a+","6b","6b+","6c","6c+","7a","7a+","7b","7b+","7c","7c+","8a","8a+","8b","8b+","8c"]
ALP_SCALE  = ["II","III","III+","IV−","IV","IV+","V−","V","V+","VI−","VI","VI+"]

def grade_pos(grade, kind):
    """Return 0..1 position on the relevant scale, or None."""
    if not grade or grade == "—": return None
    g = grade.split("/")[0].strip()
    scale = FREE_SCALE if kind == "free" else ALP_SCALE
    if g in scale:
        return scale.index(g) / (len(scale) - 1)
    for token in re.split(r"[ /]", grade):
        token = token.strip()
        if token in scale:
            return scale.index(token) / (len(scale) - 1)
    return None

def grade_band(grade, kind):
    """Coarse band for filtering."""
    p = grade_pos(grade, kind)
    if p is None: return "other"
    if kind == "alpine":
        i = ALP_SCALE.index(grade.split("/")[0].strip()) if grade.split("/")[0].strip() in ALP_SCALE else None
        if i is None: return "other"
        return "alp-easy" if i <= 4 else ("alp-mid" if i <= 7 else "alp-hard")
    g = grade.split("/")[0].strip()
    if g not in FREE_SCALE: return "other"
    i = FREE_SCALE.index(g)
    if i <= 3:  return "f5"     # 5a-6a
    if i <= 6:  return "f6a"    # 6a+-6b+
    if i <= 8:  return "f6c"    # 6c-6c+
    if i <= 11: return "f7a"    # 7a-7b
    if i <= 14: return "f7b"    # 7b+-7c+
    return "f8"

CSS = r"""
/* ============ tokens ============ */
:root{
  --sea:#06272E; --sea-2:#0C3A44; --sea-deep:#03161B;
  --paper:#F1F3EF; --paper-2:#E6EAE4; --card:#FFFFFF;
  --ink:#16211F; --ink-2:#4A5A57; --ink-3:#7C8B88;
  --rock:#8C3A22;
  --alpine:#C8202A;      /* red topo line = alpine route */
  --free:#17629E;        /* blue topo line = free route */
  --rule:#D3DAD4;
  --maxw:1180px;
  --fd:"IBM Plex Sans Condensed",-apple-system,BlinkMacSystemFont,sans-serif;
  --fb:"IBM Plex Sans JP","IBM Plex Sans",-apple-system,BlinkMacSystemFont,sans-serif;
  --fm:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{animation:none!important;transition:none!important}}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--fb);font-size:16.5px;line-height:1.62;-webkit-font-smoothing:antialiased}
img{max-width:100%;display:block}
a{color:inherit}
.wrap{max-width:var(--maxw);margin:0 auto;padding:0 24px}
.narrow{max-width:760px}

/* ============ masthead ============ */
.mast{position:sticky;top:0;z-index:60;background:rgba(6,39,46,.97);backdrop-filter:blur(10px);border-bottom:1px solid rgba(255,255,255,.1)}
.mast .wrap{display:flex;align-items:center;gap:22px;height:56px}
.mark{font-family:var(--fd);font-weight:700;color:#fff;text-decoration:none;letter-spacing:.16em;text-transform:uppercase;font-size:14px;white-space:nowrap}
.mark span{color:#8FB0A8;font-weight:600}
.mnav{margin-left:auto;display:flex;gap:20px;align-items:center}
.mnav a{color:#B9CBC6;text-decoration:none;font-size:13.5px;letter-spacing:.03em;padding:4px 0;border-bottom:1.5px solid transparent}
.mnav a:hover,.mnav a[aria-current]{color:#fff;border-bottom-color:currentColor}
@media(max-width:860px){.mnav{gap:14px}.mnav a{font-size:12.5px}.mark{font-size:12.5px}}
@media(max-width:600px){.mnav a.opt{display:none}}

/* ============ hero ============ */
.hero{position:relative;background:var(--sea-deep);overflow:hidden}
.hero-img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.5}
.hero-shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(3,22,27,.4) 0%,rgba(3,22,27,.55) 45%,rgba(3,22,27,.92) 100%)}
.hero-in{position:relative;padding:96px 0 52px;color:#fff}
.hero-eyebrow{font-family:var(--fm);font-size:12px;letter-spacing:.22em;text-transform:uppercase;color:#8FB0A8;margin:0 0 20px}
.hero-ja{font-family:var(--fd);font-weight:700;font-size:clamp(76px,15vw,190px);line-height:.82;letter-spacing:.02em;margin:0}
.hero-en{font-family:var(--fd);font-weight:700;text-transform:uppercase;letter-spacing:.13em;font-size:clamp(17px,2.4vw,27px);margin:20px 0 0;color:#EAF2EF}
.hero-sub{max-width:640px;margin:20px 0 0;font-size:17px;color:#C6D6D1;line-height:1.6}
.hero-stats{display:flex;flex-wrap:wrap;gap:34px;margin:38px 0 0;padding-top:26px;border-top:1px solid rgba(255,255,255,.16)}
.stat b{display:block;font-family:var(--fd);font-weight:700;font-size:34px;line-height:1;color:#fff}
.stat span{font-family:var(--fm);font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#8FB0A8}

/* zone hero variant */
.hero.zone .hero-in{padding:78px 0 44px}
.hero.zone .hero-ja{font-size:clamp(58px,11vw,132px)}

/* ============ sections ============ */
section{padding:72px 0}
section.tight{padding:48px 0}
.shead{display:flex;align-items:baseline;gap:16px;margin:0 0 30px;padding-bottom:14px;border-bottom:2px solid var(--ink)}
.shead h2{font-family:var(--fd);font-weight:700;text-transform:uppercase;letter-spacing:.09em;font-size:24px;margin:0}
.shead .n{font-family:var(--fm);font-size:12px;color:var(--ink-3);letter-spacing:.1em;margin-left:auto}
h3{font-family:var(--fd);font-weight:700;font-size:21px;letter-spacing:.03em;margin:34px 0 12px}
p{margin:0 0 15px}
.lede{font-size:19px;line-height:1.55;color:var(--ink-2)}

/* ============ zone grid ============ */
.zgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:20px}
.zcard{position:relative;display:block;text-decoration:none;background:var(--card);border:1px solid var(--rule);overflow:hidden;transition:transform .22s ease,box-shadow .22s ease}
.zcard:hover{transform:translateY(-3px);box-shadow:0 12px 30px rgba(6,39,46,.13)}
.zcard .tab{position:absolute;left:0;top:0;bottom:0;width:7px;background:var(--zc);z-index:2}
.zcard figure{margin:0;aspect-ratio:16/10;overflow:hidden;background:var(--paper-2)}
.zcard figure img{width:100%;height:100%;object-fit:cover;transition:transform .5s ease}
.zcard:hover figure img{transform:scale(1.04)}
.zcard .body{padding:18px 20px 20px 26px}
.zcard .zn{font-family:var(--fm);font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--zc);font-weight:600}
.zcard h3{margin:6px 0 2px;font-size:22px}
.zcard .ja{font-size:14px;color:var(--ink-3);margin:0 0 8px}
.zcard p{font-size:14.5px;color:var(--ink-2);margin:0;line-height:1.5}
.zcard .cnt{margin-top:12px;font-family:var(--fm);font-size:11.5px;color:var(--ink-3);letter-spacing:.06em}

/* ============ crag / routes ============ */
.crag{margin:0 0 12px;background:var(--card);border:1px solid var(--rule)}
.crag>summary{list-style:none;cursor:pointer;padding:18px 22px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.crag>summary::-webkit-details-marker{display:none}
.crag>summary:hover{background:var(--paper-2)}
.crag .cname{font-family:var(--fd);font-weight:700;font-size:21px;letter-spacing:.02em}
.crag .cja{font-size:14.5px;color:var(--ink-3)}
.crag .cglos{font-size:13.5px;color:var(--ink-3);font-style:italic}
.crag .cmeta{margin-left:auto;display:flex;align-items:center;gap:12px}
.chev{width:11px;height:11px;border-right:2px solid var(--ink-3);border-bottom:2px solid var(--ink-3);transform:rotate(45deg);transition:transform .2s}
details[open]>summary .chev{transform:rotate(-135deg)}
.cbody{padding:0 22px 24px}
.cblurb{color:var(--ink-2);font-size:15.5px;max-width:70ch;margin:0 0 18px}

.pill{font-family:var(--fm);font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;padding:3px 8px;border:1px solid var(--rule);color:var(--ink-2);white-space:nowrap}
.pill.n{color:var(--ink-3)}
a.pill.map{text-decoration:none;border-color:#B9C6BF;color:var(--sea-2);background:#EDF2EE}
a.pill.map:hover{background:var(--sea);color:#fff;border-color:var(--sea)}

/* route table */
table.rt{width:100%;border-collapse:collapse;font-size:15px}
table.rt th{font-family:var(--fm);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--ink-3);text-align:left;font-weight:500;padding:0 10px 8px 0;border-bottom:1px solid var(--rule)}
table.rt td{padding:13px 10px 13px 0;border-bottom:1px solid var(--rule);vertical-align:top}
table.rt tr:last-child td{border-bottom:0}
.rnum{font-family:var(--fm);font-size:12.5px;color:var(--ink-3);width:40px;white-space:nowrap}
.rname{font-weight:600;line-height:1.3}
.rname .ja{display:block;font-weight:400;font-size:13px;color:var(--ink-3);margin-top:1px}
.rgrade{font-family:var(--fm);font-weight:500;font-size:14.5px;white-space:nowrap;width:112px}
.rgrade .orig{display:block;font-size:11px;color:var(--ink-3);font-weight:400}
.rlen{font-family:var(--fm);font-size:12.5px;color:var(--ink-2);white-space:nowrap;width:104px}
.rnote{color:var(--ink-2);font-size:14.5px;line-height:1.5}
.stars{color:var(--rock);letter-spacing:.05em;font-size:12px;white-space:nowrap}
.warn{color:var(--alpine);font-weight:500}

/* the kind marker: red = alpine, blue = free — the book's own topo convention */
.kind{display:inline-block;width:3px;height:100%;min-height:20px;vertical-align:top}
td.kcell{width:16px;padding-right:0;position:relative}
td.kcell i{position:absolute;left:0;top:12px;bottom:12px;width:3px;background:var(--k)}

/* grade bar */
.gbar{position:relative;height:3px;background:var(--paper-2);margin-top:6px;width:88px}
.gbar i{position:absolute;top:-2px;width:7px;height:7px;background:var(--k);border-radius:50%;transform:translateX(-50%)}

/* ============ figures ============ */
.figs{display:grid;gap:16px;margin:22px 0 0}
.fig{margin:0;border:1px solid var(--rule);background:var(--card)}
.fig img{width:100%;cursor:zoom-in;background:var(--paper-2)}
.fig figcaption{font-family:var(--fm);font-size:11.5px;color:var(--ink-3);padding:9px 12px;letter-spacing:.04em;border-top:1px solid var(--rule)}

/* ============ callouts ============ */
.alert,.note{padding:14px 18px;font-size:15px;margin:0 0 15px;border-left:3px solid}
.alert{background:#FCEEEE;border-color:var(--alpine);color:#6E1A1F}
.note{background:#EDF2EE;border-color:var(--sea-2);color:#26443F}
.callout{background:var(--sea);color:#DCE8E4;padding:30px 32px;border-left:4px solid var(--rock)}
.callout h3{color:#fff;margin-top:0}
.callout a{color:#9FC4BB}

/* ============ picker ============ */
.pick{width:100%;border-collapse:collapse;font-size:15.5px;background:var(--card);border:1px solid var(--rule)}
.pick td{padding:13px 16px;border-bottom:1px solid var(--rule)}
.pick tr:last-child td{border-bottom:0}
.pick td:first-child{font-weight:600;width:36%}
.pick a{color:var(--sea-2);text-decoration:none;border-bottom:1px solid rgba(23,98,158,.3)}
.pick a:hover{border-bottom-color:currentColor}

/* ============ filter UI ============ */
.filters{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 8px}
.filters input[type=search]{font-family:var(--fb);font-size:15px;padding:9px 13px;border:1px solid var(--rule);background:var(--card);min-width:230px;flex:1}
.filters input[type=search]:focus{outline:2px solid var(--sea-2);outline-offset:-1px}
.chip{font-family:var(--fm);font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;padding:7px 12px;border:1px solid var(--rule);background:var(--card);cursor:pointer;color:var(--ink-2)}
.chip[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}
.chip.k-alpine[aria-pressed=true]{background:var(--alpine);border-color:var(--alpine)}
.chip.k-free[aria-pressed=true]{background:var(--free);border-color:var(--free)}
.fcount{font-family:var(--fm);font-size:12px;color:var(--ink-3);margin:14px 0}
tr.hid{display:none}
.rzone{font-family:var(--fm);font-size:11px;letter-spacing:.06em;text-transform:uppercase}
.rzone a{color:var(--zc);text-decoration:none}
.rzone a:hover{text-decoration:underline}

/* ============ timeline ============ */
.tl{border-left:2px solid var(--rule);padding-left:26px;margin-left:6px}
.tl .ev{position:relative;padding:0 0 26px}
.tl .ev::before{content:"";position:absolute;left:-33px;top:7px;width:9px;height:9px;background:var(--rock);border-radius:50%}
.tl .yr{font-family:var(--fm);font-size:12.5px;letter-spacing:.1em;color:var(--rock);font-weight:500}
.tl p{margin:3px 0 0;color:var(--ink-2);font-size:15.5px}

/* ============ glossary ============ */
.gloss{width:100%;border-collapse:collapse;font-size:15px;background:var(--card);border:1px solid var(--rule)}
.gloss td{padding:11px 14px;border-bottom:1px solid var(--rule);vertical-align:top}
.gloss tr:last-child td{border-bottom:0}
.gloss td:first-child{font-weight:600;white-space:nowrap;width:150px}
.gloss td:nth-child(2){font-size:13.5px;color:var(--ink-3);white-space:nowrap;width:130px}

/* ============ page archive ============ */
.arch{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:14px;margin-top:18px}
.arch a{text-decoration:none;border:1px solid var(--rule);background:var(--card);display:block}
.arch a:hover{border-color:var(--sea-2)}
.arch img{width:100%;aspect-ratio:4/3;object-fit:cover;background:var(--paper-2)}
.arch span{display:block;font-family:var(--fm);font-size:10.5px;color:var(--ink-3);padding:7px 9px;letter-spacing:.04em}

/* ============ prev/next ============ */
.pn{display:flex;gap:14px;flex-wrap:wrap;margin-top:44px;padding-top:24px;border-top:1px solid var(--rule)}
.pn a{flex:1;min-width:230px;text-decoration:none;border:1px solid var(--rule);background:var(--card);padding:16px 18px;border-left:5px solid var(--zc2)}
.pn a:hover{background:var(--paper-2)}
.pn small{font-family:var(--fm);font-size:10.5px;letter-spacing:.13em;text-transform:uppercase;color:var(--ink-3)}
.pn b{display:block;font-family:var(--fd);font-size:19px;margin-top:3px}

/* ============ footer ============ */
footer{background:var(--sea-deep);color:#93A9A4;padding:52px 0 40px;font-size:14px;margin-top:60px}
footer a{color:#B9CBC6}
footer h4{font-family:var(--fd);text-transform:uppercase;letter-spacing:.12em;font-size:13px;color:#fff;margin:0 0 12px}
.fgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:34px}
.fgrid p{font-size:13.5px;line-height:1.6}

/* ============ lightbox ============ */
#lb{position:fixed;inset:0;background:rgba(3,22,27,.96);z-index:200;display:none;align-items:center;justify-content:center;padding:24px;cursor:zoom-out}
#lb.on{display:flex}
#lb img{max-width:100%;max-height:92vh;object-fit:contain;cursor:default}
#lb .cap{position:absolute;bottom:14px;left:0;right:0;text-align:center;color:#9FB5B0;font-family:var(--fm);font-size:12px;padding:0 20px}
#lb .x{position:absolute;top:16px;right:20px;color:#fff;font-size:30px;line-height:1;background:none;border:0;cursor:pointer;font-family:var(--fd)}

:focus-visible{outline:2px solid var(--rock);outline-offset:2px}
@media(max-width:720px){
  section{padding:52px 0}
  .wrap{padding:0 18px}
  table.rt .rlen,table.rt th.hlen{display:none}
  .crag>summary{padding:15px 16px}
  .cbody{padding:0 16px 20px}
  .hero-stats{gap:22px}
  .pick td:first-child{width:auto}
}
"""

JS = r"""
// lightbox
(function(){
  var lb=document.getElementById('lb'), im=lb.querySelector('img'), cp=lb.querySelector('.cap');
  document.addEventListener('click',function(e){
    var t=e.target;
    if(t.matches('.fig img, .arch img')){
      var full=t.getAttribute('data-full')||t.src;
      im.src=full; cp.textContent=t.alt||''; lb.classList.add('on');
      document.body.style.overflow='hidden';
    } else if(t.closest('#lb') && !t.matches('#lb img')){
      lb.classList.remove('on'); im.src=''; document.body.style.overflow='';
    }
  });
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape'&&lb.classList.contains('on')){lb.classList.remove('on');im.src='';document.body.style.overflow='';}
  });
})();
// open a crag if linked directly
(function(){
  if(location.hash){
    var el=document.querySelector(location.hash);
    if(el&&el.tagName==='DETAILS'){el.open=true;setTimeout(function(){el.scrollIntoView()},60);}
  }
})();
"""


HASH_FIX = r"""
// open a crag when navigated to by hash, including same-page hash changes
(function(){
  function openHash(){
    if(!location.hash) return;
    var el;
    try{ el=document.querySelector(location.hash); }catch(e){ return; }
    if(el&&el.tagName==='DETAILS'&&!el.open){
      el.open=true;
      setTimeout(function(){el.scrollIntoView({block:'start'})},60);
    }
  }
  openHash();
  window.addEventListener('hashchange',openHash);
})();
"""

FILTER_JS = r"""
(function(){
  var rows=[].slice.call(document.querySelectorAll('#idx tbody tr'));
  var q=document.getElementById('q');
  var chips=[].slice.call(document.querySelectorAll('.chip'));
  var count=document.getElementById('fcount');
  var state={pro:null,kind:null,band:null,zone:null};
  function apply(){
    var term=(q.value||'').toLowerCase().trim();
    var n=0;
    rows.forEach(function(r){
      var ok=true;
      if(term){ ok = r.getAttribute('data-s').indexOf(term)>-1; }
      if(ok&&state.pro)  ok = r.getAttribute('data-p')===state.pro;
      if(ok&&state.kind) ok = r.getAttribute('data-k')===state.kind;
      if(ok&&state.band) ok = r.getAttribute('data-b')===state.band;
      if(ok&&state.zone) ok = r.getAttribute('data-z')===state.zone;
      r.classList.toggle('hid',!ok);
      if(ok)n++;
    });
    count.textContent=n+' of '+rows.length+' routes';
  }
  chips.forEach(function(c){
    c.addEventListener('click',function(){
      var g=c.getAttribute('data-g'), v=c.getAttribute('data-v');
      var on=c.getAttribute('aria-pressed')==='true';
      chips.filter(function(o){return o.getAttribute('data-g')===g}).forEach(function(o){o.setAttribute('aria-pressed','false')});
      state[g]= on?null:v;
      if(!on)c.setAttribute('aria-pressed','true');
      apply();
    });
  });
  q.addEventListener('input',apply);
  apply();
})();
"""

def esc(s): return s

def head(title, desc, extra=""):
    pwa_head = pwa.HEAD_TAGS
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans+Condensed:wght@600;700&family=IBM+Plex+Sans+JP:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
{pwa_head}{extra}
</head><body>"""

def mast(cur=""):
    def a(href,label,opt=False):
        c=' aria-current="page"' if cur==href else ''
        o=' class="opt"' if opt else ''
        return f'<a href="{href}"{c}{o}>{label}</a>'
    return f"""<header class="mast"><div class="wrap">
<a class="mark" href="index.html">OTARU <span>赤岩</span></a>
<nav class="mnav">
{a('index.html','Guide')}
{a('routes.html','Routes')}
{a('access.html','Access')}
{a('map.html','Map')}
{a('history.html','History',True)}
{a('pages.html','Scans',True)}
<button class="searchbtn" aria-label="Search the guide"><span>Search</span> <kbd>/</kbd></button>
</nav></div></header>
<div id="sr" role="dialog" aria-modal="true" aria-label="Search">
 <div class="sbox">
  <input type="search" placeholder="Search routes, crags, grades… (English or 日本語)" aria-label="Search query" autocomplete="off">
  <div class="sres"></div>
  <div class="shint"><span>↑↓ navigate</span><span>↵ open</span><span>esc close</span></div>
 </div>
</div>"""

FOOT = """<footer><div class="wrap"><div class="fgrid">
<div><h4>Source</h4><p>Translated from the <em>Akaiwa Climbing Guidebook</em> (赤岩クライミングガイドブック), published 31 July 2014 by the Akaiwa Guidebook Council, representative Atsuhiko Tonohira. ISBN 978-4-89391-720-1.</p></div>
<div><h4>Rights</h4><p>The Council released the guidebook as free PDF data in March 2026 and has given permission for this English edition. Copyright remains with the original authors. Commercial use requires their permission: <a href="mailto:tonohira@hotmail.com">tonohira@hotmail.com</a>.</p></div>
<div><h4>Warning</h4><p>Climbing at Akaiwa is dangerous. Much fixed protection is decades-old rusted iron, several walls are actively collapsing, and the guidebook records seven fatalities. Neither the original authors nor this translation accept any liability. Carry a rack, test everything, wear a helmet.</p></div>
</div></div></footer>
<div id="lb"><button class="x" aria-label="Close">&times;</button><img alt=""><div class="cap"></div></div>
<script src="app.js"></script></body></html>"""

def figs(imgs, cls="figs"):
    if not imgs: return ""
    out=[f'<div class="{cls}">']
    for f,c in imgs:
        out.append(f'<figure class="fig"><img src="img/web/{f}" data-full="img/full/{f}" alt="{c}" loading="lazy" width="1100"><figcaption>{c}</figcaption></figure>')
    out.append('</div>')
    return "".join(out)

def maplink(coord, acc):
    if not coord:
        return '<span class="pill n">trail approach</span>'
    label = "Map" if acc=="exact" else "Map ≈"
    return f'<a class="pill map" href="https://maps.google.com/?q={coord}" target="_blank" rel="noopener">📍 {label}</a>'

def route_rows(routes, zone_color, with_zone=None):
    out=[]
    for r in routes:
        k = r["kind"]
        pro = r.get("pro","trad")
        kc = PRO_COLOR[pro]
        pos = grade_pos(r["grade"], k)
        bar = ""
        if pos is not None:
            bar = f'<div class="gbar" style="--k:{kc}"><i style="left:{pos*100:.0f}%"></i></div>'
        stars = '<span class="stars">'+('★'*r["stars"])+'</span>' if r["stars"] else ''
        orig = f'<span class="orig">{r["orig"]}</span>' if r["orig"] else ''
        ja = f'<span class="ja">{r["ja"]}</span>' if r["ja"] else ''
        zc = ""
        if with_zone:
            zc = f'<td class="rzone" style="--zc:{with_zone[2]}"><a href="{with_zone[0]}">{with_zone[1]}</a></td>'
        badge = f'<span class="pbadge p-{pro}">{PRO_LABEL[pro][0]}</span>'
        if r.get("aid"): badge += '<span class="pbadge p-aid">Aid</span>'
        out.append(
          f'<tr class="rt-row" data-n="{r["n"]}" style="--rowk:{kc}" data-k="{k}" data-p="{pro}" data-b="{grade_band(r["grade"],k)}" data-z="{with_zone[1] if with_zone else ""}" '
          f'data-s="{html.escape((str(r["n"])+" "+r["en"]+" "+r["ja"]+" "+r["grade"]+" "+r["orig"]).lower(), quote=True)}">'
          f'<td class="kcell"><i style="--k:{kc}"></i></td>'
          f'<td class="rnum"><span class="numlink">{r["n"]}</span></td>'
          f'<td class="rname">{r["en"]} {stars}{badge}{ja}</td>'
          f'<td class="rgrade">{r["grade"]}{orig}{bar}</td>'
          f'<td class="rlen">{r["length"]}</td>'
          f'{zc}'
          f'<td class="rnote">{r["note"]}</td></tr>')
    return "".join(out)


def build_search_and_map(OUTDIR, total_routes, total_crags):
    import json as _json
    entries=[]; pts={}
    for z in ZONES:
        entries.append({"t":z["en"].replace("&amp;","&"),"j":z["ja"],"u":f"zone-{z['id']}.html",
                        "s":f"{len(z['crags'])} crags","k":"zone","c":z["color"]})
        for c in z["crags"]:
            url=f"zone-{z['id']}.html#{c['id']}"
            cn=c["en"].replace("&amp;","&")
            entries.append({"t":cn,"j":c["ja"],"u":url,
                            "s":f"{len(c['routes'])} routes \u00b7 "+z["en"].replace("&amp;","&"),
                            "k":"crag","c":z["color"]})
            for r in c["routes"]:
                nm=r["en"].replace("&amp;","&")
                entries.append({"t":nm,"j":r["ja"],"u":url,
                                "g":r["grade"] if r["grade"]!="\u2014" else "",
                                "s":PRO_LABEL[r.get("pro","trad")][0]+" \u00b7 "+cn+" \u00b7 "+z["en"].replace("&amp;","&"),
                                "k":"route","c":z["color"]})
            if c["map"]:
                lat,lng=c["map"].split(",")
                key=c["map"]
                pts.setdefault(key,{"lat":float(lat),"lng":float(lng),"c":z["color"],
                                    "a":c["acc"],"z":z["en"].replace("&amp;","&"),"items":[],"n":"",
                                    "pro":{k:0 for k in PRO_LABEL}})
                pts[key]["items"].append({"n":cn,"u":url,"r":f"{len(c['routes'])} routes","pro":c["pro_tally"]})
                for kk,vv in c["pro_tally"].items(): pts[key]["pro"][kk]+=vv
    for p in ("access.html","routes.html","history.html","pages.html","map.html","index.html"):
        pass
    for t,u,d in [("Access & safety","access.html","Travel, approaches, hazards"),
                  ("All routes","routes.html","Filterable index"),
                  ("Map","map.html","Every location"),
                  ("History & glossary","history.html","1926\u20132014"),
                  ("Guidebook scans","pages.html","88 original pages")]:
        entries.append({"t":t,"j":"","u":u,"s":d,"k":"page"})
    _json.dump(entries, open(f"{OUTDIR}/search.json","w"), ensure_ascii=False, separators=(",",":"))

    # the parking lot doubles as the approximate reference for some crags, so merge
    # anything sharing its exact coordinate into one pin rather than stacking markers
    lat,lng=PARKING.split(",")
    park=pts.pop(PARKING, None)
    pmark={"lat":float(lat),"lng":float(lng),"c":"#16211F","a":"exact","park":True,
           "n":"Akaiwa Pass parking \u8d64\u5ca9\u5ce0\u99d0\u8eca\u5834",
           "z":"Start here \u00b7 about 20 spaces","items":[]}
    if park:
        pmark["z"]="Start here \u00b7 crags below are approximated to this point"
        pmark["items"]=park["items"]
    plist=[pmark]
    for k,v in pts.items():
        v=dict(v)
        if len(v["items"])==1: v["n"]=v["items"][0]["n"]
        else: v["n"]=f"{len(v['items'])} crags \u2014 {v['z']}"
        plist.append(v)

    zlegend="".join(f'<span><i style="background:{z["color"]}"></i>{z["en"]}</span>' for z in ZONES)
    mp = head("Map \u2014 Otaru Akaiwa Climbing Guide","Interactive map of every crag at Otaru Akaiwa, with directions.",
              '<link rel="stylesheet" href="vendor/leaflet.css">')
    mp += mast("map.html")
    mp += f"""
<section>
 <div class="wrap">
  <div class="shead"><h2>Every location</h2><span class="n">{len(plist)} pins \u00b7 tap a pin for routes and directions</span></div>
  <div class="mapfilter"><span class="lbl">Show crags with</span>
    <button class="chip p-sport" data-v="sport" aria-pressed="false">Sport routes</button>
    <button class="chip p-trad"  data-v="trad"  aria-pressed="false">Trad routes</button>
    <button class="chip p-boulder" data-v="boulder" aria-pressed="false">Boulders</button>
  </div>
  <div id="map"></div>
  <div class="maplegend">{zlegend}<span><i class="dash"></i>dashed = approximate</span></div>
  <p class="mapnote">The guidebook contains only hand-drawn maps and no coordinates. Solid pins are verified crag coordinates; dashed pins mark the nearest confirmed reference point, with the crag description carrying the last hundred metres. Where several crags share one reference point they are grouped into a single pin. Nothing here is invented.</p>
 </div>
</section>
<section class="tight">
 <div class="wrap narrow">
  <div class="shead"><h2>Getting to the pass</h2></div>
  <p>Everything starts from the <a href="https://maps.google.com/?q={PARKING}" target="_blank" rel="noopener">Akaiwa Pass parking lot</a>, four kilometres north of central Otaru. From there the Otaru Nature Trail runs east to the small towers, the Big Wall and the ridges, and west to Naka-Akaiwa, the West Wall and the Three Towers.</p>
  <p><a href="access.html"><strong>Full access notes, approach times and hazards \u2192</strong></a></p>
 </div>
</section>
<script src="vendor/leaflet.js"></script>
<script>window.MAPPTS={_json.dumps(plist, ensure_ascii=False)};</script>
<script>{MAP_JS}</script>"""
    mp += FOOT
    open(f"{OUTDIR}/map.html","w").write(mp)
    return len(entries), len(plist)


def topo_hint(has_topo):
    if has_topo:
        return ('<p class="topohint">The <b>numbered circles printed on the diagram</b> are the same numbers '
                'as the list below \u2014 find the number, and you have the route. Tapping a route highlights '
                'the guidebook\u2019s own <b>red trad lines</b> or <b>blue sport lines</b> and fades the rest, '
                'which narrows the picture down to the right family of lines; the printed number then tells '
                'you which one. Per-line highlighting isn\u2019t possible from a scan, so nothing here guesses '
                'at a route\u2019s exact path.</p>')
    return ('<p class="topohint">This crag\u2019s topo is a photograph rather than a drawn diagram, so '
            'the route lines can\u2019t be highlighted. The <b>numbers on the picture</b> match the '
            'numbers below, and the English key gives each name.</p>')

def pro_pills(c):
    t=c.get("pro_tally",{})
    out=""
    for p in ("sport","trad","mixed","boulder"):
        if t.get(p):
            out+=f'<span class="pbadge p-{p}">{t[p]} {PRO_LABEL[p][0].lower()}</span>'
    return out

def zone_map_block(zpl, z):
    if not zpl:
        return ('<div class="shead" style="margin-top:44px"><h2>Location</h2></div>'
                '<p class="note">No verified coordinates exist for this zone. Navigate to the '
                '<a href="https://www.google.com/maps/search/?api=1&query=%E8%A5%BF%E8%B5%A4%E5%B2%A9%E5%B1%B1">Nishi-Akaiwa-yama trail</a> '
                'and follow the approach descriptions above. <a href="map.html">See the full map \u2192</a></p>')
    nexact=sum(1 for v in zpl if v.get("a")=="exact" and not v.get("park"))
    return (f'<div class="shead" style="margin-top:44px"><h2>Where these crags are</h2>'
            f'<span class="n">{len(zpl)-1} pin{"s" if len(zpl)-1!=1 else ""} \u00b7 {nexact} verified</span></div>'
            f'<div class="mapfilter"><span class="lbl">Show crags with</span>'
            f'<button class="chip p-sport" data-v="sport" aria-pressed="false">Sport</button>'
            f'<button class="chip p-trad" data-v="trad" aria-pressed="false">Trad</button></div>'
            f'<div id="map" class="mini"></div>'
            f'<div class="maplegend"><span><i style="background:{z["color"]}"></i>{z["en"]}</span>'
            f'<span><i style="background:#16211F"></i>Parking</span>'
            f'<span><i class="dash"></i>dashed = approximate</span>'
            f'<span style="margin-left:auto"><a href="map.html" style="color:var(--sea-2)">All zones on one map \u2192</a></span></div>')

# ------------------------------------------------------------------ pages
def build():
    PRO_COUNTS = annotate(ZONES)
    # docs/img holds the page scans and is committed; it is never regenerated.
    # Everything else under docs/ is generated output and gets replaced.
    if not os.path.isdir(os.path.join(IMG, "full")):
        raise SystemExit("docs/img/full missing - the page scans are required")
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f in ("img", ".nojekyll", "CNAME"):
            continue
        p = os.path.join(OUT, f)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    open(f"{OUT}/style.css","w").write(CSS + EXTRA_CSS + TOPO_CSS + pwa.PWA_CSS)
    open(f"{OUT}/app.js","w").write(JS + HASH_FIX + SEARCH_JS + TOPO_JS + pwa.REGISTER_JS)
    open(f"{OUT}/.nojekyll","w").write("")
    shutil.copytree(os.path.join(SRC, "vendor"), f"{OUT}/vendor")
    if not os.path.isdir(TOPO_BUILD):
        raise SystemExit("build/topo missing - run `make topos` first")
    shutil.copytree(TOPO_BUILD, f"{OUT}/topo")
    TOPO_META = _json0.load(open(os.path.join(ROOT, "build", "topo_meta.json")))

    total_routes = sum(len(c["routes"]) for z in ZONES for c in z["crags"])
    total_crags  = sum(len(z["crags"]) for z in ZONES)

    # ---------------- index
    zcards=[]
    for z in ZONES:
        n = sum(len(c["routes"]) for c in z["crags"])
        zcards.append(f"""<a class="zcard" href="zone-{z['id']}.html" style="--zc:{z['color']}">
<i class="tab"></i>
<figure><img src="img/thumb/{z['hero']}" alt="" loading="lazy"></figure>
<div class="body"><div class="zn">{z['tag']}</div>
<h3>{z['en']}</h3><p class="ja">{z['ja']}</p>
<p>{z['lede']}</p>
<div class="cnt">{len(z['crags'])} crags · {n} routes</div></div></a>""")

    picker = [
      ("First day at Akaiwa","zone-naka.html","Naka-Akaiwa — Oku-Risu and Tobira","Beginner-friendly, flat base area, short approach"),
      ("Hard sport clipping","zone-west.html#face44","44 Face","Bell Bottom 6c+, Magnitude 7c+, shaded in summer"),
      ("The single most famous route","zone-naka.html#tobira","Orange, 6c","Hokkaido's first 5.11, led in 1983"),
      ("The hardest thing here","zone-west.html#crystal","The Winged One, 8b+/8c","Yoshida, 1998, Crystal Face"),
      ("Splitter cracks","zone-west.html#nishi-oku","Red Wall Crack into The Fore Play","The crack apprenticeship ladder"),
      ("Beginner multi-pitch","zone-ridges.html#table","Table Ridge, 4 pitches","Sea views, moderate, popular"),
      ("A serious alpine day","zone-bigwall.html","East Big Wall — Satō or Kobayashi","The area's benchmark"),
      ("The longest route","zone-ridges.html#mado","Mado-iwa Ridge, 7 pitches","Finishes through a hole in the rock"),
      ("Best sport route on a tower","zone-ridges.html#daikoku","Soldier Blue, 7c+","11 bolts, long and magnificent"),
      ("Bouldering","zone-naka.html#kani-iwa","Kani-iwa","Gravel landing, many eliminates"),
      ("Winter training","zone-towers.html#winter","Sōhyō Gully and Sky Ridge","Mixed ground and crampon practice"),
      ("A quick after-work session","zone-koganto.html","Eastern Small Towers","Five to fifteen minute approaches"),
    ]
    prows="".join(f'<tr><td>{a}</td><td><a href="{b}">{c}</a> — <span style="color:var(--ink-3)">{d}</span></td></tr>' for a,b,c,d in picker)

    idx = head("Otaru Akaiwa Climbing Guide — 小樽赤岩",
               "English guide to Otaru Akaiwa, Hokkaido's largest climbing area: 194 routes across six zones, translated from the 2014 Japanese guidebook with French grades.")
    idx += mast("index.html")
    idx += f"""
<div class="hero">
  <img class="hero-img" src="img/web/intro-1.jpg" alt="">
  <div class="hero-shade"></div>
  <div class="wrap hero-in">
    <p class="hero-eyebrow">Otaru · Hokkaidō · 北海道最大のクライミングエリア</p>
    <h1 class="hero-ja">赤岩</h1>
    <p class="hero-en">Akaiwa Climbing Guide</p>
    <p class="hero-sub">Sea cliffs of hardened red andesite, four kilometres north of Otaru. Hokkaido's largest climbing area, and the ground where the island's free climbing was invented.</p>
    <div class="hero-stats">
      <div class="stat"><b>194</b><span>routes in the book</span></div>
      <div class="stat"><b>6</b><span>zones</span></div>
      <div class="stat"><b>{total_crags}</b><span>crags</span></div>
      <div class="stat"><b>250 m</b><span>cliffs to the sea</span></div>
    </div>
  </div>
</div>

<section>
 <div class="wrap">
  <div class="shead"><h2>The six zones</h2><span class="n">Colours follow the guidebook's page tabs</span></div>
  <div class="zgrid">{''.join(zcards)}</div>
 </div>
</section>

<section class="tight">
 <div class="wrap">
  <div class="shead"><h2>Where should I go?</h2></div>
  <table class="pick">{prows}</table>
 </div>
</section>

<section class="tight">
 <div class="wrap narrow">
  <div class="shead"><h2>Reading the grades</h2></div>
  <p>The guidebook grades free routes in <strong>YDS</strong> and alpine pitches in Japanese <strong>級</strong>. This edition leads with <strong>French sport grades</strong> and keeps the original underneath.</p>
  <p class="note">Alpine grades here are rated considerably stiffer than the free grades — the guidebook says so itself. A “IV” pitch on a rotten ridge is not a sport 6a.</p>
  <p>Every route is tagged <strong style="color:#17629E">sport</strong> or <strong style="color:#C8202A">trad</strong>, and both the route list and the maps can be filtered by it. That split is derived from the guidebook's own protection notes rather than assumed: all of its alpine routes need a rack, and so do the free routes it marks <b>NP</b>, even where the grade looks like a sport grade.</p>
  <p class="protip">Of the routes described here: <strong>{PRO_COUNTS['sport']} sport</strong>, <strong>{PRO_COUNTS['trad']} trad</strong>, {PRO_COUNTS['mixed']} either, {PRO_COUNTS['toprope']} top-rope, {PRO_COUNTS['boulder']} boulder problems.</p>
  <p><a href="routes.html"><strong>Browse and filter all {total_routes} routes →</strong></a></p>
 </div>
</section>

<section class="tight">
 <div class="wrap">
  <div class="callout">
   <h3>Before you go</h3>
   <p>Anchors on popular routes have been re-equipped with chemical anchors, but intermediate protection is largely original: rusted pitons and 6 mm bolts, described in the book as essentially scrap iron. Bring cams and nuts on everything, including routes that look bolted.</p>
   <p>There is no water and no bins. Urushi — Japanese poison oak — is strong in the eastern zones. Crows will open your pack. <a href="access.html">Read the full access and safety notes →</a></p>
  </div>
 </div>
</section>
"""
    idx += FOOT
    open(f"{OUT}/index.html","w").write(idx)

    # ---------------- zone pages
    for i,z in enumerate(ZONES):
        prev = ZONES[i-1] if i>0 else None
        nxt  = ZONES[i+1] if i<len(ZONES)-1 else None
        crags=[]
        for c in z["crags"]:
            nroutes=len(c["routes"])
            topofig, has_topo = topo_block(c, TOPO_META, PRO_COLOR, PRO_LABEL)
            crags.append(f"""<details class="crag" id="{c['id']}" style="--zc:{z['color']}">
<summary><span class="cname">{c['en']}</span><span class="cja">{c['ja']}</span>
{f'<span class="cglos">{c["gloss"]}</span>' if c['gloss'] else ''}
<span class="cmeta">{pro_pills(c)}<span class="pill n">{nroutes} route{'s' if nroutes!=1 else ''}</span>{maplink(c['map'],c['acc'])}<i class="chev"></i></span></summary>
<div class="cbody">
{f'<p class="cblurb">{c["blurb"]}</p>' if c['blurb'] else ''}
{topo_hint(has_topo)}
<div class="cragwrap{'' if has_topo else ' notopo'}">
 <div>
  <table class="rt"><thead><tr><th></th><th>#</th><th>Route</th><th>Grade</th><th class="hlen">Length</th><th>Notes</th></tr></thead>
  <tbody>{route_rows(c['routes'], z['color'])}</tbody></table>
 </div>
 <div class="topopane">{topofig}</div>
</div>
{figs(c['imgs'][1:] if has_topo else c['imgs'])}
</div></details>""")

        pn=[]
        if prev: pn.append(f'<a href="zone-{prev["id"]}.html" style="--zc2:{prev["color"]}"><small>← Previous zone</small><b>{prev["en"]}</b></a>')
        if nxt:  pn.append(f'<a href="zone-{nxt["id"]}.html" style="--zc2:{nxt["color"]}"><small>Next zone →</small><b>{nxt["en"]}</b></a>')

        # map pins for this zone only
        import json as _j
        zp={}
        for c in z["crags"]:
            if not c["map"]: continue
            la,lo=c["map"].split(",")
            zp.setdefault(c["map"],{"lat":float(la),"lng":float(lo),"c":z["color"],"a":c["acc"],
                                    "z":z["en"].replace("&amp;","&"),"items":[],"n":"",
                                    "pro":{k:0 for k in PRO_LABEL}})
            zp[c["map"]]["items"].append({"n":c["en"].replace("&amp;","&"),"u":f"#{c['id']}","r":f"{len(c['routes'])} routes","pro":c["pro_tally"]})
            for kk,vv in c["pro_tally"].items(): zp[c["map"]]["pro"][kk]+=vv
        zpl=[]
        pla,plo=PARKING.split(",")
        for k,v in zp.items():
            v=dict(v)
            v["n"]=v["items"][0]["n"] if len(v["items"])==1 else f"{len(v['items'])} crags"
            zpl.append(v)
        if zpl:
            zpl.append({"lat":float(pla),"lng":float(plo),"c":"#16211F","a":"exact","park":True,
                        "n":"Akaiwa Pass parking","z":"Start here","items":[]})
        p = head(f"{z['en']} {z['ja']} — Otaru Akaiwa Climbing Guide", z['lede'].replace('<em>','').replace('</em>',''),
                 '<link rel="stylesheet" href="vendor/leaflet.css">' if zpl else '')
        p += mast()
        p += f"""
<div class="hero zone">
  <img class="hero-img" src="img/web/{z['hero']}" alt="">
  <div class="hero-shade"></div>
  <div class="wrap hero-in">
    <p class="hero-eyebrow" style="color:{z['color']}">Zone {i+1} of 6 · {z['tag']}</p>
    <h1 class="hero-ja">{z['ja']}</h1>
    <p class="hero-en">{z['en']}</p>
    <p class="hero-sub">{z['lede']}</p>
  </div>
</div>
<section>
 <div class="wrap">
  <div class="narrow">{z['intro']}</div>
  <div class="shead" style="margin-top:44px"><h2>Crags</h2><span class="n">Tap a crag to open its routes</span></div>
  {''.join(crags)}
  {zone_map_block(zpl, z)}
  <div class="pn">{''.join(pn)}</div>
 </div>
</section>"""
        if zpl:
            p += f'<script src="vendor/leaflet.js"></script>\n<script>window.MAPPTS={_j.dumps(zpl, ensure_ascii=False)};</script>\n<script>{MAP_JS}</script>'
        p += FOOT
        open(f"{OUT}/zone-{z['id']}.html","w").write(p)

    # ---------------- routes index
    rows=[]
    for z in ZONES:
        for c in z["crags"]:
            rows.append(route_rows(c["routes"], z["color"], with_zone=(f"zone-{z['id']}.html#{c['id']}", z["en"], z["color"])))
    bands=[("f5","5a–6a"),("f6a","6a+–6b+"),("f6c","6c–6c+"),("f7a","7a–7b"),("f7b","7b+–7c+"),("f8","8a+"),
           ("alp-easy","II–IV"),("alp-mid","IV+–V+"),("alp-hard","VI−–VI+")]
    chips = "".join(
        f'<button class="chip p-{p}" data-g="pro" data-v="{p}" aria-pressed="false" '
        f'title="{PRO_LABEL[p][1]}">{PRO_LABEL[p][0]}</button>' for p in PRO_ORDER)
    chips += '<span class="chipsep"></span>'
    chips += '<button class="chip k-alpine" data-g="kind" data-v="alpine" aria-pressed="false" title="Multi-pitch, original-era routes">Alpine</button>'
    chips += '<button class="chip k-free" data-g="kind" data-v="free" aria-pressed="false" title="Graded in YDS by the book">Free</button>'
    for v,l in bands:
        chips += f'<button class="chip" data-g="band" data-v="{v}" aria-pressed="false">{l}</button>'
    zchips = "".join(f'<button class="chip" data-g="zone" data-v="{z["en"]}" aria-pressed="false">{z["en"]}</button>' for z in ZONES)

    rp = head("All routes — Otaru Akaiwa Climbing Guide", f"Filterable index of every route at Otaru Akaiwa, with French grades.")
    rp += mast("routes.html")
    rp += f"""
<section>
 <div class="wrap">
  <div class="shead"><h2>All routes</h2><span class="n">{total_routes} entries · the book\u2019s 194 routes, with long multi-pitch lines split by pitch</span></div>
  <div class="filters"><input type="search" id="q" placeholder="Search name, Japanese name or grade…" aria-label="Search routes">{chips}</div>
  <p class="protip"><strong>Trad</strong> means you need a rack: every alpine route in the book, plus the free routes it marks <b>NP</b>. <strong>Sport</strong> means bolt-protected. <strong>Mixed</strong> takes either. Derived from the guidebook's own protection notes, not assumed from the grade.</p>
  <div class="filters">{zchips}</div>
  <p class="fcount" id="fcount"></p>
  <table class="rt" id="idx"><thead><tr><th></th><th>#</th><th>Route</th><th>Grade</th><th class="hlen">Length</th><th>Zone</th><th>Notes</th></tr></thead>
  <tbody>{''.join(rows)}</tbody></table>
 </div>
</section>
<script>{FILTER_JS}</script>"""
    rp += FOOT
    open(f"{OUT}/routes.html","w").write(rp)

    # ---------------- access
    pins=[("🅿️","Akaiwa Pass parking 赤岩峠駐車場","Start here. About 20 spaces, full on May, June and September weekends.",PARKING,"exact")]
    for z in ZONES:
        for c in z["crags"]:
            if c["map"]:
                pins.append(("",f"{c['en']} {c['ja']}",z["en"],c["map"],c["acc"]))
    seen=set(); prow=[]
    for ic,name,note,coord,acc in pins:
        key=(name,coord)
        if key in seen: continue
        seen.add(key)
        mark = "✓" if acc=="exact" else "≈"
        prow.append(f'<tr><td>{ic} {name}</td><td style="color:var(--ink-3)">{note}</td><td><a class="pill map" href="https://maps.google.com/?q={coord}" target="_blank" rel="noopener">📍 Open</a></td><td class="rnum">{mark}</td></tr>')

    ap = head("Access &amp; safety — Otaru Akaiwa Climbing Guide","How to reach Otaru Akaiwa by car or bus, approach times for each zone, and the hazards to plan for.")
    ap += mast("access.html")
    ap += f"""
<section>
 <div class="wrap">
  <div class="shead"><h2>Getting there</h2></div>
  <div class="narrow">
  <p><strong>By car.</strong> Four kilometres north of central Otaru, fifteen minutes from Otaru Station and under an hour from Sapporo. The last stretch is rutted dirt but passable in a low rental car. About twenty spaces at the pass; effectively full on high-season weekends, so arrive by 07:00.</p>
  <p><strong>By public transport.</strong> Chūō Bus from JR Otaru Station to <em>Akaiwa 2-chōme</em> (赤岩2丁目), then walk the paved lane uphill for about twenty minutes. A taxi from the station also works. Climbers from Honshū traditionally arrive on the Otaru ferry.</p>
  </div>
  <table class="pick" style="margin-top:24px">
   <tr><td>East along the coastal trail</td><td><a href="zone-koganto.html">Eastern Small Towers</a>, <a href="zone-bigwall.html">East Big Wall</a>, <a href="zone-ridges.html">Eastern Towers &amp; Ridges</a><br><span style="color:var(--ink-3)">5 minutes to Kannon-iwa, 30 to Table Ridge</span></td></tr>
   <tr><td>West, then the Numazaki-shindō branch</td><td><a href="zone-naka.html">Naka-Akaiwa</a>, <a href="zone-west.html">West Wall</a>, 44 Face<br><span style="color:var(--ink-3)">15 to 25 minutes</span></td></tr>
   <tr><td>West to the Nishi-Akaiwa summit rest point</td><td><a href="zone-towers.html">Three Rock Towers</a><br><span style="color:var(--ink-3)">About 20 minutes, then a fixed-rope descent</span></td></tr>
  </table>
  {figs([("intro-5.jpg","Overall map and access — pp. 8–9"),("intro-6.jpg","Zone maps — pp. 10–11")])}
 </div>
</section>

<section class="tight">
 <div class="wrap">
  <div class="shead"><h2>Every location</h2><span class="n">✓ verified crag coordinates · ≈ nearest reference point</span></div>
  <p class="note">The guidebook contains only hand-drawn maps, with no coordinates. Pins marked ✓ come from a verified crag database; those marked ≈ point to the nearest confirmed reference, with the crag description carrying the last hundred metres. Nothing here is invented.</p>
  <table class="pick">{''.join(prow)}</table>
 </div>
</section>

<section class="tight">
 <div class="wrap narrow">
  <div class="shead"><h2>Hazards</h2></div>
  <h3>Fixed gear</h3>
  <p>Start, finish and belay anchors on popular routes have been re-equipped with chemical anchors by the Akaiwa route maintenance council. Intermediate protection is largely original — rusted pitons and 6 mm bolts. Bring a rack on everything and test what you find. A topo marking a belay does not guarantee an anchor exists.</p>
  <h3>Rockfall and collapse</h3>
  <p>Off the trade routes the rock is genuinely rotten. Actively degrading: the Crystal Face to Crystal Right band, the Kannon Route and Double Crack on Oku-Risu, the Gakkari ridge crest, the Fudō A-Face, the Central Band of the East Big Wall, and much of Black Ridge's final wall.</p>
  <h3>Urushi 🌿</h3>
  <p>Japanese poison oak grows strongly between Table Ridge, Fudō Ridge and the East Big Wall, and on P2 of Minazuki Ridge. A careless brush costs a week. Long sleeves, gloves, and learn to identify it.</p>
  <h3>Crows and snakes</h3>
  <p>Crows open pack zips and raid food, especially at the Table Ridge drop-off — hang packs in a tree or weight the zip with a stone. In nesting season they will strike your helmet mid-route. Aoi-daishō, karasu-hebi and mamushi live here; meeting one mid-pitch is startling enough to make you fall.</p>
  <h3>Water, waste, camping</h3>
  <p>No water source anywhere and no bins: carry everything in and out. Camping is not developed — three to five tents fit beside the trail near the toilet, but not around the Hakuryū shrine hall.</p>
  <h3>Seasons</h3>
  <p>Rock season runs roughly April to November, and the 44 Face stays cool and shaded even in midsummer. Spring is club rescue and crampon training season. In January and February the Ishikari Bay low can dump half a metre to a metre of wind-driven snow; the guidebook describes the result as “a crag connected to Himalayan mountaineering”.</p>
  <h3>Etiquette</h3>
  <p>The trails are shared with hikers and with pilgrims visiting the Tainai-meguri passage and the Fudō Myōō statues. Akaiwa is a religious site as well as a crag. Don't knock rock down the pilgrimage path, and keep the noise down.</p>
  {figs([("intro-4.jpg","Responsibility, fixed gear and grade tables — pp. 6–7"),("intro-7.jpg","Backing up a rappel — p. 12")])}
 </div>
</section>"""
    ap += FOOT
    open(f"{OUT}/access.html","w").write(ap)

    # ---------------- history
    evs="".join(f'<div class="ev"><div class="yr">{y}</div><p>{t}</p></div>' for y,t in TIMELINE)
    grows="".join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a,b,c in GLOSSARY)
    hp = head("History &amp; glossary — Otaru Akaiwa Climbing Guide","Ninety years of climbing at Otaru Akaiwa, from the 1926 reconnaissance to the last route added before the guidebook went to press.")
    hp += mast("history.html")
    hp += f"""
<section>
 <div class="wrap narrow">
  <div class="shead"><h2>Ninety years on the red rock</h2></div>
  <p class="lede">Essentially the whole arc of Hokkaido climbing was written on these sea cliffs — from aid-climbing expeditions in the 1930s to the island's first 8a in 1989.</p>
  <div class="tl">{evs}</div>
  <div class="alert"><strong>In memoriam.</strong> The guidebook records seven fatalities between 1961 and 1996, most of them on the East Big Wall. Climb accordingly.</div>
  <h3>E/W numbering</h3>
  <p>An old cataloguing system split the crags into West (W1 Doryoku through W27 Naka-Chimney) and East (E1 Maten through E37 Ebisu) groups. The details are now lost, but the table survives in the book as a piece of Akaiwa history.</p>
 </div>
</section>
<section class="tight">
 <div class="wrap">
  <div class="shead"><h2>The original records</h2><span class="n">Chronology and free-ascent tables, pp. 142–155</span></div>
  {figs([("history-2.jpg","Chronology 1926–1955, pp. 142–143"),("history-3.jpg","Chronology 1936–1963, pp. 144–145"),("history-4.jpg","Chronology 1963–1980, pp. 146–147"),("history-5.jpg","Chronology 1982–85, accident list and free ascents, pp. 148–149"),("history-6.jpg","Free ascents 1985–1994, pp. 150–151"),("history-7.jpg","Free ascents 1994–2005, pp. 152–153"),("history-8.jpg","Free ascents 2009–2014 and the E/W table, pp. 154–155")])}
 </div>
</section>
<section class="tight">
 <div class="wrap narrow">
  <div class="shead"><h2>Glossary</h2></div>
  <table class="gloss">{grows}</table>
  <p style="margin-top:20px;color:var(--ink-3);font-size:14.5px">The original book also carries columns on backing up a rappel, belaying the second, daisy-chain failure modes, sewn versus home-made slings, choosing shoes for Akaiwa, fixed versus equalised anchors, and fall factors. All are reproduced in the <a href="pages.html">page scans</a>.</p>
 </div>
</section>"""
    hp += FOOT
    open(f"{OUT}/history.html","w").write(hp)

    # ---------------- page archive
    secs=[]
    for title, items in PAGES:
        cards="".join(f'<a href="img/full/{f}" onclick="return false"><img src="img/thumb/{f}" data-full="img/full/{f}" alt="{c}" loading="lazy"><span>{c}</span></a>' for f,c in items)
        secs.append(f'<div class="shead" style="margin-top:38px"><h2>{title}</h2></div><div class="arch">{cards}</div>')
    pp = head("Guidebook scans — Otaru Akaiwa Climbing Guide","All 88 pages of the original 2014 Akaiwa guidebook, including the fold-out route topos.")
    pp += mast("pages.html")
    pp += f"""<section><div class="wrap">
  <div class="shead"><h2>Original pages</h2><span class="n">88 pages · click to enlarge</span></div>
  <p class="narrow">Every page of the source guidebook, in book order. Use these when you want the original Japanese, the exact topo lines, or a photograph not reproduced elsewhere on the site.</p>
  {''.join(secs)}
</div></section>"""
    pp += FOOT
    open(f"{OUT}/pages.html","w").write(pp)

    ne,np = build_search_and_map(OUT, total_routes, total_crags)

    # --- PWA: installable + offline ---------------------------------------
    icons = pwa.make_icons(os.path.join(OUT, "icons"))
    open(f"{OUT}/manifest.webmanifest","w").write(pwa.manifest(icons))
    precache = [f for f in os.listdir(OUT) if f.endswith((".html",".css",".js",".json",".webmanifest"))]
    precache += [f"icons/{f}" for f in os.listdir(os.path.join(OUT,"icons"))]
    precache += [f"topo/{f}" for f in os.listdir(os.path.join(OUT,"topo"))]
    precache += [f"img/web/{f}" for f in os.listdir(os.path.join(IMG,"web"))]
    precache += ["vendor/leaflet.css","vendor/leaflet.js"]
    open(f"{OUT}/sw.js","w").write(pwa.service_worker(sorted(precache)))
    print(f"built: {total_routes} routes, {total_crags} crags, {len(ZONES)} zones")
    print(f"search index: {ne} entries | map pins: {np}")
    print(f"pwa: {len(precache)} assets precached, {len(icons)} icons")
    print("files:", sorted(f for f in os.listdir(OUT) if f.endswith(('.html','.css','.js'))))

if __name__ == "__main__":
    build()


# ------------------------------------------------------------------ app data
def _plain(html):
    """Strip tags and unescape, for the app's plain-text fields."""
    import html as _h
    return _h.unescape(re.sub(r"<[^>]+>", "", html or "")).strip()


def topo_layers(crag_id, topo_dir=None):
    """Which topo files exist for a crag, checked on disk rather than assumed.

    Returns e.g. {"base": "tobira.jpg", "trad": "tobira-trad.png"}. Only the
    layers actually produced by `make topos` are listed, so a crag whose line
    extraction was rejected (see CLAUDE.md) simply gets no overlay.
    """
    topo_dir = topo_dir or os.path.join(ROOT, "docs", "topo")
    found = {}
    if os.path.exists(os.path.join(topo_dir, f"{crag_id}.jpg")):
        found["base"] = f"{crag_id}.jpg"
    for layer in ("trad", "sport"):
        if os.path.exists(os.path.join(topo_dir, f"{crag_id}-{layer}.png")):
            found[layer] = f"{crag_id}-{layer}.png"
    return found if "base" in found else {}


# Human labels for the bands grade_band() returns. Two scales are kept apart
# on purpose: the guidebook never equates a UIAA numeral with a French grade,
# so neither does the app.
BAND_LABEL = {
    "alp-easy": "II–IV",   "alp-mid": "IV+–V",  "alp-hard": "V+–VI+",
    "f5":  "5a–6a",  "f6a": "6a+–6b+",  "f6c": "6c–6c+",
    "f7a": "7a–7b",  "f7b": "7b+–7c+",  "f8":  "8a+",
    "other": "Ungraded",
}
# Display order, easiest first within each scale, alpine before free.
BAND_ORDER = ["alp-easy", "alp-mid", "alp-hard",
              "f5", "f6a", "f6c", "f7a", "f7b", "f8", "other"]


def export_app_json(path=None):
    """Export the whole guide as one JSON file for the native app."""
    import json as _j
    from protection import PRO_LABEL
    path = path or os.path.join(ROOT, "app", "AkaiwaGuide", "Resources", "guide.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    present = {grade_band(r["grade"], r.get("kind", "free"))
               for z in ZONES for c in z["crags"] for r in c["routes"]}
    out = {"bands": [{"id": b, "label": BAND_LABEL[b]}
                     for b in BAND_ORDER if b in present],
           "areas": [{
        "id": "akaiwa", "name": "Otaru Akaiwa", "nameJa": "小樽赤岩",
        "parking": PARKING,
        "zones": [{
            "id": z["id"], "name": z["en"].replace("&amp;", "&"), "nameJa": z["ja"],
            "color": z["color"], "tag": z["tag"],
            "lede": _plain(z.get("lede")), "intro": _plain(z.get("intro")),
            "crags": [{
                "id": c["id"], "name": c["en"].replace("&amp;", "&"), "nameJa": c["ja"],
                "gloss": c["gloss"], "map": c["map"], "acc": c["acc"],
                "blurb": _plain(c.get("blurb")), "topo": topo_layers(c["id"]),
                "routes": [{
                    "n": str(r["n"]), "name": r["en"].replace("&amp;", "&"),
                    "nameJa": r["ja"], "grade": r["grade"], "orig": r["orig"],
                    "length": r["length"], "stars": r["stars"],
                    "pro": r.get("pro", "trad"), "proLabel": PRO_LABEL[r.get("pro", "trad")][0],
                    "note": _plain(r["note"]),
                    "kind": r.get("kind", "free"),
                    "band": grade_band(r["grade"], r.get("kind", "free")),
                } for r in c["routes"]],
            } for c in z["crags"]],
        } for z in ZONES],
    }]}
    with open(path, "w") as fh:
        _j.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    n = sum(len(c["routes"]) for z in ZONES for c in z["crags"])
    t = sum(1 for z in ZONES for c in z["crags"] if topo_layers(c["id"]))
    print(f"app data: {path} ({n} routes, {t} crags with topos, "
          f"{os.path.getsize(path)//1024} KB)")
