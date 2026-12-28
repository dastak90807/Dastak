/* Lets keyboard users scroll wide tables and long review quotes: a box gets a Tab stop only while it actually overflows. */
(function(){
  var SEL='.table-wrap,.hiw-table-wrap,.rev blockquote';
  function update(){
    document.querySelectorAll(SEL).forEach(function(el){
      var over=el.scrollWidth>el.clientWidth+1||el.scrollHeight>el.clientHeight+1;
      var usable=over&&!el.closest('[aria-hidden="true"],[inert]')&&!el.querySelector('a[href],button');
      if(usable&&!el.hasAttribute('tabindex')){el.tabIndex=0;el.setAttribute('data-scroll-focus','');}
      else if(!usable&&el.hasAttribute('data-scroll-focus')){el.removeAttribute('tabindex');el.removeAttribute('data-scroll-focus');}
    });
  }
  var timer;
  window.addEventListener('resize',function(){clearTimeout(timer);timer=setTimeout(update,200);});
  window.addEventListener('load',update);
  if(document.readyState!=='loading')update();else document.addEventListener('DOMContentLoaded',update);
})();

/* A side box inside the main content, footer or a named section is announced as a note, not as a separate side area. */
(function(){
  function fix(){
    document.querySelectorAll('main aside,footer aside,section[aria-label] aside,section[aria-labelledby] aside').forEach(function(el){
      if(!el.hasAttribute('role'))el.setAttribute('role','note');
    });
  }
  window.addEventListener('load',fix);
  if(document.readyState!=='loading')fix();else document.addEventListener('DOMContentLoaded',fix);
})();
