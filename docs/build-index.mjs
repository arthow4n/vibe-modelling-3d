// The root catalog is also the Pages catalog. Render only the small Markdown
// subset used in the tables. Keep arbitrary HTML and scripts out of the input.
import { readFileSync, writeFileSync, copyFileSync, mkdirSync, statSync } from 'node:fs'
import { execFileSync } from 'node:child_process'

const site = 'https://arthow4n.github.io/vibe-modelling-3d/'
const repo = 'https://github.com/arthow4n/vibe-modelling-3d/blob/master/'
const source = readFileSync('README.md', 'utf8')
const template = readFileSync('docs/index.html', 'utf8')
const paths = new Set(execFileSync('git', ['ls-files', '-z', 'docs', 'model'],
  {encoding: 'utf8', maxBuffer: 8 * 1024 * 1024}).split('\0').filter(Boolean))
// Only complete, explicitly named designs are built. Never run a command from
// Markdown. A local --check resolves the same targets without running CAD.
const designs = [
  {folder:'swatch_palette', prints:['swatch_palette'], review:'pickup', cover:'palette', slug:'palette'},
]
const outputs = new Map()
const run = (binary, ...args) => execFileSync(binary, args, {stdio:'inherit'})
for (const {folder, prints, review, cover, slug} of designs) {
  const base = 'model/'+folder+'/'
  const source = base+review+'.py'
  const output = base+'renders/scratch/'+review+'_review'
  const checks = base+'checks.py'
  for (const file of [source, checks, ...prints.map(s => base+s+'.py')]) {
    if (!paths.has(file)) throw Error('Missing design source '+file)
  }
  const register = (to, from) => {
    if (paths.has(to) || outputs.has(to)) throw Error('Duplicate output '+to)
    outputs.set(to,from)
    paths.add(to)
  }
  const image = 'docs/images/'+slug+'.png'
  register(image,output+'.png')
  register('docs/reviews/'+slug+'.html',output+'.html')
  for (const stem of prints) {
    for (const ext of ['.step','.stl']) register('docs/files/'+stem+ext,base+stem+ext)
  }
  if (process.argv.includes('--build')) {
    if (process.argv.includes('--check')) throw Error('Choose --build or --check')
    run('./execute.py',checks)
    for (const stem of prints) run('./evaluate_model.py',base+stem+'.py','--slice','--summary')
    run('./evaluate_model.py',source,'--compare',cover,'--summary')
    copyFileSync(output+'.png',image)
    run('./evaluate_model.py',source,'--compare','all','--summary')
  }
}
if (process.argv.includes('--build')) {
  mkdirSync('docs/files',{recursive:true})
  for (const [to,from] of outputs) {
    if (!to.startsWith('docs/images/')) copyFileSync(from,to)
    const file = statSync(to)
    if (!file.isFile() || !file.size) throw Error('Empty output '+to)
  }
}

const html = s => s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const links = s => [...s.matchAll(/\[([^\]]+)\]\(([^)]+)\)/g)].map(([,label,url]) => ({label,url}))
const sections = (a,b) => source.split('\n'+a+'\n')[1].split('\n'+b+'\n')[0].trim()

function local(path) {
  if (!paths.has(path)) throw Error('Missing catalog target ' + path)
  return path
}

function format(s) {
  let out = '', at = 0
  for (const match of s.matchAll(/\[([^\]]+)\]\(([^)]+)\)/g)) {
    const target = match[2]
    let href
    if (target.startsWith('model/')) {
      local(target.split('#')[0])
      href = repo + target
    } else if (target.startsWith(site+'files/') || target.startsWith(site+'reviews/')) {
      href = target.slice(site.length)
      local('docs/'+href.split('#')[0])
    } else throw Error('Unexpected catalog link '+target)
    out += html(s.slice(at,match.index)) + '<a href="' + html(href) + '">' + html(match[1]) + '</a>'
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

const seenReviews = new Set()
function review([name,tag,description,pictures]) {
  const {label,url} = links(name)[0]
  if (!url.startsWith(site+'reviews/')) throw Error('Unexpected published URL ' + url)
  const target = url.slice(site.length)
  const file = local('docs/'+target.split('#')[0])
  if (seenReviews.has(file)) throw Error('Duplicate review ' + file)
  seenReviews.add(file)
  const id = 'view-' + seenReviews.size
  const views = links(pictures)
  const media = views.map(({label,url},i) => {
    if (!url.startsWith('docs/images/')) throw Error('Review image must be in docs/images')
    const src = html(local(url).slice(5))
    return '<input type="radio" name="'+id+'" id="'+id+'-'+i+'" '+(i?'':'checked')+'>'+
      '<label for="'+id+'-'+i+'">'+html(label)+'</label>'+
      '<a class="still" href="'+html(target)+'"><img loading="lazy" src="'+src+'" alt="'+html(label)+'"></a>'
  }).join('')
  const figure = views.length ? '<figure aria-label="'+html(label)+'">'+media+'</figure>' : ''
  return '<article>'+figure+'<small>'+html(tag)+'</small><h3><a href="'+html(target)+'">'+html(label)+
    '</a></h3><p>'+html(description)+'</p><a class="open" href="'+html(target)+'">Open review ↗</a></article>'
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

const bench = format(sections('## On the bench','### Open 3D reviews from a link'))
const reviews = rows(sections('### Open 3D reviews from a link','## Models'),4).map(review).join('\n')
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
if (!reviews || !seenModels.size) throw Error('Empty catalog')
let page = template
for (const [key,value] of Object.entries({bench,reviews,models,count:seenModels.size})) {
  const pattern = new RegExp('<!-- '+key+' -->[\\s\\S]*?<!-- /'+key+' -->')
  if (!pattern.test(page)) throw Error('Missing marker ' + key)
  page = page.replace(pattern, () => '<!-- '+key+' -->'+value+'<!-- /'+key+' -->')
}
if (!process.argv.includes('--check')) writeFileSync('docs/index.html',page)
console.log(seenModels.size,'models,',seenReviews.size,'interactive reviews')
