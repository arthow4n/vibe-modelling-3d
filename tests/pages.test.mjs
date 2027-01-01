import test from 'node:test'
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {dirname, join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {withSketch,withUse,playback} from '../docs/portable-review.mjs'
import {checkPlayback,inputs,modules} from '../docs/interaction-proof.mjs'
import {guideRoutes,inputFiles,output,receipt,changedRoutes,checkReport} from '../docs/guide-proof.mjs'
import {compare} from '../examples/fit/review.mjs'

test('published reviews keep their STEP links and drop obsolete mesh downloads',()=>{
  const folder=new URL('../docs/reviews/',import.meta.url)
  const links=page=>[...page.matchAll(/href="([^"]+\.step)"/gi)].map(match=>match[1])
  for(const name of readdirSync(folder).filter(name=>name.endsWith('.html'))){
    const original=readFileSync(new URL(name,folder),'utf8')
    const page=withUse(original,'docs/reviews/'+name)
    assert.deepEqual(links(page),links(original),name)
    assert.doesNotMatch(page,/href="[^"]+\.stl"/i,name)
  }
})

test('the published copy of an archived review has one offline editor and the same scene data',()=>{
  const read=file=>readFileSync(new URL('../'+file,import.meta.url),'utf8')
  const source=read('docs/reviews/hinge-release.html')
  const page=withSketch(source,read)
  const data=s=>s.split('id="data">')[1].split('</script>')[0]
  assert.equal(data(page),data(source))
  assert.match(page,/function surfaceAt\(/)
  assert.ok(page.includes(read('docs/sketch/selection.js')))
  assert.match(page,/>Mark \/ measure<\/button>/)
  assert.match(page,/function portableCapture\(/)
  assert.doesNotMatch(page,/\nimport |<script src=/)
  assert.equal(withSketch(page,read),page)
  assert.equal(withSketch(read('docs/reviews/pixel-grip.html'),read),read('docs/reviews/pixel-grip.html'))
})

test('archived assemblies get the same video compositor as new portable reviews',()=>{
  const read=file=>readFileSync(new URL('../'+file,import.meta.url),'utf8')
  const compositor=s=>s.slice(s.indexOf('function moviePage('),s.indexOf('async function exportAssembly('))
  for(const name of ['connector-439eedb43b73','squirrel-f158b69e4f67']){
    const source=read('docs/reviews/'+name+'.html')
    const page=withSketch(source,read)
    assert.equal(compositor(page),compositor(read('cad_inspection/assembly_movie.js')))
    assert.match(page,/canvasOnly:\$\('canvasOnly'\).checked,settings:/)
    assert.match(page,/id="canvasOnly"> 3D view only/)
    assert.equal(withSketch(page,read),page)
  }
})

test('both generations of portable guide share the live player and editor without changing their timeline',()=>{
  const read=file=>readFileSync(new URL('../'+file,import.meta.url),'utf8')
  const timeline=page=>page.slice(page.indexOf('function assembleTimeline('),page.indexOf('// Render a dissolving unit'))
  const data=page=>page.split('id="data">')[1].split('</script>')[0]
  for(const name of ['pixel-assembly-e30c66c42c28','pixel-glide-23c9e596ca3b','squirrel-f158b69e4f67']){
    const source=read('docs/reviews/'+name+'.html')
    const page=withSketch(source,read)
    assert.equal(data(page),data(source))
    assert.ok(page.includes(timeline(source)))
    assert.ok(page.includes(read('cad_inspection/walkthrough.js').split('function assemblyPlayer(){')[1].trim()))
    assert.equal(page.match(/function imageButton\(/g).length,1)
    assert.equal(page.match(/id="tourFree"/g).length,1)
    assert.equal(page.match(/id="sketch-editor"/g).length,1)
    assert.doesNotMatch(page,/\nimport |<script src=/)
    assert.equal(withSketch(page,read),page)
  }
})

test('older use guides keep the manual controls and require fresh comparisons',()=>{
  const read=file=>readFileSync(new URL('../'+file,import.meta.url),'utf8')
  const report=JSON.parse(read('docs/guide-playback.json'))
  const index=new Map(Object.entries(report.blobs))
  for(const name of Object.keys(playback)){
    const file='docs/reviews/'+name+'.html'
    const original=read(file),page=withUse(original,file)
    assert.equal(withUse(page,file),page)
    assert.match(page,/worker-src 'self'; media-src blob:/)
    assert.equal(page.match(/id="useTools"/g).length,1)
    assert.equal(page.match(/use-legacy\.mjs/g).length,1)
    const files=modules(file,read)
    checkPlayback(name,files,index,report)
    for(const f of [file,'docs/objects/use-guides.mjs','docs/objects/use-model.mjs',
      'docs/objects/use-video.mjs','docs/objects/use-movie.mjs','docs/objects/mp4.mjs',
      'docs/objects/pixel-pocket.json']){
      const changed=new Map(index).set(f,'changed')
      assert.throws(()=>checkPlayback(name,files,changed,report),/Stale guide comparison/)
    }
    const partial=structuredClone(report)
    delete partial.coverage[name+playback[name].at(-1)+'&play=use']
    assert.throws(()=>checkPlayback(name,files,index,partial),/Missing guide comparison/)
  }
  const file='docs/reviews/sink-kit.html'
  assert.equal(withUse(read(file),file),read(file))
})

test('only routes using the changed playback input need another browser comparison',()=>{
  const read=file=>readFileSync(new URL('../'+file,import.meta.url),'utf8')
  const routes=guideRoutes(read),report=JSON.parse(read(output))
  const {blobs,browser,coverage}=report
  assert.equal(routes.length,15)
  assert.equal(Object.values(coverage).reduce((n,c)=>n+c.poses,0),4357)
  assert.deepEqual(changedRoutes(routes,report,browser,blobs),[])
  const changed='0'.repeat(40)
  const affected=file=>changedRoutes(routes,report,browser,{...blobs,[file]:changed}).map(r=>r.key)
  const keys=(...names)=>routes.filter(r=>names.includes(r.key.split('#')[0])).map(r=>r.key)
  assert.deepEqual(affected('docs/objects/dental-wrap.json'),['dental-packing#wrap&play=use'])
  assert.deepEqual(affected('docs/objects/dental-pods.json'),
    ['dental-packing#pods&goal=brush&play=use','dental-packing#pods&goal=paste&play=use'])
  assert.deepEqual(affected('docs/objects/pixel-pocket.json'),keys('pixel-three','pixel-pocket'))
  assert.deepEqual(affected('docs/objects/three-reaches.json'),keys('pixel-three'))
  assert.deepEqual(affected('docs/objects/pixel.mjs'),keys('pixel-three','pixel-pocket','pixel-grip'))
  for(const file of ['docs/reviews/sunglasses-shell.html','docs/objects/sunglasses.css',
    'docs/images/sunglasses/inside.webp'])
    assert.deepEqual(affected(file),keys('sunglasses-shell'))
  for(const file of ['examples/fit/check-guides.mjs','examples/fit/controls.mjs','cad_inspection/read-sketch.mjs',
    'docs/guide-proof.mjs','docs/portable-review.mjs','docs/objects/use-guides.mjs','docs/objects/orbit.mjs',
    'docs/objects/use-movie.mjs','docs/objects/mp4.mjs','docs/objects/use.css','docs/sketch/ink.mjs'])
    assert.deepEqual(affected(file),Object.keys(coverage),file)
  for(const version of [{chromium:'1.2.3.4'},{playwright:'1.2.3'},{node:'v1.2.3'}])
    assert.deepEqual(changedRoutes(routes,report,{...browser,...version},blobs),routes)
  // A new transitive import changes one route's graph even if the global
  // list already contained the file. The old receipt must fail closed.
  const edited=guideRoutes(file=>read(file)+(file==='docs/objects/shades.mjs'?"\nimport './pixel.mjs'":''))
  assert.deepEqual(inputFiles(edited),inputFiles(routes))
  assert.throws(()=>changedRoutes(edited,report,browser,blobs),/inconsistent receipt for sunglasses-shell/)
})

test('a valid-looking hash or changed pose count cannot replace a painted route',()=>{
  const read=file=>readFileSync(new URL('../'+file,import.meta.url),'utf8')
  const routes=guideRoutes(read),report=JSON.parse(read(output)),[first,second]=routes
  const {blobs,browser}=report
  function reject(edit){
    const bad=structuredClone(report)
    edit(bad)
    assert.throws(()=>changedRoutes(routes,bad,browser,blobs))
    assert.throws(()=>checkReport(routes,bad,new Map(Object.entries(blobs))))
  }
  reject(r=>delete r.coverage)
  reject(r=>r.extra=true)
  reject(r=>r.browser.extra=true)
  reject(r=>delete r.coverage[first.key])
  reject(r=>delete r.coverage[first.key].receipt)
  reject(r=>r.coverage.extra=r.coverage[first.key])
  reject(r=>r.coverage[first.key]=r.coverage[second.key])
  reject(r=>r.browser.settings.viewport.width--)
  reject(r=>delete r.browser.playwright)
  reject(r=>delete r.blobs['docs/objects/three-reaches.json'])
  reject(r=>r.blobs['docs/objects/pixel-pocket.json']='a'.repeat(40))
  // Even a freshly recalculated receipt cannot bless different frozen poses.
  for(const change of [{poses:2},{digest:'b'.repeat(64)}]){
    reject(r=>r.coverage[first.key]=receipt(first,browser,blobs,{...r.coverage[first.key],...change}))
  }
})

test('a standalone scene keeps its dependencies local and preserves the export graph',()=>{
  const read=file=>readFileSync(new URL('../'+file,import.meta.url),'utf8')
  const report=JSON.parse(read('docs/checks/sunglasses-carry.json'))
  const extra=new Map([
    ['docs/objects/study.mjs',`import {standalone} from './use-video.mjs'
      import {build} from './study-pose.mjs'
      export const load=standalone(import.meta.url,build)`],
    ['docs/objects/study-pose.mjs',"export {harbour as build} from './pixel-harbour.mjs'"]
  ])
  const withStudy=file=>extra.get(file)??read(file)
  const study=modules('docs/objects/study.mjs',withStudy)
  assert.ok(study.has('docs/objects/study-pose.mjs'))
  assert.ok(study.has('docs/objects/mp4.mjs'))
  assert.ok(!study.has('docs/objects/use-model.mjs'))
  assert.throws(()=>modules('docs/objects/study.mjs',file=>
    file==='docs/objects/study-pose.mjs'?"import './unresolved.mjs'":withStudy(file)),/unresolved.mjs/)
  const before=inputs(report,read)
  assert.deepEqual(inputs(report,withStudy),before)
  assert.deepEqual(inputs(report,withStudy,{sparse:true}).filter(f=>!report.blobs[f]),[])
  for(const name of ['use-movie','use-video','mp4','lookout-flex','sunglasses-motion','myohand','orbit']){
    const file='docs/objects/'+name+'.mjs'
    assert.ok(before.includes(file),file)
    assert.throws(()=>inputs(report,f=>{if(f===file)throw Error('Missing '+f);return read(f)}),/Missing/)
  }
})

const builder = fileURLToPath(new URL('../docs/build-index.mjs', import.meta.url))

test('a visual reference needs a paired observation at a specific frame',()=>{
  const row='| F24 ![Recorded](reach.jpg) | ![Model](reach.webp) |'
  const note='[Original](https://example.org/clip) CC BY 4.0\n'+row
  const group={record:'model/bracket/reach.md',source:'https://example.org/clip',rights:'CC BY 4.0',
    views:[{image:'reach.webp',reference:'reach.jpg',frame:'F24'}]}
  assert.equal(compare(group,()=>note).size,3)
  for(const s of ['F24','reach.jpg','reach.webp','CC BY 4.0','https://example.org/clip'])
    assert.throws(()=>compare(group,()=>note.replace(s,'')),/Pair|rights/)
  assert.throws(()=>compare(group,()=>note.replace(' | !',' |\n!')),/Pair/)
})
const url = 'https://arthow4n.github.io/vibe-modelling-3d/reviews/bracket.html'
const catalog = `# Workshop

## On the bench

**Folding shelf bracket.** The brace supports the shelf.
[Fold the shelf](${url}#view=fold) · [Print files](model/bracket/README.md)

### Open 3D reviews from a link

| [Shelf bracket](${url}) | CAD only | Watch the brace clear the wall. | [Open](docs/images/open.png) · [Moving brace](docs/images/side.png#view=fold) |

## Models

### Prototypes

| [Shelf bracket](model/bracket/README.md) | No sample | Unprinted | Check the hinge. | [Files](model/bracket/README.md) |

### How to interpret the records
`

function workshop(t) {
  const cwd = mkdtempSync(join(tmpdir(), 'workshop-'))
  t.after(() => rmSync(cwd, {recursive:true, force:true}))
  const run = (cmd, ...args) => execFileSync(cmd, args, {cwd, stdio:'pipe'})
  const build = (...args) => run(process.execPath, builder, ...args)
  function write(file, content) {
    mkdirSync(dirname(join(cwd, file)), {recursive:true})
    writeFileSync(join(cwd, file), content)
  }
  run('git', 'init', '-q')
  write('docs/index.html', readFileSync(new URL('../docs/index.html', import.meta.url)))
  for (const file of ['docs/filter.js','docs/workshop.svg','docs/images/open.png',
                      'docs/images/side.png','model/bracket/README.md']) write(file, '')
  return {cwd,run,build,write}
}

test('the Pages guide gate verifies staged reports and dependencies outside the sparse tree',t=>{
  const {run,write,cwd}=workshop(t)
  const source=file=>readFileSync(new URL('../'+file,import.meta.url))
  const routes=guideRoutes(file=>source(file).toString())
  for(const file of [...inputFiles(routes),output])write(file,source(file))
  run('git','add','.')
  for(const dir of ['examples','cad_inspection'])rmSync(join(cwd,dir),{recursive:true})
  const check=()=>run(process.execPath,'docs/guide-proof.mjs').toString()
  const tampered=JSON.parse(source(output))
  tampered.coverage[routes[0].key].digest='f'.repeat(64)
  write(output,JSON.stringify(tampered))
  assert.match(check(),/15 legacy guides/) // The working copy is not staged.
  run('git','add',output)
  assert.throws(check,/inconsistent receipt/)
  write(output,source(output))
  run('git','add',output)
  const local='docs/objects/dental-wrap.json'
  write(local,source(local)+'\n')
  run('git','add',local)
  assert.throws(check,/Stale guide comparison.*dental-wrap/)
  write(local,source(local))
  run('git','add',local)
  // The original page must still pass the independent frozen-control gate.
  const page='docs/reviews/pixel-grip.html'
  const controls=()=>run(process.execPath,'--input-type=module','-e',
    "import {checkActions} from './docs/interaction-proof.mjs';checkActions(new Set(['"+page+"']))")
  controls()
  write(page,source(page)+'\n')
  run('git','add',page)
  assert.throws(controls,/needs an interaction check/)
  write(page,source(page))
  run('git','add',page)
  rmSync(join(cwd,output))
  run('git','add','-u',output)
  assert.throws(check,/guide-playback\.json/)
})

test('Pages requires a fresh staged report for a new hand review, even in a sparse checkout',t=>{
  const {run,build,write,cwd}=workshop(t)
  write('README.md',catalog)
  const page='docs/reviews/bracket.html',adapter='model/bracket/action.mjs'
  write(page,'<title>Model review</title><h1 id="title"></h1>'+
    '<script type="application/json" id="data">{"scenes":[{"name":"fold"}]}</script>'+
    '<script type="module" src="../objects/try.mjs"></script>')
  write('docs/objects/try.mjs',"export {carry} from './grip.mjs'")
  const grip='docs/objects/grip.mjs'
  write('docs/objects/use-video.mjs','')
  write('docs/objects/use-movie.mjs',"import('./export-only.mjs')")
  const worker='docs/objects/export-only.mjs'
  write(worker,"export const scale=1")
  write(grip,"import './use-video.mjs'\nimport {hand} from './myohand.mjs'\nexport const carry=hand")
  write('docs/objects/myohand.mjs','export const hand=1')
  run('git','add','.')
  assert.throws(()=>build('--check'),/needs an interaction check/)
  // This is a staging fixture. The separate pump test exercises a real study.
  const report='docs/checks/bracket.json', mesh='docs/objects/frame.json'
  const proof='model/bracket/proof.md', image='model/bracket/trial.webp'
  const records=[proof,image,'model/bracket/frame.jpg']
  const balance='physical_analysis/statics.py'
  for(const f of [adapter,mesh,balance,...records])write(f,f)
  for(const f of ['arm.py','check.py','trajectory.py','review.mjs','comparison.py','coordination.py','coordination.json'])
    write('examples/fit/'+f,f)
  run('git','add','.')
  const blobs=Object.fromEntries(run('git','ls-files','-s').toString().trim().split('\n')
    .map(line=>line.split(/[\t ]/)).map(([,id,,file])=>[file,id]))
  const measure={joint:'deviation',degrees:1,at:4,stop:'high'}
  const nearest={arm:measure,wrist:measure,index:measure,thumb:measure}
  const results={fold:{poses:28,moves:10,side:'r',digits:['index'],
    support:{actor:'bracing',side:'l',digits:['thumb','index'],maxSlip:.001,travelError:.01},
    native:{poses:56,bodyGap:14,loadedWrist:[{nearest}],supportLimits:nearest,
    coordination:{r:{flagged:0}}},views:[{file:image,record:proof}],
    refinement:{extra:16,maxSurfaceStep:2}}}
  const tasks=[{actions:['fold'],record:proof,chosen:'Palm',alternative:'Thumb',posture:{r:{wristMM:42}}}]
  const proofData={page,adapter,assets:[mesh,balance],records,results,blobs,step:{surface:3},tasks}
  const fold={route:'#fold',start:-2,end:9,digest:'f'.repeat(64)}
  for(const controls of [undefined,{fold:{...fold,end:8}},{missing:fold}]){
    write(report,JSON.stringify({...proofData,controls}))
    run('git','add',report)
    assert.throws(()=>build('--check'),/public control coverage/)
  }
  for(const bad of [[],[...tasks,...tasks],[{...tasks[0],posture:{}}]]){
    write(report,JSON.stringify({...proofData,controls:{fold},tasks:bad}))
    run('git','add',report)
    assert.throws(()=>build('--check'),/Incomplete task comparison/)
  }
  const native=results.fold.native
  for(const maxSlip of [undefined,-.1,.1]){
    const support={...results.fold.support,maxSlip}
    write(report,JSON.stringify({...proofData,controls:{fold},results:{fold:{...results.fold,support}}}))
    run('git','add',report)
    assert.throws(()=>build('--check'),/Incomplete task comparison/)
  }
  for(const bad of [{...native,supportLimits:undefined},{...native,loadedWrist:[{nearest:{wrist:measure}}]}]){
    write(report,JSON.stringify({...proofData,controls:{fold},results:{fold:{...results.fold,native:bad}}}))
    run('git','add',report)
    assert.throws(()=>build('--check'),/Incomplete task comparison/)
  }
  write(report,JSON.stringify({...proofData,controls:{fold}}))
  run('git','add',report)
  build('--check')
  const manual=readFileSync(join(cwd,page),'utf8')
  write(page,manual+'<div id="useTools"></div>')
  run('git','add',page)
  assert.throws(()=>build('--check'),/Missing guided control coverage/)
  write(page,manual)
  run('git','add',page)
  write('docs/objects/unrelated.mjs',"import './use-video.mjs'")
  write('docs/objects/unrelated.json','{}')
  run('git','add','docs/objects')
  build('--check')
  for(const file of [grip,worker,mesh,adapter,proof,image,records[2],balance,
    'examples/fit/arm.py','examples/fit/trajectory.py']){
    const old=readFileSync(join(cwd,file),'utf8')
    write(file,old+'\n')
    build('--check')
    run('git','add',file)
    assert.throws(()=>build('--check'),/Stale interaction evidence/)
    write(file,old)
    run('git','add',file)
  }
  rmSync(join(cwd,'model'),{recursive:true})
  rmSync(join(cwd,'examples'),{recursive:true})
  build()
})

test('stacked print records keep trial and full files separate and link back from the player', t => {
  const {cwd,run,build,write} = workshop(t)
  write('README.md', `# Workshop

## Models

### Prototypes

| [Shelf bracket](model/bracket/README.md)<br>**Test printed** · Full bracket unprinted<br>Check the hinge <first>.<br>Trial · [STEP](model/bracket/trial.step)<br>Full · [STEP](model/bracket/whole.step) |

### How to interpret the records

## On the bench

### Open 3D reviews from a link

| [Assemble the bracket](${url}#play=all)<br>[Print files](model/bracket/README.md#print)<br>Fit the pin before folding.<br>Stills · [Open](docs/images/open.png) |
`)
  for (const part of ['trial','whole']) write('model/bracket/'+part+'.step','')
  const path = 'docs/reviews/bracket.html'
  const data = '{"walkthroughs":[["fold"]],"scenes":[{"name":"fold","assembly":{"title":"Bracket · short arm","poses":[{}]}}]}'
  write(path, `<title>Model review</title><body><h1 id="title"></h1><main id="stage">
<span id="tourName"></span><div class="row between" id="buildLabel"></div></main>
<script type="application/json" id="data">${data}</script>
<script>
function videoLabel(route){const title=route[0].assembly.title.split(' · ')[0];return title}
function movieLabel(plan){const title=plan.route[0].assembly.title.split(' · ')[0];return title}
</script></body>`)
  run('git', 'add', '.')
  build()
  const home = readFileSync(join(cwd, 'docs/index.html'), 'utf8')
  assert.match(home, /<strong>Test printed<\/strong> · Full bracket unprinted/)
  assert.match(home, /Check the hinge &lt;first&gt;\./)
  assert.match(home, /<div>Trial · .*?trial\.step.*?<\/div><div>Full · .*?whole\.step/)
  assert.match(home, /<!-- tours --><article id="review-bracket">.*?Play assembly/)
  const page = readFileSync(join(cwd, path), 'utf8')
  assert.ok(page.includes(data))
  assert.match(page, /title=route\[0\]\.assembly\.title;/)
  assert.match(page, /title=plan\.route\[0\]\.assembly\.title;/)
  assert.match(page, /id="reviewReturn" href="\.\.\/#assemblies"/)
  assert.match(page, /id="staticGuide"[\s\S]*?href="\.\.\/images\/open\.png"/)
  assert.equal(page.match(/README\.md#print"/g).length,3) // Header, playback and inspection

  // The use walkthrough and manual view remain separate destinations
  // both during assembly playback and after choosing Inspect step.
  const manual=url.replace('bracket.html','use.html#short')
  const tag=`[Review](${manual}) · [How to use](${manual}&play=use) · [Print files]`
  write('docs/reviews/use.html','<title>Shelf</title><h1>Review</h1>')
  write('README.md',readFileSync(join(cwd,'README.md'),'utf8').replace('[Print files]',tag)+
    `| [Using the bracket](${manual}) | Trial | Fold the shelf. | [Open](docs/images/open.png) |\n`)
  write(path,run('git','show',':'+path))
  run('git','add','README.md','docs/reviews/use.html')
  build()
  const linked=readFileSync(join(cwd,path),'utf8')
  assert.match(linked,/id="reviewReturn" href="\.\.\/reviews\/use\.html#short"/)
  assert.equal(linked.match(/href="\.\.\/reviews\/use\.html#short&amp;play=use"/g).length,3)
})

test('Pages keeps object names and matches thumbnails by view across caption edits', t => {
  const {cwd,run,build,write} = workshop(t)
  write('README.md', catalog)
  // Legacy portable pages assign their source filename on startup.
  const path = 'docs/reviews/bracket.html'
  write(path, `<title>Model review</title><h1 id="title"></h1>
<script type="application/json" id="data">{"source":"frame.py","scenes":[{"name":"fold","assembly":{"poses":[{},{}]}}]}</script>
<script>document.title=model.source+' · Model review';</script>`)
  run('git', 'add', '.')
  build()
  const home = readFileSync(join(cwd, 'docs/index.html'), 'utf8')
  assert.match(home, /<h3><a [^>]+>Folding shelf bracket<\/a>/)
  const tile = home.match(/<a [^>]*href="reviews\/bracket.html#view=fold"[^>]*>.*?<\/a>/)?.[0]
  assert.ok(tile?.includes('src="images/side.png"') && tile.includes('Fold the shelf'))
  const page = readFileSync(join(cwd, path), 'utf8')
  assert.ok(page.includes('<title>Shelf bracket</title>') && page.includes('<h1>Shelf bracket</h1>'))
  assert.ok(page.includes('Watch the brace clear the wall.'))
  assert.ok(!page.includes('document.title=model.source'))
  // --check reads the index even while the next edit is in the working tree.
  write('README.md', catalog.replaceAll('view=fold','view=missing'))
  build('--check')
  run('git', 'add', 'README.md')
  assert.throws(() => build('--check'), /Missing scene/)
  for (const sample of ['1','2','-1','']) {
    write('README.md', catalog.replaceAll('view=fold','view=fold&sample='+sample))
    run('git', 'add', 'README.md')
    if (sample==='1') build('--check')
    else assert.throws(() => build('--check'), /Missing assembly check/)
  }
  write('README.md', catalog.replaceAll('view=fold','play=all'))
  run('git', 'add', 'README.md')
  assert.throws(() => build('--check'), /Missing assembly walkthrough/)
  write(path, page.replace('{"source"', '{"walkthroughs":[["fold"]],"source"'))
  run('git', 'add', path)
  build('--check')
  for (const step of ['fold','other']) {
    write('README.md', catalog.replaceAll('view=fold','play=all&start='+step))
    run('git', 'add', 'README.md')
    if (step==='fold') build('--check')
    else assert.throws(() => build('--check'), /Missing assembly walkthrough/)
  }
  write('README.md', catalog.replace('side.png#view=fold','side.png'))
  run('git', 'add', 'README.md')
  assert.throws(() => build('--check'), /Missing On the bench link/)
})
