// Independent checks on the complete display skin and material parts.
// Move the skin into the pre-indexed local frame of each solid.
import assert from 'node:assert/strict'
import {vertices} from '../../docs/objects/webxr-hand.mjs'
import {flesh,forearm,landmarks} from '../../docs/objects/palm.mjs'
import {map} from '../../docs/objects/pocket-use.mjs'
import {joint} from '../../docs/objects/three-model.mjs'
import {dot,subtract} from '../../docs/objects/solids.mjs'
import {inspectSurface,selfClear,encloses,crossings} from '../../examples/fit/hand-clearance.mjs'
import {designs} from './objects.mjs'

const cache=new Map()
function index(m){
  if(!cache.has(m))cache.set(m,inspectSurface(m))
  return cache.get(m)
}
export function local(placement){
  const o=placement([0,0,0])
  const axes=[[1,0,0],[0,1,0],[0,0,1]].map(p=>subtract(placement(p),o))
  return p=>{
    const v=subtract(p,o)
    return axes.map(a=>dot(a,v))
  }
}

export function intact(h,mesh,label,internal=false){
  assert(Math.min(...selfClear(h))>=0,label+' self contact')
  assert(!crossings(mesh).length,label+' skin crossing')
  if(internal){
    const skin=flesh(h)
    for(const l of landmarks(h))assert(encloses(skin,l.point),label+' exposed '+l.name)
  }
}

function middle(h){
  const m=flesh(h)
  const weighted=vertices.map(v=>{
    for(let i=3;i<v.length;i+=2)if(v[i]>=10&&v[i]<=14)return true
    return false
  })
  return inspectSurface({points:m.points,faces:m.faces.filter(row=>row.every(i=>weighted[i]))})
}
const gap=(tree,a)=>tree.near({a,b:a,r:0},.1).gap

export function check(type,state,h,label,{anatomy=false,hit,name}={}){
  const {fixed,local:parts}=designs[type]
  const skin=forearm(h,144)
  if(anatomy)intact(h,skin,label,true)
  let distance
  function test(key,m,inv){
    const tree=index(m)
    const hits=tree.against(inv?map(skin,inv):skin)
    assert(!hits.length,label+' crosses '+key+' at '+hits[0]?.point)
    if(key===name&&hit?.point){
      // Independent point-to-triangle distances. The point returned by
      // the solver must actually be on both the displayed bodies.
      const a=gap(tree,inv?inv(hit.point):hit.point)
      const b=gap(middle(h),hit.point)
      distance=a+b
      assert(distance<.00052,label+' skin or part misses contact by '+distance)
    }
  }
  for(const [key,m] of Object.entries(fixed))if(key!=='frame')test(key,m)
  for(const [key,m] of Object.entries(parts))test(key,m,local(joint(type,state,key)))
  if(hit)assert(Number.isFinite(distance),label+' missing witness')
  return distance
}
