// Follow through after a displaced first touch. No steering, lateral
// correction or curling after the opening. The slight height bias tapers
// out as the wrist lifts (motion.mjs). Report the first obstruction.
import assert from 'node:assert/strict'
import {types} from '../../docs/objects/three-model.mjs'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {sequence} from './motion.mjs'
import {check} from './audit.mjs'
import {target} from './contact.mjs'

const fmt=x=>+x.toFixed(3)
function trial(type,opts){
  const label=type+' '+JSON.stringify(opts)
  const rows=sequence(type,opts,2)
  const first=rows.findIndex(r=>r.hit)
  const arm=type==='bow'?31.5:type==='glide'?30.5:1
  assert(first>0)
  for(const [i,{state,hit,drive}] of rows.entries()){
    if(i>=first){
      assert(hit&&drive>0,label+' missing drive at '+i)
      assert(state.y>=rows[i-1].state.y,label+' backtrack at '+i)
    }
    try{
      check(type,state,reaching(state),label,{hit,name:target(type)})
    }catch(error){
      if(!error.message.startsWith(label+' crosses '))throw error
      const position=i<=first?'by first contact':type==='span'?'at '+fmt(state.usb)+' mm of foot travel':'at '+fmt(state.fold)+' degrees'
      console.log(error.message,position)
      return
    }
  }
  console.log(label,'through, initial lift per N',fmt(rows[first].drive/arm))
}

for(const type of process.argv.slice(2).length?process.argv.slice(2):types){
  for(const gap of [.6,1.2])trial(type,{gap})
  for(const offset of [-5,-2.5,2.5,5])trial(type,{offset})
  if(type==='span')for(const roll of [45,90,135,180,270])trial(type,{roll})
}
