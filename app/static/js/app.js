(function(){
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const csrf=()=>document.querySelector('meta[name=csrf-token]').content;
function base(){return {responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{x:{ticks:{color:css('--mute'),maxTicksLimit:8},grid:{display:false}},y:{beginAtZero:true,ticks:{color:css('--mute')},grid:{color:css('--line')}}}};}
const reg={};
function mk(id,cfg){if(reg[id])reg[id].destroy();const el=document.getElementById(id);if(!el||!window.Chart)return;reg[id]=new Chart(el,cfg);return reg[id];}
const short=l=>l.map(s=>{const d=new Date(s+'T00:00:00');return isNaN(d)?s:d.toLocaleDateString(undefined,{month:'short',day:'numeric'});});
window.Setwise={csrf,css,mk,short,
 bar(id,labels,data,unit){mk(id,{type:'bar',data:{labels,datasets:[{data,backgroundColor:css('--accent'),borderRadius:6,label:unit}]},options:base()});},
 line(id,labels,sets,opts){const o=base();o.scales.y.beginAtZero=false;if(sets.length>1)o.plugins.legend={display:true,labels:{color:css('--mute')}};
  const cols=[css('--accent'),css('--gold')];mk(id,{type:'line',data:{labels:short(labels),datasets:sets.map((s,i)=>({label:s.label,data:s.data,borderColor:cols[i],backgroundColor:cols[i],tension:.3,pointRadius:3,fill:false}))},options:o});},
 donut(id,labels,data){mk(id,{type:'doughnut',data:{labels,datasets:[{data,borderColor:css('--surface'),backgroundColor:['#5b8cff','#f2b84b','#3ddc97','#ff6b6b','#b37bff','#4fd1e8','#ff9f5a','#8ee05a','#e86bb5','#9aa7b8']}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'right',labels:{color:css('--mute'),boxWidth:12}}}}});}};
document.querySelectorAll('[data-close]').forEach(b=>b.addEventListener('click',()=>b.closest('.celebrate').remove()));
document.querySelectorAll('form[data-confirm]').forEach(f=>f.addEventListener('submit',e=>{if(!confirm(f.dataset.confirm))e.preventDefault();}));
setTimeout(()=>document.querySelectorAll('.toasts .toast').forEach(t=>{t.classList.add('hide');setTimeout(()=>t.remove(),500);}),4500);
})();
