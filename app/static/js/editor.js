(function(){
const W=window.WS, st=JSON.parse(JSON.stringify(W.data)), started=Date.now();
const $=id=>document.getElementById(id), esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
$('w-name').value=st.name||'';$('w-date').value=st.date;$('w-dur').value=st.duration??'';$('w-notes').value=st.notes||'';
['name','date','notes'].forEach(k=>$('w-'+k).addEventListener('input',e=>st[k]=e.target.value));
$('w-dur').addEventListener('input',e=>st.duration=e.target.value);
const list=$('ex-list');const imgOf=id=>{const e=W.exercises.find(x=>x.id==id);return e?`<img class="ex-thumb ${e.photo?'':'art'}" src="${esc(e.thumb)}" alt="">`:'';};
function render(){
  list.innerHTML=st.exercises.map((ex,i)=>`<div class="card ex-card" data-i="${i}">
   <div class="between"><h3>${imgOf(ex.exercise_id)}${esc(ex.name)} <em class="tag">${esc(ex.muscle)}</em></h3><button type="button" class="link" data-act="rm-ex">Remove</button></div>
   ${W.lasts[ex.exercise_id]?`<p class="hint">Last time: ${esc(W.lasts[ex.exercise_id])} (${W.wl}×reps)</p>`:''}
   <div class="set-row head"><span>Set</span><span>${W.wl}</span><span>Reps</span><span>Rest (s)</span><span></span><span></span></div>
   ${ex.sets.map((s,j)=>`<div class="set-row" data-j="${j}"><span>${j+1}</span>
     <input class="input" inputmode="decimal" data-f="weight" value="${esc(s.weight??'')}" aria-label="Weight">
     <input class="input" inputmode="numeric" data-f="reps" value="${esc(s.reps??'')}" aria-label="Reps">
     <input class="input" inputmode="numeric" data-f="rest" value="${esc(s.rest??'')}" placeholder="90" aria-label="Rest seconds">
     <button type="button" class="ico ok" data-act="done" title="Done, start rest timer">✓</button>
     <button type="button" class="ico" data-act="rm-set" title="Remove set">×</button></div>`).join('')}
   <div class="row"><button type="button" class="btn ghost sm" data-act="add-set">Add set</button></div>
   <input class="input" data-f="notes" style="margin-top:.7rem" placeholder="Exercise notes" value="${esc(ex.notes||'')}"></div>`).join('')||'<div class="card empty"><p class="muted">No exercises yet. Add your first one below.</p></div>';
}
list.addEventListener('input',e=>{const c=e.target.closest('.ex-card');if(!c||!e.target.dataset.f)return;const ex=st.exercises[+c.dataset.i];
  if(e.target.dataset.f==='notes'){ex.notes=e.target.value;return;}ex.sets[+e.target.closest('.set-row').dataset.j][e.target.dataset.f]=e.target.value;});
list.addEventListener('click',e=>{const b=e.target.closest('[data-act]');if(!b)return;const c=b.closest('.ex-card'),i=+c.dataset.i,ex=st.exercises[i],a=b.dataset.act;
  if(a==='rm-ex'){st.exercises.splice(i,1);render();}
  else if(a==='add-set'){const l=ex.sets[ex.sets.length-1]||{};ex.sets.push({weight:l.weight??'',reps:l.reps??'',rest:l.rest??''});render();}
  else if(a==='rm-set'){ex.sets.splice(+b.closest('.set-row').dataset.j,1);render();}
  else if(a==='done'){const row=b.closest('.set-row');row.classList.toggle('done');if(row.classList.contains('done'))startTimer(+(ex.sets[+row.dataset.j].rest)||90);}});
// rest timer
let tmr=null,left=0;const tb=$('timer'),tl=$('t-left');
function show(){tl.textContent=Math.floor(left/60)+':'+String(left%60).padStart(2,'0');}
function startTimer(s){left=s;tb.hidden=false;show();clearInterval(tmr);tmr=setInterval(()=>{left--;show();if(left<=0){clearInterval(tmr);tb.hidden=true;if(navigator.vibrate)navigator.vibrate(300);}},1000);}
$('t-add').onclick=()=>{left+=30;show();};$('t-stop').onclick=()=>{clearInterval(tmr);tb.hidden=true;};
// picker
const dlg=$('picker'),pq=$('pick-q'),pl=$('pick-list'),pg=$('pick-groups'),pd=$('pick-detail'),pm=$('pick-main');let grp='';
const used=new Set(Object.keys(W.lasts).map(Number)),lab=a=>a.map(r=>W.regions[r]||r).join(', ');
const ORDER=['Chest','Back','Shoulders','Biceps','Triceps','Legs','Glutes','Abs','Calves','Full body'];const groups=ORDER.filter(g=>W.exercises.some(e=>e.muscle===g));
const byId=id=>W.exercises.find(x=>x.id==id),dots=d=>({Beginner:'●○○',Intermediate:'●●○',Advanced:'●●●'}[d]||'');
function tile(e){return `<div class="tile" data-id="${e.id}" role="button" tabindex="0" aria-label="Add ${esc(e.name)}"><img class="${e.photo?'photo':'art'}" src="${esc(e.thumb)}" data-anim="${esc(e.art_anim||'')}" data-still="${esc(e.thumb)}" alt="" loading="lazy">
 <b>${e.fav?'♥ ':''}${esc(e.name)}</b><span>${esc(lab(e.main)||e.muscle)}</span><button type="button" class="info" data-info aria-label="Details for ${esc(e.name)}">i</button></div>`;}
function pick(){const q=pq.value.toLowerCase();
  pg.innerHTML=[['','All'],['__fav','Favorites'],['__used','Yours'],...groups.map(g=>[g,g])].map(([k,l])=>`<button type="button" class="chip ${k===grp?'on':''}" data-g="${k}">${l}</button>`).join('');
  const ok=e=>(grp===''||(grp==='__fav'?e.fav:grp==='__used'?used.has(e.id):e.muscle===grp))&&(!q||(e.name+' '+e.equipment+' '+lab(e.main)+' '+lab(e.other)+' '+e.muscle).toLowerCase().includes(q));
  const rows=W.exercises.filter(ok).sort((a,b)=>(b.fav-a.fav)||(used.has(b.id)-used.has(a.id))||a.name.localeCompare(b.name));
  pl.innerHTML=rows.map(tile).join('')||'<p class="muted">No matches. Try another word or <a href="/exercises">browse the finder</a>.</p>';}
function add(id){const ex=byId(id);st.exercises.push({exercise_id:ex.id,name:ex.name,muscle:ex.muscle,notes:'',sets:[{weight:'',reps:'',rest:''}]});if(dlg.open)dlg.close();render();quick();
  const cards=list.querySelectorAll('.ex-card');if(cards.length)cards[cards.length-1].scrollIntoView({behavior:'smooth',block:'center'});}
function showPick(){pd.hidden=true;pm.hidden=false;}
function detail(id){const e=byId(id);pm.hidden=true;pd.hidden=false;
  pd.innerHTML=`<div class="between"><button class="link" type="button" data-back>&larr; Back to all</button><button class="link" type="button" data-dlg-close>Close</button></div>
  <h3>${esc(e.name)}</h3><p class="muted">${esc(e.muscle)} · ${esc(e.equipment)} <span class="diff">${dots(e.difficulty)}</span></p>
  <div class="qv-vis">${e.photo?`<img class="ex-photo" src="${esc(e.photo)}" alt="">`:(e.art_anim?`<img class="art-big" src="${esc(e.art_anim)}" alt="${esc(e.name)} animation">`:'')}
  <div class="maps big"><figure><img src="${esc(e.map_front)}" alt="Front"><figcaption>Front</figcaption></figure><figure><img src="${esc(e.map_back)}" alt="Back"><figcaption>Back</figcaption></figure></div></div>
  <p><i class="dot pri"></i> <b>Main:</b> ${esc(lab(e.main)||'–')}<br><i class="dot sec"></i> <b>Also:</b> ${esc(lab(e.other)||'–')}</p>
  ${e.summary?`<p class="lead">${esc(e.summary)}</p>`:''}${e.steps?`<p>${esc(e.steps)}</p>`:''}
  ${e.tips.length?'<ul class="tips-list">'+e.tips.map(t=>'<li>'+esc(t)+'</li>').join('')+'</ul>':''}
  <div class="row wrap qv-actions"><button class="btn" type="button" data-add="${e.id}">Add to workout</button>${e.link?`<a class="btn ghost" href="${esc(e.link)}" target="_blank" rel="noopener noreferrer nofollow">Watch how it's done</a>`:''}</div>`;}
$('add-ex').onclick=()=>{pq.value='';grp='';showPick();pick();dlg.showModal();pq.focus();};
$('quick-all').onclick=$('add-ex').onclick;
dlg.addEventListener('click',e=>{if(e.target.closest('[data-dlg-close]')||e.target===dlg){dlg.close();return;}if(e.target.closest('[data-back]')){showPick();return;}const a=e.target.closest('[data-add]');if(a)add(a.dataset.add);});
pq.addEventListener('input',pick);
pg.addEventListener('click',e=>{const b=e.target.closest('[data-g]');if(b){grp=b.dataset.g;pick();}});
pl.addEventListener('click',e=>{const t=e.target.closest('.tile');if(!t)return;if(e.target.closest('[data-info]')){detail(t.dataset.id);return;}add(t.dataset.id);});
pl.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.classList.contains('tile')){e.preventDefault();add(e.target.dataset.id);}});
const hover=(e,on)=>{const im=e.target.closest&&e.target.closest('.tile img.art, .qtile img.art');if(im&&im.dataset.anim)im.src=on?im.dataset.anim:im.dataset.still;};
document.addEventListener('mouseover',e=>hover(e,true));document.addEventListener('mouseout',e=>hover(e,false));
// quick-add strip: recent, then favorites, else popular starters
function quick(){const POP=['Barbell Bench Press','Back Squat','Deadlift','Pull-Up','Overhead Press','Barbell Row','Lat Pulldown','Barbell Curl','Triceps Pushdown','Leg Press'];
  let ids=[...(W.recent||[])];W.exercises.filter(e=>e.fav&&!ids.includes(e.id)).forEach(e=>ids.push(e.id));
  let title='Quick add: your recent and favorite exercises';if(!ids.length){ids=POP.map(n=>(W.exercises.find(e=>e.name===n)||{}).id).filter(Boolean);title='Popular starting points';}
  const have=new Set(st.exercises.map(x=>x.exercise_id));ids=ids.filter(i=>!have.has(i)).slice(0,10);
  $('quick').hidden=!ids.length;$('quick-title').textContent=title;
  $('quick-strip').innerHTML=ids.map(i=>{const e=byId(i);return `<button type="button" class="qtile" data-id="${e.id}"><img class="${e.photo?'photo':'art'}" src="${esc(e.thumb)}" data-anim="${esc(e.art_anim||'')}" data-still="${esc(e.thumb)}" alt=""><span>${esc(e.name)}</span></button>`;}).join('');}
$('quick-strip').addEventListener('click',e=>{const t=e.target.closest('.qtile');if(t)add(t.dataset.id);});
// save
$('save').onclick=async()=>{const btn=$('save'),err=$('err');err.hidden=true;if(!st.duration&&!W.save.includes('/api/workouts/'))st.duration=Math.max(1,Math.round((Date.now()-started)/60000));
  btn.disabled=true;
  try{const r=await fetch(W.save,{method:W.method,headers:{'Content-Type':'application/json','X-CSRFToken':Setwise.csrf()},body:JSON.stringify(st)});
    const j=await r.json();if(r.ok&&j.redirect){location.href=j.redirect;return;}err.textContent=j.error||'Could not save. Try again.';}
  catch(x){err.textContent='Network error. Your entries are still here, so try again.';}
  err.hidden=false;err.scrollIntoView({behavior:'smooth',block:'center'});btn.disabled=false;};
render();quick();
})();
