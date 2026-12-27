import {unit,cross,dot,normal,subtract,oval} from './solids.mjs'

// MyoArm right collision geometry, Copyright 2025 Vikash Kumar, Vittorio Caggiano.
// Apache License 2.0, see myosim-license.txt. Derived from MyoHub/myo_sim
// 0a3e0814f68d01be9bd0700054d759236e1ea951 (0.2.3), myoarm_r_chain.xml.
// Changes: radius subtree only, local mm, no actuation or visual meshes.
// Store one side. Reflect the complete local kinematics for the other.
const bodies = [
  ["radius",-1,[0,0,0]],
  ["lunate",0,[18,-242,25]],
  ["scaphoid",1,[12.345,-4.464,-1.254]],
  ["pisiform",1,[-13.388,-9.886,-10.593]],
  ["triquetrum",1,[-10.784,-7.499,-1.289]],
  ["capitate",1,[3.992,-15.054,2.327]],
  ["trapezium",5,[15.293,-4.569,-10.308]],
  ["firstmc",6,[7.2,-5.4,-2.5]],
  ["proximal_thumb",7,[16.5,-29.2,-12.7]],
  ["distal_thumb",8,[14,-25.9,-10.1]],
  ["trapezoid",5,[9.143,-4.062,-2.464]],
  ["hamate",5,[-10.969,-2.495,-0.75]],
  ["secondmc",5,[14.685,-37.62,5.032]],
  ["2proxph",12,[3.501,-28.243,3.62]],
  ["midph2",13,[7.51,-41.273,7.326]],
  ["distph2",14,[3.333,-24.888,1.22]],
  ["thirdmc",5,[0.477,-39.239,7.377]],
  ["3proxph",16,[0.24,-26.29,1.778]],
  ["midph3",17,[1.65,-44.211,6.23]],
  ["distph3",18,[1.365,-29.047,1.954]],
  ["fourthmc",5,[-12.046,-40.519,3.513]],
  ["4proxph",20,[-1.83,-23.689,-0.173]],
  ["midph4",21,[-3.528,-40.255,1.345]],
  ["distph4",22,[-2.317,-24.789,0.563]],
  ["fifthmc",5,[-21.896,-34.683,-4.218]],
  ["5proxph",24,[-1.597,-21.431,-1.496]],
  ["midph5",25,[-5.279,-35.563,-2.879]],
  ["distph5",26,[-2.871,-20.677,-2.243]]
]

const joints = [
  ["pro_sup",0,[-0.017161,0.992666,-0.119668],[-1.5708,1.5708]],
  ["deviation",1,[0,0,1],[-0.174533,0.436332]],
  ["flexion",1,[1,0,0],[-0.785398,0.785398]],
  ["cmc_flexion",7,[-0.042399,-0.665286,0.745384],[-0.78,0.7]],
  ["cmc_abduction",7,[0.495557,0.731736,0.467959],[-0.5,0.78]],
  ["mp_flexion",8,[-0.084295,-0.203488,0.975442],[-0.785398,0.698132]],
  ["ip_flexion",9,[-0.050102,-0.479623,0.876043],[-1.309,0.436332]],
  ["mcp2_flexion",13,[0.995013,0.09975,0],[0,1.5708]],
  ["mcp2_abduction",13,[-0.054999,0.085899,0.994785],[-0.261799,0.261799]],
  ["pm2_flexion",14,[0.97517,0.0998334,-0.197677],[0,1.5708]],
  ["md2_flexion",15,[0.995004,0.0998334,0],[0,1.5708]],
  ["mcp3_flexion",17,[0.980067,0,0.198669],[0,1.5708]],
  ["mcp3_abduction",17,[-0.198669,0,0.980067],[-0.261799,0.261799]],
  ["pm3_flexion",18,[1,0,0],[0,1.5708]],
  ["md3_flexion",19,[1,0,0],[0,1.5708]],
  ["mcp4_flexion",21,[0.900447,0,0.434966],[0,1.5708]],
  ["mcp4_abduction",21,[-0.434966,0,0.900447],[-0.261799,0.261799]],
  ["pm4_flexion",22,[0.921061,0,0.389418],[0,1.5708]],
  ["md4_flexion",23,[0.825336,0,0.564642],[0,1.5708]],
  ["mcp5_flexion",25,[0.825336,0,0.564642],[0,1.5708]],
  ["mcp5_abduction",25,[-0.564642,0,0.825336],[-0.261799,0.261799]],
  ["pm5_flexion",26,[0.825336,0,0.564642],[0,1.5708]],
  ["md5_flexion",27,[0.867728,-0.149438,0.474042],[0,1.5708]]
]

