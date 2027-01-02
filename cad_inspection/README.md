# Reusable CAD inspections

Request named, annotated views of actual model geometry without writing another
cut/rotate/export script. Orthographic cameras, framing, sections and annotations
compose with existing assembly/check APIs. The evaluator owns execution, caching
and publication. Rendering success is not requirement acceptance or physical
validation.

## Review in chat

```sh
./evaluate_model.py model/storage_tray/storage_tray.py --review --summary
./evaluate_model.py model/dental_travel_case/inset_mini_views.py --review --summary \
  --inspect outside --inspect drive --inspect seated --inspect short --inspect released
```

Open the **current** `review_image.path` to judge the silhouette, footprint,
proportions and reach. For a plain model it shows four angles. Named views give
one panel each, in order. Whole objects share one physical scale. Explicit
`Frame` regions fill their panels, with any enlargement marked relative to
the smallest scale on the board. The board uses pixel padding. It shows
planar sections as CAD contours and cutaways as solids at the inspected pose.
[Series](#try-a-whole-action) keep a common centre across poses. Try an
assembly with its contents and surroundings before spending time on details.
For close fits, dimensions or annotations use the CAD drawings below.

Use `review.path` locally to turn the object, point or try motion. For the
owner, link straight to the [published view](#share-a-review-on-github-pages)
with your recommendation and the GitHub record. The two local files default
to `renders/scratch/<stem>_review.{png,html}`. The shaded board uses CadQuery's VTK
in a separate process. If EGL fails, check `review.warning` and use the drawings.
No browser, server or additional service is needed to generate the review.

* Open the local HTML in a current browser with WebGL 2. It contains the
  display meshes, drawings and sketch editor and requires no network.
  If 3D is unavailable it can still show embedded images. GitHub may show raw HTML.
* Drag to orbit, pan with Shift-drag or two fingers, pinch or scroll to zoom.
  **Only** isolates and frames a part. **Show all** fits all parts.
  Hide the desk, contents or hand gauges to see the object's size. The
  approximate XYZ bounds use the **whole selected parts** at the current
  pose in world coordinates, even in a section. Try one finish to see if the form still
  explains the controls. The free cut slider leaves open edges. **CAD cutaway**
  uses the section solids with hatched faces at the cut. For a checked
  pair with positive CAD overlap, yellow stripes can locate shared area
  on the visible cut faces. Try **End of stroke**. The marker needs stencil
  support, uses display triangles and can miss contact outside this plane.
  Use the reported volume for the complete parts.
* Choose **Mark / measure** and tap a surface. Tap a second point for
  distance. The viewer returns to browsing when you finish the pair or
  copy the point. **Clear** removes the points. **Copy for chat** identifies
  this review, view, part, sampled position and approximate world coordinates.
  Recheck on native geometry before editing. A point on a section can be
  inside the original solid. Distances are straight chords on a display mesh.
* Choose **Draw** to [share a sketch](#share-a-sketch) of this pose.
  The snapshot includes your measurement and any cutaway. A saved HTML
  file copies a fragment you can reopen with the same file.
* Try **Open by hand**. Drag through the actual CAD sections to follow the
  pink gauge and the spring. Each position has its own check against the
  uncut body. The last positions deliberately show an impossible grip.
  Arrows overlay the geometry and can point through surfaces. Turn them off
  to inspect shape. Labels and highlights stay in the drawings.
* With a [motion inspection](#compose-with-engineering-evidence), the slider
  visits only the supplied samples. The moving geometry follows the recorded
  world poses. Try the same lift across the three lock positions above. A
  failed lift means the bolt obstructs the loop. There is no contact response
  or force prediction. Read `check.status` separately from image `ok`.
  For this rigid replay **Sheet** returns to the fixed selected sample.
  For a planar section or motion across a cut plane the browser opens
  the drawing. Choose **3D model** to explore the uncut parts. A link
  to a specific motion sample opens the 3D view when available.

The plain review follows the evaluator's selection including named assemblies
or legacy `show_object` calls. Use distinct names. Six-digit hex colors carry
through, surfaces are opaque. A selected `result` excludes other shown objects.
Named inspections use the specified components, cameras and colors. They may
show different assemblies entirely. Review files are never manufacturing inputs.

## Assembly from loose parts

**Can the last part get in?** Try the [quarter-turn key](../examples/quarter_turn.py).
It fits under the plate. Lower it crosswise and it collides with both
sides of the slot. Align it, lower it, then turn.

```sh
./evaluate_model.py examples/quarter_turn.py --compare all --summary
./evaluate_model.py model/double_ended_connector/assembly_guide.py --compare seat --compare seat-trial --summary
```

1. Make a [named configuration](../assembly_geometry/README.md#from-loose-parts-to-a-fitted-assembly)
   of the intended fit. Include the pin, fasteners and parts installed
   earlier. Keep the print layout separate. For a rough design try the
   tightest join first. Use a simple section or sequence for a trivial
   drop-in. Keep the same physical explanation even for a hand check.
2. Describe each pickup and installation **forward**, starting clear of
   the other unit. Each `Join` takes everything already attached to the
   named part. Give the camera a view across the travel. Say which way
   up, how to hold the work, and what signals a correct seat or a jam.
   The [connector](../model/double_ended_connector/assembly_guide.py)
   carries a stem and sleeve together. Its thread moves turn and advance
   at the same time. The key uses two successive moves.

```python
# Given the key example's locked configuration, drop, turn and view
from assembly_geometry import Join, PairRequirement
from cad_inspection import AssemblyStep, assembly_inspections

step = AssemblyStep(Join('key', 'plate', (drop, turn)), view, 'Insert and turn',
                    'Align with the slot. Lower fully, then turn 90°.')
inspections = assembly_inspections(locked, {'key': step}, title='Quarter-turn latch',
    assumptions='Hold the plate clear of the bench. Retention untested.',
    requirement=PairRequirement('Allow touch at the slot', max_overlap_mm3=0))
```

3. Use `--compare <step>` as you design. Try a different order or
   approach with `trial_of='<step>'` on a second plan. Merge the returned
   recipes with the main ones. Only that alternative join runs, named
   `<step>-trial`. It assumes its own preceding placements. Finish with
   `--compare all --summary`. Read `assembly.steps`, `assembly.trials` and
   each `check`. A successful command can report a failed path. A later
   step assumes the preceding joins can actually be made. Add
   `--report /path/to/answer.json` for every pair, pose and probe.
4. Watch **Play all** on a narrow screen before handoff. A complete
   plan gets a continuous walkthrough in the same HTML, with the link
   in `review.walkthrough.link` (`#play=all`). It lays out the parts,
   follows each join in assembly order and shows the target at the end.
   Rejected trials stay in the manual comparison. A failed check gets
   a closer look. Playback continues **assuming that step can be made**.
   Tap to pause, change speed or scrub across the whole build.
   **Free view** holds the exact frame, even halfway through a move.
   **Inspect step** opens the step controls and fit checks.
   Choose **Resume all** to return to the walkthrough.
   The walkthrough and single steps share a speed from 0.5× to 8×.
   Both start at 1.5×. Choosing a speed saves just that number for
   the other assembly pages and tabs on the same origin, under
   `arthow4n/vibe-modelling-3d:assembly-speed:v1` in local storage.
   The controls still work with storage blocked.
5. Inspect the board as well. Each row shows the start, an intermediate
   check and the attempted seat. **Steps** shows the parts and the
   target. In manual review, **Play** stops at the first
   failed or unresolved sample. Drag through the motion, or use **−**
   and **+** for checked positions. **See inside** superimposes the two
   units. Red shows the projected CAD overlap at that check, even when
   buried. **What was checked?** lists the pairs and limits and lets
   you copy a link. Use the reported fragment, e.g.
   `#view=seat-trial&sample=9`, on that revision only. Sample indices
   start at zero. With EGL and an all-assembly review, a browser without
   WebGL can play the three recorded stills per join.

For two complete builds on one page, combine two inspection dictionaries
with distinct step names. See [the Pixel case and trial](../model/pixel_three/assembly_guide.py).
The first route opens with `#play=all`. Use the first step of another route
as its `start`, e.g. `#play=all&start=trial-hoop`. The evaluator lists
both under `review.walkthroughs`. A separate `trial_of` comparison stays
outside both movies.

For a pin finished in place, pass an `as_inserted` configuration with
the plain tip and a `forming` instruction to that step. Keep the receiver
unchanged. The insertion uses the entry shape. The evaluator checks the
finished shape against every receiver, and the next join must carry the
finished part. The report lists these separate checks in `formed_fit`.
The change of shape itself, heat and tool access remain untested.

To look under a part, choose **Free view** or drag the moving model.
Drag to turn it. Use two fingers to pan and pinch to zoom. On a computer,
Shift-drag to pan and scroll to zoom. Choose **Mark**, tap a surface
and use **Copy link** to share the frame, camera and point. **Draw** lets
you sketch directly on that frame. Use **Copy for chat** in the editor to
include your marks and notes in the link. **Guide view** restores the
guide camera at the same instant. **Play** resumes with that camera.

Free view needs WebGL 2. A point on the opening layout or a transition
describes the displayed arrangement. For measured fit, use **Inspect step**
and choose a checked position.

For a copy to watch offline, choose **Video** → **Create MP4**. Pick
portrait or landscape and adjust the speed for this copy. The silent
720p video follows the proposed sequence with the same directions
and fit warnings by default. Choose **3D view only** to omit captions,
warnings and arrows. Keep the page open. **Hide** lets you continue
inspecting while the browser makes the file. Choose **Save** when it
finishes, then **Save MP4** or **Share** if available.

The browser renders and encodes at 24 frames per second in a worker.
It needs WebGL 2 on an OffscreenCanvas and a WebCodecs H.264 encoder.
Export can take longer than playback and shares the device’s graphics
resources. The limit is 96 MB of encoded frames. No upload or advance
render is needed. The interactive guide works without video support.
Use its position links for rejected routes and individual measurements.

Open with what the object does. For example, give `assembly_inspections`
an `overview` like “Two hooks join a cord to a key ring. A threaded
sleeve locks each hook.” The camera follows the moving parts. If a sleeve hides
the thread, use `fade='moving'` on its `AssemblyStep`. For a pin going
into a bearing, use `fade='fixed'`. This changes visibility only.
Use `cues=('Slide over the square end.', 'Turn twice.')` for one short
caption per move. Without cues the player uses the step instruction.
Use `fit_note` to explain a measured failure, such as a pad that must
flex. Give `assembly_inspections` a `finish_camera` and `finish_note`
when the last fastener faces away from the useful final view. See the
[folding ring](../model/pixel_pocket/assembly_guide.py) for an example.

The opening layout, changes of viewpoint and time spent on each move
are for explanation. They do not model a bench layout, handling speed
or the handoff between separate units. Verify that every turn is visible,
that the captions say which way up and that you can spot a blocked fit.
Send the walkthrough and a direct link to any uncertain position.

The checks cover the sampled rigid placements of the two units. Refine
near thin obstacles, turns and changes of contact. The frames in between
are for display. A known shape can justify stronger evidence, such as
the [full cylinder swept by a straight pin](../model/pixel_pocket/fit.py).
Test capture, tool and finger access, required flex, print variation and
force separately. Keep any necessary interference visible. Show the
setup, stop condition and remaining physical test in the object record.
For moving joints within a unit or deforming parts, use
[object-specific poses](#try-a-whole-action) with their own checks.

## Product use

Choose **How to use** beside the model or in its assembly guide. For example,
[open the sliding case](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-carry.html#slide&play=use),
lift out the glasses, return them and close the case. Pick a step to pause
there. **Play this step** isolates the action. **Inspect step** opens the
original controls at the same pose. **Back to guide** restores the paused
guide. Drag to pause and turn the object. Pan with two fingers or
Shift-drag, then pinch or scroll to zoom. **Copy for chat** keeps this
view. **Play** returns to the guide camera. Use **Mark** or **Draw** in
either view.

**Video** saves the whole guide or a selected step with the guide’s camera
and instructions. Choose **3D view only** to leave out the instructions.
From manual inspection the dialog preselects a matching action.
Export uses the same [silent MP4 encoder](../docs/objects/mp4.mjs)
and limits as assembly, with a 2D OffscreenCanvas and WebCodecs H.264.

For a new review, show one ordinary task from start to finish. Include the
contents, support and release. Separate independent goals when one would
reset the other. Keep failed attempts and clearance checks in inspection.
Show known limitations in the guide as well as in the object record.

- For a new orbit review with one guide, keep the loader beside the
  scene. The page and video worker both call it. Adding the review
  then leaves other guides and their evidence unchanged. For example,
  in a module without page controls such as `study.mjs`, write

  ```js
  import {standalone} from './use-video.mjs'
  import {build} from './study-scene.mjs'

  export const load=standalone(import.meta.url,async()=>{
    const response=await fetch(new URL('./study.json',import.meta.url))
    if(!response.ok)throw Error('Could not load the study')
    return build(await response.json()) // {id,guide,pose}
  })
  ```

  Import `load` directly from `./study.mjs` in the page controller.
  Pass `usePlayer` and `usage: () => source` to `linkView` after
  `const source=await load()`. Keep imports literal and list fetched
  meshes in the interaction study's assets. Follow
  [the sliding case](../docs/reviews/sunglasses-carry.html) for the shared
  stage, use controls, assembly link and worker permissions.
- Existing families and reviews with multiple goals use
  [use-model.mjs](../docs/objects/use-model.mjs) and
  [use-guides.mjs](../docs/objects/use-guides.mjs). Changes there require
  fresh shared evidence. Each cue runs the original control up to a named
  stop over a number of seconds, with a direction and optional camera
  change. Playback, seeking, shared poses and video all use
  [one timeline](../docs/objects/use-sequence.mjs).
- Append `&play=use` to the product fragment. For one step add its ID,
  e.g. `#slide&play=use&action=take`. **Copy for chat** includes the native
  pose, time, camera and any mark. A time or reduced motion opens paused.
  Run `node --test tests/use-*.test.mjs` with Playwright and Chromium.
  Check the workshop links at desktop and phone widths, reopen a sketch
  and decode both a single action and a full video.

The Pages build and local chat reader add the walkthrough to six older
reviews when preparing the displayed copy. Their checked-in HTML and
private controls stay frozen. See [the playback comparison](../examples/fit/motion.md#playback-on-older-reviews)
for the browser checks that keep the guide and manual poses together.

## Save an image

Choose **Image** to capture the model as it appears when you tap, including
visible surface marks. The PNG leaves out the player controls. Playback
can continue while you look at the preview. Use **Copy image** to paste
it into a chat or **Download image** to keep the file. If your browser
blocks clipboard access, download the PNG and attach it instead.

## Share a sketch

Start with **Sketch an idea** in the workshop or **Draw** beside a model.
Drawing freezes the view. Circle a detail, trace a new edge or draw a curved
**Arrow** to show movement. Use two fingers to move or zoom the paper,
or choose **Pan** to move it with one finger. Choose **Pen** to draw again.
To aim at a surface, hold your finger still until the magnifier appears,
then slide and lift. On a computer use Shift-drag and the wheel to navigate.

Tap **Explain marks** to type or dictate a note for the lines you just drew.
For example, circle the guard and say “Trim towards this arc so it sits
flatter in my pocket.” Choose **New note**, tap the hinge and add “Keep
this pin and the ring opening.” Tap a number to add to that group.
When the drawing gets crowded, tap the note count to find an explanation
in the list. The selected number has a ring around it.

Want to draw everything first? Choose **New note** then **Pick marks**.
Tap the lines, points or arrows that belong together, then **Explain marks**.
To move a line into an existing note, open that note and choose **Pick
marks from other notes**. **Undo** reverses a move, an eraser sweep or a
deleted note. The other numbers and colours stay the same.

**Clear** at the top removes all the notes and ink and fits the original
view. **Undo** brings the whole sketch back while the editor is open.
**Resume sketch** returns to the last drawing you edited on this page in
this tab when session storage is available.

**Copy for chat** puts the notes and drawing in one paste. Send the entire
message unchanged, including the link after the notes. Short sketches store
the words, frame, camera and ink in the URL fragment after `#`. Compression
and URL-safe encoding save space but anyone with that link can read it.
Nothing is uploaded by the editor.

When the URL would exceed 4,000 characters or the notes exceed 32,000 UTF-16
units, the editor keeps the words in numbered blocks beside the link.
The link opens the view and marks. Paste the whole message into **Restore
notes** to edit the comments again. The local reader does this automatically.
Detailed ink can still make a long link. If chat trims the message, send the
paste as a text file. If the notes exceed one PNG, keep the text with the
numbered image.

For chats that take pictures, choose **Image** in the editor.
**Frame + marks** keeps just the frame and your ink. **With notes**
includes the margins, numbered comments and an enlarged detail for small,
tightly grouped marks. Copy, download or share the PNG. It preserves the
original even after a model changes.

### Receive a sketch

Read the numbered requests, then **look at the marks**. The first example
below is a new idea. The second shows a change to an existing model.
Open a shared link in a browser or save the paste locally and run this
from a matching checkout.

```sh
node cad_inspection/read-sketch.mjs < paste.txt
```

Open the PNG at the printed path. This uses Node 22+, Playwright and
Chromium (`CHROMIUM_PATH` can select an installed browser). It loads the
review and assets from this checkout, ignoring the pasted host.
If the browser is unavailable or you pass `--ink`, the reader shows just
the numbered marks. It uses the repository's CairoSVG offline for a PNG,
or writes SVG with Node alone. Read the corresponding notes in the paste.
If the link was truncated or the view has changed, ask for the original PNG.

Try two example pastes from the editor. The [cable clip](../examples/sketch/cable-clip.txt)
starts on a blank sheet. The [Pixel ring](../examples/sketch/pixel-ring.txt)
shows which edge could shrink and which opening to keep. The detachable grip
remains retired.

```sh
node cad_inspection/read-sketch.mjs < examples/sketch/cable-clip.txt
node cad_inspection/read-sketch.mjs < examples/sketch/pixel-ring.txt
```

For a trusted standalone file, use
`node cad_inspection/read-sketch.mjs --review path/to/review.html < paste.txt`.
Use the revision in the message to find the matching file. The editor is
embedded in new reviews. Pages adds it to the displayed copies of older
exports. Previously downloaded files stay as they were.

**Which part should change?** In the Pixel example the red outline crosses
the socket. The author asks to trim the guard and keep the opening. The
socket appears under the line because of the camera angle. Check the guard
in section before changing its profile.

The location key samples the visible surface at a dot, loop centre, line
midpoint or arrow end. Coordinates are approximate XYZ in millimetres in
the displayed assembly. Poses and comparison layouts can move the parts.
Use the named part and view to find the native geometry and verify dimensions.
In a section drawing the key names the panel. A freehand idea has no
implied scale.

### Keep sketches working in new reviews

The [workshop editor](../docs/sketch/editor.mjs) takes a picture of the
stage, the original frame size, a view link and an optional function for
sampling visible geometry. Custom pages using [`linkView`](../docs/objects/view-link.mjs)
get **Draw** beside their share button. Keep the canvas and any section
drawings together in `.scene`. For inline SVG sections allow `data:` in
`img-src` so the [adapter](../docs/sketch/review.mjs) can draw them on a
canvas. Check the pose, the marks and the part names on a second screen.

Single-file reviews use [the same sources](../docs/sketch/portable.txt)
in dependency order. The Python exporter and Pages builder combine them
into one module and embed the same [point controls](../docs/sketch/selection.js)
beside the CAD picker. Keep imports local and names distinct across the
module files. Run `node --test tests/sketch*.test.mjs tests/pages.test.mjs` with
Playwright and Chromium for the touch, clipboard and replay checks.

## Share a review on GitHub Pages

For a useful public review, give the owner an ordinary link. The
[Pages workflow](../.github/workflows/pages.yml) publishes only [`docs/`](../docs/)
on `master`. Keep **GitHub Actions** as the Pages source. New links can go
directly to the file.

Use [documentation writing](../.agents/skills/documentation-writing/SKILL.md)
when choosing the title, captions, controls and each view's explanation.
Introduce the object, purpose, size, status and ordinary action. Check the
rendered result in isolation, including links that skip the opening view.
Separate prescribed movement, calculations and print reports.
For custom pages reuse [camera and surface links](../docs/objects/view-link.mjs)
where useful. A fixed camera makes a [small change](https://arthow4n.github.io/vibe-modelling-3d/reviews/sunglasses-e.html#back&side=1)
easy to compare. Try the [actual finish](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-grip.html#remove&detail=1&plain=1)
before using colour to explain the joint.

1. Inspect the result. Check that sharing the **entire** review is appropriate.
   The HTML contains hidden parts, references, drawings and commentary too.
   Respect licences and do not publish private or unapproved material.
2. Copy the current `review.path` alone to `docs/reviews/<object>-<revision>.html`
   using `review.revision`. A custom, public model demo can use a descriptive
   filename and local assets. Keep private drafts in scratch.
3. In the same commit, add one [review row](../README.md#open-3d-reviews-from-a-link)
   per published HTML file. Link to the useful pose, name the subject, explain
   the decision and link representative views in `docs/images/`.
   Link the page from the object's current record. Update its [model
   row](../README.md#models) and [current work](../README.md#on-the-bench).
   The catalogue uses one table cell per row so the files stay visible
   on phones. Put `<br>` between the name, status, description and links.
   In a model row, distinguish the test piece from the full object and
   group files by print job or variant. Include credits and direct links
   for use and assembly. In a review row, label the image links **Stills**.

   A paragraph under **On the bench** promotes the first review it links.
   Give that paragraph a bold descriptive title followed by the explanation
   you want on the homepage. End with links separated by `·`, including
   the print record. Other reviews stay available below the catalogue.
   An assembly link ending in `#play=all` goes under **All assembly guides**.
   In the status field, link the manual review first, then **How to use**
   with `&play=use` when available, and the matching instructions labelled **Print files** or **Print 4 parts** with the
   actual count. The player reuses those links. For a separate trial,
   add a direct playback link with the starting step. The build adds
   the title, status and introduction to the published copy. Keep the
   original HTML and revision in Git.

   The first image is the cover. For each additional thumbnail on a
   promoted review, append the matching view fragment to the image link,
   e.g. `docs/images/dental/tube.webp#reach&at=2` for `dental-cup.html#reach&at=2`.
   Captions can change independently. On other reviews a fragment opens
   that pose directly from the still. Leave it off to open the review link.
   For a replacement, retire stale entries and images together. Preserve
   valuable comparisons and give archived links an immutable commit.
4. Stage the files, then run `node docs/build-index.mjs --check`. The Pages
   job runs `node docs/build-index.mjs` with a sparse checkout of `docs`,
   `product_verification` and root files. It checks tracked paths via Git
   and [print recommendations](../product_verification/acceptance.md)
   against staged evidence. Try this in a disposable copy before publishing.
   Do not edit the generated lists in HTML.
   When changing the builder or portable template, run
   `node --test tests/pages.test.mjs` for the title, view and thumbnail checks.
   Verify the current plate, cleanup steps and linked print files still
   match each other after edits.
5. Use `https://arthow4n.github.io/vibe-modelling-3d/reviews/<filename>`.
   Append `#play=all` for a complete assembly walkthrough. With reduced
   motion enabled the walkthrough opens paused. Without a fragment the
   review opens in manual mode.
   Link straight to a view in `review.scenes` with `#view=drive-06` or to an
   exact rigid motion sample with `#view=short&at=0.5` (parameter value).
   Verify the deployed revision in a browser before calling it live.
   Check desktop and mobile. Follow the index link, try the action, reopen
   a shared view and try the fallback without 3D. Send the
   GitHub and Pages links with the decision. Keep private work private.
   If a deployment fails, fix the publishing path or report the blocker.

## Compare before detailing

Start with `./evaluate_model.py path/to/rough.py --compare all --first-look`.
Open `review_image.path`. The numbered board keeps one scale and hides
captions, arrows and verdicts. Compare with [real use](../examples/fit/motion.md#before-fitting-the-hand).
For an assembly, the middle panel shows the middle sample. The annotated
review may show a different pose selected for the worst overlap.
Which part looks heavy or unnecessary? Where would you reach? What
supports the load when contact changes? Name something hidden that could
reverse your reading. Choose a section, other side or in-between pose and
[measure the difference](../execution/README.md#try-to-disprove-a-design).
Use `view='name'` in the experiment to point to that inspection. Rerun
without `--first-look` to see the explanation and numbers. Keep the same
camera and conditions through the revision.

Use `--compare all --summary` for the shaded board and interactive review.
Or select only the useful scenes with `--compare flat --compare standing`.
This runs the same factories and checks as `--inspect`. It skips individual
drawings except for sections, hidden edges, labels and highlights. If you
need every drawing, including on a host without EGL, use `--inspect all --review`.

Put rough alternatives on the **same datum**. Give each the same contents
and camera. Use one explicit world region big enough for all of them to keep
the background fixed. In the interactive review, switching between ordinary
views with the same region, camera and section preserves the orbit, zoom,
free cut and hidden parts. Hide the contents once to compare inside. Change
views to clear measurements. **Reset** restores the starting view.

For example, try the same stack under a shelf. This is a space claim only.
Use a [separate folder](../execution/README.md#cad-iterations-and-incremental-outputs)
for a scratch study. Run
`./evaluate_model.py /path/to/rough.py --compare all --summary`.

```python
from functools import partial
import cadquery as cq
from cad_inspection import Camera, Frame, Inspection, Region, View

view = View(Camera((1, -2, .11)), frame=Frame(Region((-55, -35, 0), (55, 35, 100))),
            colors=(('stack', '#c2855c'), ('shelf', '#648787')))
result = cq.Workplane().box(80, 50, 30, centered=(True, True, False))
upright = result.rotate((0, 0, 0), (0, 1, 0), 90).translate((-15, 0, 40))
shelf = cq.Workplane().box(110, 70, 10).translate((0, 0, 95))

def look(name, shape):
    scene = cq.Assembly(name='study').add(shape, name='stack').add(shelf, name='shelf')
    return Inspection(scene, view, purpose='Can you lift a card out?', title=name)

inspections = {name: partial(look, name, shape)
               for name, shape in [('Flat', result), ('Upright', upright)]}
```

Standing the cards up saves 50 mm of width but leaves only 10 mm overhead.
Try the actual withdrawal path before committing to a holder. To compare a
detail, reuse a second, smaller frame across the alternatives.
For a [card display](../model/postcard_display/README.md)
the loaded front view hides nearly every difference. The empty and side views
reveal the backing height, footprint and silhouette.

## Compare edits to one solid

How low can the two stops on a lid hang before they hit the handle?
[Try three heights](../performance/fixtures/features/cove.py). The rounded
lid, hinge eyes and release window stay the same. Build that shape once.
Join both stops at each height and section each complete lid against the
same handle.

```sh
./evaluate_model.py performance/fixtures/features/cove.py --inspect all --fresh \
  --output-dir "$(mktemp -d)" --summary
```

Open the reported sheet. At 41.6 mm the outlines cross and the solids
overlap by 27.878 mm³. At 42.2 and 42.8 mm there is room with the handle
seated. There is still a separate [travel check](../model/dental_duo/checks.py).
The case remains a declined study.

For your own scratch entry point, use
[`feature_inspections`](features.py) with named, immutable parameter values.

```python
from cad_inspection.features import feature_inspections

result, inspections = feature_inspections(
    blank, finish, inspect, choices={'low': 41.6, 'middle': 42.2, 'current': 42.8},
    selected='current')
```

- `blank()` returns a fresh `cq.Shape` before the first operation affected
  by any choice. Include fillets here only when their edges and radii
  are independent of the edit.
- `finish(shape, value)` returns the complete edited shape. Keep the
  connectivity, dimensions and other part requirements in the builder.
- `inspect(shape, value)` checks that part and returns an `Inspection` or
  `CheckedInspection`. Use the same datum, frame and gauge each time.
  Try a setting that should fail.

The selected edit runs on the original blank. It alone supplies `result`.
Other edits run only when requested, each on a separate copy of the blank
taken before the selected operation. Inspecting the selected part also
uses a copy. `--inspect low` cannot switch the export to the low setting.
Sharing happens inside this evaluation. The existing [reuse rules](../execution/README.md#cad-iterations-and-incremental-outputs)
still govern later calls.

Use this when several known edits share expensive work. If a dimension
changes an earlier operation, move the split earlier or rebuild each part.
For a quick rejection, try just the actual contact features against the
gauge first. A clear local section cannot settle the rest of the solid.
Always rebuild the chosen design from the production source and check its
actual STEP, fit, motion and print evidence.

## Build a sealed panel with ties

For a flat sandwich with two solid skins, draw the rectangular air space
once. Put square holes in that sketch wherever material should connect
the skins. [`TiePanel`](panels.py) extrudes it perpendicular to the named
plane. All lengths are in mm.

```python
import cadquery as cq
from cad_inspection.panels import TiePanel, enclose_panels

stock = cq.Workplane().box(12, 10, 2).val()
air = TiePanel(plane='XY', centre=(0, 0, 0), width=10, height=8,
               thickness=.4, tie=.8, columns=(-3, 0, 3), rows=(-2, 2))
result = enclose_panels(stock, air)
```

This leaves six square posts and two 0.8 mm skins. `centre` is the world
centre of the air box. Column and row offsets follow the named axes in
order (`XY`, `XZ` or `YZ`). Keep every tie clear of the others and of
the panel edges. Supply all panels at once on a valid solid with one
closed outer shell. Their entire rectangular boxes must lie strictly
inside that shell and clear of each other. For an open or clipped
channel, use an ordinary Boolean such as `stock.cut(air.cutter())`.

[Try the liner edit and see the checks](../performance/fixtures/panels/README.md).
The helper only constructs geometry. Verify the actual skin thickness,
tie spacing, assembly and toolpaths for the new design. Equal surfaces
can tessellate differently and change a print program.

## Run a view

From the repository root:

```sh
./evaluate_model.py model/circular_vent_enclosure/inspections.py --list-inspections
./evaluate_model.py model/circular_vent_enclosure/inspections.py --inspect joint-cutaway
./evaluate_model.py model/dental_travel_case/inspections.py --inspect all --output-dir renders/inspection
./evaluate_model.py model/dental_travel_case_liner/inspections.py --inspect rim-detail
```

Read JSON `available_inspections`, each `inspections[].ok`, `settings`, `evidence`
and `reused`, then **open the successful PNG** for a visual conclusion. `recipe_reused`
and `evidence_reused` separately identify retained construction/check results.
Each view
has SVG/PNG files in `<output-dir>/<source-stem>_inspections/`; selecting several
also produces `sheet.svg`/`sheet.png`. Captions and component line-color legends
are included. Annotation leaders are overlays, not visibility/contact proof.

`--inspect` repeats or accepts `all`. Listing does not call inspection factories
or generate images; it still evaluates the source's ordinary `result`. Failed
views are reported independently. An old image on disk is not a current result.
Legacy `--views front,isometric` remains compatible and shares camera frames.
Inspection image dimensions must be 200–4096 pixels to accommodate captions.

Inspection scenes may contain hardware, contents or hands: **never print/export
those scenes**. Export from the production source. Display cuts/framing do not
modify `result` or geometry used by checks.

## Declare a recipe

Keep a normal dictionary of lazy factories named `inspections` in the model
entry point. No global registry, assembly or verification plan is required for
a simple shape:

```python
from cad_inspection import Camera, Frame, Region, Section, Label, View, Inspection

def catch_detail():
    configuration = make_configuration('closed')  # existing object factory
    center = catch_center(dimensions)             # object-owned datum
    return Inspection(
        configuration,
        View(Camera((1, -2, .6), up=(0, 0, 1)),
             components=('body', 'cap'),
             frame=Frame(Region.around(center, (12, 8, 16)), margin_mm=2),
             section=Section(center, (0, 1, 0), mode='cutaway', keep='positive'),
             colors=(('body', '#1769a6'), ('cap', '#ce741c')),
             annotations=(Label(center, 'Catch'),)),
        purpose='Inspect the catch and nearby release space in the closed pose.',
        title='Closed catch', question_ids=('opening.capture',))

inspections = {'catch-detail': catch_detail}
result = make_configuration('closed').assembly()
```

Names use letters/digits/underscores/hyphens. `sheet` and `all` are reserved. Factories return
`Inspection` or `CheckedInspection` and run only when selected. Derive anchors
from current parameters/builders, rather than saved pixels or unstable face
indices. A missing selected component fails explicitly. Object-owned datum
functions may serve checks and pictures; independent acceptance/reference
fixtures must still protect against a shared mistaken assumption.

| Primitive | Contract |
| --- | --- |
| `Camera(direction, up)` | Direction **from subject toward viewer**; world upright reference. Finite nonzero/nonparallel vectors required. |
| `Camera.named(name)` | Eight established orthographic presets. |
| `Camera.look_at(eye, target, up=...)` | Derives direction; framing stays independent. No perspective/depth of field. |
| `Frame(region=None, margin_mm=2)` | Fit whole displayed subject or projected world-space region, with physical margin. Image clipping never creates solid cut faces. |
| `Region(minimum, maximum)` / `.around(center, size)` | World-space box, or component-local box with `component=...`; projects all eight corners. |
| `Section(origin, normal, mode, keep)` | `planar` contours or `cutaway` solid retaining the `positive`/`negative` normal side. `keep` is irrelevant to planar mode. |
| `View.components` | Exact assembly paths; empty selects all. A plain shape is named `subject`. |
| `View.colors` | Selected-component colours for the line drawing and shaded review. Hidden-line removal preserves cross-component occlusion in the drawing. |
| `Label(point, text, offset_px)` | Model-space anchor, pixel-space text displacement. |
| `Anchor(component, point)` | Point in a component's authored frame, transformed through its existing assembly placement. Labels/arrows accept anchors; `Region.around(anchor, size)` makes framing/highlights follow the part. |
| `Arrow(start, end, text)` | Model-space endpoints, optional caption. |
| `Highlight(region, text)` | Projected region rectangle; an overlay, not a selected face. |

Subjects may be Shapes, Workplanes, native unconstrained Assemblies or stable
`assembly_geometry.Configuration` snapshots. Resolve constraints upstream. Exact
paths distinguish hierarchical/repeated instances. Recipes contain resolved data,
not serialized callbacks or implicit persistent topology names.

`settings.view` in the SVG metadata or JSON receipt is a resolved JSON-compatible
recipe (including annotation kinds). It can be reused as a quick spec's `view`;
parameter-dependent anchors should remain in the object's Python factory.

For a moving part, for example, use `Label(Anchor('cap', local_catch), 'Catch')`
and `Frame(Region.around(Anchor('cap', local_catch), (12, 8, 16)))`. The existing
assembly placement supplies rotation/translation, including ancestor/root poses.
The authored frame includes any placement already baked into the part builder;
it is not automatically the part centroid. No second component tree is created.
JSON points may likewise be `{"component": "cap", "point": [0, 0, 12]}`.

Empty sections fail. Wholly removed components appear in `removed_by_section`;
all removed fails. Frames outside projected subject bounds fail; bounds overlap
does not guarantee feature visibility. Inspect the image and change camera or
section when line drawings remain ambiguous. Annotations can point to hidden or
sectioned-away positions; they are overlays, not proof of accessibility.

## Quick JSON views

Supply `--view-spec FILE.json --inspect detail`. The file becomes a declared
input; the view uses the source's `result`, preserving native assembly names:

```json
{
  "detail": {
    "purpose": "Inspect the inside wall at the seam",
    "title": "Catch section",
    "view": {
      "camera": {"direction": [1, -2, 0.5], "up": [0, 0, 1]},
      "frame": {"region": {"minimum": [20, -5, 30], "maximum": [35, 5, 45]}, "margin_mm": 2},
      "section": {"origin": [0, 0, 0], "normal": [0, 1, 0], "mode": "cutaway", "keep": "positive"},
      "annotations": [{"kind": "label", "point": [25, 0, 35], "text": "Seam"}]
    }
  }
}
```

`camera` may be a preset string. `components`, `colors` (JSON object), and
`show_hidden` belong inside `view`. `title` and `question_ids` belong alongside
`purpose` and `view` on the inspection entry; they are not `View` fields. Unknown
fields and duplicate names are errors. Move repeated recipes into object Python
so anchors follow parameter changes. `--show-hidden` controls legacy views;
named recipes explicitly own `show_hidden`.

## Try a whole action

Use ordinary inspections for distinct concepts or a couple of states. For
one moving rigid part, [motion_inspection](#compose-with-engineering-evidence)
checks and replays its poses with one drawing. Use **PoseSeries** when one
input changes several parts, the geometry itself, an applied load or the
interpretation. Return an ordinary inspection or a pair inspection per value.

```python
from cad_inspection import PoseSeries

inspections = {
    'drive': PoseSeries(drive, 'Open by hand', 'mm', (0, 1.8, 5.5, 10, 14.2, 14.75, 15.5, TRAVEL)),
}
```

In the [working example](../model/dental_travel_case/inset_mini_views.py),
`drive(t)` builds the placed gauge and a prescribed bent spring, describes
the current part of the stroke and checks the actual gauge against the rim.
The [calculation](../model/dental_travel_case/notes/inset_mini.md#reaching-the-slider)
uses a round gauge for a specific grip. The control in the browser **replays**
the samples, including the failures. It does not infer a hand motion.

- Use strictly increasing values. For a sequence like insert, turn, pull,
  use step numbers with empty units and describe each action in `purpose`.
  Keep the world frame, camera and section fixed. Use consistent part names.
  Derive arrows and observations from each state. For instance, draw the
  weight through the current centre of mass relative to the table contacts.
- `--inspect drive` evaluates just this series. It produces `drive-01`,
  `drive-02`, etc. with individual drawings and results. The summary includes
  each input, purpose and any pair outcome. Check these values and the
  assumptions behind them. A completed drawing can show a failed criterion.
  If a frame cannot be built, no replacement review is published.
- Pick pictures such as first contact, maximum bend and release. On a
  long series, add e.g. `stills=(0, 5.5, 15.5)` to `PoseSeries` to show
  just these input values on the board. The browser and full report
  keep every sample. `--compare drive --summary` keeps all
  checks, errors and chosen stills in the console. No interpolated poses.
- A series timed in `ms` or `s` has **Play** in 3D. Use real sample times,
  including pauses. The browser may skip frames to keep pace. Drag to
  any recorded position or jump to the first failed or inconclusive pair
  check. For a prescribed sequence without timing, keep the actual input
  (angle, distance or step) on the slider.
- Compare two ways the same action could go. For example, [let go of a lid](../physical_analysis/README.md#what-happens-when-you-let-go)
  with its joint free, then with the angle fixed. The [example](../examples/hinge_release.py)
  turns the dynamics result directly into poses. Use the same explicit
  world frame, camera, section and units throughout both series. Changing
  views keeps the camera and cut. With nonempty units it also keeps the
  same input value if present, otherwise the new series starts at the beginning.

## Compose with engineering evidence

`pair_inspection(configuration, first, second, requirement, view=..., purpose=...)`
runs the existing complete-geometry pair check and returns `CheckedInspection`:
`.inspection` is the display recipe, `.answer` is the native `PairResult`, usable
directly by assertions or `product_verification.engineering_evidence()`. The view
includes status and an unsigned-gap arrow when closest points are available.
Witnesses are not contact patches, penetration depths or collision locations.
An illustrated failed/inconclusive check can still render successfully:
`inspections[].ok` describes rendering; read `evidence.status` for the native
engineering outcome. Its status never changes merely because a picture exists.

`motion_inspection(configuration, moving, obstacle, requirement, samples=...,
transform=..., parameter=..., units=..., select=..., view=..., purpose=...)`
checks the path once. `select` is a checked sample or `'first_unsuccessful'`;
the latter raises if all pass. It replays the exact recorded native pose without
calling the transform callback again, preserving hierarchy/root transforms and
other components. `.answer` is the native `MotionResult`; `.selected_sample`
identifies the illustration. Sampled success never means continuous clearance.
Only the selected node's geometry moves, including when that node has children;
descendants keep their checked world poses. Solved snapshots are accepted, but
the display copy discards source constraint declarations rather than re-solving
them. Source constraints/resolution and descriptive parameters remain preserved.

Both adapters calculate on complete geometry **before** display sections.
They do not attach arbitrary old results to new geometry. A shared object factory
can serve a checker and its diagnostic recipe; numerical checking must not
require rendering. `question_ids` are descriptive links, not requirements or
automatic coverage. Existing verification `Evidence.reference` can link an
inspection image/receipt without new verification CLI flags or implicit I/O.

Human-interaction scenes may supply positioned CAD/reference geometry and
model-space skin/contact points or outward-normal arrows. Keep simulator-to-CAD
units/frames and anatomy/proxy provenance in the object adapter. This renderer
does not import MuJoCo/MyoSim, validate a grasp or replace native collision checks.
Existing simulator outline/deformation plots remain appropriate.

## Compare a slice with the exported wall

When a spring root, skin or small gap drives the decision, compare it in the
same coordinates as the diagnostic STL. Keep the primary slice once with
[`--slice-keep-run --summary`](../.agents/skills/orca-slicer-printability/SKILL.md#run-the-review).
Pass `slice.kept_run_directory` to a scratch script via `./execute.py script.py RUN`.
Place the vertical cut across the feature using two XY points and a height
range in **STL millimetres**, before bed placement. For example, on the
[A16 cup](../model/tpu_damping_box/README.md#ordinary-classic-repair--r2)
the following window shows whether both skins exist.

```python
from pathlib import Path
import sys
from cad_inspection import slice_section
from cad_inspection.render import png

svg, data = slice_section(sys.argv[1], start_mm=(2.3, 22.2), end_mm=(5.3, 22.2),
                          z_mm=(8.2, 11.8))
Path(sys.argv[1], "section.png").write_bytes(png(svg))
```

The outline comes from the kept mesh. `data["bands"]` contains the clipped
nominal path spans measured from the first point, grouped by height and role.
For raw paths in bed coordinates use [manufacturing](../physical_analysis/README.md#sliced-manufacturing-paths).
Check nearby cuts if one crosses a seam or touches an edge. A single section
cannot establish continuity, sag or bonding.

Use one centred, unscaled STL, Q2C linear planar moves, one material and
no raft or Z offset. The overlay checks both file hashes and the translated
footprint against the primary plate. It excludes the separate support probe.
Rerun an old slice if the retained hashes are missing.

## Identity and qualification

Retain lazy results only under a distinct, complete deterministic declaration
for each entry. [Bare `--reuse` can select another entry's shape](../execution/README.md#cad-iterations-and-incremental-outputs).
Declare non-Python assets and keep unknown or stateful factories fresh. Subject geometry,
resolved settings, annotations, check results, runtime and implementation identify
image artifacts. `--fresh` bypasses reuse. Image reuse does not mean fresh checking
or fresh visual review. Reconstructed kernel geometry need not serialize identically;
cache misses are conservative, not evidence of changed engineering behavior.
Warm geometry/recipe retention inherits the execution layer's bounded idle-worker
capacity and lifetime. A later request may rebuild geometry even when its images
are reusable; this framework does not add a second geometry cache.

Existing `ArtifactCache`, staging, source guards and destination ownership apply.
Publication from the same source/inspection directory is serialized. A changed
input during evaluation prevents publication. SVG metadata/JSON retain resolved
settings and geometry hashes. `render()` returns `(SVG bytes, settings)` and
`sheet()` composes SVGs in memory; neither writes files or runs checks.
Managed outputs, including dynamic inspection names and reports, cannot replace
the source or a declared input, or write into a declared input directory. The
publication boundary checks the complete output set before publishing any file.

[Tests](../tests/test_cad_inspection.py) cover independent known sections/volumes,
camera raster orientation, off-center framing, shared-scene occlusion, hierarchical
motion replay, annotations, sheet ID isolation and managed discovery/reuse/export
behavior. Real object recipes exercise installed hardware, layered liners and
small catch details without revising printable geometry. Historical drawings
remain preserved.

Qualified on Python 3.14.7 / CadQuery 2.8.0: **323 tests passed**, covering the
inspection/evaluator boundary, assembly geometry, execution/telemetry and product
verification. All three object sheets were generated and visually inspected.
Regressions cover solved-snapshot replay, geometry-bearing root/nested parents
with fixed descendants, and input collisions across inspection, sheet, legacy
view, export and report publication. An independent blind review identified the
two replay defects; fix verification found no further actionable issues.
After correcting the volatile `CODEX_TOOL_CALL_ID` identity input, a separate
coding-agent tool call reused the vent's geometry, all three lazy recipes and all
three images. Ordinary model environment changes still invalidate identity.

| Consumer | Concrete reuse |
| --- | --- |
| Vent joint | Same installed assembly/hardware; camera, local anchor, frame and section replace the special rotated/cropped inspection pose. |
| Historical dental C2 | Whole, seam and catch sections share actual component builders and section/annotation primitives; existing explanatory drawings stay intact. |
| Earlier dental case liner (uniform L20) | Installed and rim-detail views share the real rigid/TPU scene, without rotating product geometry toward a fixed camera. |

The C2/liner sheets remain applicable across the bookkeeping-only environment
identity correction: their builders, recipes, rendering implementation and tool
versions did not change. Delivered SVG metadata was checked against each native
receipt. This does not refresh any product's physical or manufacturing evidence.
The replay/publication fixes also leave these static example renderings unchanged.

Initial implementation attribution: GPT-6-based Codex (exact variant/reasoning
effort not exposed), OpenAI, shared-workspace Codex agent; no subagents.
Follow-up fixes include an independent fresh-context Codex code review; its exact
model variant/reasoning effort is not exposed.

## Check an exported bed

For new work, use `./evaluate_model.py model/object/part.py --mesh` or
`--slice`. Reopen the STEP and the private binary STL generated together.
A stale private pair or conflicting sibling fails the check. For a separate
mesh, pass `--mesh PATH` to the exchange command with a single STEP.
For unchanged earlier layouts the check can read the
[original mesh from Git](../execution/README.md#recover-an-earlier-slice-input)
without writing anything. For example,
the following uses a 0.04 mm mesh comparison budget per bound and centroid
coordinate and 0.2% per signed volume. Choose these for the export resolution,
independently of fit or printer tolerance.

```sh
uv run --locked python -m cad_inspection.exchange --mm .04 --fraction .002 \
  model/sunglasses_case_liner/sunglasses_case_liner.step
```

Two parts there have 276 enclosed air pockets. [The comparison](exchange.py)
matches each separately, checks oriented triangle edges and reports both
hashes. With evaluator JSON in hand, call `compare(step, mm=.04, fraction=.002,
sliced_sha256=report["slice"]["input_sha256"])` to reject a stale slice.

For a print record, add `--slice-run` with the folder from a centred
`--slice` or `--slice-existing` review with `--slice-keep-run`. Use one STEP,
its diagnostic mesh and presets inside the repository. This compares the
retained mesh, G-code and three preset copies to their hashes or source
files. When the run includes `cad.json`, both export hashes must match. Try this after the [Pixel slices](../model/pixel_grip/paths.md#reproduce-from-the-root).

```sh
run=$(python -c 'import json; print(json.load(open(".execution/pixel_case.json"))["slice"]["kept_run_directory"])')
./execute.py cad_inspection/exchange.py model/pixel_grip/pixel_case.step \
  --mm .005 --fraction .0006 --slice-run "$run"
```

The [result](../model/pixel_grip/beds.json) includes the selected bed,
estimates, relative profile paths and review flags. Check notices locally
and explain consequential ones in the record. Raw logs can contain private
paths. G-code hashes identify **that run**, including timestamps. In a
repeat slice even the order of paths can change.

The checks can catch a shifted bed at identical total volume. They cannot
certify surface identity, self-intersection, CAD source freshness or printability.
Keep checking the actual features that matter.

### Check a STEP import in Orca

A separate STL slice cannot tell us how Orca tessellated a STEP. When a
seam matters, use an isolated test session. Open the STEP on a fresh
Q2C 0.4 plate, keep the parts together and record the deflections.
Save a temporary project immediately. Keep it private. The saved
project can contain local paths and machine information.

```sh
uv run --locked python -m cad_inspection.exchange --mm .04 --fraction .002 \
  --orca-project /tmp/just-imported.3mf model/sunglasses_shell/fold_trial.step
```

This optional check reads trusted, centred, unedited Orca 2.4 projects
with one assembly. It checks edge pairs **by vertex index**, keeps the
part offsets and compares the resulting surfaces to the STEP. It also
checks the matching STL. It does not inspect toolpaths or enforce a
print profile. Keep the usual slice and placement checks.

**Why keep the indices?** We reopened the [original Pixel V4S](https://github.com/arthow4n/vibe-modelling-3d/tree/9ad30d92112e7eccc26c9cd0493577efa7672406/model/pixel_11_pro_xl_case)
and the [repair](../model/pixel_11_pro_xl_case/notes/import.md) in
Linux OrcaSlicer 2.4.2, linear 0.003 mm, angular 0.50 and splitting
off. Both had zero repair counters. The first showed four non-manifold
edges in Orca and failed this check. Joining coincident vertices would
hide the seam. The repair passed with 67,868 imported triangles. See
also the [dental liners](../model/dental_cup/beds.json) including the
enclosed air and [sunglasses hinge](../model/sunglasses_shell/beds.json).
