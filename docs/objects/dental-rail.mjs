import {standalone} from './use-video.mjs'
import {caseGuide} from './dental-duo.mjs'

export const load=standalone(import.meta.url,()=>caseGuide('rail'))
