// Compare the contact points on each review mesh. Estimate a static
// lower bound for resisted torque during the loose part of the task.
import {readFileSync as file} from 'node:fs'
import assert from 'node:assert/strict'
import {inspectPose} from '../../examples/fit/scene.mjs'
import {witness} from '../../examples/fit/action.mjs'
import {cross,dot,subtract,unit} from '../../docs/objects/solids.mjs'
import {grip,handle} from '../../docs/objects/lookout-hold.mjs'
import {placement} from '../../docs/objects/lookout.mjs'

const read=f=>JSON.parse(file(f,'utf8'))
const {brush_centres_from_axis_mm:[,cg]}=read('model/squirrel_lookout/beds.json')
const hand=read('docs/objects/lookout-hands.json')
const round=x=>+x.toFixed(4)
const weight=.12
for(const source of ['lookout-grip','lookout']){
  const product=read('docs/objects/'+source+'.json')
  const frame=handle(product,hand)
  for(const at of [grip.acquire,grip.raised,grip.free,grip.release]){
    const shot=frame(at)
    const scene=inspectPose(source+' '+at,shot.parts,shot.hands,.65)
    const held=scene.actor('Tail hand')
    const body=scene.actor('Shoulder hand')
    function sites({h,skin},object){
      const target=scene.object(object).target
      const hits=['thumb','index'].map(digit=>witness(h,skin,digit,target,.23))
      assert.ok(hits.every(hit=>hit&&hit.alignment>.7&&hit.palmar>4))
      return hits
    }
    const pair=sites(held,'Tail'),brace=sites(body,'Body')
    const [a,b]=pair.map(p=>p.v)
    const axis=unit(subtract(b,a))
    const {turn,shift}=placement(product,'remove',2)
    const centre=turn(cg).map((v,i)=>v+shift[i])
    console.log(source,at,'gaps',pair.concat(brace).map(hit=>round(hit.gap)),
      'min gap to limb proxies',round(scene.clearance))
    if(at!==grip.free)continue
    // A force at either of two isolated points creates no moment
    // about the line joining them. Gravity does. A soft pinch needs
    // finite contact patches, an additional contact or a changed pose.
    const moment=Math.abs(dot(axis,cross(subtract(centre,a),[0,0,-weight])))
    assert.ok(Number.isFinite(moment)&&moment>.1, String(moment))
    console.log('sites',a.map(round),b.map(round),'centre',centre.map(round),
      'point-pinch residual N mm',round(moment))
    for(const [mu,radius] of [[.4,4],[.2,2]]){
      // Opposed flat pads. Bound both gravity and torque by friction.
      console.log('mu',mu,'radius mm',radius,'at least N per pad',round(Math.max(weight,moment/radius)/(2*mu)))
    }
  }
}
