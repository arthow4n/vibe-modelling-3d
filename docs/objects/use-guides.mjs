// Follow the intended product route. A proposed move may have a known
// limitation. Keep its warning with the action it concerns. Comparisons,
// alternative starts and assembly trials stay in manual inspection.
import {action} from './use-sequence.mjs'

const use=(name,steps,notice='Proposed motion · Unprinted')=>({name,steps,notice})

// The pickup is always the authored right-hand approach. The separate
// reading-to-photo action has two real poses to choose from in inspection.
function withPhotoHand(guide,left,view) {
  if(!left)return guide
  const turn=guide.steps.find(s=>s.id==='hold')
  turn.view={...turn.view,...view}
  turn.title='Turn in your left hand'
  turn.cues[0][2]='Start again in a left-hand reading grip. Turn 32° for a photo. The handoff is omitted.'
  return {...guide,hand:'left'}
}

function pocketGrip(v,data) {
  const {poses,at:touch}=data[v].pull
  const pad=poses.findIndex(p=>p.pads)
  const span=v==='span'
  const view={page:'pickup',v,path:'pull'}
  const name={glide:'Glide',bow:'Bow',span:'Span'}[v]
  return use('Pixel 11 Pro XL · '+name,[
    action('pickup','Catch the grip',{...view,look:'rear'},0,[
      [touch,4.5,'Reach from the USB end with your middle finger. Keep the phone braced.'],
      [touch+(span?18:10),5,{
        bow:'Push high on the rounded rim to turn the hoop about its pin.',
        glide:'Push towards the camera. The two heels ride up the ramps as the pin slides.',
        span:'Push the sleeve towards the camera. The near feet slide in and raise the arch.'
      }[v],{look:'close'}],
      [pad,5.5,span?'Lift through the arch. Curl your fingertip down to the back of the phone.':
        'Slide through the hoop. Lift with the back of your finger, then curl the tip down.',{look:'side'}]
    ]),
    action('brace','Take the edges',{...view,look:'tips'},pad,[
      [poses.findIndex(p=>p.pads?.length===3),4.5,'Keep the screen supported. Brace the back with your index and ring fingers.'],
      [poses.length-1,4.5,'Close your thumb and little finger on the edges. Test over a cushion with a dummy phone.',{look:'rear'}]
    ]),
    action('hold','Turn for a photo',{page:'hold',v,path:'right',look:'rear'},0,[
      [20,6,'Start again in a reading grip. Turn the swivel through 32°. The model omits the change of grip and weight.']
    ])
  ],v==='glide'?'R1 archive · Rejected axle · No load':'Archive · Filament axle risk · No load')
}

function revisedGlide(){
  return use('Pixel 11 Pro XL · Glide R2',[
    action('lift','Hook from USB',{page:'lift',detail:1},0,[
      [17,5,'Brace the dummy. Slide low from USB with your middle finger. Both heels should climb together.'],
      [95,5,'Hook under the rim and lift freely. Take the edges before pulling. The hand is omitted.']
    ]),
    action('turn','Turn and return',{page:'turn'},0,[
      [32,4,'Keep supporting the dummy as you turn the swivel for a photo.'],
      [0,4,'Turn back until the free end points towards USB. Keep your fingertip clear of the joint.']
    ]),
    action('close','Fold flat',{page:'close',detail:1},95,[
      [17,4,'Support the dummy. Withdraw your finger and lower the hoop gently.'],
      [0,4,'Guide it towards USB down both ramps. Stop at a jam, a proud edge or any keeper movement.']
    ])
  ],'R2 motion study · Dummy only')
}

function retainedGlide(){
  const grip=revisedGlide()
  grip.steps.find(s=>s.id==='turn').cues[0][2]='Support the edges. Only the grip should turn. Stop if a screw turns or a seam opens.'
  return use('Pixel 11 Pro XL · Glide R3',[
    action('remove','Remove the case',{page:'remove'},0,[
      [50,4,'Support the folded case screen up. Undo a long corner screw with a hand PH1. Leave all six rear screws in place.',{detail:1}],
      [200,7,'Remove the other three front screws diagonally. Set them aside where they cannot roll away.'],
      [245,3,'Lift the screen rim straight up without flexing the case.'],
      [300,3,'Set the rim aside. Support the dummy from below before moving it.'],
      [350,4,'Lift the dummy clear of the rails and camera opening. Stop if anything catches.'],
      [400,3,'Set the dummy down. The green shield should hold the grip, rest and four corner nuts in the back.'],
      [500,5,'Turn the empty back over low above padding. Stop if anything falls out, lifts or binds. A loose corner nut can tick inside its slot.']
    ]),
    action('refit','Refit the dummy',{page:'refit'},0,[
      [100,4,'Turn the back inside up. Check that the shield is flat and the screw tips are recessed.'],
      [150,3,'Line up the dummy and its camera island. Keep the screen facing you.'],
      [200,3,'Lower the dummy straight into the tray. Check the edges and keys.'],
      [255,3,'Line up the USB openings with the screw recesses facing out.'],
      [300,3,'Rest the rim flat. Never pull it into place with the screws.'],
      [500,9,'Centre the four nuts if needed. Start all long screws by hand, alternating corners. Snug evenly and check the joint.']
    ]),
    ...grip.steps
  ],'R3 · Unprinted · Dummy only')
}

