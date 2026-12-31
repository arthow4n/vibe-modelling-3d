// A cut through the limiting triangle pair. This is a still, with the
// unmodified pocket and both arms checked in the full scene separately.
import {reach} from '../../docs/objects/myoarm.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {transverse} from '../../docs/objects/sections.mjs'
import {cross,dot,subtract,unit} from '../../docs/objects/solids.mjs'

export function section(f,initial,stop,trial,gap){
  const axes=[f.opening,cross(f.opening,f.swivel),f.swivel]
  const project=v=>axes.map(axis=>dot(axis,v))
  const {point,normal,arm}=trial.contact
  const [cut,y,z]=project(point)
  const slice=mesh=>transverse({faces:mesh.faces,points:mesh.points.map(p=>
    project(subtract(p,f.base)))},cut)
  const skin=q=>slice(forearm(reach('r',q,[0,0,0]),'elbow'))
  const bodies=Object.entries(f.meshes).map(([name,mesh])=>[name,slice(mesh)])
  const colors={phone:'#254859',base:'#7797a0',hinge:'#587687',loop:'#e8ab43',skin:'#e6b899'}
  const lines=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="618" viewBox="0 0 920 618">',
    '<title>The pad normal points against opening</title>',
    '<desc>Slice through the first visible contact. The two lower views share a scale. The surface normal points against opening.</desc>',
    '<rect width="100%" height="100%" fill="#faf9f5"/>',
    '<g fill="#173340" font-family="DejaVu Sans,sans-serif">'
  ]
  function text(x,y,s,size=17,weight=400,color='#173340'){
    lines.push(`<text x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" fill="${color}">${s}</text>`)
  }
  function panel(id,offset,top,w,h,scale,cy,cz,hand){
    const xy=([u,v])=>[(w/2+(u-cy)*scale).toFixed(2),(h/2-(v-cz)*scale).toFixed(2)]
    lines.push(`<g transform="translate(${offset} ${top})"><clipPath id="${id}"><rect width="${w}" height="${h}"/></clipPath>`,
      `<g clip-path="url(#${id})"><rect width="${w}" height="${h}" fill="#e7eeed"/>`)
    for(const [name,loops] of [...bodies,['skin',hand]]){
      const path=loops.map(row=>'M'+row.map(xy).join('L')+'Z').join('')
      lines.push(`<path d="${path}" fill-rule="evenodd" fill="${colors[name]}" stroke="#294955" stroke-width="1.25"/>`)
    }
    const [cx,cz0]=xy([y,z]),[px,pz]=xy([0,0])
    if(id==='overview'){
      lines.push(`<circle cx="${cx}" cy="${cz0}" r="16" stroke="#ad3729" stroke-width="3" fill="none"/>`,
        `<circle cx="${px}" cy="${pz}" r="4" fill="white"/>`)
      text(18,30,'USB end',16,700)
      text(330,25,'Middle finger',16,700)
      text(147,70,'Loop',16,700)
      text(+px+56,+pz+5,'Pivot',16,700)
      text(18,h-14,'Phone',16,700,'white')
    }
    if(id==='touch'){
      for(const [v,color] of [[normal,'#9b2518'],[unit(cross(f.opening,point)),'#005f60']]){
        const [,a,b]=project(v)
        lines.push(`<path transform="translate(${cx} ${cz0}) rotate(${Math.atan2(-b,a)*180/Math.PI})" d="M0 -2H65V-8L84 0L65 8V2H0Z" fill="${color}"/>`)
      }
      lines.push(`<circle cx="${cx}" cy="${cz0}" r="5" fill="#192d3a" stroke="white" stroke-width="1.5"/>`)
      text(253,32,'Opening motion',16,700,'#005f60')
      text(78,200,'Pad normal',16,700,'#831f15')
    }
    const step=id==='overview'?5:1,ink=step===5?'white':'#173340'
    lines.push(`<path d="M${w-20-step*scale} ${h-12}h${step*scale}" stroke="${ink}" stroke-width="4"/>`)
    text(w-20-step*scale,h-21,step+' mm',14,700,ink)
    lines.push('</g></g>')
  }
  text(20,33,'Where the middle finger lands',25,700)
  text(20,60,'24° diagonal   ·   0° swivel   ·   10° rest   ·   Section through first contact')
  panel('overview',20,76,880,242,15,-16,1.3,skin(stop))
  text(20,353,'Saved pose  ·  '+gap.toFixed(2)+' mm skin gap',18,700)
  text(470,353,'First touch  ·  middle joint bends '+trial.pip[0].toFixed(3)+'°',18,700)
  panel('start',20,368,430,208,47,y,z,skin(initial))
  panel('touch',470,368,430,208,47,y,z,skin(stop))
  text(20,604,'The normal force alone would have a closing arm of '+(-arm).toFixed(2)+' mm. The ring stayed fixed.',17,700)
  return lines.join('\n')+'\n</g></svg>\n'
}
