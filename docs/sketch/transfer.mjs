// Sketch links are ordinary review links with a final fragment parameter.
// Neither feedback nor pixels are uploaded. An HTTPS URL is optional for a
// portable file, which can reopen its own fragment completely offline.
export const maxNotes = 20
export const maxText = 600
const maxPayload = 512 * 1024
const encoder = new TextEncoder()

async function bytesFrom(stream) {
  const chunks=[]
  let total=0
  const reader=stream.getReader()
  while (true) {
    const {value,done}=await reader.read()
    if (done) break
    total+=value.length
    if (total>maxPayload) {
      await reader.cancel()
      throw Error('Sketch too large')
    }
    chunks.push(value)
  }
  return new Uint8Array(await new Blob(chunks).arrayBuffer())
}

function pack({tool,width,points}) {
  const line=[tool==='arrow'?1:0,width*8]
  let x=0,y=0
  for (const [u,v] of points) {
    line.push(u*8-x,v*8-y)
    x=u*8
    y=v*8
  }
  return line
}

export function packSketch(frame, notes) {
  return [frame,notes.map(n=>[n.text,...n.strokes.map(pack)])]
}

export async function encodeSketch(frame, notes) {
  const data=packSketch(frame,notes)
  let bytes=encoder.encode(JSON.stringify(data))
  if (bytes.length>maxPayload) throw Error('Too much ink for a link. Send the image instead.')
  unpackSketch(data)
  const zip=typeof CompressionStream!=='undefined'
  if (zip) bytes=await bytesFrom(new Blob([bytes]).stream().pipeThrough(new CompressionStream('deflate')))
  let binary=''
  for (const byte of bytes) binary+=String.fromCharCode(byte)
  return (zip?'1z':'1u')+btoa(binary).replaceAll('+','-').replaceAll('/','_').replace(/=+$/,'')
}

function checkSketch(valid) {
  if (!valid) throw Error('Invalid or incomplete sketch')
}

export async function decodeSketch(code) {
  checkSketch(code.length<=maxPayload*1.4 && /^1[zu][A-Za-z0-9_-]+$/.test(code))
  const raw=atob(code.slice(2).replaceAll('-','+').replaceAll('_','/'))
  let bytes=Uint8Array.from(raw,c=>c.charCodeAt(0))
  if (code[1]==='z') bytes=await bytesFrom(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate')))
  checkSketch(bytes.length<=maxPayload)
  return unpackSketch(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)))
}

export function unpackSketch(data) {
  checkSketch(Array.isArray(data) && data.length===2)
  const [frame,groups]=data
  checkSketch(frame && [frame.width,frame.height].every(n=>Number.isInteger(n) && n>0 && n<=8192))
  checkSketch(Array.isArray(groups) && groups.length>0 && groups.length<=maxNotes)
  let strokes=0
  const notes=groups.map(group=>{
    checkSketch(Array.isArray(group))
    const [text,...lines]=group
    checkSketch(typeof text==='string' && text.length<=maxText)
    return {text,strokes:lines.map(line=>{
      checkSketch(++strokes<=2048 && Array.isArray(line) && line.length>=4 && line.length%2===0)
      const [arrow,width]=line
      checkSketch([0,1].includes(arrow) && line.every(Number.isSafeInteger) && width>=1 && width<=1024)
      let x=0,y=0
      const points=[]
      for (let i=2; i<line.length; i+=2) {
        x+=line[i]/8
        y+=line[i+1]/8
        checkSketch(Math.abs(x)<=65536 && Math.abs(y)<=65536)
        points.push([x,y])
      }
      return {tool:points.length===1?'dot':arrow?'arrow':'pen',width:width/8,points}
    })}
  })
  return {frame,notes}
}

export function linkWithInk(source, code) {
  const [path,fragment]=source.split('#')
  return path+'#'+(fragment?fragment+'&':'')+'sketch='+code
}

export function sketchCode(hash) {
  return new URLSearchParams(hash.replace(/^#/,'')).get('sketch')
}

export function sourceURL(fragment='') {
  // Never send cookies, queries, file paths or temporary access parameters.
  const path=/^https?:$/.test(location.protocol)?location.origin+location.pathname:''
  return path+fragment
}
