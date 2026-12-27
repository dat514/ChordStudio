'use strict';
const root=document.documentElement, theme=document.getElementById('theme');
function applyTheme(value){root.dataset.theme=value;theme.textContent=value==='dark'?'☀':'☾';theme.setAttribute('aria-pressed',String(value==='dark'));try{localStorage.setItem('cs-site-theme',value)}catch{}}
try{const saved=localStorage.getItem('cs-site-theme');if(saved==='dark'||saved==='light')applyTheme(saved)}catch{}
theme.addEventListener('click',()=>applyTheme(root.dataset.theme==='dark'?'light':'dark'));
const tabs=[...document.querySelectorAll('[data-preview]')],picture=document.getElementById('previewImage');
function activate(tab){tabs.forEach(t=>{t.setAttribute('aria-selected',String(t===tab));t.tabIndex=t===tab?0:-1});picture.src=tab.dataset.preview;picture.alt=tab.dataset.alt;document.getElementById('previewPanel').setAttribute('aria-labelledby',tab.id)}
tabs.forEach((t,i)=>{t.addEventListener('click',()=>activate(t));t.addEventListener('keydown',e=>{let n=e.key==='ArrowRight'?(i+1)%tabs.length:e.key==='ArrowLeft'?(i+tabs.length-1)%tabs.length:e.key==='Home'?0:e.key==='End'?tabs.length-1:null;if(n!==null){e.preventDefault();activate(tabs[n]);tabs[n].focus()}})});

picture.addEventListener('load',()=>{
 picture.classList.remove('enter');
 requestAnimationFrame(()=>requestAnimationFrame(()=>picture.classList.add('enter')));
});

function syncPreviewTheme(){
 const dark=root.dataset.theme==='dark';
 document.querySelector('meta[name="theme-color"]').content=dark?'#191c20':'#e9e8e4';
 const active=tabs.findIndex(t=>t.getAttribute('aria-selected')==='true');
 if(active===0||active===1)activate(tabs[dark?1:0]);
}
syncPreviewTheme();
theme.addEventListener('click',syncPreviewTheme);
