# Which gesture still works when you turn it?

**Sprig** is caught listening. The cheek lifts towards a sound, one wrist hangs below the other and a curve of air separates the brush from the back. The body and tail can have the same finish. No base, dark beads, painted markings or visible pivot have to explain the pose.

![Sprig in clay, side, front and oblique](../../../docs/images/sprig/sprig.webp)

## Looking before modelling

The object has to invite a second look from across a desk. I compared the pictures below with the clay boards side by side, including the nearly end-on view. The sculptures in the links were compared at similar *apparent height*. Their camera distance and hidden depths are unknown. Only the original studies below share an exact camera and scale. The photographs stay at their sources.

| Look at | What changes as you move around it | Consequence for Sprig |
| --- | --- | --- |
| [Bosma bronze, photographs 2, 4, 3 and 8](https://www.1stdibs.com/furniture/decorative-objects/sculptures/animal-sculptures/art-deco-bronze-figurine-squirrel-johannes-bosma-netherlands-circa-1925/id-f_18626632/) | In profile the rim of the tail continues the crouching back, above a little triangle of daylight. Near the end the almost planar figure shrinks to a narrow strip. | Keep one clear side contour and test the width across both thighs. Leave daylight for flex. |
| [Spring Copenhagen, Hazel](https://springcopenhagen.com/products/squirrel) | In profile a very narrow taper opens between back and brush. Seen obliquely the round ears separate and the dark eye on pale wood carries much of the expression. | Test the face without colour. Look at the far eye against the forehead when the nearer cheek is lit. |
| [Michael Tatom, My Acorn](https://sorrelsky.com/products/ta000567) | The turn of the face cuts across the direction of the paws. The light on the cheek, short muzzle and bent elbow is enough to read the action. | Give the head and wrists different axes. Remove the prop. |
| [Squirrel netsuke, The Met](https://www.metmuseum.org/art/collection/search/59780) and [Ferdinand Parpan's animals](https://www.ferdinandparpan.fr/animaux) | The little carving folds paw, flank and cheek together. Parpan leaves broad unbroken reflections between a few very dark cuts. | Test the folded idea. Reserve deep accents for the inside of the ear and lid. |
| [Pascal Masi, Galerie Hammer](https://www.galerie-hammer.com/pascal-masi.html) and [white ceramic ornament, Dunelm](https://www.dunelm.com/product/country-living-white-ceramic-squirrel-ornament-1000275264) | A tucked foot and twisting broad tail make a long dive feel light. At the other extreme two large, quiet masses can read clearly in a single glaze. | Try a forward diagonal and a weighted upright pose before deciding. |

## From life

- [Jo Heard's Yorkshire series](https://www.joheard.co.uk/blog/the-enchanted-world-of-yorkshires-red-squirrels) shows the long line from lowered muzzle to raised rump at the water, then a different distribution of weight in the air. In [Vera van der Waal's view over the pool](https://www.rootsmagazine.nl/nieuws/fotograferen-vanuit-kijkhutten) the outstretched front feet stay behind the nose. Try the low face without a water reflection.
- In [Robert Harvey's seated study](https://www.naturalworldphotography.net/british-mammals/red-squirrel) the jaw reaches the nut and the brush answers the arc of the shoulder. [The airborne view at EcoTalk](https://www.ecotalk.co.uk/community-stories/lets-bring-back-red-squirrel) separates the front paws and shows how quickly the broad cheeks narrow to the muzzle.
- Step through [Doug Coldwell's field sequence](../../squirrel_flick/notes/field.md) at frames 1070, 1074, 1076, 1078, 1081 and 1086 of [the original film](https://commons.wikimedia.org/wiki/File:Squirrel_squealing.ogv). Watch the tip leave the back and return as the lower brush rises. [Naturhistoriska riksmuseet](https://www.nrm.se/fakta-om-naturen/djur/daggdjur/gnagare/ekorre) describes the short vertebrae near the body that let the tail fold close. Keep the flexibility low and the sweep in the plane of the back. This is a geometric gesture. Neither the spring rate nor the timing comes from the film.

## Four first gestures

Read each strip left to right. Side, front and three-quarter views use one orthographic width of 148 mm. The ground stays at zero. All are independent virtual clay, before any print bed or fitting.

**Drink** has the strongest diagonal. There is air under the chin line in the reference where the water and reflection begin. Against a desk the nose looks cut off. The two eyes and brush line up in a stack.

![Drink](../../../docs/images/sprig/drink.webp)

**Kernel** puts nearly all the weight over the rump. The nut and mouth become one shapeless ball. A narrow slot beside the back leaves too little room for a moving brush.

![Kernel](../../../docs/images/sprig/kernel.webp)

**Updraft** raises the chest and leaves one paw behind. Its long throat and raised nose read like a lookout animal. The low root nearly rests on the table. The circular eyes protrude from the face.

![Updraft](../../../docs/images/sprig/updraft.webp)

**Turning** looks back across its shoulder. The small space between tip and muzzle works from the side but the brush masks the outline of the head when seen down the spine.

![Turning](../../../docs/images/sprig/turning.webp)

## What survives a change of face?

**Rill** turns the drinking head and narrows the lid. The cheek appears from the front. The tall ears and tapering snout are close to a hare.

![Rill](../../../docs/images/sprig/rill.webp)

**Sentry** closes the wrists and raises the tail root. The feet can carry the figure alone. The dimple eye loses its gaze from the front and both paws look stuck at the same height from across the room.

![Sentry](../../../docs/images/sprig/sentry.webp)

**Dawn** has a raised, narrow muzzle with a short, slanting eye. The crown clears the tail from the side. The pointed ears and chest read more like a sitting fox.

![Dawn](../../../docs/images/sprig/dawn.webp)

**Eddy** tests a shorter drink with larger cheeks, a rounder orbit and more space under the belly. Its footprint gives wide support. The far brow sticks out like a second nose. Most of the expression remains down against the table.

![Eddy](../../../docs/images/sprig/eddy.webp)

**Sprig** shifts the head off axis and drops the near wrist. The small triangle under the chin, bulging thighs and taller brush remain legible across the three views. The far brow and eye still need to recede. The back-heavy pose must stand with the full raised brush. The designed insert has to disappear within the sweep at the rump.

![Sprig](../../../docs/images/sprig/sprig.webp)

## Repeat the boards

Use the repository environment and Blender 4.3.2. The clay surfaces and Cycles previews are temporary. The files above are original renders.

```sh
B=model/squirrel_sprig/notes/studio
S=$(mktemp -d)
for source in studies life expression
do
  ./execute.py "$B/$source.py" "$S" --step .55
done
blender -b --python "$B/board.py" -- "$S" 500 3 12 drink kernel updraft turning rill sentry dawn
blender -b --python "$B/board.py" -- "$S" 500 5 16 eddy sprig
for name in drink kernel updraft turning rill sentry dawn eddy sprig
do
  montage "$S/$name"{0,1,2}.png -tile 3x -geometry +0+0 -quality 83 "$S/$name.webp"
done
```

## From clay to the two parts

The upper row shows why the first eye failed. In the front view the far eye breaks the outline, leaving a second small nose. Below it, the eyelid and the shallow recess sit within the cheek. The lights, dimensions and camera stay fixed within each column.

![An eye proud of the cheek above, then the recessed eye below](../../../docs/images/sprig/brow.webp)

In the upper row the first tail filled the crease at the hip. The lower row keeps the weight near the tip and narrows the waist. The open curve reaches the body without an exposed collar. It also needs less [calculated bending force](load.md#why-the-waist-got-smaller). Seen directly from the front, most of the tail hides behind the head. The oblique view explains the turn of the cheek and the offset wrists best.

![Two versions of the root on the same body, with the retained narrow waist below](../../../docs/images/sprig/waist.webp)

The delivered parts, assembled at their nominal seat, return to the same 148 mm frame used for the sketches. The straight edge on the back of the brush remains visible near the end view. Its small flat is the TPU print surface. The two materials may differ in gloss even in the same colour.

![Final geometry in the three original cameras](../../../docs/images/sprig/final.webp)

The editable [control net](../control.json) came from [a separate blank](studio/blank.py) and a [quad layout](studio/cage.py) with target 1150 and seed 23. The saved 1046 control points and 1044 quads are authoritative. Remeshing a sketch may change the layout. [The CAD surface](../skin.py) shares edge poles between cubic patches. Tangents near irregular vertices are approximate. [Ear hollows, lids and nose](../face.py) are cuts and additions in the turned head's own coordinates. The finished STEP contains curved surfaces. Temporary triangles serve the image, motion and slicer checks.

See [how to regenerate the final images](print.md#repeat-the-studio-views).
