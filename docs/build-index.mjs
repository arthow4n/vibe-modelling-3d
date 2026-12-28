// The root catalog is also the Pages catalog. Render only the small Markdown
// subset used in the tables. Keep arbitrary HTML and scripts out of the input.
import { readFileSync, writeFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'

const site = 'https://arthow4n.github.io/vibe-modelling-3d/'
const repo = 'https://github.com/arthow4n/vibe-modelling-3d/blob/master/'
// The catalog and the tracked file list must describe the same commit, even
// when another round of edits is already in the working tree.
const check = process.argv.includes('--check')
const read = file => check
  ? execFileSync('git', ['show', ':'+file], {encoding:'utf8'})
  : readFileSync(file, 'utf8')
const source = read('README.md')
const template = read('docs/index.html')
const paths = new Set(execFileSync('git', ['ls-files', '-z', 'docs', 'model'],
  {encoding: 'utf8', maxBuffer: 8 * 1024 * 1024}).split('\0').filter(Boolean))
const html = s => s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const linkPattern = /\[([^\]]+)\]\(([^)]+)\)/g
const links = s => [...s.matchAll(linkPattern)].map(([,label,url]) => ({label,url}))
const sections = (a,b) => source.split('\n'+a+'\n')[1].split('\n'+b+'\n')[0].trim()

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
  const model = url.startsWith('model/')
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

function rows(block, n) {
  return block.split('\n').filter(l => l.startsWith('| [')).map(line => {
    const cells = line.slice(1,-1).split('|').map(s => s.trim())
    if (cells.length !== n) throw Error('Expected ' + n + ' columns in ' + line)
    return cells
  })
}

// A plain paragraph works by itself. A final list of links separated by
// dots becomes shortcuts. Matching a picture by caption is optional.
function details(text, label, views) {
  const start = text.indexOf('[')
  const list = text.slice(start)
  if (start < 0 || /[^\s·.]/.test(list.replace(linkPattern,''))) return '<p>'+format(text)+'</p>'
  const tiles = [], more = [], records = []
  for (const action of links(list)) {
    // Keep the print record distinct even when a comparison follows it.
    const record = action.url.startsWith('model/')
    const image = !record && views.find(v => v.label === action.label)
    const a = link(action.label,action.url,image)
    if (image) tiles.push(a)
    else if (record) records.push(a)
    else more.push(a)
  }
  return '<p>'+format(text.slice(0,start))+'</p><aside aria-label="'+html(label)+'">'+
    (tiles.length ? '<div class="poses">'+tiles.join('')+'</div>' : '')+
    more.join('')+records.join('')+'</aside>'
}

const notes = sections('## On the bench','### Open 3D reviews from a link')
  .split(/\n\s*\n/).filter(Boolean).map(text => ({
    text, review:links(text).find(link => link.url.startsWith(site+'reviews/'))?.url.split('#')[0]
  }))
const seenReviews = new Set()
const active = []
const older = []
const jumps = []
function review([name,tag,description,pictures]) {
  const {label,url} = links(name)[0]
  const target = reviewPath(url)
  const file = 'docs/'+target.split(/[?#]/)[0]
  if (seenReviews.has(file)) throw Error('Duplicate review ' + file)
  seenReviews.add(file)
  const views = links(pictures).map(({label,url}) => {
    if (!url.startsWith('docs/images/')) throw Error('Review image must be in docs/images')
    return {label,src:html(local(url).slice(5))}
  })
  const note = notes.find(n => n.review === url.split('#')[0])
  const title = '<h3><a href="'+html(target)+'">'+html(label)+'</a></h3>'
  const subject = '<small>'+html(tag)+'</small>'
  if (note) {
    note.used = true
    const id = 'review-'+html(file.slice('docs/reviews/'.length,-5))
    const photo = views[0]
    const heading = note.text.match(/^\*\*([^*]+?)\.?\*\*\s*/)
    jumps.push('<a href="#'+id+'">'+html(heading?.[1] || label)+'</a>')
    const detail = details(note.text.slice(heading?.[0].length || 0),label,views)
    const hero = photo ? '<a href="'+html(target)+'" class="hero" aria-label="Explore '+html(label)+
      ' in 3D"><img src="'+photo.src+'" alt="'+html(photo.label)+'"></a>' : ''
    active.push('<article><div id="'+id+'">'+hero+'</div>'+subject+title+detail+'</article>')
    return
  }
  const id = 'view-' + seenReviews.size
  const media = views.map(({label,src},i) =>
    '<input type="radio" name="'+id+'" id="'+id+'-'+i+'" '+(i?'':'checked')+'>'+
    '<label for="'+id+'-'+i+'">'+html(label)+'</label>'+
    '<a class="still" href="'+html(target)+'"><img loading="lazy" src="'+src+'" alt="'+html(label)+'"></a>'
  ).join('')
  const figure = views.length ? '<figure aria-label="'+html(label)+'">'+media+'</figure>' : ''
  older.push('<article>'+figure+subject+title+'<p>'+html(description)+'</p>'+
    '<a class="open" href="'+html(target)+'">Open review</a></article>')
}

const seenModels = new Set()
function model([name,sample,status,decision,files]) {
  const slug = links(name)[0].url.split('/')[1]
  if (!/^[a-zA-Z0-9_-]+$/.test(slug) || seenModels.has(slug)) throw Error('Model ID ' + slug)
  seenModels.add(slug)
  return '<li id="'+slug+'"><div><h4>'+format(name)+'</h4><p>'+html(decision)+'</p></div>'+
    '<dl><div><dt>Sample</dt><dd>'+html(sample)+'</dd></div><div><dt>Object</dt><dd>'+
    html(status)+'</dd></div></dl><div class="files">'+format(files)+'</div></li>'
}

rows(sections('### Open 3D reviews from a link','## Models'),4).forEach(review)
const bench = notes.filter(n => !n.used).map(n => '<p>'+format(n.text)+'</p>').join('\n')
const reviews = active.join('\n')
const archive = older.join('\n')
const shortcuts = jumps.join(' ')
const groups = sections('## Models','### How to interpret the records').split('\n### ').slice(1)
const models = groups.map(block => {
  const title = block.split('\n')[0]
  return '<div class="family"><h3>'+html(title)+'</h3><ul>'+rows(block,5).map(model).join('\n')+'</ul></div>'
}).join('\n')

for (const path of paths) {
  if (/^docs\/reviews\/.+\.html$/.test(path) && !seenReviews.has(path)) throw Error('Add review ' + path)
  const name = path.match(/^model\/([^/]+)\//)?.[1]
  if (name && !seenModels.has(name)) throw Error('Add model ' + name)
}
if (!seenReviews.size || !seenModels.size) throw Error('Empty catalog')
local('docs/filter.js')
local('docs/workshop.svg')
let page = template
for (const [key,value] of Object.entries({bench,shortcuts,reviews,archive,models,count:seenModels.size})) {
  const pattern = new RegExp('<!-- '+key+' -->[\\s\\S]*?<!-- /'+key+' -->')
  if (!pattern.test(page)) throw Error('Missing marker ' + key)
  page = page.replace(pattern, () => '<!-- '+key+' -->'+value+'<!-- /'+key+' -->')
}
if (page.includes('](')) throw Error('Unrendered Markdown link in workshop')
if (!check) writeFileSync('docs/index.html',page)
console.log(seenModels.size,'models,',seenReviews.size,'interactive reviews')
