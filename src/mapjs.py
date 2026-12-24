# -*- coding: utf-8 -*-
"""The Leaflet map: pins, filter, three base maps."""

MAP_JS = r"""
(function(){
  var PCOL={sport:'#155C96',trad:'#C8202A',mixed:'#7A4FA3',boulder:'#8C3A22',toprope:'#0F8C7A'};
  var el=document.getElementById('map');
  if(!el||typeof L==='undefined')return;
  var pts=window.MAPPTS||[];
  if(!pts.length)return;
  var filter=null, markers=[];
  var map=L.map(el,{scrollWheelZoom:false,zoomSnap:.5});
  map.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>');
  var gsi='<a href="https://maps.gsi.go.jp/development/ichiran.html">\u56fd\u571f\u5730\u7406\u9662 / GSI Japan</a>';
  // the GSI tiles lie in this site (src/tiles.py), so the map asks no other server and works without signal
  var box=L.latLngBounds([43.2285,140.9760],[43.2435,141.0085]), fine=L.Browser.retina;
  function gsiLayer(n){return L.tileLayer('tiles/'+n+'/{z}/{x}/{y}.webp',{minZoom:13,maxZoom:18,minNativeZoom:fine?13:14,maxNativeZoom:fine?16:17,tileSize:fine?128:256,zoomOffset:fine?1:0,bounds:box,attribution:gsi})}
  var bases={'Contours':gsiLayer('std'),'Aerial photo':gsiLayer('seamlessphoto'),
    'Streets':gsiLayer('pale')};
  bases['Contours'].addTo(map);
  var layers=L.control.layers(bases,null,{collapsed:false,position:'bottomleft'}).addTo(map);
  var narrow=matchMedia('(max-width:800px)'), control=layers.getContainer(), corner=control.parentNode;
  function placeLayers(){
    if(narrow.matches) el.after(control);
    else corner.appendChild(control);
  }
  placeLayers(); narrow.addEventListener('change',placeLayers);
  var group=[], chosen=null, info=document.getElementById('mapinfo'), empty=info.innerHTML;
  function show(){
    info.innerHTML=chosen?chosen.__say(filter):empty;
    markers.forEach(function(m){ var e=m.getElement(); if(e) { e.classList.toggle('chosen',m===chosen); e.setAttribute('aria-label',m.options.title) } });
  }
  pts.forEach(function(p){
    var icon=L.divIcon({
      className:'', iconSize:[24,24], iconAnchor:[12,12],
      html:'<div class="mpin '+(p.a==='exact'?'':'approx')+(p.park?' park':'')+'" style="background:'+p.c+'"></div>'
    });
    var m=L.marker([p.lat,p.lng],{icon:icon,title:p.n,zIndexOffset:(p.park?1000:0),riseOnHover:true}).addTo(map);
    m.__pro=p.pro||{}; m.__park=!!p.park; markers.push(m);
    m.__zc=p.c;
    m.__say=function(flt){
    var body='<h3>'+p.n+'</h3>';
    if(p.z) body+='<div class="acc">'+p.z+'</div>';
    if(p.pro&&(p.pro.trad||p.pro.sport||p.pro.mixed)){
      var bits=[];
      if(p.pro.sport) bits.push('<span class="pro p-sport">'+p.pro.sport+' sport</span>');
      if(p.pro.trad)  bits.push('<span class="pro p-trad">'+p.pro.trad+' trad</span>');
      if(p.pro.mixed) bits.push('<span class="pro p-mixed">'+p.pro.mixed+' mixed</span>');
      body+='<div style="margin:6px 0 0;display:flex;gap:4px 16px;flex-wrap:wrap">'+bits.join('')+'</div>';
    }
    var items=p.items||[];
    if(flt) items=items.filter(function(i){return !i.pro||i.pro[flt]>0});
    if(items.length>1){
      body+='<ul class="pl">'+items.map(function(i){
        var ex=flt&&i.pro?' <span class="acc">'+i.pro[flt]+' '+flt+'</span>':' <span class="acc">'+i.r+'</span>';
        return '<li><a href="'+i.u+'">'+i.n+'</a>'+ex+'</li>';
      }).join('')+'</ul>';
    } else if(items.length===1&&items[0].u){
      body+='<div style="margin-top:5px"><a href="'+items[0].u+'">Open the routes</a></div>';
    }
    body+='<div class="acc" style="margin-top:8px">'+(p.a==='exact'?'Verified coordinates':'Nearest known point')+'</div>';
    body+='<div style="margin-top:6px"><a href="https://maps.google.com/?q='+p.lat+','+p.lng+'" target="_blank" rel="noopener">Directions in Google Maps</a></div>';
    return body; };
    m.on('click',function(){
      chosen=m; show();
      if(narrow.matches) info.scrollIntoView({block:'center'});
    });
    group.push(m);
  });
  map.fitBounds(L.featureGroup(group).getBounds().pad(0.18)); map.setMaxBounds(box); map.setMinZoom(14.5);
  // pins closer than a fingertip step aside; a thin line leads to the true point
  var leads=L.layerGroup().addTo(map);
  function spread(){
    var q=markers.map(function(m){m.__at=m.__at||m.getLatLng();return map.latLngToLayerPoint(m.__at)}), o=q.map(function(p){return p.clone()});
    for(var k=0;k<40;k++) for(var i=0;i<q.length;i++) for(var j=0;j<i;j++){
      var d=q[i].subtract(q[j]), l=Math.max(.01,Math.hypot(d.x,d.y)); if(l>=30) continue;
      var u=l<1?L.point(1,0):d.divideBy(l), s=(30-l)/2; q[i]=q[i].add(u.multiplyBy(s)); q[j]=q[j].subtract(u.multiplyBy(s));
    }
    leads.clearLayers();
    markers.forEach(function(m,i){ var to=map.layerPointToLatLng(q[i]); m.setLatLng(to);
      if(q[i].distanceTo(o[i])>5&&map.hasLayer(m)){ L.polyline([m.__at,to],{color:'#0C1F2A',weight:2,interactive:false}).addTo(leads); L.circleMarker(m.__at,{radius:3,color:'#0C1F2A',fillOpacity:1,weight:1,interactive:false}).addTo(leads) } });
  }
  spread(); show(); map.on('zoomend',spread);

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
        else { if(map.hasLayer(m)) map.removeLayer(m); if(chosen===m) chosen=null; }
        if(!m.__park){
          var d=m.getElement()&&m.getElement().querySelector('.mpin');
          if(d) d.style.background = filter ? (PCOL[filter]||m.__zc) : m.__zc;
        }
      });
      show(); spread();
    });
  });
  map.once('focus',function(){map.scrollWheelZoom.enable()});
  el.addEventListener('click',function(){map.scrollWheelZoom.enable()});
})();
"""
