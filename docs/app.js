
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
