let current=null;
const $=id=>document.getElementById(id);
$('generate').addEventListener('click', async()=>{
 const idea=$('idea').value.trim(); if(idea.length<8){$('status').textContent='Please enter a story idea with at least 8 characters.';return;}
 $('generate').disabled=true;$('status').textContent='Building the 15-scene storyboard…';
 try{const res=await fetch('/api/storyboard',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({idea,language:$('language').value,tone:$('tone').value,protagonist:$('hero').value||'A lone traveler'})});if(!res.ok)throw new Error('Request failed');current=await res.json();render(current);$('export').disabled=false;$('status').textContent='Storyboard ready. Use “Generate image” on one scene to test AI image generation.';}catch(e){$('status').textContent='Could not generate storyboard: '+e.message;}finally{$('generate').disabled=false;}
});
function render(data){$('scenes').innerHTML=data.scenes.map(s=>`<article class="scene"><div class="num">${String(s.scene).padStart(2,'0')}</div><div><h3>${escapeHtml(s.title)}</h3><p>${escapeHtml(s.narration)}</p><details><summary>VISUAL PROMPT & PRODUCTION NOTES</summary><code>VISUAL: ${escapeHtml(s.visual_prompt)}\nCAMERA: ${escapeHtml(s.camera)}\nSFX: ${escapeHtml(s.sound_effects)}</code></details><button class="image-button" data-scene="${s.scene}">GENERATE IMAGE FOR SCENE ${s.scene}</button><p class="image-status" id="image-status-${s.scene}">One image per click. Provider usage may incur charges.</p><div id="image-result-${s.scene}" class="image-result"></div></div><div class="meta">${String(s.start).padStart(2,'0')}s — ${s.duration}s</div></article>`).join('');}
function escapeHtml(v){return String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
$('scenes').addEventListener('click',async e=>{
 const btn=e.target.closest('.image-button');if(!btn)return;
 const n=Number(btn.dataset.scene), scene=current?.scenes?.find(s=>s.scene===n);if(!scene)return;
 const status=$('image-status-'+n), result=$('image-result-'+n);
 btn.disabled=true;status.textContent='Generating one image… this may take a little while.';
 try{const res=await fetch('/api/generate-image',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:scene.visual_prompt})});const data=await res.json();if(!res.ok)throw new Error(data.detail||'Image request failed');result.innerHTML=`<img alt="Generated artwork for scene ${n}" src="${data.image_data_url}"><a download="horror-scene-${n}.png" href="${data.image_data_url}">Download PNG</a><small>Model: ${escapeHtml(data.model)}</small>`;status.textContent='Image generated successfully.';}catch(err){status.textContent=err.message;}finally{btn.disabled=false;}
});
$('export').addEventListener('click',()=>{if(!current)return;const blob=new Blob([JSON.stringify(current,null,2)],{type:'application/json'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='horror-studio-storyboard.json';a.click();URL.revokeObjectURL(url);});
