// Pair by event and useful line of sight. Cameras aren't calibrated across
// scenes. The public page and these views use the same poses and rasteriser.
const record='model/sunglasses_wrap/notes/comparison.md'
const tea='https://huggingface.co/datasets/freddie007/GigaHands/tree/0908ac4be5688d8c5c881807348e872c3e67cba9'
const footage='https://t.pimg.jp/mp4/135/821/674/1/135821674.mp4'
const tin='https://vimeo.com/823770350'

function view(label,at,name,eye,target,span,reference,frame){
  return {label,at,image:'views/'+name+'.webp',eye,target,span,reference,frame,width:480,height:338}
}

const side=[-1,-.58,.78],under=[.51,-1,-.8],angle=[-.54,-1,.78]
function captured(at,name,eye,target,span,id,step='open'){
  return view('wrap '+step,at,name,eye,target,span,'recordings/'+id+'.jpg','F'+id.split('-').at(-1))
}

function glasses(kind,step,at,name,frame,eye,target,span){
  return view(kind+' '+step,at,kind+'-'+name,eye,target,span,footage+'#t='+frame/24,'F'+frame)
}

function transition(kind,taking){
  const wrap=kind==='wrap'
  const at=taking?(wrap?-30:-11):(wrap?120:118)
  const eye=wrap?[-1,-.12,.27]:taking?[-.9,-1,.8]:[-.35,-1,.45]
  return glasses(kind,taking?'take':'return',at,taking?'approach':'withdraw',
    taking?64:450,eye,[20,12,wrap?136:83],wrap?430:374)
}

export const comparisons=[{
  record,source:tea,rights:'CC BY-NC 4.0',
  views:[
    captured(12,'catch',side,[12,-20,16],350,'036-3-007_cam1-55'),
    captured(12,'below',under,[6,-52,8],153,'036-3-030_cam1-56'),
    captured(32,'clear',under,[6,-66,16],177,'036-3-030_cam1-69'),
    captured(46,'guide',side,[10,-42,25],338,'036-3-007_cam1-75'),
    captured(75,'rise',side,[12,-10,63],381,'036-3-007_cam1-83'),
    captured(92,'end',side,[28,20,190],290,'036-3-007_cam1-83'),
    captured(100,'release',angle,[34,18,134],550,'036-3-007_cam1-120'),
    captured(28,'reach',angle,[33,-5,83],295,'036-4-007_cam1-48','take'),
    captured(60,'lift',angle,[26,-6,87],302,'036-4-007_cam1-96','take'),
    captured(100,'out',angle,[24,10,107],408,'036-4-007_cam1-109','take'),
    captured(34,'support',[-.7,-1,1.4],[5,-26,20],365,'039-3-007_cam1-84'),
    captured(46,'flank',[.47,-1,-.63],[0,-52,36],194,'041-4-007_cam1-60'),
    captured(12,'ends',[-.45,-1,1.68],[0,-20,20],341,'042-6-024_cam1-143'),
    captured(67,'hold',[-.45,-1,1.68],[6,-26,52],362,'042-6-024_cam1-150'),
    captured(74,'other',[-1,.3,.2],[0,-16,54],354,'050-3-020_cam0-26')
  ]
},{
  record,source:'https://pixta.jp/footage/135821674',rights:'PIXTA preview',
  views:['wrap','slide'].flatMap(kind=>[
    transition(kind,true),
    glasses(kind,'take',40,'pinch',72,[-1,-.33,1.13],[38,-14,68],152),
    glasses(kind,'return',60,'seat',447,[-.57,-1,1.71],[25,-9,59],248),
    transition(kind,false),
    ...(kind==='wrap'?[glasses(kind,'close',70,'press',468,[-1,-.7,.26],[0,-34,24],194)]:[])
  ])
},{
  record,source:tin,rights:'Vimeo player',
  views:[
    view('slide open',12,'engage',[-.35,-1,1.4],[15,-14,46],344,tin+'#t=11s','11 s'),
    view('slide open',45,'groove',[-.62,-1,.71],[0,9,70],174,tin+'#t=13s','13 s'),
    view('slide open',69,'shift',[-1,-.38,.29],[8,36,64],331,tin+'#t=14s','14 s'),
    view('slide open',87,'park',[-.52,-1,1.68],[0,42,44],342,tin+'#t=14s','14 s'),
    view('slide close',22,'return',[-.69,.75,.49],[14,78,61],292,tin+'#t=15s','15 s')
  ]
}]
