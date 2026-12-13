(function(){
  var els=document.querySelectorAll('.slide,[data-view]');
  if(!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('in-view')});return}
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)e.target.classList.add('in-view')})},{threshold:.25});
  els.forEach(function(e){io.observe(e)});
  var slides=document.querySelectorAll('.slide');
  document.addEventListener('keydown',function(ev){
    if(ev.key!=='ArrowDown'&&ev.key!=='ArrowUp'&&ev.key!==' ')return;
    var y=window.scrollY,idx=0;
    slides.forEach(function(s,i){if(s.offsetTop<=y+10)idx=i});
    var n=ev.key==='ArrowUp'?Math.max(0,idx-1):Math.min(slides.length-1,idx+1);
    ev.preventDefault();slides[n].scrollIntoView({behavior:'smooth'});
  });
})();
