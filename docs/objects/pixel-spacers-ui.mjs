import {load} from './pixel-spacers.mjs'
import {linkView} from './view-link.mjs'
import {usePlayer} from './use-player.mjs'

const source=await load()
const $=id=>document.getElementById(id)
const tabs=[...document.querySelectorAll('#sizes a')]
let page,at
const fragment=()=>[page,new URLSearchParams(at?{at}:{})]
const viewer=linkView({name:'Pixel spacers',fragment,usage:()=>source,usePlayer,
  caption:()=>$('reading').textContent,reset:()=>{draw();viewer.replace()},ready:()=>{}})
function draw(params,keep=false){
  const scene=source.pose({page,at})
  $('reading').textContent=scene.value
  $('lift').value=at
  $('motion').hidden=['bare','plate'].includes(page)
  $('note').textContent=page==='plate'?'One 270 × 270 mm bed. Keep the 12 mm gaps.':
    page==='bare'?'Check the bare phone first. The bank is omitted.':
    'Point the rounded corners toward USB. Leave 2 mm below the estimated camera edge.'
  for(const a of tabs)a.toggleAttribute('aria-current',a.hash==='#'+page)
  viewer.show({...scene,alt:scene.value},params,keep)
}
function route(){
  const [key,...rest]=location.hash.slice(1).split('&')
  page=tabs.some(a=>a.hash==='#'+key)?key:'5'
  const params=new URLSearchParams(rest.join('&'))
  at=['bare','plate'].includes(page)?0:Math.min(22,Math.max(0,Number(params.get('at'))||0))
  draw(params)
}
$('lift').oninput=e=>{at=+e.target.value;draw(undefined,true);viewer.replace()}
$('sizes').hidden=$('share').hidden=false
$('hint').textContent='Drag to turn'
window.addEventListener('hashchange',route)
route()
