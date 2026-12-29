// Shared inputs to the hand, clearance, section and accessory studies.
import fs from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {product,types} from '../../docs/objects/three-model.mjs'

const read=file=>unpack(JSON.parse(fs.readFileSync(new URL('../../docs/objects/'+file,import.meta.url))))
export const original=read('pixel-pocket.json'), meshes=read('pixel-three.json')
export const designs=Object.fromEntries(types.map(type=>[type,product(type,meshes,original)]))
