// Test the same projection used on Pages. This is a geometric mask,
// including the loop but excluding fingers, real optics and image processing.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {locate} from '../../docs/objects/pixel-use.mjs'
import {frame,lenses} from '../../docs/objects/pixel-lens.mjs'

const file=new URL('../../docs/objects/pixel-grip.json',import.meta.url)
const {hoop}=unpack(JSON.parse(fs.readFileSync(file)))
const pose=state=>({points:hoop.points.map(locate(state,'hoop')),faces:hoop.faces})
const {wide,ultra}=lenses
function sweep(fold,rise,lens){
  const intrusion=[]
  for(let angle=0;angle<360;angle+=10){
    const picture=frame(pose({angle,fold,rise}),lens)
    intrusion.push(100*(1-picture.top))
  }
  const count=intrusion.filter(x=>x>0).length
  console.log('Fold, field, hits of 36, height %',fold,lens.field,count,
    Math.min(...intrusion).toFixed(1),Math.max(...intrusion).toFixed(1))
  return count
}
assert.equal(sweep(0,0,wide),0)
assert.equal(sweep(0,0,ultra),36)
assert.equal(sweep(0,0,{...ultra,y:ultra.y+15}),0)
assert(sweep(-28,0,{...ultra,y:ultra.y+15})>0)
for(const [angle,rise] of [[74.32,-.327],[81,0],[87.59,.327]]){
  assert.equal(sweep(angle,rise,wide),0)
  assert.equal(sweep(-angle,rise,wide),0)
  assert.equal(sweep(angle,rise,ultra),0)
  sweep(-angle,rise,ultra)
}
for(const fold of [0,81,-81,-87.59]){
  for(const z of [0,-1.5]){
    const shape=pose({fold,rise:fold===-87.59?.327:0})
    const pct=100*(1-frame(shape,{...ultra,z}).top)
    console.log('Offset, fold, inset, height %',0,fold,z,pct.toFixed(2))
    if(fold>0)assert.equal(pct,0)
    if(fold===0)assert(pct>9)
  }
}
// An edge across the sensor. All vertices are outside the crop.
const edge={points:[[-6,-.5,1],[6,-.5,1],[0,-3,1]],faces:[[0,1,2]]}
assert(frame(edge,{x:0,y:0,field:90}).paths.length)
