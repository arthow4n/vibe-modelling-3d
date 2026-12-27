import {stock,roundCorner,roundRect,oval} from './solids.mjs'

const kit = {
  L:260.4, D:95, H:44.4, s:1.6, g:.45, floor:1.6, outerR:13, lowerR:2.5,
  t:1.6, zbeam:33.6, root:56, aim:7.8, zone:19.2, stop:9.7, palm:23.5,
  notch:20.9, notchZ:[3.8,33], tooth:24.65, ramp:31.65, proj:1.9,
  window:[23.9,32.4], pocketRight:69, wall:38, brace:25.5,
  brushY:77.3, tubeY:30.3, seat:1.8, slope:.466,
  rearX:125, portWidth:48, portLow:6.5, portHigh:33.2
}

function hood(k) {
  const {s,L,D,H,g,notch,window:slot,rearX,notchZ:[low,high]} = k
  const {split,band,block,finish} = stock()
  const edge = g+s, roof = H+edge, upper = k.outerR, lower = k.lowerR
  const x0 = rearX-k.portWidth/2, x1 = rearX+k.portWidth/2
  const a = k.portLow, b = k.portHigh, r = 11
  block(-edge,L+edge,0,D+edge,-edge,roof)
  block(-g,L+g,0,D+g,-g,H+g,false)
  block(-edge,-g,0,notch,low,high,false)
  block(-edge,-g,...slot,14,26,false)
  block(x0,x1,D+g,D+edge,a,b,false)

  // Roof rails keep an inverted handle away from its power switch.
  for (const x of [18,146]) block(x-2,x+2,63,D+g,36.8,H+g)
  // Sink a finger rest into the headroom over the crimp.
  // Printing from the rear limits the steep face to 6 mm over 7.5 mm.
  const centre = rearX
  band(0,centre-39,centre-20,7)
  band(0,centre+20,centre+39,7)
  band(1,4,19,7)
  split(1,23,24,30.5,32)
  for (const [radius,end,direction] of [[upper,roof,-1],[lower,-edge,1]]) {
    const n = radius>5 ? 10 : 4
    band(0,-edge,radius-edge,n)
    band(0,L+edge-radius,L+edge,n)
    band(2,end,end+direction*radius,n)
  }
  band(1,notch-5.8,notch,5)
  band(2,low,low+5.8,5)
  band(2,high-5.8,high,5)
  band(0,x0,x0+r,7)
  band(0,x1-r,x1,7)
  band(2,a,a+r,7)
  band(2,b-r,b,7)
  split(1,slot[0]+.6,slot[1]-.6)
  split(2,14.6,25.4)

  return finish((x,y,z) => {
    if (z>=H+g-1e-6 && y>=4 && y<=32 && Math.abs(x-centre)<=39) {
      const t = Math.max(0,(Math.abs(x-centre)-20)/19)
      const w = Math.cos(t*Math.PI/2)**2
      const d = y<19 ? 6*Math.sin((y-4)*Math.PI/30)**2
        : y<=23 ? 6 : y<=24 ? 6-.4*(y-23)
        : y<=30.5 ? 5.6-.8*(y-24) : .4*(32-y)/1.5
      z -= w*d
    }
    if (y>D && x>=x0 && x<=x1) [x,z] = roundRect(x,z,x0,x1,a,b,r)
    if (x<0 && z>=low && z<=high) {
      if (y<=notch) [y,z] = roundRect(y,z,-8,notch,low,high,5.8)
      else [y,z] = roundRect(y,z,...slot,14,26,.6)
    }
    const sign = x<L/2 ? -1 : 1, up = z>H/2
    const radius = up ? upper : lower
    const cx = sign<0 ? radius-edge : L+edge-radius
    const cz = up ? roof-radius : radius-edge
    const [u,v] = roundCorner(x-cx,z-cz,sign,up?1:-1)
    return [cx+u,y,cz+v]
  })
}

