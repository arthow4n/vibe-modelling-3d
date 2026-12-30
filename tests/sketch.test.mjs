import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {mkdtempSync,readFileSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
import test from 'node:test'
import {deflateSync} from 'node:zlib'
import {arrowHead,badges,closestMark,completeStroke,historyFor,moveMark,nearStroke,newNote,onPaper,simplify,transformView} from '../docs/sketch/ink.mjs'
import {chatText,detailBox,plainText} from '../docs/sketch/sheet.mjs'
import {decodeSketch,encodeSketch,linkWithInk,sketchCode} from '../docs/sketch/transfer.mjs'
import {inkOnly,readPaste} from '../cad_inspection/read-sketch.mjs'

const frame={width:400,height:600}
const loop=completeStroke([[100,100],[200,100],[200,200],[100,200],[101,100]],'pen',1)
const arrow=completeStroke([[300,100],[305,105],[350,150],[350,250]],'arrow',2)
const dot=completeStroke([[36.55,-25],[37,-26]],'pen',1)
const notes=[
  {text:'滑动 ↗︎\nPreserve <this & that>.',strokes:[loop,arrow]},
  {text:'Leave this alone.',strokes:[dot]}
]
const source={frame,context:[],url:'https://example.invalid/sketch.html'}

test('thin a scribble at screen resolution, preserve corners and tap position',()=>{
  const pts=Array.from({length:2000},(_,i)=>[i,i%2*.1])
  assert.deepEqual(simplify(pts,.2),[pts[0],pts.at(-1)])
  assert.equal(loop.points.length,5)
  assert.deepEqual(dot,{tool:'dot',points:[[36.5,-25]],width:3})
  assert.equal(arrow.width,1.5)
  assert.equal(nearStroke([301,101],arrow,2),true)
  assert.equal(nearStroke([150,150],loop,10),false)
  const [a,b]=arrowHead(arrow)
  assert.ok(a[1]<250 && b[1]<250 && (a[0]-350)*(b[0]-350)<0)
  assert.ok(nearStroke(a,arrow,.1))
})

test('pinch keeps its pivot, even at the zoom limit',()=>{
  const before={x:-30,y:20,scale:2}
  const after=transformView(before,[100,80],[90,200],9,1)
  assert.equal(after.scale,10)
  assert.deepEqual(onPaper(before,[100,80]),onPaper(after,[90,200]))
})

test('a concentrated close-up gets a second view, scattered and normal-size marks need only one',()=>{
  assert.equal(detailBox([{strokes:[dot]}],1),undefined)
  assert.equal(detailBox(notes,1),undefined)
  const thin=completeStroke([[188,252],[195,268],[210,277]],'arrow',4)
  const box=detailBox([{strokes:[thin]}],1)
  assert.ok(box.width<=230)
  assert.ok(thin.points.every(([x,y])=>x>box.x && x<box.x+box.width && y>box.y && y<box.y+box.height))
})

test('note numbers stay clear of edges and neighbouring marks',()=>{
  const mark={...dot,points:[[3,3]]}
  const pins=badges([{strokes:[mark]},{strokes:[{...mark,points:[[12,3]]}]}],10,{x:0,y:0,...frame})
  assert.ok(pins.every(p=>p.position.every(n=>n>=10)))
  assert.ok(Math.hypot(...pins[0].position.map((n,i)=>n-pins[1].position[i]))>20)
})

test('undo restores the note and its marks together, new work drops the redo branch',()=>{
  const h=historyFor(notes)
  h.select(1)
  h.commit([notes[0]],0)
  h.undo()
  assert.deepEqual(h.value,{notes,index:1})
  h.redo()
  assert.equal(h.value.notes.length,1)
  h.undo()
  h.commit([newNote()],0)
  assert.equal(h.canRedo,false)
  h.undo()
  assert.equal(h.value.notes[0].strokes[0],loop)
})

test('pick the closest stroke, keep its points and leave the other notes in place',()=>{
  const top=completeStroke([[40,44],[60,44]],'pen',1)
  const bottom=completeStroke([[40,52],[60,52]],'pen',1)
  const state={notes:[{text:'Profile',strokes:[top,bottom]},newNote(),notes[1]],index:1}
  assert.equal(closestMark(state.notes,[44,51],13),bottom)
  assert.equal(closestMark(state.notes,[44,71],13),undefined)
  const next=moveMark(state,bottom)
  assert.deepEqual(next[0],{text:'Profile',strokes:[top]})
  assert.equal(next[1].strokes[0],bottom)
  assert.equal(next[2],notes[1])
  assert.equal(state.notes[0].strokes.length,2)
  assert.equal(moveMark({notes:next,index:1},bottom),next)
})

test('chat replay survives line breaks, Unicode and empty groups without renumbering',async()=>{
  const groups=[newNote(),...notes]
  const text=await chatText(source,groups)
  assert.match(text,/2\. Blue/)
  assert.match(text,/Arrow down/)
  assert.doesNotMatch(text,/Loop centre|XYZ/)
  const paste=await readPaste('See\n'+text+'\nthis please')
  assert.deepEqual(paste.notes,groups)
  assert.equal(paste.page,'sketch.html')
  const svg=inkOnly(paste)
  assert.ok(svg.includes('>2</text>') && svg.includes('>3</text>'))
  assert.ok(!svg.includes('<this'))
})

test('only the final sketch is read and the pasted domain is discarded',async()=>{
  const code=await encodeSketch(frame,notes)
  const path='https://invalid.example/path/reviews/pixel-grip.html#remove&detail=1'
  const link=linkWithInk(path,code)
  const paste=await readPaste('#sketch=1uQQ\n[link]('+link+')')
  assert.equal(paste.page,'reviews/pixel-grip.html')
  assert.equal(paste.hash,'#remove&detail=1&sketch='+code)
  assert.equal(sketchCode(paste.hash),code)
  assert.deepEqual(await readPaste(link.replace('.html','').replaceAll('&','&amp;')),paste)
  assert.equal((await readPaste('https://preview.invalid/sketch#sketch='+code)).page,'sketch.html')
  assert.equal((await readPaste('#view=clip&sketch='+code)).page,undefined)
  await assert.rejects(readPaste('Dropped the fragment'))
  await assert.rejects(readPaste(link.slice(0,-5)))
})

test('pastes from a previous editor stay readable without a browser',async()=>{
  const example=name=>readPaste(readFileSync(new URL('../examples/sketch/'+name+'.txt',import.meta.url),'utf8'))
  const clip=await example('cable-clip')
  assert.equal(clip.page,'sketch.html')
  assert.equal(clip.notes[2].strokes[0].tool,'arrow')
  assert.match(clip.notes[3].text,/6 mm/)
  const ring=await example('pixel-ring')
  assert.equal(ring.page,'reviews/pixel-grip.html')
  assert.deepEqual(ring.notes.map(n=>n.strokes.map(s=>s.tool)),[['pen','pen'],['dot'],['arrow']])
  assert.match(ring.notes[1].text,/Keep the ring/)
})

test('with Node alone the CLI explicitly falls back to safe numbered ink',t=>{
  const tmp=mkdtempSync(join(tmpdir(),'sketch-reader-test-'))
  t.after(()=>rmSync(tmp,{recursive:true,force:true}))
  const cli=fileURLToPath(new URL('../cad_inspection/read-sketch.mjs',import.meta.url))
  const input=readFileSync(new URL('../examples/sketch/cable-clip.txt',import.meta.url))
  const env={...process.env,TMPDIR:tmp,TEMP:tmp,TMP:tmp,PATH:'',NODE_PATH:'',CHROMIUM_PATH:join(tmp,'absent')}
  const result=spawnSync(process.execPath,[cli],{input,encoding:'utf8',env})
  assert.equal(result.status,0,result.stderr)
  assert.match(result.stderr,/Numbered marks only/)
  const file=result.stdout.trim()
  assert.match(file,/ink-only\.svg$/)
  assert.match(readFileSync(file,'utf8'),/>4<\/text>/)
})

test('visible mesh hits distinguish loop centre, arrow endpoints, line midpoint and misses',()=>{
  const points=[]
  const inspect={...source,image:true,title:'Grip',sample:(x,y)=>{
    points.push([x,y])
    return y>=0?{part:'dial',point:[x/10,y/10,0]}:undefined
  }}
  const line=completeStroke([[8,6],[12,24]],'pen',1)
  const text=plainText(inspect,[...notes,{text:'',strokes:[line]}])
  assert.deepEqual(points,[[150,150],[300,100],[350,250],[36.5,-25],[10,15]])
  const [requests,locations]=text.split('\n\nUnder the marks')
  assert.match(requests,/2\. Blue .*Leave this alone\./)
  assert.doesNotMatch(requests,/dial/)
  assert.match(locations,/1\. Loop centre/)
  assert.match(locations,/3\. Line midpoint/)
  assert.match(text,/Loop centre .*dial ≈ \(15, 15, 0\) mm/)
  assert.match(text,/Tail .* → Tip .*dial/)
  assert.doesNotMatch(text,/Dot .*over/)
  assert.match(text,/approximate/)
  const long=plainText(inspect,[{text:'Motion',strokes:[line,line,line,line,arrow,dot]}])
  assert.match(long,/Tail .* → Tip /)
  assert.match(long,/Dot /)
  assert.match(long,/\+2 more marks/)
})

test('marks on paired drawings keep the pane name without inventing a depth',()=>{
  const section={...source,image:true,title:'Fit',region:(x,y)=>x>225?'Section B':'Plan A'}
  const text=plainText(section,notes)
  assert.match(text,/Loop centre .* in “Plan A” \(2D\)/)
  assert.match(text,/Tail .* in “Section B” .* → Tip .* in “Section B”/)
  assert.doesNotMatch(text,/XYZ| mm/)
})

test('reject malformed or oversized input before it reaches canvas',async()=>{
  const uncompressed=data=>'1u'+Buffer.from(JSON.stringify(data)).toString('base64url')
  const data=[frame,[['Text',[0,24,0,0]]]]
  assert.equal((await decodeSketch(uncompressed(data))).notes[0].text,'Text')
  for (const bad of [[frame,[]],[{width:0,height:25},data[1]],[frame,[[42]]],
    [frame,[['label',[1,0,5,6]]]],[frame,[['label',[1,24,5,6,7]]]],
    [frame,[['label',[2,24,5,6]]]],[frame,[['label',[0,24,5,999999]]]]]) {
    await assert.rejects(decodeSketch(uncompressed(bad)))
  }
  await assert.rejects(decodeSketch('1z'+deflateSync(Buffer.alloc(600000)).toString('base64url')))
  await assert.rejects(encodeSketch(frame,[{text:'',strokes:Array(2049).fill(dot)}]))
})

test('dictation survives direct links and compact paste with empty groups and nested links',async()=>{
  const words='Ändra bågen 🧰.\n\n請保留這個位置。\n[Note 2]\n#sketch=1uQQ\n'
  const groups=[newNote(),{text:words.repeat(40),strokes:[loop,arrow]},notes[1]]
  const full=await chatText(source,groups)
  assert.deepEqual((await readPaste(full.split('\n').at(-1))).notes,groups)
  groups[1].text='  '+words.repeat(10000)+'  \n'
  const text=await chatText(source,groups)
  const link=text.split('\n').at(-1)
  assert.ok(link.length<500)
  assert.ok(text.includes(groups[1].text))
  assert.deepEqual((await readPaste('See\n'+text.replaceAll('\n','\r\n')+'\nThanks')).notes,groups)
  await assert.rejects(readPaste(link),/complete original message/)
  await assert.rejects(readPaste(text.replace('Ändra','')),/complete original message/)
})
