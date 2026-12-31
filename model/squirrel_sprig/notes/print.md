# What reached the plates

**Study only · DENY.** The body has support-dependent walls and the fit is sensitive to small errors. No printed result or Orca desktop STEP import is on record. These settings identify the studies.

![PETG supports and overhangs in side view, TPU brush in bed view](../../../docs/images/sprig/deposition.webp)

## Two separate jobs

OrcaSlicer 2.4.2, QIDI Q2C 0.4 mm, centred on High Temp Plate. The plate choice is an assumption. Both use a 0.20 mm first layer and subsequent layers, two walls, 7% adaptive cubic and 0.04 mm elephant-foot compensation. The profiles are [PETG body](../profiles/seat.json) and [TPU brush](../profiles/plume.json).

| Solid in the supplied orientation | Material and temperature | Orca estimate | Support |
| --- | --- | --- | --- |
| [Body](../body.step), feet down | Generic PETG, 245 then 250 °C, bed 80 °C | 26.99 g including support and startup, 1 h 54 min 27 s | Automatic trees at 32°, bridge limit 6 mm, 0.20 mm vertical gap, two upper interface layers, 0.28 mm interface spacing |
| [Brush](../tail.step), small flat down | TPU 95A, 230 °C, bed 35 °C, maximum 9 mm³/s | 11.08 g including startup, 27 min 3 s | Off. The separate automatic probe also drew no supports. |

Both start temperatures matched the Q2C commands. No log notices showed up. The PETG evaluation returned **2, review required**, because support was generated. The TPU evaluation returned 0. [Recorded identities and results](evidence.json) include exact profile, effective settings, toolpath and mesh hashes. The support screen counts model and tree paths separately. It excludes the startup allowance from deposited material mass.

## The support that looked harmless from outside

![Rejected 38 degree tree paths in green, including the hidden root](../../../docs/images/sprig/rejected-support.webp)

The 38° tree ran up inside the hip. Pulling that tree out through the tapered opening risks damaging the guide. The other three strategies kept it clear. Compare the longest runs without measured backing in each height band. All four use the same body mesh.

| Support, maximum bridge | Inside guide, 0–26 mm | Below 2 mm | Paws, 30–52 mm | Head, above 52 mm |
| --- | ---: | ---: | ---: | ---: |
| 38° tree, 4 mm | 2740 mm of support paths | 1.02 mm | 2.10 mm | 2.26 mm |
| 29° tree, 10 mm | 0 mm | 3.83 mm | 1.16 mm | 2.03 mm |
| 38° normal from plate, 10 mm | 0 mm | 1.35 mm | 5.93 mm | 5.60 mm |
| **32° tree, 6 mm** | **0 mm** | **1.30 mm** | **2.55 mm** | **2.17 mm** |

[Earlier runs](alternatives.json) preserve the process differences and exact slice identities. The 32° trial avoids the long run below the body and keeps the worst remaining run smaller than the other clear-channel options. No open runs over 0.30 mm were found between 2 and 30 mm. The probe checks the nominal channel and an additional half-bead plus 0.10 mm around it. The selected tree has no sampled path in either region. Removal around the muzzle and under the wrists remains unproven.

[The path reader](../paths.py) samples each extruded segment at most 0.13 mm apart. A wall, bottom surface or bridge sample is treated as backed if its horizontal footprint overlaps the nearest earlier bead by at least 0.05 mm in the preceding layer. A support directly below or one gap of 0.20 mm away also counts. This approximate test can miss a wider, more distant neighbour or overestimate how well a separated support carries the line. It does not measure heat, cooling, infill collapse or achievable bridge length.

Before crediting support, the longest affected PETG run is 11.11 mm. After crediting it, 66 runs longer than 0.30 mm remain, totalling 53.38 mm. The worst is at height 40.0 mm near a forepaw. No whole isolated contour was found under this sampling rule. The TPU walls and bottom have no flagged run above that threshold. Internal bridge infill is outside the wall screen.

## What fits inside the hip?

The stem and channel differ by 0.25 mm normal to each of ten flats. The actual extrusion programs leave much less room. [The check](../passage.py) samples deposited segments at 0.055 mm or closer, with a half-segment allowance. It projects both sets of beads into the plane across the guide. For each PETG sample it includes the stem sections that could pass it during axial insertion or removal. It seeks a separating projection along one of the ten normals.

| Region along the guide | Rounded strand model | Rectangular strand model |
| --- | ---: | ---: |
| Straight run 0.9–18 mm | 0.137 mm | 0.056 mm |
| Mouth 18–25.2 mm | 0.085 mm | 0.006 mm |

