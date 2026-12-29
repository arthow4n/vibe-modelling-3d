// Use the review's own rasteriser and the checked scene. No replacement
// pose or promotional rendering for the observation sheet.
import {raster} from '../../docs/objects/orbit.mjs'

export function snapshot(parts,{eye,target,span,width=640,height=420}){
  if(!(eye.length===3&&target.length===3&&[...eye,...target,span].every(Number.isFinite)&&
       Math.hypot(...eye.slice(0,2))>0&&span>0&&
       [width,height].every(x=>Number.isInteger(x)&&x>0)))
    throw Error('Specify the comparison camera and span in mm')
  const pixels=raster(parts,width,height,eye,{target,span})
  for(let i=0;i<pixels.length;i+=4)if(!pixels[i+3])pixels.set([240,239,233,255],i)
  return {width,height,rgba:Buffer.from(pixels).toString('base64')}
}
