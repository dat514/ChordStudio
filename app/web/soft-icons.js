'use strict';
// Replace the remaining text glyphs with matching line icons; re-run when the app rewrites a label.
(()=>{const P={'☀':'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M19 5l-1.5 1.5M6.5 17.5L5 19"/>',
'☾':'<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>','☰':'<path d="M5 7h14M5 12h14M5 17h9"/>',
'⚙':'<path d="M4 7h9M19 7h1M4 17h1M11 17h9"/><circle cx="16" cy="7" r="3"/><circle cx="8" cy="17" r="3"/>','⇧':'<path d="M12 16V5M7.5 9.5L12 5l4.5 4.5M5 19h14"/>'};
const fix=root=>{const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),found=[];let n;while((n=w.nextNode())){const c=n.nodeValue.trimStart()[0];if(P[c]&&!n.parentElement.closest('script,style,option,textarea'))found.push([n,c])}
for(const [node,c] of found){node.nodeValue=node.nodeValue.trimStart().slice(1).trimStart();const s=document.createElementNS('http://www.w3.org/2000/svg','svg');s.setAttribute('viewBox','0 0 24 24');s.setAttribute('class','sfIcon');s.setAttribute('aria-hidden','true');s.innerHTML=P[c];node.parentNode.insertBefore(s,node)}};
let queued=false;const run=()=>{queued=false;fix(document.body);for(const el of document.querySelectorAll('.sfIcon'))if(el.nextElementSibling?.classList.contains('sfIcon'))el.remove()};
new MutationObserver(()=>{if(!queued){queued=true;requestAnimationFrame(run)}}).observe(document.body,{subtree:true,childList:true,characterData:true});run()})();

// React to label changes only. Playback and seeking use the media clock.
for (const id of ['currentChord','transValue','capoValue']) {
 const node=document.getElementById(id);
 if(!node)continue;
 let value=node.textContent, motion;
 new MutationObserver(()=>{
   if(value===node.textContent)return;
   value=node.textContent;
   motion?.cancel();
   if(!matchMedia('(prefers-reduced-motion: reduce)').matches)
     motion=node.animate([{opacity:.5,translate:'0 3px'},{opacity:1,translate:'0 0'}],{duration:180,easing:'ease-out'});
 }).observe(node,{childList:true,characterData:true,subtree:true});
}
