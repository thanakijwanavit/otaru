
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

/* PWA registration + a small offline indicator */
(function(){
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function(){
      navigator.serviceWorker.register('sw.js').catch(function(){});
    });
  }
  function flag(){
    var el = document.getElementById('offbar');
    if (!navigator.onLine) {
      if (!el) {
        el = document.createElement('div');
        el.id = 'offbar';
        el.textContent = 'Offline \u2014 showing the saved guide';
        document.body.appendChild(el);
      }
    } else if (el) { el.remove(); }
  }
  window.addEventListener('online', flag);
  window.addEventListener('offline', flag);
  document.addEventListener('DOMContentLoaded', flag);
})();