function broadPlate(last) {
  const pick={page:'pickup'}
  return use('Pixel 11 Pro XL · Broad plate',[
    action('pickup','Find the plate',pick,0,[
      [6,4,'Reach from the USB end. The middle finger meets the green plate beside the folded ring.'],
      [14,4,'Press as you slide in. The plate rocks on its support and lifts the ring.',{side:1}]
    ]),
    action('hook','Hook the ring',{...pick,side:1},14,[
      [last,5.5,'Keep sliding. The back of the finger takes over from the plate and lifts the ring.']
    ]),
    action('hold','Turn for a photo',{page:'hold'},0,[
      [10,5,'Start again in a reading grip. The ring turns with your middle finger as you change to a photo grip.']
    ]),
    action('fold','Fold it flat',{page:'case',angle:180},95,[
      [0,4.5,'With your finger out and the free end facing USB, press the ring level with its carrier.']
    ])
  ])
}

function detachable() {
  return use('Pixel 11 Pro XL · Detachable ring',[
    action('scoop','Raise the loop',{page:'scoop'},-15,[
      [0,4,'Support the screen on your palm. Catch the overhanging loop at the USB end.',{detail:1}],
      [88,4,'Roll your fingertip up with the loop until the finger opening is clear.']
    ]),
    action('swivel','Turn the ring',{page:'case',at:1},0,[
      [90,4,'Turn the raised loop and its centre. The release dial stays still.'],
      [0,3.5,'Turn back to line up the grip before removing it.']
    ],'angle'),
    action('remove','Unlock the grip',{page:'remove'},-25,[
      [0,4,'Keep supporting the phone across the screen. Press the notch in towards the phone.'],
      [40,4,'Sweep right to the open padlock. Let go of the dial before lifting.']
    ]),
    action('lift','Lift the grip off',{page:'lift'},-36,[
      [0,3.5,'Hook a finger through the upright loop.'],
      [18,3.5,'Lift straight out. The socket stays in the case.']
    ]),
    action('refit','Lock it back in',{page:'refit'},-25,[
      [0,4,'Start with the grip aligned over the socket at the open padlock. Press in.'],
      [40,4,'Sweep left to the closed padlock. Release and check the tabs with a gentle pull.']
    ])
  ],'Retired for bulk · Posed hands')
}

function carry(page,range) {
  const slide=page==='slide'
  const move=(id,title,cues)=>action(id,title,{page,view:id},range(page,id).start,cues)
  return use('Sunglasses · '+(slide?'Sliding roof':'Wraparound'),[
    move('open',slide?'Slide the roof back':'Peel the front open',slide?[
      [45,4,'Cradle the base in your left hand. Push the far slope of the near groove with your right thumb.'],
      [64,3,'Leave 89.4 mm clear behind the case. Pause with the roof 72 mm open.'],
      [75,3,'Keep the case level. Lift your thumb clear and move it back to the exposed edge. Check that the roof stays put.'],
      [100,4,'Push the edge away until the runners reach their stops. Lift off without pressing down.']
    ]:[
      [32,4,'Hold the case off the table. Hook your right thumb under the bar and pull it past the button.'],
      [46,3,'Keep your thumb underneath. Guide the side of the loop with your index finger.'],
      [67,3,'Steady the bar as the roof starts to turn. Check that the shallow lip gives enough grip.'],
      [100,4,'Let your index finger clear first. Follow the bar up with your thumb. Check that the cover stays up on its own.']
    ]),
    move('take','Lift out the glasses',[
      [0,2,slide?'Release the edge. Bring your open hand towards the upper rim.':
        'Leave the loop upright. Lift your fingers over the shield and reach towards the rim.'],
      [40,1.5,'Hold the base level. Pinch the upper rim near the bridge, clear of the lenses.'],
      [100,3.5,'Lift straight up until both folded arms clear the sides.']
    ]),
    move('return','Put the glasses back',[
      [60,4,'Lower the frame with the folded arms at the back. Let the rims rest on the lining.'],
      [100,1.5,'Release the rim. Check that the arms sit below the lip.'],
      [range(page,'return').end,1.5,slide?'Open your fingers and reach across to the far edge.':
        'Lift your fingers clear of the upright shield before reaching for the loop.']
    ]),
    move('close',slide?'Slide the roof shut':'Fasten the loop',slide?[
      [60,3.5,'Push the far edge towards you with your middle finger. Keep the pressure level.'],
      [100,3,'Check both tips return. Downward pressure on the overhang can jam the runners.']
    ]:[
      [42,4,'Guide the bar with your index pad. Fold the wide panel forward until it meets the cradle.'],
      [100,4.5,'Press the bar in with your index finger. Check that the loop surrounds both ears of the button.']
    ])
  ])
}