const skin = [
  ["radius_coll",0,[30],[0,0,0,15,-235.841,28]],
  ["radius_coll_2",0,[20],[15,0,-5,25,-240,25]],
  ["radius_coll_3",0,[20],[-10,0,-10,15,-240,25]],
  ["1mcskin",7,[9.5],[-2,4,3,16.5,-29.2,-12.7]],
  ["proximal_thumb_coll",8,[8.5],[0,0,0,14,-25.9,-10.1]],
  ["distal_thumb_coll",9,[6.5],[0,0,0,10,-18,-7]],
  ["distal_thumb_coll_2",9,[7,5.5,2],[15,-18,-7],[0.2,1.57,1.5]],
  ["2mcskin_coll",12,[10,28],[0,0,0],[1.42,0.15,-0.1]],
  ["proxph2_coll",13,[9,20],[4,-21,3.62],[1.45,0.15,-0.35]],
  ["midph2_coll",14,[8,12],[1.3,-12,0],[1.5,0.14,-0.35]],
  ["distph2_coll",15,[7,8],[1,-8,0],[1.5,0.14,-0.35]],
  ["distph2_coll_2",15,[5,8,2],[3,-18,5.5],[0.2,0.1,0.15]],
  ["3mcskin_coll",16,[10,28],[0,0,0],[1.42,0.01,0]],
  ["proxph3_coll",17,[9,22],[1,-22,4],[1.5,0.045,-0.35]],
  ["midph3_coll",18,[8,14],[1.2,-14,0],[1.55,0.06,-0.35]],
  ["distph3_coll",19,[7,8],[1.3,-9,-2],[1.6,0.05,0]],
  ["distph3_coll_2",19,[5.5,8,2],[2,-19,3],[0.2,0,0]],
  ["4mcski",20,[9.5,26],[1,2,0],[1.55,-0.08,0]],
  ["proxph4_coll",21,[8.5,18],[-1,-20,0.8],[1.57,-0.08,0]],
  ["midph4_coll",22,[7.5,10],[0,-12,-1],[1.58,-0.08,0]],
  ["distph4_coll",23,[6.8,8],[0,-10,-2],[1.6,-0.1,0]],
  ["distph4_coll_2",23,[5,8,2],[-4,-19,3],[0.2,-0.5,0]],
  ["5mcskin",24,[9.5,24],[1,2,-1],[1.6,-0.13,0]],
  ["5proxph_coll",25,[8,16],[-3,-18,-2],[1.68,-0.1,0]],
  ["5midph_coll",26,[7,9],[-1,-11,-2.5],[1.68,-0.12,0]],
  ["5distph_coll",27,[6,7],[-0.2,-9,-2],[1.65,-0.1,0]],
  ["5distph_coll_2",27,[4.5,6,2],[-5,-18,0],[0.2,-0.8,0]]
]

// Matrices are arrays of column vectors, positions in mm, angles in radians.
const identity = [[1,0,0],[0,1,0],[0,0,1]]
function add(a,b) { return [a[0]+b[0],a[1]+b[1],a[2]+b[2]] }
function mul(a,k) { return [a[0]*k,a[1]*k,a[2]*k] }
function apply(M,v) {
  return [M[0][0]*v[0]+M[1][0]*v[1]+M[2][0]*v[2],
    M[0][1]*v[0]+M[1][1]*v[1]+M[2][1]*v[2],
    M[0][2]*v[0]+M[1][2]*v[1]+M[2][2]*v[2]]
}
function product(A,B) { return B.map(v => apply(A,v)) }
function rotate(axis,angle) {
  const [x,y,z] = unit(axis), s = Math.sin(angle), c = Math.cos(angle), d = 1-c
  return [[c+x*x*d,x*y*d+z*s,x*z*d-y*s],
    [x*y*d-z*s,c+y*y*d,y*z*d+x*s],[x*z*d+y*s,y*z*d-x*s,c+z*z*d]]
}
function euler(angles) {
  let R=identity
  for (let j=0; j<3; ++j) R=product(R,rotate(identity[j],angles[j]))
  return R
}

