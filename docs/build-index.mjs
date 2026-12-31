// The root catalog is also the Pages catalog. Render only the small Markdown
// subset used in the tables. Keep arbitrary HTML and scripts out of the input.
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { withSketch, withUse } from './portable-review.mjs'
import { checkActions } from './interaction-proof.mjs'

const site = 'https://arthow4n.github.io/vibe-modelling-3d/'
const repo = 'https://github.com/arthow4n/vibe-modelling-3d/blob/master/'
// The catalog and the tracked file list must describe the same commit, even
// when another round of edits is already in the working tree.
const check = process.argv.includes('--check')
// Pages omits the model and CAD tools. Read the shared portable player from the
// same Git index in a sparse checkout, and from disk in a local build.
const read = file => check || (file.startsWith('cad_inspection/') && !existsSync(file))
  ? execFileSync('git', ['show', ':'+file], {encoding:'utf8', maxBuffer:32 * 1024 * 1024})
  : readFileSync(file, 'utf8')
const source = read('README.md')
const template = read('docs/index.html')
const paths = new Set(execFileSync('git', ['ls-files', '-z', 'docs', 'model', 'physical_analysis/README.md'],
  {encoding: 'utf8', maxBuffer: 8 * 1024 * 1024}).split('\0').filter(Boolean))
