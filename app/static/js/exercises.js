(function(){
const L=window.LIB,$=id=>document.getElementById(id),esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const st={q:L.init.q||'',group:L.init.group||'',region:'',equip:'',diff:'',fav:false,mine:!!L.init.mine};
const url=(t,id)=>t.replace(/\/0(\/|$)/,'/'+id+'$1');
const dots=d=>{const n={Beginner:1,Intermediate:2,Advanced:3}[d]||0;return n?`<span class="diff" title="${d}">${'●'.repeat(n)}<i>${'●'.repeat(3-n)}</i></span>`:'';};
const labels=a=>a.map(r=>L.regions[r]||r).join(', ');
function match(e){
  if(st.group&&e.group!==st.group)return false;
  if(st.region&&!e.main.includes(st.region)&&!e.other.includes(st.region))return false;
  if(st.equip&&e.equipment!==st.equip)return false;
  if(st.diff&&e.difficulty!==st.diff)return false;
  if(st.fav&&!e.fav)return false;
  if(st.mine&&!e.custom)return false;
  const q=st.q.trim().toLowerCase();
  if(q&&!(e.name+' '+e.group+' '+e.equipment+' '+labels(e.main)+' '+labels(e.other)).toLowerCase().includes(q))return false;
  return true;}
const score=e=>(st.region&&e.main.includes(st.region)?0:1);
function list(){return L.exercises.filter(match).sort((a,b)=>score(a)-score(b)||(b.fav-a.fav)||a.name.localeCompare(b.name));}
function card(e){return `<article class="card ex-card2" data-id="${e.id}" tabindex="0" role="button" aria-label="${esc(e.name)}, open details">
  <img class="ex-thumb ${e.photo?'':(e.art?'art':'map')}" src="${esc(e.thumb)}" data-anim="${esc(e.art_anim||'')}" data-still="${esc(e.thumb)}" alt="" loading="lazy">
  <div class="ex-info"><b>${esc(e.name)}</b><span class="muted">${esc(labels(e.main)||e.group)}</span>
  <span class="meta">${esc(e.equipment)} ${dots(e.difficulty)}</span></div>
  <button class="heart ${e.fav?'on':''}" data-fav="${e.id}" type="button" aria-label="${e.fav?'Remove from':'Add to'} favorites" aria-pressed="${e.fav}">${e.fav?'♥':'♡'}</button></article>`;}
function render(){const r=list();$('grid').innerHTML=r.map(card).join('');$('none').hidden=r.length>0;
  $('count').textContent=r.length+' exercise'+(r.length===1?'':'s');
  $('map-sel').textContent=st.region?L.regions[st.region]:'All muscles';$('map-clear').hidden=!st.region;
  document.querySelectorAll('.bm .r').forEach(g=>g.classList.toggle('sel',g.dataset.r===st.region));
  document.querySelectorAll('#groups .chip').forEach(c=>c.classList.toggle('on',c.dataset.g===st.group));
  document.querySelectorAll('#equip .chip').forEach(c=>c.classList.toggle('on',c.dataset.e===st.equip));
  [['f-fav','fav'],['f-mine','mine']].forEach(([id,k])=>{$(id).classList.toggle('on',st[k]);$(id).setAttribute('aria-pressed',st[k]);});}
// filters ui
$('groups').innerHTML=['All',...L.groups].map(g=>`<button type="button" class="chip" data-g="${g==='All'?'':g}">${g}</button>`).join('');
$('equip').innerHTML=[...new Set(L.exercises.map(e=>e.equipment).filter(Boolean))].sort().map(x=>`<button type="button" class="chip" data-e="${esc(x)}">${esc(x)}</button>`).join('');
$('groups').addEventListener('click',e=>{const b=e.target.closest('[data-g]');if(b){st.group=b.dataset.g;render();}});
$('equip').addEventListener('click',e=>{const b=e.target.closest('[data-e]');if(b){st.equip=st.equip===b.dataset.e?'':b.dataset.e;render();}});
$('q').addEventListener('input',e=>{st.q=e.target.value;render();});$('q').value=st.q;
$('diff').addEventListener('change',e=>{st.diff=e.target.value;render();});
$('f-fav').onclick=()=>{st.fav=!st.fav;render();};$('f-mine').onclick=()=>{st.mine=!st.mine;render();};
$('map-clear').onclick=()=>{st.region='';render();};
const mobile=()=>matchMedia('(max-width:900px)').matches;if(mobile())$('mapbox').open=false;
function pickRegion(g){const r=g.dataset.r;st.region=st.region===r?'':r;render();if(mobile()&&st.region){$('mapbox').open=false;$('count').scrollIntoView({behavior:'smooth',block:'start'});}}
document.querySelectorAll('.bm .r').forEach(g=>{g.addEventListener('click',()=>pickRegion(g));g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();pickRegion(g);}});});
$('surprise').onclick=()=>{const r=list();if(r.length)open(r[Math.floor(Math.random()*r.length)].id);};
// favorite
async function toggleFav(id){const e=L.exercises.find(x=>x.id==id);
  try{const r=await fetch(url(L.favUrl,id),{method:'POST',credentials:'same-origin',headers:{'X-CSRFToken':Setwise.csrf()}});if(r.ok){e.fav=(await r.json()).fav;render();if($('qv').open)open(id);}}catch(x){}}
