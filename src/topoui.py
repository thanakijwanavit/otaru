# -*- coding: utf-8 -*-
"""The linked topo viewer: diagram beside the routes, English key, and
highlighting of the printed route lines."""

TOPO_CSS = r"""
/* ================= linked topo viewer ================= */
.cragwrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:26px;align-items:start}
.cragwrap.notopo{grid-template-columns:1fr}
@media(max-width:900px){.cragwrap{grid-template-columns:1fr;gap:18px}}

.topopane{position:sticky;top:70px}
@media(max-width:900px){.topopane{position:static}}
.topofig{margin:0;border:1px solid var(--rule);background:#fff}
.topostage{position:relative;line-height:0;background:var(--paper-2)}
.topostage>img.base{width:100%;cursor:zoom-in}
.topostage>img.layer{position:absolute;inset:0;width:100%;height:100%;opacity:0;pointer-events:none;
  transition:opacity .18s ease;mix-blend-mode:normal}
.topostage.hl-trad  >img.layer.l-trad {opacity:1;filter:drop-shadow(0 0 3px rgba(200,32,42,.95)) drop-shadow(0 0 7px rgba(200,32,42,.6))}
.topostage.hl-sport >img.layer.l-sport{opacity:1;filter:drop-shadow(0 0 3px rgba(23,98,158,.95)) drop-shadow(0 0 7px rgba(23,98,158,.6))}
.topostage.dim>img.base{filter:grayscale(.55) brightness(1.06) contrast(.9)}

.topobar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:9px 12px;border-top:1px solid var(--rule);
  font-family:var(--fm);font-size:11px;letter-spacing:.05em;color:var(--ink-3)}
.topobar button{font-family:var(--fm);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;
  padding:5px 9px;border:1px solid var(--rule);background:var(--card);cursor:pointer;color:var(--ink-2)}
.topobar button[aria-pressed=true].t-trad{background:#C8202A;color:#fff;border-color:#C8202A}
.topobar button[aria-pressed=true].t-sport{background:#17629E;color:#fff;border-color:#17629E}
.topobar .zoom{margin-left:auto;color:var(--sea-2);text-decoration:none;border-bottom:1px solid rgba(23,98,158,.35)}

/* English key that replaces the guidebook's Japanese legend box */
.topokey{border-top:1px solid var(--rule);padding:12px 14px;background:var(--paper)}
.topokey h4{font-family:var(--fd);font-size:12.5px;letter-spacing:.11em;text-transform:uppercase;
  margin:0 0 9px;color:var(--ink-3)}
.topokey ol{list-style:none;margin:0;padding:0;display:grid;gap:3px}
.topokey li{display:flex;align-items:baseline;gap:9px;font-size:14px;line-height:1.35;padding:3px 5px;cursor:pointer;border-radius:2px}
.topokey li:hover{background:var(--card)}
.topokey li.on{background:var(--card);box-shadow:inset 3px 0 0 var(--kc)}
.knum{font-family:var(--fm);font-size:11px;font-weight:500;color:#fff;background:var(--kc);
  min-width:20px;height:19px;display:inline-flex;align-items:center;justify-content:center;border-radius:3px;flex:none;padding:0 4px}
.kname{font-weight:600}
.kja{color:var(--ink-3);font-size:12.5px;margin-left:4px}
.kgrade{margin-left:auto;font-family:var(--fm);font-size:12px;color:var(--ink-2);white-space:nowrap;padding-left:8px}

/* route rows become clickable and link back to the topo */
table.rt tr.rt-row{cursor:pointer}
table.rt tr.rt-row:hover{background:var(--paper-2)}
table.rt tr.rt-row.on{background:#FFF9E3}
table.rt tr.rt-row.on td{border-bottom-color:#E8D9A0}
.numlink{font-family:var(--fm);font-size:11px;color:#fff;background:var(--ink-3);border-radius:3px;
  min-width:19px;height:18px;display:inline-flex;align-items:center;justify-content:center;padding:0 4px}
tr.rt-row.on .numlink,tr.rt-row:hover .numlink{background:var(--rowk)}

.topohint{font-size:13px;color:var(--ink-2);margin:0 0 14px;padding:9px 12px;background:#EDF2EE;border-left:3px solid var(--sea-2)}
.topohint b{font-family:var(--fm);font-size:12px}
"""

