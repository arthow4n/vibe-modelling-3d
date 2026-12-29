import assert from 'node:assert/strict'
import test from 'node:test'
import {deflateSync} from 'node:zlib'
import {arrowHead,badges,completeStroke,historyFor,nearStroke,newNote,onPaper,simplify,transformView} from '../docs/sketch/ink.mjs'
import {chatText,plainText} from '../docs/sketch/sheet.mjs'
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
  assert.equal((await readPaste('#view=clip&sketch='+code)).page,undefined)
  await assert.rejects(readPaste('Dropped the fragment'))
  await assert.rejects(readPaste(link.slice(0,-5)))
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
  assert.match(text,/Loop centre .*dial ≈ \(15, 15, 0\) mm/)
  assert.match(text,/Tail .* → Tip .*dial/)
  assert.doesNotMatch(text,/Dot .*over/)
  assert.match(text,/approximate/)
})

test('reject malformed or oversized input before it reaches canvas',async()=>{
  const uncompressed=data=>'1u'+Buffer.from(JSON.stringify(data)).toString('base64url')
  const data=[frame,[['Text',[0,24,0,0]]]]
  assert.equal((await decodeSketch(uncompressed(data))).notes[0].text,'Text')
  for (const bad of [[frame,[]],[{width:0,height:25},data[1]],[frame,[['x'.repeat(601)]]],
    [frame,[['label',[1,0,5,6]]]],[frame,[['label',[1,24,5,6,7]]]],
    [frame,[['label',[2,24,5,6]]]],[frame,[['label',[0,24,5,999999]]]]]) {
    await assert.rejects(decodeSketch(uncompressed(bad)))
  }
  await assert.rejects(decodeSketch('1z'+deflateSync(Buffer.alloc(600000)).toString('base64url')))
  await assert.rejects(encodeSketch(frame,[{text:'',strokes:Array(2049).fill(dot)}]))
})
