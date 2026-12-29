import test from 'node:test'
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {dirname, join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {withSketch} from '../docs/portable-review.mjs'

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

const builder = fileURLToPath(new URL('../docs/build-index.mjs', import.meta.url))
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