const axes = joints.map(row => unit(row[2]))
const fixed = skin.map(([,body,size,p,angles]) => {
  if (p.length===6) return {body,a:p.slice(0,3),b:p.slice(3),r:size[0]}
  const R=euler(angles||[0,0,0])
  if (size.length===3) return {body,centre:p,R,size}
  const dt=mul(R[2],size[1])
  return {body,a:subtract(p,dt),b:add(p,dt),r:size[0]}
})

function hand(side,q,R=identity,wrist=[0,0,0]) {
  if (!['r','l'].includes(side) || q.length!==23) throw Error('Hand configuration')
  // Put the neutral lunate origin at the placement point. Reflection is
  // applied to the whole chain, including translations and local rotations.
  const basis = side==='l' ? [R[0],R[1],mul(R[2],-1)] : R
  const root = subtract(wrist,apply(basis,bodies[1][2]))
  const P=[], M=[], J=[]
  let index=0
  for (let i=0; i<bodies.length; ++i) {
    const [,parent,t] = bodies[i]
    let m = parent<0 ? basis : M[parent]
    P.push(parent<0 ? root : add(P[parent],apply(m,t)))
    while (joints[index]?.[1]===i) {
      const angle=q[index], [lo,hi]=joints[index][3]
      if (!(angle>=lo-1e-8 && angle<=hi+1e-8)) throw Error('Range '+joints[index][0])
      J.push({axis:mul(apply(m,axes[index]),side==='l'?-1:1),pos:P[i]})
      if (angle!==0) m=product(m,rotate(axes[index],angle))
      index++
    }
    M.push(m)
  }
  const shapes = fixed.map((shape,i) => {
    const {body,a,b,r,centre,size} = shape
    const base=P[body], m=M[body], name=skin[i][0]+'_'+side
    if (centre) {
      const rot=product(m,shape.R)
      if (side==='l') rot[2]=mul(rot[2],-1)
      return {i,name,c:add(base,apply(m,centre)),R:rot,size}
    }
    return {i,name,a:add(base,apply(m,a)),b:add(base,apply(m,b)),r}
  })
  return {side,shapes,J,P,M}
}

// The distal ellipsoids face the fingernails. The imported flexor tendon
// lengths decrease with negative thumb IP, positive finger DIP rotation.
function flexor(h,digit) {
  const i=5+5*digit, joint=h.J[6+4*digit], {a,b,r}=h.shapes[i]
  const c=mul(add(a,b),.5), axis=unit(subtract(b,a))
  const v=mul(cross(joint.axis,subtract(c,joint.pos)),digit===0?-1:1)
  const n=unit(subtract(v,mul(axis,dot(axis,v))))
  return {n,a,b,c,axis,r,point:add(c,mul(n,r))}
}

function handParts(h,{color='#c68a61',hot=[],accent='#bf371a',arm=62,flat=false,n=14}={}) {
  const parts=[]
  for (const shape of h.shapes) {
    const {name,i,r,size} = shape
    let mesh
    if (size) {
      const rows = []
      for (let j=-5; j<=5; j++) {
        const a = j*Math.PI/10.1
        rows.push([size[2]*Math.sin(a),0,0,size[0]*Math.cos(a),size[1]*Math.cos(a)])
      }
      mesh = oval(2,rows,n)
      mesh.points = mesh.points.map(p => add(shape.c,apply(shape.R,p)))
    } else {
      let {a,b} = shape
      const axis=unit(subtract(b,a))
      let span=Math.hypot(...subtract(b,a))
      if (i<3 && arm<span) {
        span=arm
        a=subtract(b,mul(axis,span))
      }
      const x=unit(cross(Math.abs(axis[2])>.9 ? identity[0] : identity[2],axis))
      const columns=[x,cross(axis,x),axis]
      const rows=[]
      for (let j=-5;j<=5;j++) {
        const angle=j*Math.PI/10.05, u=r*Math.cos(angle)
        if (j===0) rows.push([0,0,0,u,u])
        rows.push([(j<0?0:span)+r*Math.sin(angle),0,0,u,u])
      }
      mesh=oval(2,rows,n)
      mesh.points=mesh.points.map(p => add(a,apply(columns,p)))
    }
    const tone=hot.includes(i)?accent:size&&!flat?'#ecc096':color
    parts.push({name,mesh,color:tone})
  }
  return parts
}

export {hand,handParts,flexor,add,mul,apply,product,euler,rotate,joints,skin}
