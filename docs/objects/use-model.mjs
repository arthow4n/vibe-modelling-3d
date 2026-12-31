// The review and the export worker open the same CAD and pose sources.
// Load only the requested family. The worker never imports a page controller.
import {unpack} from './solids.mjs'

export async function readModel(id) {
  const response=await fetch(new URL(id+'.json',import.meta.url))
  if(!response.ok)throw Error('Could not load '+id+'.')
  return response.json()
}

export async function loadModel(id,read=readModel) {
  switch(id){
    case 'pixel-key':{
      const [{keyStudy},data,old]=await Promise.all([import('./pixel-key.mjs'),read(id),read('pixel-arc')])
      return keyStudy(data,old)
    }
    case 'pixel-roll':{
      const [{roll},data,old]=await Promise.all([import('./pixel-roll.mjs'),read(id),read('pixel-arc')])
      return roll(data,old)
    }
    case 'pixel-bridge':{
      const [{bridge},data,old]=await Promise.all([import('./pixel-bridge.mjs'),read(id),read('pixel-arc')])
      return bridge(data,old)
    }
    case 'pixel-arc':{
      const [{arc},data]=await Promise.all([import('./pixel-arc.mjs'),read(id)])
      return arc(data)
    }
    case 'glide-r3':{
      const {loadRetained}=await import('./glide-r3.mjs')
      return loadRetained(read)
    }
    case 'glide-r2':{
      const [{glideReview},release,family,reference]=await Promise.all([
        import('./glide-r2.mjs'),read(id),read('pixel-three'),read('pixel-pocket')])
      return glideReview(release,family,reference)
    }
    case 'flick':{
      const [{flickReview},data]=await Promise.all([import('./flick.mjs'),read(id)])
      return flickReview(data)
    }
    case 'bramble':{
      const [{brambleReview},tail,body]=await Promise.all([import('./lookout-flex.mjs'),read('lookout-flex'),read(id)])
      return brambleReview(tail,body)
    }
    case 'lookout-flex':{
      const [{flexReview},tail,body]=await Promise.all([import('./lookout-flex.mjs'),read(id),read('lookout')])
      return flexReview(tail,body)
    }
    case 'lookout':{
      const [{lookoutReview},data]=await Promise.all([import('./lookout.mjs'),read(id)])
      return lookoutReview(data)
    }
    case 'squirrel':{
      const [{squirrelReview},data]=await Promise.all([import('./squirrel.mjs'),read(id)])
      return squirrelReview(data)
    }
    case 'pixel-three':{
      const [{studies,size},mesh,ref,data]=await Promise.all([
        import('./three-scenes.mjs'),read(id),read('pixel-pocket'),read('three-reaches')])
      const build=studies(unpack(mesh),unpack(ref),data)
      return {id,build,data,pose(s){
        const shot=build(s)
        // The rear inspection view concentrates on the hoop. Begin
        // farther back so the entire handset and approach are visible.
        const zoom=s.page==='pickup'&&s.look==='rear'?.69:1
        return {...shot,zoom,value:s.page==='hold'?+(s.at*1.6).toFixed(1)+'° turn':size(s.v,shot.state)}
      }}
    }
    case 'pixel-pocket':{
      const [{scenes},{paths},mesh]=await Promise.all([
        import('./pocket.mjs'),import('./pocket-motion.mjs'),read(id)])
      const build=scenes(unpack(mesh))
      return {id,build,last:paths[0].length-1,pose(s){
        const shot=build({...s,key:s.page})
        const degrees=s.page==='hold'?s.at*3.2:shot.fold??s.at
        return {...shot,value:+degrees.toFixed(1)+(s.page==='hold'?'° turn':'° fold')}
      }}
    }
    case 'pixel-grip':{
      const [{scenes},mesh]=await Promise.all([import('./pixel.mjs'),read(id)])
      const build=scenes(unpack(mesh))
      return {id,build,pose(s){
        const {page,at,angle}=s
        const value=page==='case'?angle+'° turn':
          page==='scoop'?(at<0?'Reach':at+'° lift'):
          page==='lift'?(at<0?'Reach':at+' mm lift'):
          at<-5?'Reach':at<=0?((at+5)/5).toFixed(1)+' mm press':
          at+'° '+(page==='refit'?'left':'right')
        return {...build({...s,key:page}),value}
      }}
    }
    case 'sunglasses-shell':{
      const [{scenes},data]=await Promise.all([import('./sunglasses.mjs'),read(id)])
      const meshes=unpack(data),build=scenes(meshes)
      return {id,build,meshes,pose({page,at}){
        const value=at<0?'Reach':page==='take'?at+' mm lift':at>87?'Release':at+'° open'
        return {...build(page,at),value}
      }}
    }
    case 'sunglasses-carry':{
      const [{carryView},{prepare},{range},slide,wrap,printed]=await Promise.all([
        import('./carry-view.mjs'),import('./sunglasses-motion.mjs'),import('./sunglasses-use.mjs'),
        read('sunglasses-slide'),read('sunglasses-wrap'),read('sunglasses-e')])
      const models={slide:prepare(slide),wrap:prepare(wrap),printed:prepare(printed)}
      const build=(...args)=>carryView(models,...args)
      return {id,build,range,pose:({page,view,at})=>build(page,view,at)}
    }
    case 'dental-pods':
    case 'dental-wrap':{
      const [{handling,display},data]=await Promise.all([import('./dental-handling.mjs'),read(id)])
      const build=handling(id.slice('dental-'.length),data)
      return {id,build,pose(s){
        const pose=build(s.do,s.at)
        // The entire height matters when a lid or brush clears its case,
        // including on short landscape screens.
        return {...display(pose,pose.text),focus:{...pose.focus,aspect:1.04},value:pose.text}
      }}
    }
    case 'dental-cup':{
      const [{scenes,stroke},data]=await Promise.all([import('./dental-cup.mjs'),read(id)])
      const build=scenes(unpack(data))
      return {id,build,pose({page,at,take}){
        const {press,lift}=stroke(at)
        const value=(take??at)<0?'Reach':page==='reach'?take+' mm lift':
          at<=12?(press*1.43).toFixed(1)+' mm press':Math.round(lift)+' mm lift'
        return {...build(page,at,take),value}
      }}
    }
    default:throw Error('Unknown product review')
  }
}
