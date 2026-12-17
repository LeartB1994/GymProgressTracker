window.Coach=(function(){
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function md(t){ // tiny markdown renderer; escapes first, so model output can never inject HTML
  const blocks=esc(t).split(/\n{2,}/);
  return blocks.map(b=>{b=b.trim();if(!b)return'';
    const inline=x=>x.replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>').replace(/`(.+?)`/g,'<code>$1</code>');
    const lines=b.split('\n');let out='',list=null;
    const close=()=>{if(list){out+='</'+list+'>';list=null;}};
    for(const l of lines){let m;
      if((m=l.match(/^#{1,2} (.*)/))){close();out+='<h3>'+inline(m[1])+'</h3>';}
      else if((m=l.match(/^#{3,} (.*)/))){close();out+='<h4>'+inline(m[1])+'</h4>';}
      else if((m=l.match(/^\s*[-*] (.*)/))){if(list!=='ul'){close();out+='<ul>';list='ul';}out+='<li>'+inline(m[1])+'</li>';}
      else if((m=l.match(/^\s*\d+[.)] (.*)/))){if(list!=='ol'){close();out+='<ol>';list='ol';}out+='<li>'+inline(m[1])+'</li>';}
      else{close();out+='<p>'+inline(l)+'</p>';}}
    close();return out;}).join('');}
function init(o){const $=id=>document.getElementById(id);const sel=new Set();
  $('focus').addEventListener('click',e=>{const b=e.target.closest('[data-f]');if(!b)return;const k=b.dataset.f;sel.has(k)?sel.delete(k):sel.add(k);b.classList.toggle('on',sel.has(k));b.setAttribute('aria-pressed',sel.has(k));});
  $('go').onclick=async()=>{const err=$('err'),btn=$('go');err.hidden=true;btn.disabled=true;btn.textContent='Analysing…';
    try{const r=await fetch(o.url,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRFToken':Setwise.csrf()},
      body:JSON.stringify({focus:[...sel],question:$('q').value,period:+$('period').value,consent:o.needConsent?!!($('consent')&&$('consent').checked):true})});
      const j=await r.json();
      if(!r.ok){err.textContent=j.error||'Something went wrong.';err.hidden=false;}
      else{$('out').innerHTML=md(j.text);$('perma').href=j.url;$('result').hidden=false;$('left').textContent=j.remaining+' reports left today';$('result').scrollIntoView({behavior:'smooth'});}
    }catch(x){err.textContent='Network error. Please try again.';err.hidden=false;}
    btn.disabled=false;btn.textContent='Analyse my training';};}
return {init,md};})();
