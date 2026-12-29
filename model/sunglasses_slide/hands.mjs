// Fast feedback on one design. The publication check runs both and
// replays every arm in the native model. See examples/fit/motion.md.
import {study} from '../../examples/fit/scene.mjs'
import {exercise,review} from './action.mjs'

const {action,finish}=study(review.step)
exercise(action,process.argv.length>2?process.argv.slice(2):undefined)
console.log(finish().results)
