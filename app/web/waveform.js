'use strict';
// Shared, read-only waveform renderer for the song and sample players.
// Cache geometry, not the playhead: seeking never changes the peak data.
const paintWaveform=(()=>{
  const cache=new WeakMap();
  const clamp=(v,min,max)=>Math.min(max,Math.max(min,v));
  return function(canvas,peaks,progress=0,loop=null){
    const w=canvas.clientWidth,h=canvas.clientHeight;
    if(!w||!h)return;
    const dpr=Math.min(2,window.devicePixelRatio||1);
    const pw=Math.round(w*dpr),ph=Math.round(h*dpr);
    if(canvas.width!==pw||canvas.height!==ph){canvas.width=pw;canvas.height=ph;}
    const g=canvas.getContext('2d');g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,w,h);
    if(!peaks?.length){cache.delete(canvas);return;}
    let item=cache.get(canvas);
    if(!item||item.peaks!==peaks||item.w!==w||item.h!==h){
      const pad=4,inner=Math.max(1,w-pad*2),mid=h/2;
      const count=Math.max(1,Math.min(peaks.length,Math.floor(inner/2.8)));
      const step=inner/count,bar=Math.min(2,step*.68),path=new Path2D();
      for(let i=0;i<count;i++){
        const a=Math.floor(i*peaks.length/count),b=Math.max(a+1,Math.floor((i+1)*peaks.length/count));
        let peak=0;for(let j=a;j<b;j++)peak=Math.max(peak,Number(peaks[j])||0);
        const half=Math.max(.48,clamp(peak,0,1)*Math.max(1,mid-5));
        const x=pad+(i+.5)*step-bar/2;
        path.roundRect(x,mid-half,bar,half*2,Math.min(bar/2,half));
      }
      item={peaks,w,h,path,pad,inner};cache.set(canvas,item);
    }
    const css=getComputedStyle(document.documentElement),color=k=>css.getPropertyValue(k).trim();
    const x=clamp(Number(progress)||0,0,1)*w;
    if(loop&&Number.isFinite(loop[0])&&Number.isFinite(loop[1])){
      const start=clamp(loop[0],0,1)*w,end=clamp(loop[1],0,1)*w;
      g.fillStyle=color('--wave-loop');g.fillRect(start,0,Math.max(0,end-start),h);
    }
    g.fillStyle=color('--wave-rest');g.fill(item.path);
    if(x>0){g.save();g.beginPath();g.rect(0,0,x,h);g.clip();g.fillStyle=color('--wave-play');g.fill(item.path);g.restore();}
    g.fillStyle=color('--wave-cursor');g.fillRect(clamp(x-.7,0,Math.max(0,w-1.4)),2,1.4,Math.max(1,h-4));
  };
})();
