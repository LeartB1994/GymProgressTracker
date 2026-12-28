(function(){
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const csrf=()=>document.querySelector('meta[name=csrf-token]').content;
function base(){return {responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{x:{ticks:{color:css('--mute'),maxTicksLimit:8},grid:{display:false}},y:{beginAtZero:true,ticks:{color:css('--mute')},grid:{color:css('--line')}}}};}
const reg={};
function mk(id,cfg){if(reg[id])reg[id].destroy();const el=document.getElementById(id);if(!el||!window.Chart)return;reg[id]=new Chart(el,cfg);return reg[id];}
const short=l=>l.map(s=>{const d=new Date(s+'T00:00:00');return isNaN(d)?s:d.toLocaleDateString(undefined,{month:'short',day:'numeric'});});
const escH=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function trio(e){return `<div class="trio ${e.photo?'four':''}"><figure>${e.art_anim?`<img class="mov" src="${escH(e.art_anim)}" alt="${escH(e.name)} movement">`:'<div class="nomov">No animation</div>'}<figcaption>Movement</figcaption></figure>
<figure><img src="${escH(e.map_front)}" alt="Front view of muscles worked"><figcaption>Front</figcaption></figure><figure><img src="${escH(e.map_back)}" alt="Back view of muscles worked"><figcaption>Back</figcaption></figure>
${e.photo?`<figure><img class="photo" src="${escH(e.photo)}" alt="${escH(e.name)} photo"><figcaption>Photo</figcaption></figure>`:''}</div>${e.art_similar?'<p class="muted hint">The movement animation shows a similar exercise.</p>':''}`;}
// Illustrations play automatically while they are on screen (and rest when off screen to save battery). No hover or tap needed.
let io=null;
function watch(){const els=[...document.querySelectorAll('img[data-anim]')].filter(im=>im.dataset.anim);
  if(!('IntersectionObserver' in window)){els.forEach(im=>{im.src=im.dataset.anim;});return;}
  if(!io)io=new IntersectionObserver(es=>es.forEach(en=>{const im=en.target,want=en.isIntersecting?im.dataset.anim:(im.dataset.still||im.dataset.anim);if(want&&im.getAttribute('src')!==want)im.setAttribute('src',want);}),{rootMargin:'120px'});
  io.disconnect();els.forEach(im=>io.observe(im));}
document.addEventListener('DOMContentLoaded',watch);
window.Setwise={csrf,css,mk,short,trio,watch,
 bar(id,labels,data,unit){mk(id,{type:'bar',data:{labels,datasets:[{data,backgroundColor:css('--accent'),borderRadius:6,label:unit}]},options:base()});},
 line(id,labels,sets,opts){const o=base();o.scales.y.beginAtZero=false;if(sets.length>1)o.plugins.legend={display:true,labels:{color:css('--mute')}};
  const cols=[css('--accent'),css('--gold')];mk(id,{type:'line',data:{labels:short(labels),datasets:sets.map((s,i)=>({label:s.label,data:s.data,borderColor:cols[i],backgroundColor:cols[i],tension:.3,pointRadius:3,fill:false}))},options:o});},
 donut(id,labels,data){mk(id,{type:'doughnut',data:{labels,datasets:[{data,borderColor:css('--surface'),backgroundColor:['#5b8cff','#f2b84b','#3ddc97','#ff6b6b','#b37bff','#4fd1e8','#ff9f5a','#8ee05a','#e86bb5','#9aa7b8']}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'right',labels:{color:css('--mute'),boxWidth:12}}}}});}};
document.querySelectorAll('[data-close]').forEach(b=>b.addEventListener('click',()=>b.closest('.celebrate').remove()));
document.querySelectorAll('form[data-confirm]').forEach(f=>f.addEventListener('submit',e=>{if(!confirm(f.dataset.confirm))e.preventDefault();}));
setTimeout(()=>document.querySelectorAll('.toasts .toast').forEach(t=>{t.classList.add('hide');setTimeout(()=>t.remove(),500);}),4500);
// mobile / app view: hamburger opens the side panel as a drawer
(function(){const b=document.getElementById('burger'),s=document.getElementById('scrim');if(!b||!s)return;
function set(o){document.body.classList.toggle('nav-open',o);b.setAttribute('aria-expanded',o);b.setAttribute('aria-label',o?'Close menu':'Open menu');s.hidden=!o;}
b.addEventListener('click',()=>set(!document.body.classList.contains('nav-open')));
s.addEventListener('click',()=>set(false));
document.addEventListener('keydown',e=>{if(e.key==='Escape')set(false);});
document.querySelectorAll('#sidenav a').forEach(a=>a.addEventListener('click',()=>set(false)));
matchMedia('(min-width:901px)').addEventListener('change',e=>{if(e.matches)set(false);});})();
})();
