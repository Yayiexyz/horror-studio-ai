let current=null;
const $=id=>document.getElementById(id);
$('generate').addEventListener('click', async()=>{
 const idea=$('idea').value.trim(); if(idea.length<8){$('status').textContent='Please enter a story idea with at least 8 characters.';return;}
 $('generate').disabled=true;$('status').textContent='Building the 15-scene storyboard…';
 try{const res=await fetch('/api/storyboard',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({idea,language:$('language').value,tone:$('tone').value,protagonist:$('hero').value||'A lone traveler'})});if(!res.ok)throw new Error('Request failed');current=await res.json();render(current);$('export').disabled=false;$('status').textContent='Storyboard ready. This is a template-generated plan, not AI-generated media.';}catch(e){$('status').textContent='Could not generate storyboard: '+e.message;}finally{$('generate').disabled=false;}
});
function render(data){$('scenes').innerHTML=data.scenes.map(s=>`<article class="scene"><div class="num">${String(s.scene).padStart(2,'0')}</div><div><h3>${escapeHtml(s.title)}</h3><p>${escapeHtml(s.narration)}</p><details><summary>VISUAL PROMPT & PRODUCTION NOTES</summary><code>VISUAL: ${escapeHtml(s.visual_prompt)}\nCAMERA: ${escapeHtml(s.camera)}\nSFX: ${escapeHtml(s.sound_effects)}</code></details></div><div class="meta">${String(s.start).padStart(2,'0')}s — ${s.duration}s</div></article>`).join('');}
function escapeHtml(v){return String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
$('export').addEventListener('click',()=>{if(!current)return;const blob=new Blob([JSON.stringify(current,null,2)],{type:'application/json'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='horror-studio-storyboard.json';a.click();URL.revokeObjectURL(url);});
