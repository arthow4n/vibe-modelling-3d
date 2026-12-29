// Check the inlined worker without a GPU or a system encoder.
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'

const read=path=>readFileSync(new URL('../'+path,import.meta.url),'utf8')
const source=read('docs/objects/mp4.mjs').replace(/^export /gm,'')+read('cad_inspection/assembly_movie.js')
function worker(overrides={}){
  return runInNewContext(source+'\n;({makeMovie,assemblyMP4})',{
    self:{},Blob,TextEncoder,postMessage(){},...overrides
  })
}

test('A silent MP4 indexes the encoded samples and sync frames before the video data',async()=>{
  const {assemblyMP4}=worker()
  const samples=[[10,20],[30,40,50],[60]].map(a=>Uint8Array.from(a))
  const config=Uint8Array.of(1,66,224,31)
  const blob=assemblyMP4(720,1280,24,config,samples,[1,3])
  assert.equal(blob.type,'video/mp4')
  const file=Buffer.from(await blob.arrayBuffer())
  function children(data){
    const boxes={}
    for(let i=0;i<data.length;){
      const size=data.readUInt32BE(i)
      assert.ok(size>=8&&i+size<=data.length)
      boxes[data.toString('ascii',i+4,i+8)]=data.subarray(i+8,i+size)
      i+=size
    }
    return boxes
  }
  const top=children(file)
  assert.deepEqual(Object.keys(top),['ftyp','moov','mdat'])
  assert.deepEqual([...top.mdat],samples.flatMap(a=>[...a]))
  const mdia=children(children(children(top.moov).trak).mdia)
  const st=children(children(mdia.minf).stbl)
  const avc=children(st.stsd.subarray(8)).avc1
  assert.deepEqual([avc.readUInt16BE(24),avc.readUInt16BE(26)],[720,1280])
  assert.deepEqual([...children(avc.subarray(78)).avcC],[...config])
  const words=(b,at,n)=>Array.from({length:n},(_,i)=>b.readUInt32BE(at+4*i))
  assert.deepEqual(words(mdia.mdhd,12,2),[24,3]) // time scale and duration
  assert.deepEqual(words(st.stts,4,3),[1,3,1]) // three one-tick frames
  assert.deepEqual(words(st.stss,4,3),[2,1,3]) // two seek points
  assert.deepEqual(words(st.stsz,4,5),[0,3,2,3,1])
  assert.deepEqual(words(st.stsc,4,4),[1,1,3,1])
  assert.deepEqual(words(st.stco,4,2),[1,file.length-top.mdat.length])
})

const settings={width:1280,height:720,framerate:24}
function simulate(problem,environment={}){
  const closed=[],times=[]
  class VideoFrame{
    constructor(canvas,{timestamp}){this.timestamp=timestamp}
    close(){closed.push('frame')}
  }
  class VideoEncoder{
    static async isConfigSupported(){return {supported:true}}
    constructor({output}){this.emit=output}
    configure(){}
    encode({timestamp},{keyFrame}){
      if(problem==='truncated'&&timestamp)return
      const chunk={
        timestamp:problem==='reordered'?timestamp+41667:timestamp,
        type:keyFrame?'key':'delta',byteLength:problem==='large'?1000000000:1,copyTo(){}
      }
      const description=Uint8Array.of(problem==='format'&&timestamp?2:1)
      this.emit(chunk,{decoderConfig:{description}})
    }
    async flush(){}
    close(){closed.push('encoder')}
  }
  const {makeMovie}=worker({VideoEncoder,VideoFrame,...environment})
  return {times,closed,run:()=>makeMovie(settings,{},.125,t=>times.push(t))}
}

test('Export uses the movie clock even if the device draws slowly and releases every frame',async()=>{
  const {run,times,closed}=simulate()
  assert.equal((await run()).type,'video/mp4')
  assert.deepEqual(times,[0,1/24,2/24])
  assert.deepEqual(closed,['frame','frame','frame','encoder'])
})

test('Give live motion time on the GPU without changing movie time, then resume at full speed',async()=>{
  const self={},waits=[]
  let now=0
  const {run,times}=simulate(null,{
    self,performance:{now:()=>now+=35},
    setTimeout(done,ms){
      waits.push(ms)
      self.onmessage({data:{reviewing:false}})
      done()
    }
  })
  await self.onmessage({data:{reviewing:true}})
  await run()
  assert.deepEqual(waits,[35])
  assert.deepEqual(times,[0,1/24,2/24])
})

test('An unsupported encoder, missing frames or a changed format cannot produce a misleading file',async()=>{
  await assert.rejects(worker().makeMovie(settings,{},1,()=>{}),/cannot create MP4/)
  for(const [problem,reason] of [['truncated',/cannot create MP4/],['reordered',/reordered/],
    ['format',/changed format/],['large',/export limit/]]){
    const {run,times,closed}=simulate(problem)
    await assert.rejects(run(),reason)
    assert.equal(closed.pop(),'encoder')
    assert.equal(closed.length,times.length)
  }
})
