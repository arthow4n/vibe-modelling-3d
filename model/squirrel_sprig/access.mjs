// Diagnostic for rejected hand placements. This is not a public hand sequence.
import {readFileSync} from 'node:fs'
import {reach} from '../../docs/objects/myoarm.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {markPad,leadingPad} from '../../examples/fit/action.mjs'
import {selfClear,between} from '../../examples/fit/hand-clearance.mjs'

const {centre,poses,solve}=JSON.parse(readFileSync(0,'utf8'))
const hands=poses.map(({side,q})=>reach(side,q,centre)),skin=hands.map(h=>forearm(h,'elbow'))
if(solve) {
  const h=hands[0],s=skin[0]
  console.log(JSON.stringify(['thumb','index'].map((digit,i)=>Array.isArray(solve)
    ?leadingPad(h,s,digit,solve[i]):markPad(h,s,digit))))
}else console.log(JSON.stringify({skin,clear:hands.map(h=>Math.min(...selfClear(h))),both:between(...hands)}))
