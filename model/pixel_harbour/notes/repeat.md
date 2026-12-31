# Repeating the Harbour checks

[Results](checks.md) · [Hand comparison](control.md) · [Case and files](../README.md)

Run from the repository root using the [locked environment](../../../execution/README.md). Work in a fresh checkout for regeneration. The exporters replace files. Inspect the new results before accepting any changes to the evidence.

## Read the decision first

```sh
family=model/pixel_arc/verification.py
./execute.py --threads 1 --isolated "$family" --variant harbour --accept print
./execute.py --threads 1 --isolated "$family" --variant harbour --accept product
```

Both commands should report **DENY** with exit status 1 and reason `criterion_failed`. The [family contract](../../../product_verification/acceptance.md) applies to all eight user requirements. The bank check uses fresh geometry. The remaining checks read the retained measurements only if their recorded inputs still match. Any stale measurements invalidate the result. A denial due to stale evidence, an execution error or an incomplete selection does not reproduce the study.

For comparison, inspect the individual outcomes of these commands. A completed diagnostic can exit zero even when the evidence includes failures.

```sh
./execute.py --threads 1 --isolated "$family" --variant arc --check disc
./execute.py --threads 1 --isolated "$family" --variant arc --accept print
for model in bridge roll key; do
  ./execute.py --threads 1 --isolated "$family" --variant "$model" --check bank --check approach --check transfer
done
```

## Recreate the comparisons

```sh
p=model/pixel_harbour
work=$(mktemp -d)
for study in compare section entry limits touch compliance relief flotation; do
  ./execute.py --threads 1 "$p/$study.py"
done
```

The [yielding floor trials](second-search.md) have separate commands. To replay the recorded poses without solving for the arm again, unpack the inputs into a new directory. This keeps the original joint angles, including the failed fits.

```sh
node --input-type=module - "$work" <<'JS'
import fs from 'node:fs'
import path from 'node:path'
const trials=JSON.parse(fs.readFileSync('model/pixel_harbour/notes/hands.json'))
for(const [id,trial] of Object.entries(trials)){
  const file=path.join(process.argv[2],id+'.json')
  fs.mkdirSync(path.dirname(file),{recursive:true})
  fs.writeFileSync(file,JSON.stringify(trial.input))
}
JS
bash "$p/replay.sh" "$work"
node --input-type=module - "$work" <<'JS'
import fs from 'node:fs'
import path from 'node:path'
import assert from 'node:assert/strict'
const trials=JSON.parse(fs.readFileSync('model/pixel_harbour/notes/hands.json'))
for(const [id,trial] of Object.entries(trials))
  assert.deepEqual(JSON.parse(fs.readFileSync(path.join(process.argv[2],id+'.result'))),trial)
JS
```

The separate `rest.py` run groups four independent starts per wrist direction and swivel. Compare its `starts.json` with the retained record. These four poses have no connecting path.

For a new fit, use another empty directory. Numerical optimisation can select different postures. The open-ring insertion is a control for threading only. Keep the deliberately displaced control with it.

```sh
work=$(mktemp -d)
./execute.py --threads 1 "$p/control-grid.py" "$work/controls"
./execute.py --threads 1 "$p/rest.py" "$work/rest"
./execute.py --threads 1 "$p/calibrate.py" "$work/newctl" direct 0 pocket 0
./execute.py --threads 1 "$p/calibrate.py" "$work/newctl" angle 24 pocket 0
./execute.py --threads 1 "$p/calibrate.py" "$work/newctl" clear 0 open 0
./execute.py --threads 1 "$p/calibrate.py" "$work/newctl" lower 0 pocket 55
./execute.py --threads 1 "$p/insertion.py" "$work/newctl"
./execute.py --threads 1 "$p/inbetween.py" "$work/newctl"
./execute.py --threads 1 "$p/edge.py" "$work/outer"
./execute.py --threads 1 "$p/reach.py" --fit --mode sweep --fold 0 15 30 55 80 --save "$work/h3.json"
./execute.py --threads 1 "$p/reach.py" --fit --mode hook --fold 0 15 30 --save "$work/h4.json"
./execute.py --threads 1 "$p/reach.py" --fit --mode sweep --diagonal 24 --fold 0 15 30 --save "$work/h5.json"
for a in -24 0 24; do
  ./execute.py --threads 1 "$p/withdraw.py" --diagonal "$a" --mode sweep --save "$work/xsweep$a.json"
  ./execute.py --threads 1 "$p/threshold.py" --diagonal "$a" --mode sweep --save "$work/gsweep$a.json"
done
bash "$p/replay.sh" "$work"
```

Pass a second argument naming a directory to `gesture.mjs` to capture views of both hands and the pocket, for example `node "$p/gesture.mjs" "$work/h3.json" "$work" --fitted`. The raw images are 520 × 450 RGBA. Omitting `--fitted` on h3, h4 and h5 gives the early envelope. The other models use their own scene definitions.

## Check the build

```sh
p=model/pixel_harbour
out=.execution/harbour
mkdir -p "$out"
for study in parts guards retention room; do
  ./execute.py --threads 1 "$p/$study.py" "$out/$study.json"
done
./execute.py --threads 1 "$p/support.py" > "$out/support.json"
bash "$p/slice.sh" "$out"
./execute.py --threads 1 "$p/paths.py" "$out"
./evaluate_model.py "$p/guide.py" --views none --compare all --review --summary --report "$out/guide.json"
```

Inspect the bearing, TPU starts, exported geometry, gauges, clearance bounds and each intermediate assembly position. The [path audit](../paths.py) checks the actual kept slicer runs. It records source, STEP, mesh, profile and G-code hashes. A new export can have different bytes. Preserve the matching job and STEP together. Keep the assembly revision in the review filename. The rim collision must remain visible.

## Inspect the review

```sh
./execute.py --threads 1 "$p/review.py"
node "$p/views.mjs"
node --test tests/harbour-browser.test.mjs
node "$p/movie.mjs" "$out"
```

The [browser tests](../../../tests/harbour-browser.test.mjs) exercise the real page, the gauge and failure views, video poses, drawings and restoration from a link. The movie check exports both silent captioned MP4s and decodes frames. Inspect the videos and separate one-colour views. Compare the output of `room.py` with `docs/objects/pixel-harbour-room.json`. Changes to the shared viewer also require [replaying affected guides](../../../examples/fit/motion.md).

For a reviewed set of new inputs, `records.py hands "$work"` packs the 39 comparisons, and `records.py installation "$out/guide.json"` extracts the assembly measurements. Run both via `./execute.py --threads 1`. Reconcile all affected outputs, including stills, the fitting data, jobs and movies. Only then run `./execute.py --threads 1 "$p/records.py" index` and repeat both family decisions. The index detects later changes. It does not validate the physics.
