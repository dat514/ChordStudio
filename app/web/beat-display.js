'use strict';
// Visual grouping only: never retime audio, original analysis, edits or MIDI.
function buildDisplayGroups(cells,bpm,subdivision,mode,rawChord){
  const step=60/Math.max(1,bpm)/Math.max(1,subdivision);
  const factor=mode==='natural'&&step<.4?Math.min(8,2**Math.ceil(Math.log2(.4/step))):1;
  const groups=[],mapping=[];
  for(let i=0;i<cells.length;i++){
    const c=cells[i],prev=groups[groups.length-1];
    // Do not swallow a chord, rest, barline, gap or confidence-changing edit.
    const merge=prev&&factor>1&&prev.length<factor&&!c.downbeat&&c.bar===cells[prev.first].bar&&Math.abs(c.start-cells[i-1].end)<.025&&rawChord(i)===rawChord(i-1);
    if(merge){prev.length++;prev.end=c.end;mapping[i]=groups.length-1;}
    else{mapping[i]=groups.length;groups.push({first:i,length:1,start:c.start,end:c.end});}
  }
  return {groups,mapping,factor};
}
// A full source cell in the existing quarter-note-based time grid can be
// notated as a quarter or eighth rest. Partial cells stay N.C. rather than
// implying a duration the analysis cannot establish.
function restKind(cell,bpm,subdivision){
  if(![1,2].includes(subdivision)||!Number.isFinite(bpm)||bpm<=0)return null;
  const expected=60/bpm/subdivision,actual=cell.end-cell.start;
  if(!Number.isFinite(actual)||Math.abs(actual-expected)>Math.max(.002,expected*.035))return null;
  return subdivision===1?'quarter':'eighth';
}
if(typeof module!=='undefined')module.exports={buildDisplayGroups,restKind};

// A legacy analysis may contain valid bar numbers but omit the downbeat flag.
// This is a display-only predicate: never rewrite source timing or labels.
function isScoreBarStart(cells,i){
  const c=cells[i];if(!c)return false;
  if(c.downbeat===true)return true;
  if(i===0)return Number(c.bar)>0 && Number(c.beatInBar)===1;
  const previous=cells[i-1];
  return Number.isFinite(c.bar)&&Number.isFinite(previous.bar)&&c.bar!==previous.bar;
}
if(typeof module!=='undefined')module.exports.isScoreBarStart=isScoreBarStart;

// A continuous score: every original cell occupies exactly one column.
// Neither irregular downbeats nor section cuts consume columns or rows.
// A ribbon describes the section active at each row's first beat; a new
// section that begins within a row is marked on its exact original cell.
function planScoreRows(cells,sections,perBar,bars){
  perBar=Math.max(1,Math.floor(perBar));bars=Math.max(1,Math.floor(bars));
  const cols=perBar*bars;
  const starts=new Set(sections.map(s=>s.startCell).filter(i=>Number.isInteger(i)&&i>=0&&i<cells.length));
  const positions=[],headRows=new Map(),rows=[],midRowStarts=new Set();
  let head=null;
  for(let i=0;i<cells.length;i++){
    const row=Math.floor(i/cols),col=i%cols;
    if(starts.has(i)){
      head=i;
      if(col!==0)midRowStarts.add(i);
    }
    if(col===0){
      rows.push({gap:false,used:0});
      if(head!==null){
        const existing=headRows.get(head);
        if(existing)existing.last=row;
        else headRows.set(head,{first:row,last:row});
      }
    }
    positions.push({row,col,span:1});
    rows[row].used++;
  }
  return {cols,positions,headRows,rows,midRowStarts};
}
// Normalise legacy accidentals for display only; never alter stored edits.
function accidentalText(s){return String(s??'').trim().replace(/♯/g,'#').replace(/♭/g,'b');}
if(typeof module!=='undefined')Object.assign(module.exports,{planScoreRows,accidentalText});
