// Read a chat paste on stdin. The link identifies a local page and carries
// its state. Never navigate to, or request anything from, a pasted host.
import {existsSync, readFileSync, mkdtempSync, writeFileSync} from 'node:fs'
import {spawnSync} from 'node:child_process'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createRequire} from 'node:module'
import {fileURLToPath, pathToFileURL} from 'node:url'
import {arrowHead, badges, colour} from '../docs/sketch/ink.mjs'
import {boxFor} from '../docs/sketch/sheet.mjs'
import {decodeSketch, sketchCode, restoreNotes} from '../docs/sketch/transfer.mjs'
import {withSketch,withUse} from '../docs/portable-review.mjs'

const docs=new URL('../docs/',import.meta.url)

export async function readPaste(text) {
  // A note may itself contain a link. The actual drawing is the last one.
  const link=text.match(/(?:https?:\/\/[^\s#<>"']+)?#[^\s#<>"']*?\bsketch=1[uz][A-Za-z0-9_-]+/g)?.at(-1)
  if (!link) throw Error('Paste the full sketch link, including the fragment after #.')
  const {hash,pathname}=new URL(link.replaceAll('&amp;','&'),'https://sketch.invalid/')
  const code=sketchCode(hash) || ''
  const saved=await decodeSketch(code)
  const {frame}=saved
  const notes=saved.external?restoreNotes(text,code,saved):saved.notes
  // Some static hosts redirect public .html paths to extensionless ones.
  const name=pathname.match(/\/(sketch|reviews\/[a-zA-Z0-9_-]+)(?:\.html)?\/?$/)?.[1]
  const page=name && name+'.html'
  return {page,hash,frame,notes,...(saved.external?{paste:text}:{})}
}

// Fallback for a checkout without a browser or the matching CAD
// revision. Draw only the numbered ink. User text stays in the chat paste.
export function inkOnly({frame,notes,page}) {
  const box=boxFor(frame,notes,page==='sketch.html')
  const r=Math.max(box.width,box.height)/45
  const pins=badges(notes,r,box)
  const scale=1200/Math.max(box.width,box.height)
  const markup=['<svg xmlns="http://www.w3.org/2000/svg" width="'+Math.ceil(box.width*scale)+
    '" height="'+Math.ceil(box.height*scale)+'" viewBox="'+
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

export async function openReview(tab,{hash,page,paste},file,{original=false}={}) {
  if (!page && !file) throw Error('Specify --review FILE for a trusted standalone review.')
  if (!file && !/^(?:sketch|reviews\/[a-zA-Z0-9_-]+)\.html$/.test(page)) throw Error('Unknown review')
  const path=file?'review.html':page
  const source=readFileSync(file || new URL(path,docs),'utf8')
  const html=withSketch(original?source:withUse(source,path),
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
  if (paste) {
    // Set the value once. Simulating keyboard input for thousands of lines
    // can time out and include the entire message in a Playwright error.
    await tab.locator('#restore textarea').evaluate((field,value)=>{field.value=value},paste)
    await tab.locator('#restore button').click()
    await tab.locator('#restore').waitFor({state:'hidden'})
  }
}

class BrowserUnavailable extends Error {}

export async function launchBrowser() {
  try {
    const {chromium}=createRequire(import.meta.url)('playwright')
    const executablePath=process.env.CHROMIUM_PATH || ['/usr/bin/chromium','/usr/bin/google-chrome'].find(p=>existsSync(p))
    return await chromium.launch({executablePath,args:['--enable-unsafe-swiftshader']})
  } catch (error) {
    throw new BrowserUnavailable(error.message.split('\n')[0],{cause:error})
  }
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
    if (await tab.locator('#overflowNotes').isVisible())
      console.error('The PNG shows the numbered marks. Read the full notes in the original paste.')
    return Buffer.from(png.split(',')[1],'base64')
  } finally { await browser.close() }
}

async function preview(sketch,file,ink) {
  if (!ink) {
    try { return ['sketch.png',await renderPaste(sketch,file)] }
    catch (error) {
      // Do not conceal a stale view or a damaged paste behind a fallback.
      if (!(error instanceof BrowserUnavailable)) throw error
      console.error('Browser unavailable. '+error.message)
    }
  }
  console.error('Numbered marks only. Read the notes in chat. Ask for the PNG to see the original view.')
  const svg=inkOnly(sketch)
  // Some agent image viewers accept only raster files. Use the existing
  // locked converter offline. A Node-only checkout can still read the SVG.
  const result=spawnSync('uv',['run','--locked','--offline','cairosvg','-f','png','-'],
    {input:svg,cwd:new URL('../',docs),maxBuffer:8*1024*1024})
  return result.status===0?['ink-only.png',result.stdout]:['ink-only.svg',svg]
}

async function main(args) {
  const ink=args[0]==='--ink'
  const file=args[0]==='--review' && args[1]
  if (args.length!==(file?2:ink?1:0)) throw Error('Usage: node cad_inspection/read-sketch.mjs [--ink | --review FILE] < paste.txt')
  const sketch=await readPaste(readFileSync(0,'utf8'))
  const [name,image]=await preview(sketch,file,ink)
  const path=join(mkdtempSync(join(tmpdir(),'vibe-sketch-')),name)
  writeFileSync(path,image)
  console.log(path)
}

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  main(process.argv.slice(2)).catch(error=>{
    console.error(error.message)
    process.exitCode=1
  })
}