function rack(k, deflection) {
  const {L,D,H,t,zbeam,root,wall,floor,tooth,ramp,proj,palm,
    pocketRight:x0,rearX,stop,brushY,slope} = k
  const {split,band,block,finish} = stock()
  const radius = k.outerR-k.s-k.g
  const stay = 11
  const seat = 15.8, stations = [18,146]

  // One flat tray with an interruption under the moving blade.
  block(stay,L,0,D,0,floor)
  block(0,stay,root,D,0,floor)
  block(0,14,root,root+3.2,0,zbeam)
  block(0,t,1.6,root,0,zbeam)
  block(-proj,0,tooth,ramp,13.1,25)
  band(1,1.6,root,20)
  // Straight finger on the inside face. No hook to pull sideways.
  block(stay,palm,0,wall,0,39.6)
  block(stop,stay,1,7,0,zbeam)
  block(stay+2,palm-2,2,wall-2,0,39.6,false)
  block(stay,15,wall,root,0,26)
  block(stay,x0,wall,wall+1.6,0,24)
  block(x0,x0+1.6,0,60.9,0,32)
  block(x0,L,0,1.6,0,H)
  band(0,L-radius,L,9)
  band(2,H-radius,H,9)
  block(L-1.6,L,1.6,D,0,16)
  block(0,1.6,root+3.2,D,0,14)

  // Rear thrust face, finger cutbacks and brush seats.
  block(0,L,D-1.6,D,0,10)
  block(27,65,D-1.6,D,3.8,10,false)
  block(rearX-32,rearX+32,D-1.6,D,0,36)
  block(x0,L-1.6,59.6,61.2,0,25.6)
  block(230,253,59.6,61.2,4,25.6,false)
  for (const x of stations) block(x-5,x+5,brushY-seat,brushY+seat,0,9.3)
  split(1,brushY)
  // Hold up the light end so a finger can get beneath the crimp.
  block(114.4,116,12,49,0,20.1)
  // Round the mouth in plan and the exposed panel above the tube.
  band(0,stay,stay+2,3)
  band(0,palm-2,palm,3)
  band(1,0,2,3)
  band(0,x0,x0+10,7)
  band(2,H-10,H,7)

  return finish((x,y,z) => {
    if (x>L-radius-1e-6 && z>H-radius-1e-6) {
      const [u,v] = roundCorner(x-L+radius,z-H+radius,1,1)
      x = L-radius+u
      z = H-radius+v
    }

    if (x>=stay && x<=palm && y<=2) [x,y] = roundRect(x,y,stay,palm,0,wall,2)
    if (x>=x0 && x<=x0+10 && y<=1.6 && z>=H-10) {
      const p = roundRect(x,z,x0,L,0,H,10)
      x = p[0]
      z = p[1]
    }
    if (Math.abs(y-brushY)<=seat+1e-6 && stations.some(v => Math.abs(x-v)<=5)
        && z>floor) {
      const h = k.seat+slope*Math.abs(y-brushY)
      z = floor+(z-floor)*(h-floor)/(9.3-floor)
    }
    if (x<0) {
      y = tooth+(y-tooth)*(1+3*x/(ramp-tooth))
      z = 25-(25-z)*(1+x/(25-13.1))
    }
    if (deflection && x<=t && y<root) [x,y] = deflection.at(y,x)
    return [x,y,z]
  })
}

