// Crossings between non-adjacent triangles, excluding coplanar contact.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import {loadFlex} from '../../docs/objects/lookout-flex.mjs'
import {reach} from '../../docs/objects/myoarm.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {crossings,inspectSurface} from '../../examples/fit/hand-clearance.mjs'

const read=path=>JSON.parse(readFileSync(path))
const source=read('model/squirrel_bramble/notes/beds.json').body
const binary=readFileSync('model/squirrel_bramble/.execution/body.stl')
assert.equal(createHash('sha256').update(binary).digest('hex'),source.stl_sha256)
assert.equal(binary.length,84+50*binary.readUInt32LE(80))
const points=[],faces=[],seen=new Map()
for(let i=84;i<binary.length;i+=50){
  const face=[]
  for(let j=i+12;j<i+48;j+=12){
    const point=[0,4,8].map(k=>binary.readFloatLE(j+k))
    const key=point.join(',')
    if(!seen.has(key))seen.set(key,points.push(point)-1)
    face.push(seen.get(key))
  }
  faces.push(face)
}
const product=await loadFlex('bramble',id=>read('docs/objects/'+id+'.json'))
const [body]=product.pose({page:'off'}).parts
function measure(mesh){
  return {triangles:mesh.faces.length,crossings:crossings(mesh).length}
}
const result={stl_sha256:source.stl_sha256,sliced:measure({points,faces}),viewer:measure(body.mesh)}
// The old Lookout grip is a useful control for the new shoulder.
const {brace,shoulders}=read('model/squirrel_lookout/notes/purchase.json')
const hand=forearm(reach('l',brace,shoulders),220)
result.originalBraceCrossings={}
for(const id of ['lookout-flex','bramble']){
  const model=await loadFlex(id,key=>read('docs/objects/'+key+'.json'))
  const target=inspectSurface(model.pose({page:'remove',at:1}).parts[0].mesh)
  result.originalBraceCrossings[id]=target.against(hand).length
}
console.log(JSON.stringify(result,null,2))
assert.equal(result.sliced.crossings+result.viewer.crossings,0)