TOPO_JS = r"""
(function(){
  function setup(wrap){
    var stage=wrap.querySelector('.topostage');
    var rows=[].slice.call(wrap.querySelectorAll('tr.rt-row'));
    var keys=[].slice.call(wrap.querySelectorAll('.topokey li'));
    var btns=[].slice.call(wrap.querySelectorAll('.topobar button'));
    var cur=null;

    function clear(){
      cur=null;
      if(stage){stage.classList.remove('hl-trad','hl-sport','dim');}
      rows.forEach(function(r){r.classList.remove('on')});
      keys.forEach(function(k){k.classList.remove('on')});
      btns.forEach(function(b){b.setAttribute('aria-pressed','false')});
    }
    function show(n,pro){
      if(cur===n){clear();return;}
      clear(); cur=n;
      rows.forEach(function(r){ if(r.getAttribute('data-n')===n) r.classList.add('on'); });
      keys.forEach(function(k){ if(k.getAttribute('data-n')===n) k.classList.add('on'); });
      if(stage){
        var cls = (pro==='trad'||pro==='mixed') ? 'hl-trad' : (pro==='sport'||pro==='toprope') ? 'hl-sport' : null;
        if(cls && stage.querySelector('.l-'+cls.slice(3))){ stage.classList.add(cls,'dim'); }
      }
    }
    rows.forEach(function(r){
      r.addEventListener('click',function(e){
        if(e.target.tagName==='A')return;
        show(r.getAttribute('data-n'), r.getAttribute('data-p'));
      });
    });
    keys.forEach(function(k){
      k.addEventListener('click',function(){
        show(k.getAttribute('data-n'), k.getAttribute('data-p'));
        var t=rows.filter(function(r){return r.getAttribute('data-n')===k.getAttribute('data-n')})[0];
        if(t&&window.innerWidth<900) t.scrollIntoView({block:'center',behavior:'smooth'});
      });
    });
    btns.forEach(function(b){
      b.addEventListener('click',function(){
        var g=b.getAttribute('data-g');
        var on=b.getAttribute('aria-pressed')==='true';
        clear();
        if(!on){
          b.setAttribute('aria-pressed','true');
          stage.classList.add('hl-'+g,'dim');
          rows.forEach(function(r){
            var p=r.getAttribute('data-p');
            var m=(g==='trad')?(p==='trad'||p==='mixed'):(p==='sport'||p==='toprope');
            if(m)r.classList.add('on');
          });
          keys.forEach(function(k){
            var p=k.getAttribute('data-p');
            var m=(g==='trad')?(p==='trad'||p==='mixed'):(p==='sport'||p==='toprope');
            if(m)k.classList.add('on');
          });
        }
      });
    });
  }
  document.querySelectorAll('.cragwrap').forEach(setup);
})();
"""


def topo_block(crag, meta, pro_color, pro_label):
    """Render the topo pane: diagram, line-highlight controls, English key."""
    tid = crag["id"]
    m = meta.get(tid)
    key_items = []
    for r in crag["routes"]:
        pro = r.get("pro", "trad")
        kc = pro_color[pro]
        ja = f'<span class="kja">{r["ja"]}</span>' if r["ja"] else ""
        g = r["grade"] if r["grade"] != "—" else ""
        key_items.append(
            f'<li data-n="{r["n"]}" data-p="{pro}" style="--kc:{kc}">'
            f'<span class="knum">{r["n"]}</span>'
            f'<span><span class="kname">{r["en"]}</span>{ja}</span>'
            f'<span class="kgrade">{g}</span></li>')
    key = ('<div class="topokey"><h4>Routes in English — numbers match the diagram</h4>'
           f'<ol>{"".join(key_items)}</ol></div>')

    if not m:
        return f'<figure class="topofig">{key}</figure>', False

    layers = ""
    btns = ""
    if m["trad"]:
        layers += f'<img class="layer l-trad" src="topo/{tid}-trad.png" alt="" aria-hidden="true">'
        btns += '<button class="t-trad" data-g="trad" aria-pressed="false">Show trad lines</button>'
    if m["sport"]:
        layers += f'<img class="layer l-sport" src="topo/{tid}-sport.png" alt="" aria-hidden="true">'
        btns += '<button class="t-sport" data-g="sport" aria-pressed="false">Show sport lines</button>'

    fig = (f'<figure class="topofig">'
           f'<div class="topostage">'
           f'<img class="base" src="topo/{m["img"]}" data-full="img/full/{m["src"]}" '
           f'alt="{crag["en"]} topo — route lines drawn in the guidebook" loading="lazy" '
           f'width="{m["w"]}" height="{m["h"]}">{layers}</div>'
           f'<div class="topobar">{btns}'
           f'<a class="zoom" href="img/full/{m["src"]}" onclick="return false" '
           f'data-full="img/full/{m["src"]}">Open full scan</a></div>'
           f'{key}</figure>')
    return fig, True
