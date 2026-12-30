// Feed the same hand and the same motion solver the installed Bridge surfaces.
import fs from 'node:fs'
import {pickup} from '../pixel_arc/engage.mjs'
import {arc} from '../../docs/objects/pixel-arc.mjs'

export const data=JSON.parse(fs.readFileSync(new URL('../../docs/objects/pixel-bridge.json',import.meta.url)))
export const review={...arc(data),id:'pixel-bridge'}
export const {entries,distance,digit,lane,recover,path,above,first,load}=pickup(data,review)