const html = s => s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const linkPattern = /\[([^\]]+)\]\(([^)]+)\)/g
const links = s => [...s.matchAll(linkPattern)].map(([,label,url]) => ({label,url}))
function section(heading) {
  const content = source.split('\n'+heading+'\n')[1]
  if (!content) throw Error('Missing catalog heading ' + heading)
  return content.split(/^## /m)[0].trim()
}

function local(path) {
  if (!paths.has(path)) throw Error('Missing catalog target ' + path)
  return path
}

function reviewPath(url) {
  if (!url.startsWith(site+'reviews/')) throw Error('Unexpected published URL ' + url)
  const target = url.slice(site.length)
  local('docs/'+target.split(/[?#]/)[0])
  return target
}

function link(label,url,image) {
  const model = url.startsWith('model/') || url.startsWith('physical_analysis/README.md')
  if (model) local(url.split('#')[0])
  const href = model ? repo+url : reviewPath(url)
  const thumb = image ? '<span><img loading="lazy" src="'+image.src+'" alt=""></span>' : ''
  return '<a href="'+html(href)+'">'+thumb+html(label)+'</a>'
}

function format(s) {
  let out = '', at = 0
  for (const match of s.matchAll(linkPattern)) {
    const [, label, url] = match
    out += html(s.slice(at,match.index)) + link(label,url)
    at = match.index + match[0].length
  }
  return (out + html(s.slice(at))).replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>')
}

// A single cell stacks the record and files on narrow GitHub screens.
// Only the explicit line breaks delimit fields. Never render HTML from a row.
function rows(block, models = false) {
  return block.split('\n').filter(l => l.startsWith('| [')).map(line => {
    const cells = line.slice(1,-1).split(/<br>|\|/).map(s => s.trim())
    if (cells.length < 4 || (!models && cells.length !== 4) || cells.some(s => !s))
      throw Error('Expected a name, print record, description and links in ' + line)
    if (models && !line.includes('<br>')) {
      if (cells.length !== 5) throw Error('Expected five model columns in ' + line)
      const [name,sample,status,decision,files] = cells
      return [name,'**'+status+'** · '+sample,decision,files]
    }
    return cells
  })
}

// A plain paragraph works by itself. A final list of links separated by
// dots becomes shortcuts. The same review URL and pose identify a thumbnail.
function details(text, label, views) {
  const start = text.indexOf('[')
  const list = text.slice(start)
  if (start < 0 || /[^\s·.]/.test(list.replace(linkPattern,''))) return '<p>'+format(text)+'</p>'
  const tiles = [], more = [], records = []
  for (const action of links(list)) {
    // Keep the print record distinct even when a comparison follows it.
    const record = action.url.startsWith('model/')
    const image = !record && views.find(v => v.pose === action.url)
    const a = link(action.label,action.url,image)
    if (image) { image.used = true; tiles.push(a) }
    else if (record) records.push(a)
    else more.push(a)
  }
  return '<p>'+format(text.slice(0,start))+'</p><aside aria-label="'+html(label)+'">'+
    '<div class="actions">'+more.join('')+records.join('')+'</div>'+
    (tiles.length ? '<details><summary>More 3D views</summary><div class="poses">'+tiles.join('')+'</div></details>' : '')+
    '</aside>'
}

const notes = section('## On the bench').split(/^### Open 3D reviews from a link$/m)[0]
  .split(/\n\s*\n/).filter(Boolean).map(text => ({
    text, review:links(text).find(link => link.url.startsWith(site+'reviews/'))?.url.split('#')[0]
  }))
// Portable reviews carry their own scene captions and immutable display data.
// Add the public introduction to the Pages copy only, above the changing pose.
const published = new Map()
function prepareReview(file, label, tag, description, targets, views) {
  const original = read(file)
  let page = withUse(original,file)
  // Keep the original motion evidence intact. Shared links can open at a
  // trial, in comparison or in playback with the ordinary header hidden.
  if (tag.includes('Do not print either') && !page.includes('id="caseDecision"')) {
    if (!page.includes('<body>')) throw Error('Missing review body in '+file)
    page = page.replace('<body>', () => '<body><div class="status" id="caseDecision" '+
      'style="position:sticky;top:0;z-index:5;text-align:center">'+html(tag)+'</div>')
      .replace('Before printing','Archived trials')
      .replace('Try the joint in your hands','What the digital checks leave open')
      .replaceAll('Print and test the','Archived plan for the')
      .replace('Print <strong>both files</strong> for the 39 g trial.', 'The 39 g estimate covers both files.')
      .replace(' Reuse the band on the full case.', '')
      .replace('Test both runners','Archived runner trial')
      .replace('Test the narrow strip','Archived strip trial')
  }
  if (page !== original) published.set(file,page)
  const data = page.match(/<script type="application\/json" id="data">(.*?)<\/script>/s)
  if (data) {
    const model = JSON.parse(data[1])
    const scenes = new Map(model.scenes.map(scene => [scene.name,scene]))
    for (const url of targets) {
      const state = new URLSearchParams(new URL(url).hash.slice(1))
      const scene = state.get('view'), sample = state.get('sample')
      const start = state.get('start') ?? model.walkthroughs?.[0]?.[0]
      const route = model.walkthroughs?.find(row => row[0] === start)
      if (state.has('play') && (state.get('play') !== 'all' || state.size !== (state.has('start')?2:1) ||
          !route?.length || route.some(k => !scenes.get(k)?.assembly)))
        throw Error('Missing assembly walkthrough ' + url)
      if (scene && !scenes.has(scene)) throw Error('Missing scene ' + url)
      if (sample !== null && (!/^\d+$/.test(sample) || !scenes.get(scene)?.assembly?.poses[Number(sample)]))
        throw Error('Missing assembly check ' + url)
    }
    page = withSketch(page,read)
    const status = format(tag).replaceAll('href="reviews/','href="../reviews/')
      .replace(/ · <a href="[^"]+#play=all[^"]*">[^<]+<\/a>/g,'<span class="playLink">$&</span>')
    const intro = '<!-- catalog --><h1>'+html(label)+'</h1><p>'+status+
      ' · <a href="../">Workshop</a></p><p style="margin:8px 0">'+html(description)+
      '</p><strong id="title"></strong><!-- /catalog -->'
    page = page.replace(/<title>.*?<\/title>/, () => '<title>'+html(label)+'</title>')
      .replace(/<h1 id="title"><\/h1>|<!-- catalog -->[\s\S]*?<!-- \/catalog -->/, () => intro)
      // Older standalone exports reset the browser title on startup.
      .replace("document.title=model.source+' · Model review';", '')
      .replace("$('title').textContent=model.source;", "$('title').textContent='Selected views';")
    if (!page.includes(intro)) throw Error('Missing review header in ' + file)
    if (model.walkthroughs?.length && page.includes('id="buildLabel"') && !page.includes('id="reviewReturn"')) {
      // The walkthrough hides the normal page header. Keep the matching
      // use view and print guide within reach in both player modes.
      const parent = links(tag).find(l => l.url.startsWith(site+'reviews/'))
      const use = links(tag).find(l => l.url.startsWith(site+'reviews/') && l.url.endsWith('&play=use'))
      const how = use ? '<a href="../'+html(reviewPath(use.url))+'">'+html(use.label)+'</a>' : ''
      const print = links(tag).find(l => l.url.startsWith('model/') && (l.label.startsWith('Print ') || l.label === 'Do not print'))
      const href = parent ? html('../'+reviewPath(parent.url)) : '../#assemblies'
      const back = '<a id="reviewReturn" href="'+href+'">← '+html(parent?.label || 'Assemblies')+'</a>'
      const files = print ? link(print.label,print.url) : ''
      const caption = parent && model.walkthroughs.length===1 ? html(parent.label) : ''
      const tour = '<div class="tourLinks"><a id="tourName" href="'+href+'" data-label="'+caption+'"></a>'+how+files+'</div>'
      page = page.replace('<span id="tourName"></span>', () => tour)
        .replace("set($('tourName'),route[0].assembly.title", "set($('tourName'),$('tourName').dataset.label||route[0].assembly.title")
        .replace('<div class="row between" id="buildLabel">',m=>'<div class="row between guideLinks">'+back+how+files+'</div>'+m)
        .replace('</head>',`<style>
          .tourLinks{min-width:0;display:flex;align-items:center;flex-wrap:wrap;gap:0 18px}
          .tourLinks a,.guideLinks a{color:var(--green);text-underline-offset:3px;min-height:26px;padding-block:4px}
          .tourLinks a+a{white-space:nowrap}
          .tourLinks #tourName{white-space:normal}
          .guideLinks{margin-bottom:8px;font-size:.92rem}
          .guideLinks #reviewReturn{margin:0;font-size:inherit}
          .assembling #feedback{order:-3}
        </style></head>`)
      // The short player label drops everything after the middle dot.
      // Keep e.g. “Sunglasses case · sliding roof” in the export dialog,
      // the downloaded filename and the title painted by the video worker.
      for (const route of ['route','plan.route']) {
        const title = 'title='+route+'[0].assembly.title'
        page = page.replace(title+".split(' · ')[0]",title)
      }
      // The dental guides include two objects for scale. Count the
      // printable pieces in the file link, not the contents of the case.
      const kit = scenes.get(model.walkthroughs[0].at(-1))?.parts?.map(p => p.name) ?? []
      if (kit.includes('brush') && kit.includes('tube')) {
        const parts = print?.label === 'Do not print' ? (kit.length-2)+' case parts' : 'Print '+(kit.length-2)+' parts'
        page = page.replace("count+' loose parts'", "count+' items including brush and tube'")
          .replaceAll("a.overview,a.assumptions", "a.overview,a.assumptions?.replace(/(Four|Six) printed (parts|pieces)/,'"+parts+"')")
      }
      if (tag.includes('No print report'))
        page = page.replaceAll("a.overview,a.assumptions", "a.overview,a.assumptions?.replace(/^Unprinted\\./,'No print report.')")
    }
    // The portable viewer permits only embedded images. Link to the
    // catalogue stills without changing that policy or duplicating data.
    if (page.includes('id="stage"') && !page.includes('id="staticGuide"')) {
      const stills = views.map(v => '<a href="../'+v.src+'">'+html(v.label)+'</a>').join(' · ')
      page = page.replace('<body>',() => `<body><noscript id="staticGuide">
        <style>
          body,main{height:auto;display:block}
          #stage,aside>section,header .upper,header .playLink{display:none}
          aside,#staticGuide{display:block;max-width:60ch;margin:auto;border:0}
          #staticGuide{padding:18px 18px 0}
          #staticGuide a,header a{display:inline-block;color:var(--green);padding-block:7px}
        </style>
        <p>Enable JavaScript for the interactive model.</p>
        ${stills ? '<p>Still views · '+stills+'</p>' : ''}
      </noscript>`)
    }
    published.set(file,page)
  }
  if (!/<title>[^<]+<\/title>/.test(page) || !/<h1\b[^>]*>[^<]+/.test(page))
    throw Error('Missing public title or heading in ' + file)
}

const seenReviews = new Set()
const active = []
const assemblies = []
const additional = []
function review([name,tag,description,pictures]) {
  const {label,url} = links(name)[0]
  const target = reviewPath(url)
  const file = 'docs/'+target.split(/[?#]/)[0]
  if (seenReviews.has(file)) throw Error('Duplicate review ' + file)
  seenReviews.add(file)
  if (!label || !tag || !description) throw Error('Missing review context in ' + file)
  const base = url.split('#')[0]
  const views = links(pictures).map(({label,url}) => {
    if (!url.startsWith('docs/images/')) throw Error('Review image must be in docs/images')
    const [image,fragment] = url.split('#')
    return {label,src:html(local(image).slice(5)),pose:fragment && base+'#'+fragment}
  })
  const poses = views.map(v => v.pose).filter(Boolean)
  if (new Set(poses).size !== poses.length) throw Error('Duplicate image pose in ' + file)
  const note = notes.find(n => n.review === base)
  const targets = links(source).map(l => l.url).filter(u => u.split('#')[0] === base)
  prepareReview(file,label,tag,description,[...targets,...poses],views)
  const heading = note?.text.match(/^\*\*([^*]+?)\.?\*\*\s*/)
  const title = '<h3><a href="'+html(target)+'">'+html(heading?.[1] || label)+'</a></h3>'
  const subject = '<small>'+format(tag)+'</small>'
  const anchor = 'review-'+html(file.slice('docs/reviews/'.length,-5))
  if (note) {
    note.used = true
    const photo = views[0]
    const detail = details(note.text.slice(heading?.[0].length || 0),label,views)
    for (const view of views.slice(1)) {
      if (!view.used) throw Error('Missing On the bench link for ' + view.src + ' in ' + file)
    }
    const hero = photo ? '<a href="'+html(target)+'" class="hero" aria-label="Explore '+html(label)+
      ' in 3D"><img src="'+photo.src+'" alt="'+html(photo.label)+'"></a>' : ''
    active.push('<article id="'+anchor+'">'+hero+subject+title+detail+'</article>')
    return
  }
  const id = 'view-' + seenReviews.size
  const media = views.map(({label,src,pose},i) =>
    '<input type="radio" name="'+id+'" id="'+id+'-'+i+'" '+(i?'':'checked')+'>'+
    '<label for="'+id+'-'+i+'">'+html(label)+'</label>'+
    '<a class="still" href="'+html(pose ? reviewPath(pose) : target)+'"><img loading="lazy" src="'+src+'" alt="'+html(label)+'"></a>'
  ).join('')
  const figure = views.length ? '<figure aria-label="'+html(label)+'">'+media+'</figure>' : ''
  const tour = new URL(url).hash.startsWith('#play=all')
  const collection = tour ? assemblies : additional
  collection.push('<article id="'+anchor+'">'+figure+title+subject+'<p>'+html(description)+'</p>'+
    '<a class="open" href="'+html(target)+'">'+(tour ? 'Play assembly' : 'Open 3D view')+'</a></article>')
}

// A family can register a replacement under a different model directory.
// Resolve its owner from staged inventories, never from a saved PASS.
const registered = new Map()
const staged = file => execFileSync('git',['show',':'+file],{encoding:'utf8'})
for (const path of paths) {
  const owner = path.match(/^model\/([^/]+)\/notes\/verification_sources\.json$/)?.[1]
  if (!owner) continue
  for (const candidate of JSON.parse(staged(path)).candidates ?? []) {
    local('model/'+owner+'/verification.py')
    local('model/'+candidate.model+'/README.md')
    const key = candidate.model+'/'+candidate.variant
    if (registered.has(key)) throw Error('Duplicate print candidate '+key)
    registered.set(key, {...candidate, owner})
  }
}

// Reserve readiness claims for a checked catalog row. Free-form prose still
// needs review. Trial instructions and reports of earlier prints are distinct.
const reviewRows = rows(section('### Open 3D reviews from a link'))
const promotes = text => /(?<!\b(?:not|no) )\b(?:print[ -]?ready|ready[ -](?:to|for)[ -]print(?:ing)?|product verified|(?:approved|recommended) for printing|print (?:the )?(?:full|whole|complete) \w+)\b/i.test(text)
if (notes.some(note=>promotes(note.text)) || reviewRows.some(row=>promotes(row.join(' '))))
  throw Error('Put the checked print recommendation in the model status and link to it.')
function printStatus(slug,name,status,decision,files) {
  const claim = status.match(/^\*\*(Print-ready|Product verified) · ([\w.-]+)\*\*(?:$| · )/)
  const adopted = [...registered.values()].some(c => c.model === slug)
  const opening = adopted ? staged('model/'+slug+'/README.md').split('\n\n').slice(0,2).join(' ') : ''
  const wording = [name,status,decision,...files,opening].join(' ')
  if (!claim) {
    const limited = /^\*\*(Archive|Declined|Rejected|Study only|Trial only|Unverified)\b/.test(status)
    if (promotes(wording) || (adopted && !limited))
      throw Error('Unverified print recommendation for '+slug+'. Use a checked status or limit the claim.')
    return
  }
  const [,label,variant] = claim
  if (label === 'Print-ready' && /(?<!\b(?:not|no) )\bproduct verified\b/i.test(wording))
    throw Error('Product verified requires physical evidence for '+slug)
  const candidate = registered.get(slug+'/'+variant)
  if (!candidate) throw Error('Unregistered print candidate '+slug+'/'+variant)
  const receipt = local('model/'+slug+'/notes/acceptance.json')
  const linksOffered = links([status,decision,...files].join(' ')).map(link=>link.url)
  const jobs = linksOffered.filter(url => /\.step$/i.test(url))
  const expected = candidate.inputs.filter(f=>f.startsWith('model/'+slug+'/') && /\.step$/i.test(f))
  if (!linksOffered.includes(receipt) || !jobs.length || jobs.some(job=>!expected.includes(job)) ||
      expected.some(job=>!jobs.includes(job)))
    throw Error('Link the checked STEP files and acceptance record for '+slug+'/'+variant)
  execFileSync('python3',['-m','product_verification.acceptance',candidate.owner,slug,variant,
    label === 'Print-ready' ? 'print' : 'product'])
}

const seenModels = new Set()
function model([name,status,decision,...files]) {
  const slug = links(name)[0].url.split('/')[1]
  if (!/^[a-zA-Z0-9_-]+$/.test(slug) || seenModels.has(slug)) throw Error('Model ID ' + slug)
  seenModels.add(slug)
  printStatus(slug,name,status,decision,files)
  return '<li id="'+slug+'"><div><h4>'+format(name)+'</h4><p class="result">'+format(status)+
    '</p><p>'+html(decision)+'</p></div><div class="files">'+
    files.map(line=>'<div>'+format(line)+'</div>').join('')+'</div></li>'
}

reviewRows.forEach(review)
const bench = notes.filter(n => !n.used).map(n => '<p>'+format(n.text)+'</p>').join('\n')
const reviews = active.join('\n')
const archive = additional.join('\n')
const tours = assemblies.join('\n')
const groups = section('## Models').split('\n### How to interpret the records')[0].split(/^### /m).slice(1)
const jumps = []
const models = groups.map(block => {
  const title = block.split('\n')[0]
  const id = title.toLowerCase().replace(/[^a-z0-9]+/g,'-')
  jumps.push('<a href="#'+id+'">'+html(title)+'</a>')
  return '<div class="family" id="'+id+'"><h3>'+html(title)+'</h3><ul>'+rows(block,true).map(model).join('\n')+'</ul></div>'
}).join('\n')
const shortcuts = jumps.join(' ')

for (const path of paths) {
  if (/^docs\/reviews\/.+\.html$/.test(path) && !seenReviews.has(path)) throw Error('Add review ' + path)
  const name = path.match(/^model\/([^/]+)\//)?.[1]
  if (name && !seenModels.has(name)) throw Error('Add model ' + name)
}
if (!seenReviews.size || !seenModels.size) throw Error('Empty catalog')
checkActions(seenReviews)
local('docs/filter.js')
local('docs/workshop.svg')
let page = template
for (const [key,value] of Object.entries({bench,shortcuts,reviews,tours,archive,models,count:seenModels.size})) {
  const pattern = new RegExp('<!-- '+key+' -->[\\s\\S]*?<!-- /'+key+' -->')
  if (!pattern.test(page)) throw Error('Missing marker ' + key)
  page = page.replace(pattern, () => '<!-- '+key+' -->'+value+'<!-- /'+key+' -->')
}
if (page.includes('](')) throw Error('Unrendered Markdown link in workshop')
if (!check) {
  writeFileSync('docs/index.html',page)
  for (const [file,review] of published) writeFileSync(file,review)
}
console.log(seenModels.size,'models,',seenReviews.size,'interactive reviews')
