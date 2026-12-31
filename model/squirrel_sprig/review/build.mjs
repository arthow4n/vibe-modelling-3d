// Ship a downloadable review on a feature branch with no live Pages deploy.
// The portable file and its worker have no network dependencies.
import {readFileSync,writeFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {resolve,dirname} from 'node:path'

const here=dirname(fileURLToPath(import.meta.url)), repo=resolve(here,'../../..')
const source=file=>readFileSync(resolve(here,file),'utf8')
const file=process.argv[2]
if(!file)throw Error('Provide review.json from proof.py')
const data=JSON.parse(readFileSync(file,'utf8'))
const art=name=>'data:image/webp;base64,'+readFileSync(resolve(repo,'docs/images/sprig',name+'.webp')).toString('base64')
const boards=['final','drink','kernel','updraft','turning','rill','sentry','dawn','eddy','sprig']
const bundle=entry=>execFileSync(process.env.ESBUILD||'esbuild',[
  resolve(here,entry+'.mjs'),'--bundle','--log-level=error','--platform=browser','--format=iife',
  '--target=es2022','--legal-comments=inline','--charset=utf8'
],{encoding:'utf8',maxBuffer:4*1024*1024})
const json=text=>JSON.stringify(text).replaceAll('<','\\u003c')
const sections={THEME:source('style.css'),APP:bundle('app'),WORKER:json(bundle('movie')),
 GUIDE:json(source('../../../docs/reviews/squirrel-sprig-89c125090a7f.html')),
 MODEL:json(data),ART:json(Object.fromEntries(boards.map(name=>[name,art(name)])))}
const page=source('page.html').replace(/src="@([a-z]+)"/g,(_,name)=>'src="'+art(name)+'"')
  .replace(/\/\*([A-Z]+)\*\//g,(_,key)=>{
    if(!sections[key])throw Error('Missing '+key)
    return sections[key]
  })
writeFileSync(process.argv[3]||resolve(repo,'docs/reviews/squirrel-sprig.html'),page)
