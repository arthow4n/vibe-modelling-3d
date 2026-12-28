// Access after removing the four shoes. A hypothetical slim cutter,
// not measured jaws. Only the first 11 mm, ideal surfaces and rigid poses.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {locate} from '../../docs/objects/pixel-use.mjs'
import {join} from '../../examples/fit/contact.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'

const file=new URL('../../docs/objects/pixel-grip.json',import.meta.url)
const parts=unpack(JSON.parse(fs.readFileSync(file)))
const names=['carrier','hoop','hub','dial']
const grip=inspectSurface(join(names.map(name=>{
  const {points,faces}=parts[name]
  const move=locate({turn:20,lift:2.4},name)
  return {points:points.map(move),faces}
})))
const faces=[[0,1,2],[0,2,3],[4,6,5],[4,7,6],...[0,1,2,3].flatMap(a=>{
  const b=(a+1)%4
  return [[a,b,b+4],[a,b+4,a+4]]
})]

export function web(x,length=2.90) {
  const b=length/2
  const points=[4.4,6.4].flatMap(z=>[
    [x-.26,5-b,z],[x+.26,5-b,z],[x+.26,5+b,z],[x-.26,5+b,z]
  ])
  return {points,faces}
}

// Approach from either side of the axle, angled out towards the heel.
// For the second cut flip the bevel to trim close to the moving part.
export function blade(x,side,s,upper,slide=0,gap=.56,thickness=.19) {
  const points=[], a=16*Math.PI/180
  for (const d of [0,11]) {
    const i=s*gap*(1+d/24), j=i+s*(.45+.30*d)
    const h=(.30+thickness*d)*(upper?-1:1)
    const t=d+slide-.19
    const z=upper?5.93+.18*(d+slide):4.61+.22*(d+slide)
    for (const [b,v] of [[i,0],[j,0],[j,h],[i,.14*h]]) {
      const dx=b*Math.cos(a)+t*Math.sin(a)-.19
      const dy=t*Math.cos(a)-b*Math.sin(a)
      points.push([x+Math.sign(x)*dx,5+side*dy,z+v])
    }
  }
  return {points,faces}
}

function access(dx,length,thickness) {
  let clear=0
  for (const x of [-dx,dx]) {
    const tab=inspectSurface(web(x,length))
    for (const side of [-1,1]) for (const upper of [false,true]) {
      let ok=true
      for (const s of [-1,1]) {
        for (const travel of [10,7,5,4,3,2,1.5,1,.5,.25,0]) {
          const open=blade(x,side,s,upper,travel,.56,thickness)
          if (tab.against(open).length||grip.against(open).length) ok=false
        }
        // Only the web may be touched while closing.
        for (const gap of [.48,.36,.24,.12,0]) {
          if (grip.against(blade(x,side,s,upper,0,gap,thickness)).length) ok=false
        }
      }
      if (ok) clear++
    }
  }
  return clear
}

if (process.argv[1]?.endsWith('/clip.mjs')) {
  const before=access(7,3,.19), now=access(7.8,2.9,.19), thick=access(7.8,2.9,.30)
  console.log('Clear passes of 8', {before,now,thick})
  assert.equal(before,0)
  assert.equal(now,8)
  assert(thick<8)
  // Worst corner of a leftover top stub, parallel axle at its lowest.
  const gap=8.25-.327-Math.hypot(1.85+.5,1.45)-(4.4+.6)
  console.log('0.5 above + 0.6 below, parallel clearance',gap)
  assert(gap>.15)
}
