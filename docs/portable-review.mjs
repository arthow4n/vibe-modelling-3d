// Published copies of existing self-contained assembly reviews use the
// same video settings and frame composition as new CAD exports. Leave the
// revision, timeline, embedded meshes and live renderer untouched.
function withVideo(page) {
  if(!page.includes('id="assembly-movie"')||page.includes('id="canvasOnly"'))return page
  function patch(before,after){
    if(!page.includes(before))throw Error('Unknown assembly video template: '+before)
    page=page.replace(before,()=>after)
  }
  patch("Save the full walkthrough with directions and fit warnings. Your browser makes a silent MP4 on this device.</p>",
    `Save the full walkthrough as a silent MP4 on this device.</p>
    <label><input type="checkbox" id="canvasOnly"> 3D view only (no captions or fit warnings)</label>`)
  patch("Number(speed.value)>2?",
    `!$('canvasOnly').checked&&Number(speed.value)>2?`)
  patch("settings:formats[layout.value]",
    `canvasOnly:$('canvasOnly').checked,settings:formats[layout.value]`)
  patch("speed.onchange=layout.onchange=details;",
    `$('canvasOnly').onchange=speed.onchange=layout.onchange=details;`)
  patch("first,settings,rate}",
    `first,settings,rate,canvasOnly}`)
  patch("w=portrait?360:366;h=portrait?398:316;",
    `w=canvasOnly?settings.width/2:portrait?360:366;
  h=canvasOnly?settings.height/2:portrait?398:316;`)
  patch("moviePage(output,portrait,plan,depth)",
    `moviePage(output,portrait,plan,depth,canvasOnly)`)
  patch("height=output.height/2,top=44;",
    `height=output.height/2,top=canvasOnly?0:44;`)
  patch("    const info=walkthroughLabels(plan,shot);",
    `    if(canvasOnly){
      drawWalkthrough(shot,depth,guide);
      page.fillStyle=wash;page.fillRect(0,0,w,h);
      page.drawImage(gl.canvas,0,0,w,h);
      return;
    }
    const info=walkthroughLabels(plan,shot);`)
  patch("if(shot.layers!==layers){paint(shot);layers=shot.layers}",
    `if(shot.layers!==layers){paint(shot);layers=shot.layers}
    if(canvasOnly)return;`)
  patch("moviePage(output,portrait,plan,Math.max(1,len(sub(hi,lo)))*4)",
    `moviePage(output,portrait,plan,Math.max(1,len(sub(hi,lo)))*4,canvasOnly)`)
  return page
}

// Keep each revision's timeline (including its original kit layout),
// mesh renderer and movie worker. Share the camera and routing code with
// new exports. Only the two known assembly templates have these boundaries.
function withPlayer(page,read){
  if(!page.includes('id="assembly-player"')||!page.includes('function assemblyPlayer()')||
     page.includes('id="tourFree"'))return page
  const template=read('cad_inspection/review.html')
  const player=read('cad_inspection/walkthrough.js')
  function section(text,from,to){
    const start=text.indexOf(from),end=text.indexOf(to,start)
    if(start<0||end<=start)throw Error('Unknown portable player section '+from)
    return text.slice(start,end)
  }
  function upgrade(from,to,newStart=from){
    page=page.replace(section(page,from,to),()=>section(template,newStart,to))
  }
  upgrade('<button id="tourStage"','<div id="lens"')
  upgrade('<span id="tourName"','<div id="tourPanel"')
  upgrade('function orbit(','\n</script>','function moveCamera(')
  upgrade('function openView()', 'async function start()')
  const start=player.indexOf('function freeShot(')
  if(start<0)throw Error('Missing frame controls in walkthrough.js')
  page=page.replace(section(page,'// Render a dissolving unit','\n</script>'),()=>player.slice(start))
  return page.replace('</style>',()=>section(template,'/* Frame controls */','/* End frame controls */')+'</style>')
}

