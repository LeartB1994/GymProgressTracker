(function(){
const W=window.WS, st=JSON.parse(JSON.stringify(W.data)), started=Date.now();
const $=id=>document.getElementById(id), esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
$('w-name').value=st.name||'';$('w-date').value=st.date;$('w-dur').value=st.duration??'';$('w-notes').value=st.notes||'';
['name','date','notes'].forEach(k=>$('w-'+k).addEventListener('input',e=>st[k]=e.target.value));
$('w-dur').addEventListener('input',e=>st.duration=e.target.value);
const list=$('ex-list');const imgOf=id=>{const e=W.exercises.find(x=>x.id==id);return e&&e.image?`<img class="ex-thumb" src="${esc(e.image)}" alt="">`:'';};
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
const dlg=$('picker'),pq=$('pick-q'),pl=$('pick-list'),pg=$('pick-groups');let grp='';
const groups=[...new Set(W.exercises.map(e=>e.muscle))];
function pick(){const q=pq.value.toLowerCase();pg.innerHTML=['All',...groups].map(g=>`<button type="button" class="chip ${(g==='All'?'':g)===grp?'on':''}" data-g="${g}">${g}</button>`).join('');
  pl.innerHTML=W.exercises.filter(e=>(!grp||e.muscle===grp)&&e.name.toLowerCase().includes(q)).map(e=>`<li data-id="${e.id}">${e.image?`<img class="ex-thumb" src="${esc(e.image)}" alt="">`:''}<a><b>${esc(e.name)}</b><span>${esc(e.muscle)} · ${esc(e.equipment||'')}</span></a></li>`).join('')||'<li class="muted">No matches.</li>';}
$('add-ex').onclick=()=>{pq.value='';grp='';pick();dlg.showModal();pq.focus();};
dlg.querySelector('[data-dlg-close]').onclick=()=>dlg.close();pq.addEventListener('input',pick);
pg.addEventListener('click',e=>{const b=e.target.closest('[data-g]');if(b){grp=b.dataset.g==='All'?'':b.dataset.g;pick();}});
pl.addEventListener('click',e=>{const li=e.target.closest('li[data-id]');if(!li)return;const ex=W.exercises.find(x=>x.id==li.dataset.id);
  st.exercises.push({exercise_id:ex.id,name:ex.name,muscle:ex.muscle,notes:'',sets:[{weight:'',reps:'',rest:''}]});dlg.close();render();});
// save
$('save').onclick=async()=>{const btn=$('save'),err=$('err');err.hidden=true;if(!st.duration&&!W.save.includes('/api/workouts/'))st.duration=Math.max(1,Math.round((Date.now()-started)/60000));
  btn.disabled=true;
  try{const r=await fetch(W.save,{method:W.method,headers:{'Content-Type':'application/json','X-CSRFToken':Setwise.csrf()},body:JSON.stringify(st)});
    const j=await r.json();if(r.ok&&j.redirect){location.href=j.redirect;return;}err.textContent=j.error||'Could not save. Try again.';}
  catch(x){err.textContent='Network error. Your entries are still here, so try again.';}
  err.hidden=false;err.scrollIntoView({behavior:'smooth',block:'center'});btn.disabled=false;};
render();
})();
