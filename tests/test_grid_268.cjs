const assert=require('node:assert/strict');
const {planScoreRows,isScoreBarStart}=require('../app/web/beat-display.js');
// Regression: old 2.6.7 reserved whole measures and section rows, leaving
// visible holes; old 2.6.6 stretched source cells. Neither is permitted.
let cases=0,beatCount=0;
function check(cells,sections,perBar,bars){
 const before=JSON.stringify([cells,sections]);const cols=perBar*bars;
 const p=planScoreRows(cells,sections,perBar,bars);
 assert.equal(JSON.stringify([cells,sections]),before);
 assert.equal(p.cols,cols);assert.equal(p.positions.length,cells.length);
 assert.equal(p.rows.length,Math.ceil(cells.length/cols));
 for(let i=0;i<cells.length;i++)assert.deepEqual(p.positions[i],{row:Math.floor(i/cols),col:i%cols,span:1});
 for(let r=0;r<p.rows.length;r++)assert.deepEqual(p.rows[r],{gap:false,used:Math.min(cols,cells.length-r*cols)});
 const starts=[...new Set(sections.map(s=>s.startCell).filter(i=>Number.isInteger(i)&&i>=0&&i<cells.length))].sort((a,b)=>a-b);
 assert.deepEqual([...p.midRowStarts],starts.filter(i=>i%cols!==0));
 let rows=new Map();
 for(let r=0;r<p.rows.length;r++){
  const head=starts.filter(i=>i<=r*cols).at(-1);
  if(head!==undefined){if(rows.has(head))rows.get(head).last=r;else rows.set(head,{first:r,last:r});}
 }
 assert.deepEqual(p.headRows,rows);
 // Every boundary is represented either by its ribbon or exact-cell marker.
 for(const i of starts)assert.ok(p.midRowStarts.has(i)||p.headRows.has(i));
 cases++;beatCount+=cells.length;
}
function make(sizes){let i=0;return sizes.flatMap((n,b)=>Array.from({length:n},(_,j)=>({bar:b+1,downbeat:j===0,beatInBar:j+1,start:i*.25,end:++i*.25,chord:['C','Am','G','N','F#m7'][b%5]})));}
for(const meter of [3,4,6])for(const sub of [1,2])for(const bars of [1,2,3,4,6,8]){
 const n=meter*sub,cols=n*bars;
 for(const sizes of [[],[1],[n,n,n,n,n],[1,n-1,n+1,n,2],[cols+9,1,n],[2,2,3,1,4,7],[2,2,2,2,2,2,2,2,2,2],[n,n,n-1,2,n+3,n]]){
  const cells=make(sizes);const l=cells.length;
  for(const sections of [[],[{startCell:0}],[{startCell:0},{startCell:2},{startCell:Math.floor(l/2)}],[{startCell:l-1},{startCell:1},{startCell:1},{startCell:-1},{startCell:l},{startCell:1.5}],[...Array(l)].map((_,i)=>({startCell:i}))])check(cells,sections,n,bars);
 }
}
let seed=267268;const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n;};
for(let k=0;k<1000;k++){
 const meter=[3,4,6][rand(3)],sub=1+rand(2),bars=1+rand(8);
 const cells=make(Array.from({length:1+rand(80)},()=>1+rand(22)));
 // Include pickup/legacy irregular metadata and sections off downbeat.
 cells.forEach((c,i)=>{if(rand(9)===0)delete c.downbeat;if(rand(23)===0)c.bar=null;if(i%7===0)c.chord='N';});
 const sections=[{startCell:0}];for(let i=1;i<cells.length;i++)if(rand(19)===0)sections.push({startCell:i});
 check(cells,sections,meter*sub,bars);
}
console.log(`${cases} continuous layout cases; ${beatCount} source cells checked; zero interior row gaps, no stretched cells, exact section boundaries`);