// Archived, revisioned HTML files remain byte-for-byte intact in Git.
// The Pages build and the local chat reader both prepare the displayed copy.
// Like new exports it must keep working after Save As, without a network.
export function withSketch(page,read) {
  if (!page.includes('id="canvas"') ||
      !page.includes('<script type="application/json" id="data">')) return page
  page=withPlayer(withVideo(page),read)
  const files=read('docs/sketch/portable.txt').trim().split(/\r?\n/)
  const selection=read('docs/sketch/selection.js')
  const script=files.map(name=>read('docs/sketch/'+name)).join('\n')
    .replace(/^import \{[^}]+\} from '\.\/[\w-]+\.mjs'$/gm,'')
  if (/<\/script/i.test(script+selection) || /^import\b/m.test(script)) throw Error('Cannot inline the sketch editor')
  const editor='<script type="module" id="sketch-editor">\n'+script+'\n</script>'
  // Some releases already embedded an earlier editor. Upgrade those copies
  // too, so both a downloaded page and the chat reader use the same adapter.
  if (page.includes('id="sketch-editor"'))
    return page.replace(/<script type="module" id="sketch-editor">[\s\S]*?<\/script>/,()=>editor)

  // Expose the pure half of the existing picker with its own frozen inputs.
  // Limit this compatibility shim to the known archived viewer.
  const signature='\nfunction pick(x,y){'
  const start=page.indexOf(signature)
  const end=page.indexOf('\n  if(hit){',start)
  const copy=page.indexOf("\n$('copy').onclick=async",end)
  if (start<0 || end<0 || copy<0 || !page.slice(start,end).includes('depth=z;hit={name,point};') || !page.includes('</body>'))
    throw Error('Unknown portable review. Regenerate it with --review.')
  const inputs='{w,h,pan,scale,axes,center,items,hidden,clip}'
  return (page.slice(0,start)+'\nfunction surfaceAt('+inputs+',x,y){'+page.slice(start+signature.length,end)+
    '\n  return hit\n}\n'+selection+page.slice(copy))
    .replace('evidence();marks=[];', 'evidence();setMeasuring(false);marks=[];')
    .replace('Click a surface to mark a point.', 'Choose Mark / measure to select points.')
    .replace('>Measure</button>', '>Mark / measure</button>')
    .replace("drawing?'3D model':'Drawing'", "drawing?'3D model':'Sheet'")
    .replace('</body>',()=>editor+'\n</body>')
}

// Keep the six pre-study reviews and their private controls frozen. As for
// the sketch editor, augment only the Pages and local reader copies. All
// navigation and inspection still go through their original URL handlers.
export const playback={
  'pixel-three':['bow','glide','span'].flatMap(v=>['#case&v='+v,'#case&v='+v+'&hand=left']),
  'pixel-pocket':['#case','#case&hand=left'],
  'pixel-grip':['#scoop'],
  'dental-cup':['#open&goal=brush','#open&goal=paste'],
  'dental-packing':['#pods&goal=brush','#pods&goal=paste','#wrap'],
  'sunglasses-shell':['#open']
}
export function withUse(page,file){
  const name=file.split('/').pop().replace(/\.html$/,'')
  if(!Object.hasOwn(playback,name))return page
  // Keep the original three-way hand study and controls reproducible.
  // Retire its print recommendation on the public and local-reader copies.
  if(name==='pixel-three'&&!page.includes('id="useTools"')){
    const archived=[...page.matchAll(/href="([^"]+\/pixel_three\/(glide_trial|compare)\.step)"/g)]
      .map(([,url,id])=>'<a href="'+url+'">'+id+'.step</a>').join(' · ')
    page=page.replace('No print reports','Archive · Filament axle risk')
      .replace('and print all three on one PETG plate.', 'and compare the old filament hinges.')
      .replace('Print files ↓','File archive ↓')
      .replace('Rigid PETG trials · QIDI Q2C estimates','Original PETG trials')
      .replace('<div class="copy">','<div class="copy"><p class="note">Archive · Keep unloaded. <a href="glide-r3.html">Glide R3 removable case</a> · <a href="glide-r2.html">R2 steel pin</a></p>')
      .replace(/<p>Can you catch the folded grip[^]*?<\/p>/,
        '<p><a href="glide-r2.html"><strong>Open Glide R2 with its captive steel pin</strong></a>. This comparison shows the rejected Glide axle. Bow and Span use filament too. Keep all three unloaded.</p>')
      .replace(/<h2>Choose a trial<\/h2>[^]*?(?=<p>Play the rigid trials for )/,
        '<h2>Archive · Keep unloaded</h2><p>The owner rejected the filament axle on the printed Glide. The two other filament joints are untested. Use the <a href="glide-r2.html#print">R2 files and dummy test</a>.</p>'+
        '<details><summary>Identify the old parts · Do not reprint</summary><p>'+archived+'</p></details>')
      .replace('Play the rigid trials for','Historical rigid trials for')
      .replace('Use a weighted dummy over padding. Stop if a pin drifts, a rail cracks or a corner lifts. No suspension or impact rating.',
        'These files document the old print. Keep phones out of the samples.')
    if(!page.includes('glide-r2.html#print')||page.includes('Choose a trial')||!archived.includes('glide_trial.step'))
      throw Error('Check the archived Glide warning and file links')
  }
  // Keep the fingerprinted originals intact. Remove only the redundant
  // download beside the STEP for that same job in the displayed copy.
  page=page.replace(/(<a href="([^"]+)\.step"[^>]*>[^<]+<\/a>)\s*<a href="\2\.stl"[^>]*>STL(?: ↓)?<\/a>/g,'$1')
  if(page.includes('id="useTools"'))return page
  const script='<script type="module" src="../objects/'
  if(!page.includes(script)||!page.includes('class="guide"'))throw Error('Missing product controls for '+name)
  return page.replace("connect-src 'self';","connect-src 'self'; worker-src 'self'; media-src blob:;")
    .replace('</head>','<link rel="stylesheet" href="../objects/use.css">\n</head>')
    .replace(script,script+'use-legacy.mjs"></script>\n'+script)
    .replace('<div class="guide">','$&\n    <div id="useTools" hidden></div>')
}