// Proxy articles. Keep measured maxima separate from the assumed contour.
function contents(k) {
  const y = k.brushY, z = k.seat+15*Math.hypot(1,k.slope)
  const brush = (rows,n=56) => oval(0,rows.map(([x,r]) => [x,y,z,r,r]),n)
  const capY = k.tubeY+5.4, capZ = k.floor+20
  function tube(rows) {
    return oval(0,rows.map(([x,a,b,h]) =>
      [x,k.tubeY+5.4*Math.max(0,Math.min(1,(x-102)/128)),k.floor+(h??b),a,b]),64)
  }
  const body = [
    [96,26.8,.65,23.3],[96.7,27.5,1.15,23.3],[101,27.5,1.15,23.3],
    [104,27.2,1.9,23.2],[116,26.6,4.3,22.8],[127,25.9,8,22.15],
    [154,23.5,14,21],[178,21,18.6,20.4],[190,20.2,19.8,20.2],[203,20,20],
    [220,20,20],[222,19.7,19.7,20],[229,15.2,15.2,20],[233,11.8,11.8,20]
  ]
  const lid = rows => oval(0,rows.map(([x,r]) => [x,capY,capZ,r,r]),56)
  return [
    ['Handle', '#fffdf5', brush([[2.7,10],[3.1,12],[4.3,13.8],[5.6,14.7],
      [7.7,15],[153,15],[164,14.6],[167.7,14],[176,8],[181,5.7],[194,4.7],[230,4.6]])],
    ['Collar', '#a8aca4', brush([[161,15.05],[162,15.05]])],
    ['Power', '#314245', oval(2,[[z+13.2,117.7,y,10,5.4],[z+15.35,117.7,y,10,5.4],
      [z+15.8,117.7,y,9.3,5]],36,.78)],
    ['Head', '#fffdf5', oval(2,[[z-5.8,243.2,y,12.6,5],[z-4,243.2,y,14.5,7.5],
      [z+1,243.2,y,14.5,7.5],[z+1.6,243.2,y,14,7]],48,.7)],
    ['Bristles', '#7bb7ae', oval(2,[[z+1.6,243.5,y,13.2,6.1],
      [z+13.2,243.5,y,13.2,6.1]],36,.73)],
    ['Tube', '#f4d493', tube(body.slice(0,7))],
    ['Label', '#89b4a1', tube(body.slice(6,9))],
    ['Taper', '#f4d493', tube(body.slice(8))],
    ['Cap', '#fff6db', lid([[233,14.4],[234,15],[254,15],[255.3,14.4],[256,13]])],
    ['Seal', '#e7dab7', lid([[237,15.15],[238,15.15]])]
  ]
}

// Planar Euler elastica. Integrate rotation from the free end under
// a load normal to the current face. Integrate position from the root.
// Dimensions in mm, modulus in MPa, force in N.
function blade(k, {force=4, aim=k.aim, E=2100, t=k.t, radius=10, steps=80,
  loss=0}={}) {
  const {root,proj,window:slot,s,g} = k
  const ds = (root-aim)/steps, EI = E*k.zbeam*t**3/12
  const curvatureRate = alpha => force/EI*Math.cos(alpha)
  const {cos,sin,min,max,hypot} = Math
  const alpha = new Float64Array(steps+1)
  let omega = 0
  for (let i=0; i<steps; ++i) {
    const a = alpha[i], j = curvatureRate(a)
    const b = omega+j*ds*.5, d = curvatureRate(a+omega*ds*.5)
    const e = omega+d*ds*.5, f = curvatureRate(a+b*ds*.5)
    const h = omega+f*ds, m = curvatureRate(a+e*ds)
    alpha[i+1] = a+(omega+2*b+2*e+h)*ds/6
    omega += (j+2*d+2*f+m)*ds/6
  }
  const angle = alpha[steps]
  const xs = new Float64Array(steps+1), ys = new Float64Array(steps+1)
  xs[0] = t/2
  ys[0] = root
  for (let j=1; j<=steps; ++j) {
    const a = angle-.5*(alpha[steps-j]+alpha[steps-j+1])
    xs[j] = xs[j-1]+ds*sin(a)
    ys[j] = ys[j-1]-ds*cos(a)
  }
  // Developed material coordinate and offset from the outer face.
  function at(y,offset=0) {
    const u = (root-y)/ds, i = min(steps-1,max(0,Math.floor(u))), v = u-i
    const a = u>steps ? angle : angle-(alpha[steps-i]*(1-v)+v*alpha[steps-i-1])
    const x = u>steps ? xs[steps]+(aim-y)*sin(angle) : xs[i]*(1-v)+xs[i+1]*v
    const Y = u>steps ? ys[steps]-(aim-y)*cos(angle) : ys[i]*(1-v)+ys[i+1]*v
    return [x+(offset-t/2)*cos(a), Y+(offset-t/2)*sin(a)]
  }
  const [x,y] = at(aim), [X,Y] = at(aim,-radius)
  const lug = at(k.tooth,-proj), heel = at(k.ramp-3*proj,-proj)
  const pad = hypot(max(0,-s-g-X,X+g),max(0,k.notch-Y))-radius
  return {at,force,aim,loadY:y,angle,EI,delta:x,pad,tip:[X,Y],lug,heel,
    stop:k.stop-at(1.6,t)[0], rootStrain:omega*t/2,
    back:slot[1]-at(k.ramp)[1], front:lug[1]-slot[0],
    margin:min(lug[0],heel[0])+g-loss, fx:force*cos(angle),fy:force*sin(angle)}
}

