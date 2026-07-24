# -*- coding: utf-8 -*-
"""Search index, map page, and responsive/behaviour fixes."""

EXTRA_CSS = r"""
/* ================= global search ================= */
.searchbtn{display:flex;align-items:center;gap:8px;background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.16);
  color:#B9CBC6;font-family:var(--fb);font-size:13px;padding:6px 11px;cursor:pointer;border-radius:2px;white-space:nowrap}
.searchbtn:hover{background:rgba(255,255,255,.16);color:#fff}
.searchbtn kbd{font-family:var(--fm);font-size:10.5px;border:1px solid rgba(255,255,255,.25);padding:1px 5px;border-radius:2px;color:#8FB0A8}
@media(max-width:600px){.searchbtn kbd{display:none}.searchbtn span{display:none}.searchbtn{padding:6px 9px}}

#sr{position:fixed;inset:0;z-index:150;background:rgba(3,22,27,.75);backdrop-filter:blur(3px);display:none;padding:8vh 20px 20px}
#sr.on{display:block}
.sbox{max-width:680px;margin:0 auto;background:var(--paper);border:1px solid var(--rule);box-shadow:0 24px 70px rgba(0,0,0,.4);overflow:hidden}
.sbox input{width:100%;font-family:var(--fb);font-size:19px;padding:19px 22px;border:0;border-bottom:1px solid var(--rule);background:var(--card)}
.sbox input:focus{outline:0;border-bottom-color:var(--sea-2)}
.sres{max-height:58vh;overflow-y:auto}
.sres a{display:flex;align-items:center;gap:12px;padding:11px 22px;text-decoration:none;border-bottom:1px solid var(--rule);border-left:3px solid transparent}
.sres a:last-child{border-bottom:0}
.sres a:hover,.sres a.sel{background:var(--card);border-left-color:var(--zc,var(--sea-2))}
.sres .st{font-weight:600;font-size:15.5px;line-height:1.25}
.sres .st em{font-style:normal;background:#FDF0B8;padding:0 1px}
.sres .sj{font-size:12.5px;color:var(--ink-3)}
.sres .ss{margin-left:auto;font-family:var(--fm);font-size:11px;color:var(--ink-3);text-align:right;white-space:nowrap;letter-spacing:.04em}
.sres .sk{font-family:var(--fm);font-size:9.5px;letter-spacing:.1em;text-transform:uppercase;padding:2px 6px;border:1px solid var(--rule);color:var(--ink-3)}
.sempty{padding:34px 22px;text-align:center;color:var(--ink-3);font-size:15px}
.shint{padding:9px 22px;font-family:var(--fm);font-size:10.5px;letter-spacing:.08em;color:var(--ink-3);background:var(--paper-2);border-top:1px solid var(--rule);display:flex;gap:16px;flex-wrap:wrap}


/* ============= protection badges & chips ============= */
.pbadge{display:inline-block;font-family:var(--fm);font-size:9.5px;letter-spacing:.09em;text-transform:uppercase;
  padding:1px 6px;border-radius:2px;margin-left:7px;vertical-align:1px;font-weight:500;white-space:nowrap;color:#fff}
.p-trad .pbadge,.pbadge.p-trad{background:#C8202A}
.pbadge.p-sport{background:#17629E}
.pbadge.p-mixed{background:#7A4FA3}
.pbadge.p-toprope{background:#0F8C7A}
.pbadge.p-boulder{background:#8C3A22}
.pbadge.p-aid{background:transparent;color:var(--ink-3);border:1px solid var(--rule)}
.chip.p-trad[aria-pressed=true]{background:#C8202A;border-color:#C8202A}
.chip.p-sport[aria-pressed=true]{background:#17629E;border-color:#17629E}
.chip.p-mixed[aria-pressed=true]{background:#7A4FA3;border-color:#7A4FA3}
.chip.p-toprope[aria-pressed=true]{background:#0F8C7A;border-color:#0F8C7A}
.chip.p-boulder[aria-pressed=true]{background:#8C3A22;border-color:#8C3A22}
.chipsep{width:1px;height:26px;background:var(--rule);margin:0 4px}
.protip{font-size:13.5px;color:var(--ink-2);margin:10px 0 0;max-width:78ch;line-height:1.5}
.protip b{font-family:var(--fm);font-size:12px}

/* map protection filter */
.mapfilter{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 12px}
.mapfilter .lbl{font-family:var(--fm);font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--ink-3);margin-right:2px}
.mpin.has-both{background:linear-gradient(135deg,#17629E 0%,#17629E 50%,#C8202A 50%,#C8202A 100%)!important}

/* ================= map ================= */
#map{height:600px;background:var(--paper-2);border:1px solid var(--rule)}
#map.mini{height:340px}
.leaflet-container{font-family:var(--fb)}
.mpin{border-radius:50%;border:3px solid #fff;box-shadow:0 2px 7px rgba(0,0,0,.4);width:100%;height:100%}
.mpin.approx{border-style:dashed;opacity:.9}
.mpin.park{border-radius:3px}
.leaflet-popup-content{margin:13px 15px;font-size:14px;line-height:1.5}
.leaflet-popup-content b{font-family:var(--fd);font-size:16px;letter-spacing:.02em}
.leaflet-popup-content a{color:var(--sea-2)}
.leaflet-popup-content .pl{margin:7px 0 0;padding:0;list-style:none}
.leaflet-popup-content .pl li{padding:3px 0;border-top:1px solid var(--rule)}
.leaflet-popup-content .acc{font-family:var(--fm);font-size:10.5px;color:var(--ink-3);letter-spacing:.06em;text-transform:uppercase}
.maplegend{display:flex;flex-wrap:wrap;gap:8px 18px;margin:14px 0 0;font-family:var(--fm);font-size:11.5px;color:var(--ink-2);letter-spacing:.04em}
.maplegend span{display:flex;align-items:center;gap:7px}
.maplegend i{width:12px;height:12px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1px var(--rule)}
.maplegend i.dash{border-style:dashed;background:transparent!important;box-shadow:none;border-color:var(--ink-3)}
.mapnote{font-family:var(--fm);font-size:11px;color:var(--ink-3);margin-top:10px;letter-spacing:.03em}

/* ================= routes table: mobile stack ================= */
@media(max-width:760px){
  /* every route table stacks into blocks — the protection badge makes the
     column layout too wide for a phone */
  table.rt thead{display:none}
  table.rt tr{display:block;border-bottom:1px solid var(--rule);padding:13px 0 13px 13px;position:relative}
  table.rt tr.hid{display:none}
  #idx tr.hid{display:none}
  table.rt td{display:inline;border:0;padding:0}
  table.rt td.kcell{position:absolute;left:0;top:12px;bottom:12px;width:3px;display:block}
  table.rt td.kcell i{top:0;bottom:0}
  table.rt td.rnum{display:none}
  table.rt td.rname{display:block;font-size:16px;margin-bottom:3px}
  table.rt td.rgrade{display:inline-block;width:auto;margin-right:14px}
  table.rt td.rlen{display:inline-block;width:auto;margin-right:10px}
  table.rt td.rzone{display:inline-block}
  table.rt td.rnote{display:block;margin-top:5px}
  table.rt .gbar{display:none}
  .crag>summary{align-items:flex-start}
  .cmeta{margin-left:0;width:100%;flex-wrap:wrap;gap:6px;margin-top:8px;padding-right:22px}
  .crag>summary .chev{position:absolute;right:16px;top:20px}
  .crag{position:relative}
  #map{height:420px}
  .gloss td:first-child,.gloss td:nth-child(2){white-space:normal;width:auto}
  .gloss{display:block}
  .gloss tbody{display:block}
  .gloss tr{display:block;border-bottom:1px solid var(--rule);padding:10px 12px}
  .gloss tr:last-child{border-bottom:0}
  .gloss td{display:block;padding:0;border:0}
  .gloss td:first-child{font-size:15.5px}
  .gloss td:nth-child(2){font-size:13px;margin-bottom:3px}
  .pick td{padding:11px 13px}
  .pick td:first-child{width:auto}
  .tl{padding-left:20px}
  .filters input[type=search]{min-width:0;width:100%;flex:1 1 100%}
}
"""

