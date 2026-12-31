// Fixed matched cameras on the same triangles that drive the interactive review.
import {mkdirSync,readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {duo} from '../../docs/objects/dental-duo.mjs'
import {raster} from '../../docs/objects/orbit.mjs'

const source=duo(JSON.parse(readFileSync('docs/objects/dental-duo.json')))
const out='docs/images/dental-duo/'
mkdirSync(out,{recursive:true})
const angled=[.41,-1,.86],side=[.001,-1,.045],end=[1,-.002,.04],top=[0,-.002,1]
const parts=(page,at,options={})=>source.pose({page,at,...options}).parts
function view(file,items,eye,target,span,w=960,h=610){
  const pixels=raster(items,w*2,h*2,eye,{target,span})
  execFileSync('convert',['-size',2*w+'x'+2*h,'-depth','8','rgba:-',
    '-background','#eff2ee','-alpha','remove','-resize',w+'x'+h,'-quality','94',
    out+file+'.webp'],{input:pixels})
}
view('pair',parts('compare',0),[.20,-.61,1],[0,0,25],390,1040,940)
// The moving comparison reserves space for the tall hinge arc. For
// resting elevations, keep both bases 90 mm apart in both columns.
for(const at of [0,68]){
  const pair=look=>parts('compare',at,{look,plain:true}).map(p=>{
    const [x,y,z]=p.shift
    const excess=(at?269:146)*.35-45
    return {...p,shift:[x,y,z+(p.name.startsWith('Cove ')?-excess:excess)]}
  })
  const suffix=at?'-open':'',centre=[at?-15:0,at?66:0,24]
  view('side'+suffix,pair('side'),side,centre,322,1090,572)
  view('end'+suffix,pair('end'),end,centre,278,950,574)
}
view('plain',parts('compare',0,{plain:true}),[.20,-.61,1],[0,0,25],390,1000,910)
for(const page of ['cove','rail']){
  const y=page==='cove'?62:66,x=page==='cove'?0:-15
  view(page+'-closed',parts(page,0),angled,[0,0,25],335)
  view(page+'-open',parts(page,68),[.31,-.80,1.05],[x,y,22],388,1040,814)
  view(page+'-top',parts(page,68),top,[x,y,20],335,1000,820)
  view(page+'-large',parts(page,68,{gauge:'large'}),top,[x,y,20],335,1000,820)
  view(page+'-release',parts(page,10),[.17,-1,.22],[page==='cove'?-5:47,-52,28],132,900,520)
}
// Match the rigid inspection at the named path sample, before deformation.
const setup=JSON.parse(readFileSync('model/dental_duo/notes/assembly.json'))
const cove=parts('cove',68).filter(p=>['lid','tray','pin_left'].includes(p.name))
cove.find(p=>p.name==='pin_left').shift=[setup.cove.still.x,0,0]
view('pin',cove,[-.50,-.64,1],[-85,61,23],89,900,640)
const rail=parts('rail',0)
rail.find(p=>p.name==='lid').shift=[setup.rail.still.x,0,0]
view('slide',rail,[.32,-1,.62],[59,-27,26],201,900,640)