function twoThumb() {
  return use('Sunglasses · Two-thumb latch',[
    action('open','Open the lid',{page:'open'},-26,[
      [0,4,'Cup the base. Place your left thumb on the lower tab and your right thumb on the upper one.'],
      [39,4,'Hold the lower tab down. Lift the upper tab with your right thumb. The springs stay rigid in this view.'],
      [87,4,'Steady the lid with your index finger and guide it to the upright stops.'],
      [117,3,'Let go of the lid. Keep supporting the base.']
    ]),
    action('take','Take the frame',{page:'take'},-42,[
      [0,4,'Reach over the open case and pinch the upper rim near the bridge.'],
      [68,4,'Lift the frame level until its folded arms clear the sides.']
    ])
  ])
}

function pods(brush) {
  const lid=brush?'tall':'short',item=brush?'brush':'paste'
  const turn=action(lid,'Unscrew the '+lid+' lid',{page:'pods',do:lid},-25,[
    [0,4,brush?'Hold the narrow base. Without its lid the brush case can slide off the short pod.':
      'Keep the brush covered. Hold the narrow base and take the ribbed end of the short lid.'],
    [60,3.5,'Turn counterclockwise as seen from above. Stop after a short stroke.'],
    [560,9,'Relax your fingers and reach back between strokes. Six turns of 60° free the thread.'],
    [660,3.5,'Lift the lid straight up. Keep hold of the base.']
  ])
  if(!brush)turn.notice='Part inspection only · The short-lid regrip fails the shoulder check'
  return use('Screw-top pods · '+(brush?'Toothbrush':'Toothpaste'),[
    turn,
    action(item,brush?'Take the brush':'Take the tube',{page:'pods',do:item},-40,[
      [0,4,brush?'With the tall lid set aside, brace the narrow base and grip the handle above the switch.':
        'Pinch the tube just below the flat seal. Leave the cap shut.'],
      [124,4,brush?'Lift straight up with the brush head attached. The short lid stays on.':
        'Lift the tube straight out. Keep the tall case upright.']
    ])
  ])
}

function frontOpening() {
  const move=(id,title,cues,start=-20)=>action(id,title,{page:'wrap',do:id},start,cues)
  return use('Toothbrush case · Front opening',[
    move('band','Slide the band off',[
      [3,4,'Hold both halves below the band. Push under the wide edge to pass the bumps.'],
      [138,4,'Slide the band off the tall end. Its stretch is assumed here.']
    ],-25),
    move('front','Lift off the front',[
      [0,4,'Tip the back into your hand. Keep the loose heel supported and take the front by its tall end.'],
      [63,4,'Pull straight towards you, clear of the rim. Keep the back tipped so the tube stays in.']
    ]),
    move('tip','Tip the cap forward',[
      [0,3,'Reach for the closed cap with one finger.'],
      [6,3.5,'Draw the cap forward a little. Leave the flat seal between the fins.']
    ]),
    move('paste','Take the tube',[
      [17,4,'Change to a pinch on the sides of the cap. Lift the seal just clear of the fins.'],
      [77,3,'Draw the tube forward, keeping it tipped.']
    ]),
    move('brush','Free the brush',[
      [25,4.5,'With the tube out, grip above the switch. Lift slightly and tip the head forward.'],
      [53,3.5,'Raise the handle out of its socket. Keep the heel in your palm.'],
      [113,3,'Pull the brush forward under the upper edge.']
    ])
  ])
}