SEARCH_JS = r"""
(function(){
  var idx=null, sel=0, cur=[];
  // strip macrons/accents so "fudo" finds "Fud\u014d", "diedre" finds "Di\u00e8dre"
  function fold(s){
    return (s||'').toLowerCase()
      .replace(/[\u0101\u00e0\u00e1\u00e2\u00e4]/g,'a').replace(/[\u0113\u00e8\u00e9\u00ea\u00eb]/g,'e')
      .replace(/[\u012b\u00ec\u00ed\u00ee\u00ef]/g,'i').replace(/[\u014d\u00f2\u00f3\u00f4\u00f6]/g,'o')
      .replace(/[\u016b\u00f9\u00fa\u00fb\u00fc]/g,'u').replace(/[\u00e7]/g,'c');
  }
  var wrap=document.getElementById('sr');
  if(!wrap) return;
  var inp=wrap.querySelector('input'), out=wrap.querySelector('.sres');

  function load(cb){
    if(idx){cb();return;}
    fetch('search.json').then(function(r){return r.json()}).then(function(d){idx=d;cb();})
      .catch(function(){ out.innerHTML='<div class="sempty">Search index could not load.</div>'; });
  }
  function open(){
    wrap.classList.add('on'); document.body.style.overflow='hidden';
    load(function(){ render(inp.value); });
    setTimeout(function(){inp.focus();inp.select();},30);
  }
  function close(){ wrap.classList.remove('on'); document.body.style.overflow=''; }

  function score(e,q){
    var t=fold(e.t), j=(e.j||'').toLowerCase(), s=fold(e.s), g=fold(e.g);
    if(t===q) return 0;
    if(g===q) return 1;                     // exact grade, e.g. "6c"
    if(t.indexOf(q)===0) return 2;
    if(j.indexOf(q)===0) return 3;
    if(g.indexOf(q)===0) return 4;          // "6c" also finds 6c+
    if(t.indexOf(q)>-1) return 5;
    if(j.indexOf(q)>-1) return 6;
    if(g.indexOf(q)>-1) return 7;
    if(s.indexOf(q)>-1) return 8;
    return -1;
  }
  function mark(txt,q){
    var i=fold(txt).indexOf(q);
    if(i<0||!q) return txt;
    return txt.slice(0,i)+'<em>'+txt.slice(i,i+q.length)+'</em>'+txt.slice(i+q.length);
  }
  function render(qraw){
    var q=fold(qraw).trim();
    if(!idx){return;}
    if(!q){
      cur=idx.filter(function(e){return e.k==='zone'||e.k==='page'});
    } else {
      var hits=[];
      for(var i=0;i<idx.length;i++){
        var sc=score(idx[i],q);
        if(sc>=0) hits.push([sc,i,idx[i]]);
      }
      hits.sort(function(a,b){return a[0]-b[0]||a[1]-b[1]});
      cur=hits.slice(0,40).map(function(h){return h[2]});
    }
    sel=0;
    if(!cur.length){ out.innerHTML='<div class="sempty">Nothing matches “'+qraw.replace(/</g,'&lt;')+'”.<br><span style="font-size:13px">Try a route name, a Japanese name, or a grade like 6c.</span></div>'; return; }
    out.innerHTML=cur.map(function(e,n){
      return '<a href="'+e.u+'" class="'+(n===0?'sel':'')+'" style="--zc:'+(e.c||'var(--sea-2)')+'">'+
        '<span><span class="st">'+mark(e.t,q)+'</span>'+(e.j?'<span class="sj">'+e.j+'</span>':'')+'</span>'+
        '<span class="ss">'+(e.g?'<b>'+e.g+'</b><br>':'')+(e.s||'')+'</span>'+
        '</a>';
    }).join('');
  }
  function move(d){
    var as=out.querySelectorAll('a'); if(!as.length)return;
    as[sel]&&as[sel].classList.remove('sel');
    sel=(sel+d+as.length)%as.length;
    as[sel].classList.add('sel');
    as[sel].scrollIntoView({block:'nearest'});
  }

  document.addEventListener('click',function(e){
    if(e.target.closest('.searchbtn')){e.preventDefault();open();}
    else if(e.target===wrap){close();}
  });
  document.addEventListener('keydown',function(e){
    if(wrap.classList.contains('on')){
      if(e.key==='Escape'){close();}
      else if(e.key==='ArrowDown'){e.preventDefault();move(1);}
      else if(e.key==='ArrowUp'){e.preventDefault();move(-1);}
      else if(e.key==='Enter'){var a=out.querySelectorAll('a')[sel]; if(a){location.href=a.getAttribute('href');}}
      return;
    }
    var tag=(e.target.tagName||'').toLowerCase();
    if(tag==='input'||tag==='textarea')return;
    if(e.key==='/'||((e.metaKey||e.ctrlKey)&&e.key==='k')){e.preventDefault();open();}
  });
  inp.addEventListener('input',function(){render(inp.value)});
})();
"""

