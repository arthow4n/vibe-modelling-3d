// Read the corrected columns in the specified Open Switch Curve Meter sheets.
// Usage and pinned datasets in README.md. Only built-in Node modules and unzip.
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

const [directory, secondMeter] = process.argv.slice(2)
if (!directory) throw Error('Pass the Force curve measurements directory')
const names = [
  'Cherry-MX-Blue-RGB', 'Cherry-MX-Red', 'Cherry-MX-Hyperglide-Brown',
  'Gateron-Yellow-2', 'Akko-KTT-CS-Jelly-Black', 'Gateron-Melodic',
  'Gateron-Oil-King', 'Gateron-Milky-Blue', 'Kailh-Archon-Art-Box-Brown',
  'Gateron-Milky-Clear', 'Cherry-MX-Hyperglide-Black-2'
]
const source = 'https://github.com/bluepylons/Open-Switch-Curve-Meter/tree/af772d91768f48b3223b7d64b3cdbd5cd1ad02eb/Force%20curve%20measurements'
const mN = 9.80665 // per gram-force

function read(name) {
  const xml = execFileSync('unzip', ['-p', resolve(directory, name + '.ods'), 'content.xml'],
    {encoding: 'utf8', maxBuffer: 8 * 1024 * 1024})
  const table = xml.match(/<table:table table:name="[^"]+"[^>]*>(.*?)<\/table:table>/s)[1]
  const rows = []
  for (const row of table.matchAll(/<table:table-row\b[^>]*?>(.*?)<\/table:table-row>/gs)) {
    const cols = []
    for (const cell of row[1].matchAll(/<table:table-cell\b([^>]*?)(?:\/>|>(.*?)<\/table:table-cell>)/gs)) {
      const repeat = Number(cell[1].match(/number-columns-repeated="(\d+)"/)?.[1] ?? 1)
      const value = cell[1].match(/office:value="([^"]+)"/)?.[1]
      const text = cell[2]?.replace(/<[^>]*>/g, '')
      for (let i = 0; i < repeat && cols.length < 11; i++) {
        cols.push(value === undefined ? text : Number(value))
      }
      if (cols.length >= 11) break
    }
    rows.push(cols)
  }
  const header = rows.shift().slice(5)
  function branch(start, direction, finalState) {
    if (header[start - 5] !== 'Corrected ' + direction + 'stroke X (mm)' ||
        header[start - 4] !== 'Corrected ' + direction + 'stroke force (gf)' ||
        header[start - 3] !== 'Corrected ' + direction + 'stroke actuated?') throw Error(name + ' columns')
    // Some workbooks stop recording release force below 0.02 mm.
    const samples = rows.filter(r => r[start] !== undefined && r[start] >= 0.1).map(r => r.slice(start, start + 3))
    const points = samples.map(([x, gf, state]) => {
      if (!Number.isFinite(x) || !Number.isFinite(gf) || ![0, 1].includes(state)) throw Error(name + ' sample')
      return {um: Math.round(x * 1000), load: gf * mN, state}
    })
    const last = points.findLastIndex(r => r.state !== finalState)
    if (last < 0 || last + 1 >= points.length) throw Error(name + ' transition')
    const edge = points[last + 1].um
    if (!finalState) points.reverse()
    if (points[0].um !== 100 || points.at(-1).um < 3000 ||
        points.some((r, i) => i && (r.um <= points[i-1].um || r.um - points[i-1].um > 10))) {
      throw Error(name + ' spacing')
    }
    const loads = []
    for (let low = 100; low < 3000; low += 50) {
      const bin = points.filter(r => r.um >= low && r.um <= low + 50).map(r => r.load)
      loads.push(finalState ? Math.ceil(Math.max(...bin)) : Math.floor(Math.min(...bin)))
    }
    if (loads.some(f => !Number.isFinite(f))) throw Error(name + ' coverage')
    return [edge, loads]
  }
  const [close, down] = branch(5, 'down', 1)
  const [open, up] = branch(8, 'up', 0)
  return {name, close, open, down, up}
}

const curves = names.map(read)
console.log('// Adapted from bluepylons, Open Switch Curve Meter. CC BY 4.0')
console.log('// ' + source)
console.log('// https://creativecommons.org/licenses/by/4.0/ · Reductions in reduce.mjs')
console.log('// Stable edges in µm. Down maxima and up minima in mN for 50 µm bins from 100 to 3000.')
console.log('export const curves = [')
for (const curve of curves) console.log('  ' + JSON.stringify(curve) + ',')
console.log(']')

// Cross-check the scale of the Blue barrier using ThereminGoat's second meter.
if (secondMeter) {
  const csv = readFileSync(secondMeter, 'utf8').trim().split(/\r?\n/)
  if (!csv[5].startsWith('No.,Force,Unit,Displacement,Unit,')) throw Error('CSV header')
  const rows = csv.slice(6).map(line => line.split(','))
  const end = rows.findIndex(r => Number(r[3]) >= 3)
  if (end < 1 || rows.slice(0, end).some(r => r[2] !== 'gf' || r[4] !== 'mm')) throw Error('CSV scale')
  const peak = Math.max(...rows.slice(0, end).map(r => Number(r[1])))
  console.error('Independent Blue maximum to 3 mm', peak, 'gf', Math.round(mN * peak), 'mN')
}
