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
