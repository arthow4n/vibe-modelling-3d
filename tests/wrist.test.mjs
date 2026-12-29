import test from 'node:test'
import assert from 'node:assert/strict'
import {position} from '../docs/objects/sunglasses-use.mjs'
import {support} from '../docs/objects/sunglasses-grips.mjs'
import {vertices} from '../docs/objects/webxr-hand.mjs'
import {reach} from '../docs/objects/myoarm.mjs'
import {apply,add} from '../docs/objects/myohand.mjs'
import {flesh,skinPoint} from '../docs/objects/palm.mjs'

test('a wrist bend moves the fingers without carrying the cuff with them',()=>{
  const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
  for(const h of [support('slide'),position('wrap','open',92).right]){
    const {q,centre}=h.arm
    const straight=reach(h.side,q.toSpliced(5,2,0,0),centre)
    const neutral=flesh(straight),bent=flesh(h),old=flesh({...h,arm:undefined})
    let shift=0
    for(const [i,[,y]] of vertices.entries()){
      if(y>=14){
        assert(dist(bent.points[i],neutral.points[i])<1e-8)
        shift=Math.max(shift,dist(old.points[i],neutral.points[i]))
      }else if(y<=-8)assert.deepEqual(old.points[i],bent.points[i])
      const predicted=[0,0,0]
      for(const {j,p,w} of skinPoint([i],[1],true)){
        const t=add(h.P[j],apply(h.M[j],p))
        for(let k=0;k<3;k++)predicted[k]+=w*t[k]
      }
      assert(dist(predicted,bent.points[i])<1e-8)
    }
    assert(shift>10)
  }
})