MAP_JS = r"""
(function(){
  var PCOL={sport:'#17629E',trad:'#C8202A',mixed:'#7A4FA3',boulder:'#8C3A22',toprope:'#0F8C7A'};
  var el=document.getElementById('map');
  if(!el||typeof L==='undefined')return;
  var pts=window.MAPPTS||[];
  if(!pts.length)return;
  var filter=null, markers=[];
  var map=L.map(el,{scrollWheelZoom:false});
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{
    maxZoom:18, attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).addTo(map);

  var group=[];
  pts.forEach(function(p){
    var icon=L.divIcon({
      className:'', iconSize:[16,16], iconAnchor:[8,8],
      html:'<div class="mpin '+(p.a==='exact'?'':'approx')+(p.park?' park':'')+'" style="background:'+p.c+'"></div>'
    });
    var m=L.marker([p.lat,p.lng],{icon:icon,title:p.n,zIndexOffset:(p.park?1000:0),riseOnHover:true}).addTo(map);
    m.__pro=p.pro||{}; m.__park=!!p.park; markers.push(m);
    m.__zc=p.c;
    m.__mkpopup=function(flt){
    var body='<b>'+p.n+'</b>';
    if(p.z) body+='<div class="acc">'+p.z+'</div>';
    if(p.pro&&(p.pro.trad||p.pro.sport||p.pro.mixed)){
      var bits=[];
      if(p.pro.sport) bits.push('<span class="pbadge p-sport">'+p.pro.sport+' sport</span>');
      if(p.pro.trad)  bits.push('<span class="pbadge p-trad">'+p.pro.trad+' trad</span>');
      if(p.pro.mixed) bits.push('<span class="pbadge p-mixed">'+p.pro.mixed+' mixed</span>');
      body+='<div style="margin:6px 0 0;display:flex;gap:4px;flex-wrap:wrap">'+bits.join('')+'</div>';
    }
    var items=p.items||[];
    if(flt) items=items.filter(function(i){return !i.pro||i.pro[flt]>0});
    if(items.length>1){
      body+='<ul class="pl">'+items.map(function(i){
        var ex=flt&&i.pro?' <span class="acc">'+i.pro[flt]+' '+flt+'</span>':' <span class="acc">'+i.r+'</span>';
        return '<li><a href="'+i.u+'">'+i.n+'</a>'+ex+'</li>';
      }).join('')+'</ul>';
    } else if(items.length===1&&items[0].u){
      body+='<div style="margin-top:5px"><a href="'+items[0].u+'">Open routes &rarr;</a></div>';
    }
    body+='<div class="acc" style="margin-top:8px">'+(p.a==='exact'?'Verified coordinates':'Approximate — nearest reference point')+'</div>';
    body+='<div style="margin-top:6px"><a href="https://maps.google.com/?q='+p.lat+','+p.lng+'" target="_blank" rel="noopener">Directions in Google Maps &rarr;</a></div>';
    return body; };
    m.bindPopup(m.__mkpopup(null),{maxWidth:290});
    group.push(m);
  });
  map.fitBounds(L.featureGroup(group).getBounds().pad(0.18));

  // trad / sport filtering on the map
  var fb=document.querySelectorAll('.mapfilter .chip');
  Array.prototype.forEach.call(fb,function(b){
    b.addEventListener('click',function(){
      var v=b.getAttribute('data-v'), on=b.getAttribute('aria-pressed')==='true';
      Array.prototype.forEach.call(fb,function(o){o.setAttribute('aria-pressed','false')});
      filter = on?null:v;
      if(!on) b.setAttribute('aria-pressed','true');
      markers.forEach(function(m){
        var show = m.__park || !filter || (m.__pro[filter]>0);
        if(show){ if(!map.hasLayer(m)) m.addTo(map); }
        else { if(map.hasLayer(m)) map.removeLayer(m); }
        if(!m.__park){
          var d=m.getElement()&&m.getElement().querySelector('.mpin');
          if(d) d.style.background = filter ? (PCOL[filter]||m.__zc) : m.__zc;
        }
        m.setPopupContent(m.__mkpopup(filter));
      });
    });
  });
  map.once('focus',function(){map.scrollWheelZoom.enable()});
  el.addEventListener('click',function(){map.scrollWheelZoom.enable()});
})();
"""
