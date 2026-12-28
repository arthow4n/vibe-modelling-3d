import test from 'node:test'
import assert from 'node:assert/strict'
import {patches} from '../examples/fit/contact.mjs'

const sheet=z=>({points:[[0,0,z],[10,0,z],[10,4,z],[0,4,z]],faces:[[0,1,2],[0,2,3]]})
const flat=sheet(0)
test('count object area once, including exact contact, independent of subdivisions',()=>{
  for(const z of [.75,0])for(const step of [10,2,.4]){
    const skin=sheet(z)
    skin.faces=skin.faces.map(f=>f.reverse())
    const touch=patches(flat,skin,{step,distance:1})
    assert.equal(touch.reduce((sum,[,,,area])=>sum+area,0),40)
    for(const [[,,h],n,g] of touch){
      assert.equal(h,0)
      assert.equal(n[2],-1)
      assert.ok(Math.abs(g-z)<1e-9)
    }
  }
})
test('do not count the back face or gap beyond reach',()=>{
  for(const z of [-.5,2])assert.deepEqual(patches(flat,sheet(z)),[])
  for(const bad of [0,-1,Infinity,NaN])assert.throws(()=>patches(flat,flat,{step:bad}))
})