function squeeze(k, stroke, opts={}) {
  if (stroke===0) return blade(k,{...opts,force:0})
  let lo = 0, hi = 30
  for (let i=0; i<24; ++i) {
    const force = (lo+hi)/2
    if (blade(k,{...opts,force}).delta < stroke) lo = force
    else hi = force
  }
  const result = blade(k,{...opts,force:(lo+hi)/2})
  if (Math.abs(result.delta-stroke)>1e-4) throw Error('Stroke outside bracket')
  return result
}

// Planar drawer driven at one point. Solve for the push that balances base
// friction plus the two diagonal reactions. The sign of yaw picks the pair.
function pushLoad(k,press,{
  mu=.38, slide=14, weight=3.7, massX=142, pushX=k.rearX, braceY=k.brace
}={}) {
  const centre = k.L/2
  // The left front is flexible. Negative yaw can only count on the rigid
  // bearing behind the root. Positive yaw uses the full remaining overlap.
  const plus = k.D-slide, minus = k.D-Math.max(slide,k.root)
  const bias = press.fx*(braceY-press.loadY)+(press.delta-centre)*press.fy
      +mu*weight*(massX-centre)
  const lever = centre-pushX
  const base = mu*weight+press.fy
  const sign = bias+lever*base>=0 ? 1 : -1
  const length = sign>0 ? plus : minus
  const gain = sign*2*mu/length
  const factor = gain*lever
  if (factor>=1) return {state:'bind', length, factor, total:Infinity}
  const total = (base+gain*bias)/(1-factor)
  const guide = Math.abs(bias+lever*total)/length
  return {state:'free',length,factor,total,guide}
}

// Input is a squeeze displacement followed by a force at the rear.
function attempt(k, {stroke=5.75, force=3.5, loss=.6, mu=.38,
  weight=3.7, massX=142, pushX=k.rearX, braceY=k.brace, limit=28}={}) {
  const active = squeeze(k,stroke,{loss}), free = squeeze(k,0,{loss})
  const step = .25
  const loadAt = slide => pushLoad(k,slide<14?active:free,
    {slide,mu,weight,massX,pushX,braceY})
  let slide = 0, needed = 0, stop = 'ready'
  if (active.stop<0 || active.pad<0) stop = 'blocked'
  while (stop==='ready' && slide<limit) {
    const load = loadAt(slide)
    needed = Math.max(needed,load.total)
    if (load.state==='bind') stop = 'bind'
    else if (load.total>force) stop = 'stall'
    else if (active.margin<0 && slide+step>active.front) {
      // The tooth can only use up free play. Do not prescribe travel through it.
      slide = Math.max(0,active.front)
      stop = 'caught'
    } else slide = Math.min(slide+step,limit)
  }
  return {slide,stop,needed,active,beam:slide<14?active:free}
}

// Rest on the steeper face of the roof depression. Its tangent in YZ
// is (1,.8). Solve the centre for a round pad, not a dot on the roof.
function roofGrip(k,r=10) {
  const ny = .8/Math.hypot(1,.8), nz = 1/Math.hypot(1,.8)
  const y = 28, z = k.H+k.s+k.g-5.6+.8*(y-24)
  return {y,z,ny,nz,Y:y-r*ny,Z:z+r*nz}
}

function packed(k) {
  const cover = {name:'Cover',color:'#315b60',mesh:hood(k)}
  const base = {name:'Tray',color:'#ebd4ab',mesh:rack(k)}
  const goods = contents(k)
  return ({travel=0,beam=null,shell=true,brush=0,tube=0,empty=false}={}) => {
    const parts = shell ? [cover] : []
    parts.push({...base,mesh:beam?rack(k,beam):base.mesh,shift:[0,-travel,0]})
    if (!empty) goods.forEach(([name,color,mesh],i) => {
      const height = i<5 ? brush : tube
      if (height!==null) parts.push({name,color,mesh,shift:[0,-travel,height]})
    })
    return parts
  }
}

export {kit,hood,rack,contents,packed,attempt,squeeze,pushLoad,roofGrip}
