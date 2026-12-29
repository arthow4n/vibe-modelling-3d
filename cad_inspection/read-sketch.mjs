// Read a chat paste on stdin. The link identifies a local page and carries
// its state. Never navigate to, or request anything from, a pasted host.
import {existsSync, readFileSync, mkdtempSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createRequire} from 'node:module'
import {fileURLToPath, pathToFileURL} from 'node:url'
import {arrowHead, badges, colour} from '../docs/sketch/ink.mjs'
import {boxFor} from '../docs/sketch/sheet.mjs'
import {decodeSketch, sketchCode} from '../docs/sketch/transfer.mjs'
import {withSketch} from '../docs/portable-review.mjs'

const docs=new URL('../docs/',import.meta.url)

export async function readPaste(text) {
  // A note may itself contain a link. The actual drawing is the last one.
  const link=text.match(/(?:https?:\/\/[^\s#<>"']+)?#[^\s#<>"']*?\bsketch=1[uz][A-Za-z0-9_-]+/g)?.at(-1)
  if (!link) throw Error('Paste the full sketch link, including the fragment after #.')
  const {hash,pathname}=new URL(link.replaceAll('&amp;','&'),'https://sketch.invalid/')
  const {frame,notes}=await decodeSketch(sketchCode(hash) || '')
  // Some static hosts redirect public .html paths to extensionless ones.
  const name=pathname.match(/\/(sketch|reviews\/[a-zA-Z0-9_-]+)(?:\.html)?\/?$/)?.[1]
  const page=name && name+'.html'
  return {page,hash,frame,notes}
}

// Explicit fallback for a checkout without a browser or the matching CAD
// revision. Draw only the numbered ink. User text stays in the chat paste.
export function inkOnly({frame,notes,page}) {
  const box=boxFor(frame,notes,page==='sketch.html')
  const r=Math.max(box.width,box.height)/45
  const pins=badges(notes,r,box)
  const markup=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1200" viewBox="'+
    [box.x,box.y,box.width,box.height].join(' ')+'"><rect x="'+box.x+'" y="'+box.y+
    '" width="'+box.width+'" height="'+box.height+'" fill="white"/>']
  function line(points,width,hex) {
    markup.push('<polyline fill="none" stroke="'+hex+'" stroke-linejoin="round" stroke-linecap="round" stroke-width="'+
      width+'" points="'+points.join(' ')+'"/>')
  }
  notes.forEach(({strokes},i)=>{
    const {hex}=colour(i)
    for (const stroke of strokes) {
      const {points,width,tool}=stroke
      if (tool==='dot') line([points[0],points[0]],width*3,hex)
      else line(points,width,hex)
      if (tool==='arrow') {
        const [a,b]=arrowHead(stroke)
        line([a,points.at(-1),b],width,hex)
      }
    }
  })
  pins.forEach((pin,i)=>{
    if (!pin) return
    const [x,y]=pin.position, {hex}=colour(i)
    line([pin.origin,pin.position],r*.12,hex)
    markup.push('<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+hex+'"/>'+
      '<text x="'+x+'" y="'+(y+.36*r)+'" font-size="'+r+'" text-anchor="middle" fill="white">'+(i+1)+'</text>')
  })
  return markup.join('\n')+'</svg>'
}

const mime={html:'text/html',mjs:'text/javascript',json:'application/json',css:'text/css',
  png:'image/png',webp:'image/webp',svg:'image/svg+xml',jpg:'image/jpeg'}

export async function openReview(tab,{hash,page},file) {
  if (!page && !file) throw Error('Specify --review FILE for a trusted standalone review.')
  if (!file && !/^(?:sketch|reviews\/[a-zA-Z0-9_-]+)\.html$/.test(page)) throw Error('Unknown review')
  const path=file?'review.html':page
  const html=withSketch(readFileSync(file || new URL(path,docs),'utf8'),
    name=>readFileSync(new URL('../'+name,docs),'utf8'))
  const origin='https://sketch.invalid'
  await tab.route('**/*',route=>{
    const url=new URL(route.request().url())
    if (url.origin!==origin) return route.abort()
    const name=url.pathname.slice(1)
    if (name===path) return route.fulfill({contentType:mime.html,body:html})
    if (!file && /^(?:objects|sketch|images)\/[a-zA-Z0-9_/-]+\.(mjs|css|json|svg|png|webp|jpg)$/.test(name)) {
      return route.fulfill({path:fileURLToPath(new URL(name,docs)),contentType:mime[name.split('.').at(-1)]})
    }
    return route.abort()
  })
  await tab.goto(origin+'/'+path+hash)
}

export async function launchBrowser() {
  let chromium
  try { ({chromium}=createRequire(import.meta.url)('playwright')) }
  catch { throw Error('Playwright unavailable. Use --ink for a model-free SVG.') }
  const executablePath=process.env.CHROMIUM_PATH || ['/usr/bin/chromium','/usr/bin/google-chrome'].find(p=>existsSync(p))
  return chromium.launch({executablePath,args:['--enable-unsafe-swiftshader']})
}

export async function renderPaste(sketch,file) {
  const browser=await launchBrowser()
  try {
    const tab=await browser.newPage({serviceWorkers:'block'})
    await openReview(tab,sketch,file)
    const result=tab.locator('#preview canvas, [data-sketch-error]').first()
    await result.waitFor()
    const png=await result.evaluate(el=>{
      if (!(el instanceof HTMLCanvasElement)) throw Error(el.textContent)
      return el.toDataURL()
    })
    return Buffer.from(png.split(',')[1],'base64')
  } finally { await browser.close() }
}

async function main(args) {
  const ink=args[0]==='--ink'
  const file=args[0]==='--review' && args[1]
  if (args.length!==(file?2:ink?1:0)) throw Error('Usage: node cad_inspection/read-sketch.mjs [--ink | --review FILE] < paste.txt')
  const sketch=await readPaste(readFileSync(0,'utf8'))
  const image=ink?inkOnly(sketch):await renderPaste(sketch,file)
  const path=join(mkdtempSync(join(tmpdir(),'vibe-sketch-')),ink?'ink-only.svg':'sketch.png')
  writeFileSync(path,image)
  console.log(path)
}

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  main(process.argv.slice(2)).catch(error=>{
    console.error(error.message)
    process.exitCode=1
  })
}
