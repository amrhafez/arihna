(function(){var d=document,R=d.documentElement;R.classList.add('js');
var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
/* Live sky: follows the visitor's local time of day (never their location). The sun moves the same way in both languages. */
/* Palettes from the design language: Night, Twilight (dawn), Day; dusk keeps the site's horizon sky */
var P={night:['#060C21','#0E1A3F','#18264F','#24325C','#24325C'],dawn:['#111A44','#2B2E70','#6B4A8E','#B8708F','#CF7896'],day:['#0D2A50','#215489','#4A7DAE','#9E9E98','#CDB28E'],dusk:['#081428','#0F2A4F','#24578A','#B9AE9C','#E7B583']};
function sky(){var n=new Date(),h=n.getHours()+n.getMinutes()/60,ph=h<5||h>=19.5?'night':h<7?'dawn':h<16.5?'day':'dusk',c=P[ph],s=d.getElementById('sky');if(!s)return;
 for(var i=0;i<5;i++)s.style.setProperty('--s'+i,c[i]);
 var t=Math.max(-.06,Math.min(1.06,(h-6)/12.5)),up=ph!=='night';
 s.style.setProperty('--sx',(10+78*t)+'%');var ph2=innerWidth<561,amp=ph2?17:16;s.style.setProperty('--sy',(90-Math.sin(Math.PI*Math.max(0,Math.min(1,t)))*amp)+'%');
 s.style.setProperty('--so',up?1:0);s.style.setProperty('--st',ph==='night'?.95:ph==='day'?0:.35);
 ['g0','g1','g2','g3'].forEach(function(id,i){var g=d.getElementById(id);if(g)g.setAttribute('stop-color',c[[0,1,2,4][i]])});
 /* Moon at night, on the same low arc, with its phase from the date (no location) */
 var mo=ph==='night';s.style.setProperty('--mo',mo?1:0);
 if(mo){var hn=h<12?h+24:h,u=Math.max(0,Math.min(1,(hn-19.5)/9.5));s.style.setProperty('--mx',(12+76*u)+'%');s.style.setProperty('--my',(90-Math.sin(Math.PI*u)*amp)+'%');
  var syn=29.530588853,age=(((n.getTime()-Date.UTC(2000,0,6,18,14))/864e5)%syn+syn)%syn,f=(1-Math.cos(2*Math.PI*age/syn))/2,r=20,rx=Math.abs(1-2*f)*r,wax=age<syn/2,
   dd=wax?'M0 -20A20 20 0 0 1 0 20A'+rx+' 20 0 0 '+(f<.5?0:1)+' 0 -20Z':'M0 -20A20 20 0 0 0 0 20A'+rx+' 20 0 0 '+(f<.5?1:0)+' 0 -20Z',lp=d.getElementById('moonlit');if(lp)lp.setAttribute('d',dd)}}
sky();setInterval(sky,60000);
/* Reveal on scroll */
var els=[].slice.call(d.querySelectorAll('.rv:not(.in)'));
if(!('IntersectionObserver' in window)||rm){els.forEach(function(e){e.classList.add('in')})}else{
 var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -12% 0px'});
 els.forEach(function(e){io.observe(e)})}
/* Steps rail fills as the steps come into view */
var st=d.querySelector('.steps3'),rail=d.querySelector('.rail');
function rp(){if(!st||!rail)return;var r=st.getBoundingClientRect(),vh=innerHeight,p=Math.max(0,Math.min(1,(vh*.9-r.top)/(r.height*.8)));rail.style.setProperty('--p',rm?1:p.toFixed(3))}
addEventListener('scroll',rp,{passive:true});rp();
/* Tour: big play button, chapters, current chapter */
var v=d.getElementById('vid'),box=v&&v.parentNode,bp=d.getElementById('bigplay'),cb=[].slice.call(d.querySelectorAll('.chap button'));
function go(t){if(!v)return;v.controls=true;box.classList.add('playing');
 var seek=function(){try{v.currentTime=t}catch(e){}};if(v.readyState>0)seek();else v.addEventListener('loadedmetadata',seek,{once:true});
 var p=v.play();if(p&&p.catch)p.catch(function(){})}
if(bp)bp.addEventListener('click',function(){go(v.currentTime||0);v.focus()});
cb.forEach(function(b){b.addEventListener('click',function(){go(parseFloat(b.getAttribute('data-t')));if(innerWidth<981)box.scrollIntoView({behavior:rm?'auto':'smooth',block:'center'})})});
if(v){v.addEventListener('play',function(){box.classList.add('playing');v.controls=true});
 v.addEventListener('timeupdate',function(){var t=v.currentTime,k=-1;cb.forEach(function(b,i){if(t>=parseFloat(b.getAttribute('data-t'))-.05)k=i});cb.forEach(function(b,i){b.classList.toggle('on',i===k);if(i===k)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current')})})}
})();