These are lower bounds on separation **within the sampled side-wall model**. The first model uses a circular section with a flat extension across the bead width. Lines narrower than their layer height use a circle of the larger diameter. The second model uses the full width and height in a box. A 0.55 mm deliberate offset loses the separating projection for both the straight run and mouth. [The saved screen](passage.json) retains the affected locations. It omits the axial stop contact, unmodelled swell, support scars, rocking, shrinkage, strings and insertion forces. There is too little demonstrated tolerance at the lip to recommend a print. Blindly widening it also loses the [gravity check](load.md#how-much-can-the-stem-rock).

## Exchange and identity

Each STEP reopens as one solid with no enclosed void. The body has 1060 faces including spline surfaces, and the brush has 152. The same geometry in the same orientation supplied each diagnostic STL. The Q2C CLI ran on those exact meshes. The largest coordinate differences in the exchange check were 0.000732 mm and 0.000482 mm respectively. Relative volume errors were below 0.0001. Diagnostic meshes stay out of version control.

| Input | SHA-256 |
| --- | --- |
| Body STEP | `515146391fa2881aa8d0cbe14489ad5ca9e7f175584016428891d69c1ec4ee42` |
| Body STL | `1f088a281c89c9a612b1e986677465dff9f260dc45ddc1af97036d67c07338e9` |
| Brush STEP | `1b470833a51e753ed5d01ccadf80d4835aec4b175c9e25612beb01684e0e081b` |
| Brush STL | `3476a41b34e125336667420472fc4c449c5e1d8fa8e22be0ef5c1afea536cb32` |

## Repeat the studies

Use a disposable worktree. The exporter publishes beside the source. Regeneration can change exact bytes or the assembly revision. Keep the retained run directories for reanalysis. Compare identities before using saved evidence with a new run.

```bash
set -eu
D=model/squirrel_sprig
P=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
S=$(mktemp -d)
uv sync --locked
slice_part() {
  ./evaluate_model.py "$D/$1.py" --views none --mesh --slice --slice-keep-run \
    --slice-printer "$P/qidi-q2c-0.4-nozzle.json" --slice-process "$D/profiles/$2.json" \
    --slice-filament "$3" --slice-bed 'High Temp Plate' --output-dir "$S" \
    --report "$S/$1.json" --summary
}
slice_part body seat "$P/generic-petg-qidi-q2c-0.4.json" || test "$?" -eq 2
slice_part tail plume model/tpu_damping_box/profiles/tpu95a.json
./evaluate_model.py "$D/assembly_guide.py" --compare all --output-dir "$S/guide" \
  --report "$S/assembly.json" --summary
./execute.py --threads 2 "$D/proof.py" "$S" "$S/assembly.json" "$S/checked"
./execute.py --threads 1 "$D/passage.py" "$S"
./execute.py --threads 1 "$D/retention.py"
./execute.py --threads 1 "$D/access.py"
```

The last three commands use the retained evidence and stop or require a new comparison when inputs differ. To reproduce the rejected variants, slice the same body mesh with the three settings from the table in order. For the broader brush replace the first four rows of `LAYERS` with `fuller.stations` from the saved comparison, then run that plate in its own scratch copy. Pass those three body reports and that brush report to [alternatives.py](../alternatives.py). Its outputs are historical comparisons only.

## Repeat the studio views

Use Blender 4.3.2 and ImageMagick. The first command checks the retained STEP identities.

```bash
D=model/squirrel_sprig
S=$(mktemp -d)
./execute.py "$D/gallery.py" "$S"
B="$D/notes/studio/board.py"
blender -b --python "$B" -- "$S" 500 3 21 chosen
montage "$S"/chosen{0,1,2}.png -tile 3x -geometry +0+0 -quality 83 "$S/final.webp"
blender -b --python "$B" -- "$S" 860 1 36 --gallery hero
blender -b --python "$B" -- "$S" 640 1 24 --gallery back open tuck profile free piloted seated eye
```

## Interactive checks

The [reader source](../review/app.mjs) and [video worker](../review/movie.mjs) use the same bend and translation functions. Build with esbuild 0.25.12 and the temporary `review.json` from the matching proof run. The assembly filename and embedded guide must agree with the reported assembly revision. Test the staged catalog and real build in a clean worktree before opening the workshop from a local server.

```bash
npm install --prefix "$S/pack" --no-audit --no-fund esbuild@0.25.12
ESBUILD="$S/pack/node_modules/.bin/esbuild" node "$D/review/build.mjs" "$S/checked/review.json" "$S/portable.html"
node "$D/review/geometry.mjs"
node "$D/review/browser.mjs" http://127.0.0.1:8318/ "$S/browser" --catalog
```

The last command needs Playwright, a Chromium with H.264 WebCodecs and the built workshop served at that address. The browser check visits the actual action controls. It compares 32 manual canvas rasters, two playback endpoints and two phone views. It reopens a shared mark and two numbered notes on each reader, and saves the full and single-action MP4s and the assembly video. The portable check uses the embedded assembly on narrow screens. A local file URL can be subject to a browser administrator's policy.
