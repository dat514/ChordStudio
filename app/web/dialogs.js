'use strict';
// Modal confirmations are asynchronous. Cancel is distinct from the alternative action.
let confirmPending=null;
function askDialog(message,options={}){
 const modal=document.getElementById('appConfirm');
 if(confirmPending)return Promise.resolve(null);
 const byId=id=>document.getElementById(id), loc=(vi,en)=>uiLanguage==='en'?en:vi;
 byId('confirmTitle').textContent=options.title||loc('Xác nhận','Confirm action');
 byId('confirmBody').textContent=message;
 byId('confirmCancel').textContent=options.cancel||loc('Hủy','Cancel');
 byId('confirmAccept').textContent=options.ok||loc('Tiếp tục','Continue');
 byId('confirmAccept').classList.toggle('destructive',!!options.danger);
 byId('confirmIcon').classList.toggle('warning',!!options.danger);
 byId('confirmIcon').innerHTML=options.danger?'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 6h18M9 6V3h6v3M6 6l1 15h10l1-15M10 10v7m4-7v7"/></svg>':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10v1"/></svg>';
 byId('confirmAlternative').classList.toggle('hidden',!options.alternative);
 byId('confirmAlternative').textContent=options.alternative||'';
 const oldFocus=document.activeElement;
 return new Promise(resolve=>{
   let done=false;
   function finish(value){if(done)return;done=true;confirmPending=null;modal.close();resolve(value);if(oldFocus?.isConnected)oldFocus.focus({preventScroll:true});}
   confirmPending=finish;
   byId('confirmAccept').onclick=()=>finish(true);byId('confirmAlternative').onclick=()=>finish(false);byId('confirmCancel').onclick=byId('confirmClose').onclick=()=>finish(null);
   modal.oncancel=e=>{e.preventDefault();finish(null)};
   modal.onclose=()=>{if(!done)finish(null)};
   modal.showModal();byId(options.danger?'confirmCancel':'confirmAccept').focus();
 });
}

// Match a primary press and release on the same backdrop. A drag that
// starts on a range input or a scrollbar must never dismiss its dialog.
(()=>{
 let press=null;
 function outside(e){
   const dialog=e.target;
   if(!(dialog instanceof HTMLDialogElement)||!dialog.open)return null;
   const r=dialog.getBoundingClientRect();
   return e.clientX<r.left||e.clientX>=r.right||e.clientY<r.top||e.clientY>=r.bottom?dialog:null;
 }
 document.addEventListener('pointerdown',e=>{
   if(!e.isPrimary)return;
   const dialog=outside(e);
   press=e.button===0&&dialog?{dialog,id:e.pointerId,x:e.clientX,y:e.clientY}:null;
 },true);
 document.addEventListener('pointercancel',()=>{press=null},true);
 document.addEventListener('click',e=>{
   const start=press;
   press=null;
   if(!start||e.button!==0||outside(e)!==start.dialog||
      (e.pointerId>0&&start.id!==e.pointerId)||
      Math.hypot(e.clientX-start.x,e.clientY-start.y)>8)return;
   const d=start.dialog;
   // Follow Escape semantics, including prompts which require a decision.
   if(typeof d.requestClose==='function')d.requestClose();
   else if(d.dispatchEvent(new Event('cancel',{cancelable:true}))&&d.open)d.close();
 },true);
})();
