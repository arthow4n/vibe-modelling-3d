// Point selection in the classic CAD viewer. The Python exporter and the
// Pages upgrade for archived viewers insert this alongside surfaceAt().
function pick(x,y){
  if(!measuring)return;
  const hit=surfaceAt({w,h,pan,scale,axes,center,items,hidden,clip},x,y)
  if(hit){
    marks.push(hit);
    if(marks.length===2)setMeasuring(false);
  }
  feedback();draw();
}
function feedback(){
  $('feedback').hidden=!marks.length||drawing;
  const both=marks.length===2;
  $('readout').textContent=both?'≈ '+len(sub(marks[0].point,marks[1].point)).toFixed(1)+' mm':'Surface point';
  $('points').textContent=marks.map(({name,point},i)=>'AB'[i]+' · '+name+'\nXYZ ≈ '+xyz(point)+' mm').join('\n');
  $('copy').textContent='Copy for chat';
  $('reference').hidden=true;
  $('guide').textContent=scene?.assembly&&drawing?'3D unavailable · selected CAD stills':drawing?'Original drawing · fixed pose':
    measuring?(marks.length===1?'Tap another point for distance':'Tap a surface to mark it'):
    scene?.assembly&&$('inside').getAttribute('aria-pressed')==='true'?'Layers superimposed · Mark selects the front surface':
    w<=760?'Drag to orbit · Pinch to zoom':'Drag to orbit · Shift-drag to pan · Scroll to zoom';
}
function setMeasuring(active){
  measuring=active;
  $('measure').setAttribute('aria-pressed',String(active));
}
function clearMarks(){
  setMeasuring(false);marks=[];feedback();draw();
}
$('clear').onclick=clearMarks;
$('measure').onclick=()=>{
  if(typeof pause==='function')pause();
  if(marks.length===2)marks=[];
  setMeasuring(!measuring);feedback();draw();
};
$('copy').addEventListener('click',()=>{
  if(measuring){setMeasuring(false);feedback()}
});
