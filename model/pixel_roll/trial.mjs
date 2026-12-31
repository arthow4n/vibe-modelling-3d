// The same complete joint targets submitted to the native inverse kinematics.
import {writeFileSync} from 'node:fs'
import {path,target} from './pickup.mjs'

export function targets(){
  const frames=rows=>rows.map(r=>{
    const {axes,position,fingers,mm}=target(r)
    return {phase:r.phase,a:r.a,mm,axes,position,fingers}
  })
  return {main:frames(path(0,1)),'-15':frames(path(-15,1)),15:frames(path(15,1))}
}
if(import.meta.main)writeFileSync('model/pixel_roll/notes/targets.json',JSON.stringify(targets())+'\n')
