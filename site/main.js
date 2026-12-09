(function(){
  var top=document.getElementById('top');
  function onScroll(){top.classList.toggle('solid',window.scrollY>40)}
  window.addEventListener('scroll',onScroll,{passive:true});onScroll();

  var burger=document.getElementById('burger'),nav=document.getElementById('nav');
  burger.addEventListener('click',function(){var o=nav.classList.toggle('open');burger.setAttribute('aria-expanded',o)});
  nav.addEventListener('click',function(e){if(e.target.tagName==='A'){nav.classList.remove('open');burger.setAttribute('aria-expanded',false)}});

  var y=document.getElementById('y');if(y)y.textContent=new Date().getFullYear();

  // ver mais
  var more=document.getElementById('more');
  if(more)more.addEventListener('click',function(){
    document.querySelectorAll('.g.hide').forEach(function(g){g.classList.remove('hide')});more.remove();
  });

  // lightbox
  var lb=document.getElementById('lb'),lbImg=lb.querySelector('img'),items=[].slice.call(document.querySelectorAll('.g')),cur=0;
  function show(i){cur=(i+items.length)%items.length;lbImg.src=items[cur].getAttribute('href');}
  function open(i){show(i);lb.hidden=false;document.body.style.overflow='hidden';lb.querySelector('.lb-x').focus()}
  function close(){lb.hidden=true;document.body.style.overflow='';lbImg.src=''}
  items.forEach(function(a,i){a.addEventListener('click',function(e){e.preventDefault();open(i)})});
  lb.querySelector('.lb-x').onclick=close;
  lb.querySelector('.lb-p').onclick=function(){show(cur-1)};
  lb.querySelector('.lb-n').onclick=function(){show(cur+1)};
  lb.addEventListener('click',function(e){if(e.target===lb)close()});
  document.addEventListener('keydown',function(e){if(lb.hidden)return;if(e.key==='Escape')close();if(e.key==='ArrowLeft')show(cur-1);if(e.key==='ArrowRight')show(cur+1)});
  var sx=null;lb.addEventListener('touchstart',function(e){sx=e.touches[0].clientX},{passive:true});
  lb.addEventListener('touchend',function(e){if(sx===null)return;var d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>50)show(cur+(d<0?1:-1));sx=null});

  // formulário -> WhatsApp (por defeito) ou email, com a mensagem pronta
  var f=document.getElementById('form');
  f.addEventListener('submit',function(e){
    e.preventDefault();var d=new FormData(f),s=f.dataset;
    var via=(e.submitter&&e.submitter.value)||'wa';
    if(via==='mail'){
      var body=d.get('m')+'\n\n--\n'+d.get('n')+'\n'+d.get('e')+(d.get('p')?'\n'+d.get('p'):'');
      location.href='mailto:'+s.to+'?subject='+encodeURIComponent(s.subject)+'&body='+encodeURIComponent(body);
      return;
    }
    var txt=s.head+'\n\n'+d.get('m')+'\n\n'+s.ln+': '+d.get('n')+'\n'+s.le+': '+d.get('e')+(d.get('p')?'\n'+s.lp+': '+d.get('p'):'');
    var url='https://wa.me/'+s.wa+'?text='+encodeURIComponent(txt);
    var w=window.open(url,'_blank','noopener');if(!w)location.href=url;
  });

  // animação ao aparecer
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){en.target.classList.add('in');io.unobserve(en.target)}})},{rootMargin:'0px 0px -60px 0px'});
    document.querySelectorAll('.svc,.why,.sec,.proc li,.about>*,.contact>*').forEach(function(el){el.classList.add('reveal');io.observe(el)});
  }
})();
