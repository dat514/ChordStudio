const assert=require('node:assert/strict');
const {planScoreRows}=require('../app/web/beat-display.js');
let count=0;
for(const meter of [3,4,6])for(const subdivision of [1,2])for(const bars of [1,2,4,8]){
  const perBar=meter*subdivision,cols=perBar*bars;
  for(const sizes of [[],[perBar],[1,perBar-1,perBar+1,perBar,2],[cols+9,1,perBar],[2,2,3,1,4,7]]){
    const cells=sizes.flatMap((n,b)=>Array.from({length:n},(_,i)=>({bar:b+1,downbeat:i===0,chord:'F#m'})));
    cells.forEach((c,i)=>{c.start=i*.25;c.end=(i+1)*.25});
    for(const sections of [[],[{startCell:0},{startCell:2},{startCell:Math.floor(cells.length/2)}]]){
      const before=JSON.stringify(cells),p=planScoreRows(cells,sections,perBar,bars);
      assert.equal(JSON.stringify(cells),before);assert.equal(p.cols,cols);assert.equal(p.positions.length,cells.length);
      assert.equal(new Set(p.positions.map(x=>`${x.row}:${x.col}`)).size,cells.length);
      p.positions.forEach((x,i)=>{assert.equal(x.span,1);assert.ok(x.col>=0&&x.col<cols&&!p.rows[x.row].gap);if(i){const prev=p.positions[i-1];assert.ok(x.row>prev.row||(x.row===prev.row&&x.col===prev.col+1));}assert.equal(x.row,Math.floor(i/cols));assert.equal(x.col,i%cols)});
      p.rows.forEach((r,i)=>{assert.equal(r.used,p.positions.filter(x=>x.row===i).length);assert.ok(r.used<=cols)});
      count++;
    }
  }
}
const regular=Array.from({length:32},(_,i)=>({bar:Math.floor(i/4)+1,downbeat:i%4===0}));
const p=planScoreRows(regular,[],4,4);
assert.deepEqual(p.positions.map(x=>[x.row,x.col]),regular.map((_,i)=>[Math.floor(i/16),i%16]));
console.log(`${count} grid cases plus regular 4/4 regression passed`);
