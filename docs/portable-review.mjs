// Archived, revisioned HTML files remain byte-for-byte intact in Git.
// The Pages build and the local chat reader both prepare the displayed copy.
// Like new exports it must keep working after Save As, without a network.
export function withSketch(page,read) {
  if (!page.includes('id="canvas"') || page.includes('id="sketch-editor"') ||
      !page.includes('<script type="application/json" id="data">')) return page
  const files=read('docs/sketch/portable.txt').trim().split(/\r?\n/)
  const script=files.map(name=>read('docs/sketch/'+name)).join('\n')
    .replace(/^import \{[^}]+\} from '\.\/[\w-]+\.mjs'$/gm,'')
  if (/<\/script/i.test(script) || /^import\b/m.test(script)) throw Error('Cannot inline the sketch editor')

  // Expose the pure half of the existing picker with its own frozen inputs.
  // Limit this compatibility shim to the known archived viewer.
  const signature='\nfunction pick(x,y){'
  const start=page.indexOf(signature)
  const end=page.indexOf('\n  if(hit){',start)
  if (start<0 || end<0 || !page.slice(start,end).includes('depth=z;hit={name,point};') || !page.includes('</body>'))
    throw Error('Unknown portable review. Regenerate it with --review.')
  const inputs='{w,h,pan,scale,axes,center,items,hidden,clip}'
  return (page.slice(0,start)+'\nfunction surfaceAt('+inputs+',x,y){'+page.slice(start+signature.length,end)+
    '\n  return hit\n}'+signature+'\n  const hit=surfaceAt('+inputs+',x,y)'+page.slice(end))
    .replace('</body>',()=>'<script type="module" id="sketch-editor">\n'+script+'\n</script>\n</body>')
}
