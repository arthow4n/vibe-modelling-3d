// Check the actual slider positions, the section on screen and the two
// places where the use view changes direction. The STEP check is separate.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {bands} from '../../docs/objects/sections.mjs'
import {squirrel} from '../../docs/objects/squirrel.mjs'

const data=JSON.parse(readFileSync(new URL('../../docs/objects/squirrel.json',import.meta.url)))
const show=squirrel(data)
function throughLug(path){
  const loops=path.split('Z').filter(Boolean).map(s=>s.slice(1).split('L').map(p=>p.split(',').map(Number)))
  assert.ok(loops.length&&loops.every(loop=>loop.flat().every(Number.isFinite)))
  return bands(loops,-6.5)
}
const stops={
  swing:[[-40,0],[0,0],[40,0]],
  remove:[[0,0],[40,0],[40,2.6],[90,2.6],[90,28]],
  refit:[[90,28],[90,2.6],[36.25,2.6],[36.25,0],[0,0]]
}
for(const [mode,track] of Object.entries(stops)){
  const swing=mode==='swing'
  for(let i=0;i<=(swing?80:400);i++){
    const at=swing?i-40:i/100
    const {scene,root,section,angle,lift}=show(mode,at,false,false)
    const [base,lug]=throughLug(root),walls=throughLug(section)
    assert.deepEqual(base,[-7.6,0])
    assert.deepEqual(lug,[7.9,11.2])
    assert.deepEqual(scene.parts[1].shift,[-30.6,0,7.6+lift])
    const step=swing?i/40:at
    if(Number.isInteger(step))assert.deepEqual([angle,lift],track[step])
    assert.ok(walls.length===1||walls.length===2)
    for(const [bottom,top] of walls){
      assert.ok(bottom+lift>lug[1]||top+lift<lug[0],mode+' '+at)
    }
    if(angle===0)assert.ok(Math.abs(lug[0]-walls[0][1]-.6)<.01)
    if(angle===90)assert.equal(walls.length,1)
  }
}
console.log('Checked 81 swing, 401 removal and 401 refit positions.')