$('grid').addEventListener('click',e=>{const h=e.target.closest('[data-fav]');if(h){e.stopPropagation();toggleFav(h.dataset.fav);return;}const c=e.target.closest('.ex-card2');if(c)open(c.dataset.id);});
$('grid').addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.classList.contains('ex-card2')){e.preventDefault();open(e.target.dataset.id);}});
// quick view
function open(id){const e=L.exercises.find(x=>x.id==id);const body=$('qv-body');
  body.innerHTML=`<div class="between"><h2>${esc(e.name)}</h2><button class="link" type="button" data-x>Close</button></div>
  <p class="muted">${esc(e.group)} · ${esc(e.equipment)} ${dots(e.difficulty)}</p>
  <div class="qv-vis">${e.photo?`<img class="ex-photo" src="${esc(e.photo)}" alt="${esc(e.name)}">`:(e.art_anim?`<img class="art-big" src="${esc(e.art_anim)}" alt="${esc(e.name)} animation">`:'')}<div class="maps big"><figure><img src="${esc(e.map_front)}" alt="Front view"><figcaption>Front</figcaption></figure><figure><img src="${esc(e.map_back)}" alt="Back view"><figcaption>Back</figcaption></figure></div></div>
  <p><i class="dot pri"></i> <b>Main:</b> ${esc(labels(e.main)||'–')}<br><i class="dot sec"></i> <b>Also:</b> ${esc(labels(e.other)||'–')}</p>
  ${e.summary?`<p class="lead">${esc(e.summary)}</p>`:''}
  ${e.steps?`<h4>How to do it</h4><p>${esc(e.steps)}</p>`:''}
  ${e.tips.length?`<h4>Form tips</h4><ul class="tips-list">${e.tips.map(t=>`<li>${esc(t)}</li>`).join('')}</ul>`:''}
  <div class="row wrap qv-actions"><a class="btn" href="${L.logUrl}?ex=${e.id}">Start a workout with this</a>
  <button class="btn ghost" type="button" data-fav="${e.id}">${e.fav?'♥ Favorited':'♡ Add to favorites'}</button>
  ${e.link?`<a class="btn ghost" href="${esc(e.link)}" target="_blank" rel="noopener noreferrer nofollow">Watch how it's done</a>`:''}
  <a class="btn ghost" href="${url(L.detailUrl,e.id)}">Full page</a>${e.mine?`<a class="btn ghost" href="${url(L.editUrl,e.id)}">Edit</a>`:''}</div>`;
  if(!$('qv').open)$('qv').showModal();}
$('qv').addEventListener('click',e=>{if(e.target===$('qv')||e.target.closest('[data-x]'))$('qv').close();const h=e.target.closest('[data-fav]');if(h)toggleFav(h.dataset.fav);});
const hover=(e,on)=>{const im=e.target.closest&&e.target.closest('img.art');if(im&&im.dataset.anim)im.src=on?im.dataset.anim:im.dataset.still;};
$('grid').addEventListener('mouseover',e=>hover(e,true));$('grid').addEventListener('mouseout',e=>hover(e,false));
render();
})();