function lookout(){
  const path=(page,title,cues)=>({...action(page,title,{page,look:'side'},0,cues),scale:100})
  return use('Lookout · Rigid tail',[
    path('lift','Lift and settle',[
      [8,2.1,'Brace the shoulders. Pinch the sides of the brush and ease it away from the back.'],
      [28,2.4,'Rock it up and back. Stop at the rear seat. The rigid tip cannot flick on its own.'],
      [0,2.8,'Guide the brush back towards the ears. Keep the four paws down.']
    ]),
    path('remove','Lift the tail free',[
      [1,2.7,'Rock up to 12°, just short of halfway. Keep the same grip and hold that angle.'],
      [2,3.8,'Lift up and back, 21° from vertical. Keep hold of both parts. If it catches, return to 12°.']
    ]),
    path('refit','Slide it back in',[
      [1,3.8,'Point the tip towards the ears. Slide down and forwards at the same angle. Do not force it.'],
      [2,2.8,'Rock towards the head until it rests. Pick up the squirrel by its body.',{look:'portrait'}]
    ])
  ],'Unprinted PETG · Slow demonstration')
}

function tail() {
  // Removal and refitting each follow a four-leg path, with 100 slider
  // increments per leg. Only the free swing is measured in whole degrees.
  const path=(page,title,cues)=>({...action(page,title,{page},0,cues),scale:100})
  const post={detail:1}
  return use('Squirrel · Removable tail',[
    action('swing','Swing the tail',{page:'swing'},0,[
      [-40,3,'Brace the body below the shoulders. Turn the tail gently to the squirrel’s right.'],
      [40,4,'Swing to the left until the lug meets the end of the track. Stop there.'],
      [0,2.5,'Turn back to centre. Pick the squirrel up by the body.']
    ]),
    path('remove','Take the tail off',[
      [1,3.5,'Looking from above, turn counterclockwise to the squirrel’s left stop.'],
      [2,3.5,'Hold the tail at the stop. Lift 2.6 mm to clear the end of the track.',post],
      [3,4,'Keep the gap open. Turn another 50° counterclockwise to line the slot up with the lug.'],
      [4,3.5,'Lift straight up. Keep hold of both pieces until the tail clears the post.']
    ]),
    path('refit','Put the tail back',[
      [1,4,'Point the curl to the squirrel’s left. Lower the wide slot over the lug. Leave a 2.6 mm gap.'],
      [2,4,'Keep the gap open and turn clockwise about 54° until the tail starts to drop.'],
      [3,3,'Let the tail settle onto the flat seat.',post],
      [4,4,'Turn back to centre. Check the catch with a gentle lift over a soft surface.']
    ])
  ],'Archive · Declined before printing')
}

function stand(brush) {
  return use('Travel stand · '+(brush?'Toothbrush':'Toothpaste'),[
    action('open','Release the cover',{page:'open'},-20,[
      [0,3.5,'Brace the short cup with one hand and take the cover in the other.'],
      [12,3.5,'Press the ridged button in with your thumb. Pulling early can jam the latch.'],
      [36,3.5,'Hold the button in as you lift the cover past the latch.'],
      [100,4.5,'Keep lifting straight past the bristles. Both items stay upright in the cup.']
    ]),
    action(brush?'brush':'paste',brush?'Take the brush':'Take the tube',{page:'reach',at:brush?1:2},-40,[
      [0,4,brush?'Stand the cup on the counter. Take the handle above its switch.':
        'Steady the cup with one hand. Grasp the tube just below the sealed end.'],
      [125,4,brush?'Lift the brush straight up through the sleeve. Brace the cup if it starts to move.':
        'Lift until the cap clears the flexible tabs. Keep the tube closed.']
    ],'take')
  ])
}

// Select the actual product, then the intended outcome. Retrieving the
// brush and retrieving the paste start with separate, fully loaded cases.
export function guides(source,page,params,options=params) {
  const left=options?.get('hand')==='left'
  switch(source.id){
    case 'pixel-harbour':
    case 'pixel-key':
    case 'pixel-roll':
    case 'pixel-bridge':
    case 'pixel-arc':return [source.guide]
    case 'flick':return [source.guide]
    case 'lookout-flex':return [source.guide]
    case 'lookout':return [lookout()]
    case 'squirrel':return [tail()]
    case 'glide-r3':return [retainedGlide()]
    case 'glide-r2':return [revisedGlide()]
    case 'pixel-three':return [withPhotoHand(pocketGrip(params.get('v'),source.data),
      left||page==='hold'&&params.get('path')==='left',{path:'left'})]
    case 'pixel-pocket':return [withPhotoHand(broadPlate(source.last),
      left||page==='hold'&&params.get('variant')==='1',{variant:1})]
    case 'pixel-grip':return [detachable()]
    case 'sunglasses-carry':return page==='printed'?[]:[carry(page,source.range)]
    case 'sunglasses-shell':return [twoThumb()]
    case 'dental-pods':return [pods(true),pods(false)]
    case 'dental-wrap':return [frontOpening()]
    case 'dental-cup':return [stand(true),stand(false)]
    default:throw Error('Missing product walkthrough')
  }
}
