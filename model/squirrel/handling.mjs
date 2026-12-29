// Offline hand-access study. Read the same meshes and movement as the
// public squirrel page. Run through handling.py for native replay.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {reach} from '../../docs/objects/myoarm.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {stock} from '../../docs/objects/solids.mjs'
import {squirrel} from '../../docs/objects/squirrel.mjs'
import {follow,pad,witness} from '../../examples/fit/action.mjs'
import {snapshot} from '../../examples/fit/comparison.mjs'
import {inspectPose} from '../../examples/fit/scene.mjs'
import {brace,trace} from '../../examples/fit/trace.mjs'

const read=name=>JSON.parse(readFileSync(new URL(name,import.meta.url)))
const render=squirrel(read('../../docs/objects/squirrel.json'))
const poses=read('./notes/grip.json')
assert.deepEqual([0,4,29,45].map(index=>poses.steps[index][0]),[1,2,3,4])
const bench=stock()
bench.block(-430,430,-100,200,-25,0)
const support={name:'Bench',mesh:bench.finish(),color:'#d5d1bb'}

function frame({centre,left,fingers,yaw},[at,...arm]){
  const {scene}=render('remove',at,false,false)
  // Keep the squirrel in one place on the bench. The nose points to
  // the operator's left, turned 36 degrees away from their torso.
  const c=Math.cos(yaw),s=Math.sin(yaw)
  const parts=scene.parts.map(({name,color,mesh,shift=[0,0,0]})=>{
    const points=mesh.points.map(([x,y,z])=>{
      const u=-x-shift[0]-30.6,v=-y-shift[1]
      return [30.6+c*u-s*v,s*u+c*v,z+shift[2]]
    })
    return {name,color,mesh:{points,faces:mesh.faces}}
  })
  const hands={l:reach('l',left,centre),r:reach('r',[...arm,...fingers],centre)}
  for(const [name,h] of Object.entries(hands))
    parts.push({name,mesh:forearm(h,215),color:'#c98a62'})
  return {parts:[...parts,support],hands}
}

const digits=['thumb','index']
const allowance={gap:.65,palmar:2,alignment:.45}
const grip=digits.map((digit,i)=>({digit,...allowance,
  region:([x,y,z])=>x>24&&x<42&&(i?y>11:y< -11)&&z>49&&z<57}))

function check(label,setup){
  const pictures={},limbs=[]
  const first=frame(setup,setup.steps[0])
  const last=setup.steps.length-1
  const carry=trace({label,start:0,end:last,acquire:0,release:last,pads:grip,
    reference:first.parts[1].mesh,opposition:-.7,travelError:.04})
  let self=Infinity,other=Infinity,clearance=Infinity,braceGap=0,previous
  for(const [at,step] of setup.steps.entries()){
    const {hands,parts}=frame(setup,step)
    const pose=inspectPose(label+' '+at,parts,hands,.65)
    const left=pose.actor('l'),right=pose.actor('r')
    const base=pose.object('Body'),object=pose.object('Tail').mesh
    assert.deepEqual(base.mesh.points,first.parts[0].mesh.points)
    // The whole animal fits on the finite bench. The near edge is
    // 100 mm in front of the origin. inspectPose tests the hands and
    // forearms against this solid, including the front and sides.
    assert.equal(Math.min(...base.mesh.points.map(p=>p[2])),0)
    assert.ok(base.mesh.points.every(([x,y])=>Math.abs(x)<430&&y> -100&&y<200))
    const pair=digits.map((name,i)=>{
      const hit=witness(left.h,left.skin,name,base.target,1)
      return pad(label+' brace '+name,hit,{...allowance,region:point=>
        setup.brace[i].every((n,j)=>Math.abs(n-point[j])<3)})
    })
    braceGap=Math.max(braceGap,...pair.map(p=>p.gap))
    const hits=carry.sample({at,h:right.h,skin:right.skin,object,support:brace(label,...pair,-.75)})
    const current={hit:hits[0],skin:right.skin,object}
    // Deliberately leave the finger at the preceding frame. A coincident
    // start must not count as a carry when the tail moves away.
    if(previous)assert.throws(()=>follow('frozen grip',previous,{...previous,object},
      {travelError:.04}),/relative travel/)
    previous=current
    self=Math.min(self,pose.self)
    other=Math.min(other,pose.other)
    clearance=Math.min(clearance,pose.clearance)
    limbs.push(Object.values(hands))
    for(const [poseName,index] of Object.entries(setup.show))if(at===index){
      for(const [name,eye,span] of [['near',[.12,-1,.72],363],['far',[.25,1,.27],356]]){
        pictures[poseName+'-'+name+'.webp']=snapshot(parts,{eye,target:[0,0,44],span,width:900,height:472})
      }
    }
  }
  return {result:{...carry.finish(),braceGap,self,other,clearance},limbs,pictures}
}
console.log(JSON.stringify({removal:check('removal',poses)}))
