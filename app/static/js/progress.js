window.Progress=(function(){
let url,wl,range='30',ex='';
const $=id=>document.getElementById(id);
async function load(){
  const r=await fetch(url+'?range='+range+(ex?'&exercise='+ex:''),{credentials:'same-origin'});const d=await r.json();
  const nothing=!d.volume.data.length&&!d.bodyweight.data.length&&!d.compare.workouts.current&&!d.exercises.length;
  if($('empty'))$('empty').hidden=!nothing;
  const c=d.compare,fmt=n=>n==null?'–':Number(n).toLocaleString(undefined,{maximumFractionDigits:1});
  const items=[['Workouts','workouts',''],['Sets','sets',''],['Volume','volume',' '+wl],['Volume per workout','per_workout',' '+wl]];
  if($('cmp-grid'))$('cmp-grid').innerHTML=items.map(([l,k,u])=>{const x=c[k];const ch=x.change;return `<div><span>${l}</span><b>${fmt(x.current)}<small>${u}</small></b>${d.has_previous?`<span class="${ch==null?'':ch>=0?'up':'down'}">${ch==null?'No previous data':(ch>=0?'+':'')+ch+'% vs '+fmt(x.previous)}</span>`:'<span>All-time total</span>'}</div>`;}).join('');
  if($('cmp-note'))$('cmp-note').textContent=d.has_previous?'Compared with the same number of days immediately before this period.':'';
  const lab=d.bucket==='week'?d.volume.labels.map(s=>'Wk '+s.slice(5)):Setwise.short(d.volume.labels);
  Setwise.bar('c-vol',lab,d.volume.data,wl);
  Setwise.bar('c-freq',Setwise.short(d.frequency.labels),d.frequency.data,'workouts');
  Setwise.donut('c-mus',d.muscle.labels,d.muscle.data);
  Setwise.line('c-bw',d.bodyweight.labels,[{label:'Body weight',data:d.bodyweight.data}]);
  const sel=$('ex-sel');if(!sel.dataset.init||ex===''){sel.innerHTML=d.exercises.map(e=>`<option value="${e.id}">${e.name.replace(/</g,'&lt;')}</option>`).join('')||'<option>No exercises logged</option>';sel.dataset.init=1;}
  if(d.selected)sel.value=d.selected;ex=d.selected||'';
  Setwise.line('c-str',d.strength.labels,[{label:'Top set ('+wl+')',data:d.strength.top},{label:'Est. 1RM ('+wl+')',data:d.strength.e1rm}]);
  if($('pr-list'))$('pr-list').innerHTML=d.prs.length?d.prs.map(p=>`<li><a><b>${p.ex.replace(/</g,'&lt;')}: ${p.w} ${wl} × ${p.reps}</b><span>Previous best ${p.prev} ${wl}</span></a><small>${new Date(p.date+'T00:00:00').toLocaleDateString(undefined,{month:'short',day:'numeric',year:'numeric'})}</small></li>`).join(''):'<li class="muted">No personal records in this period. A record is a heavier lift than your previous best.</li>';
}
return {init(u,w){url=u;wl=w;
  $('ranges').addEventListener('click',e=>{const b=e.target.closest('[data-r]');if(!b)return;range=b.dataset.r;document.querySelectorAll('#ranges button').forEach(x=>x.classList.toggle('on',x===b));load();});
  $('ex-sel').addEventListener('change',e=>{ex=e.target.value;load();});load();}};
})();
