# A squirrel with a removable tail

The tail swings 40° either way on a vertical post. A shelf inside the tail
catches a lug on the post. Lift at the left stop and turn farther to take
it off. **Only the joint trial is ready to try at this stage.** The animal
below is an early study of proportions.

![Early side view of the sitting squirrel with a full brush and unfinished features](notes/study.webp)

## Try the joint

[Trial STEP](trial.step) · [STL](trial.stl) · [Plate source](trial.py) ·
[Post and socket](lock.py) · [Checks](check_joint.py)

Print both pieces as supplied, upright in PETG at 100%. Leave the socket
opening on the bed and keep supports out. Let the parts cool. Remove
loose threads and check the slot for a first-layer lip.

1. Look down at the base with the lug pointing left. Hold the base still.
   Point the tab on the other piece away from you. Match the wide slot
   underneath to the lug and lower it onto the post.
2. At the first stop there should still be a small gap. Turn the tab
   clockwise about 54° and let it drop the last 2.6 mm. Turn until the
   tab points right. Check it swings both ways. A gentle straight lift
   at centre should catch after 0.6 mm.
3. Turn counterclockwise to the stop. Lift about 2.6 mm, turn another
   50° until the tab points away again and lift straight off. Refit it.
   Stop if it sticks, scrapes heavily, cracks or pulls free at centre.

### What the trial covers

| Item | Print status | Evidence |
| --- | --- | --- |
| [Joint test](trial.step) | No print report | Orca estimates 7 g. Check the fit and repeat the turn and lift. |
| Whole squirrel | Study in progress | Tail leverage, handling and clearance around the haunches still need checking. |

The pilot has 0.22 mm radial clearance and the lug has 0.36 mm at its
outer edge. A plain loose pin offers no positive restraint. A tight one
would tie turning effort to pull-out force. The stepped track separates
these two actions without a spring, flexible insert or fastener.

The CAD check cleared 202 distinct positions through assembly, swing,
removal and refitting on the trial. A straight push at centre, a pull at
centre, overtravel at either end, too little lift and missing the release
slot all gave solid interference. A second calculation with 0.27 mm radial
clearance retained those blocks. Only the 0.22 mm version is exported.

OrcaSlicer 2.4.2 accepted the centred trial STL without notices. The
automatic tree support check at 30° generated no supports. The
[QIDI Q2C profiles](../../.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg/)
use a 0.4 mm nozzle, 0.20 mm layers, two walls and 7% adaptive cubic.
The diagnostic Cool Plate setting was 60 °C and the nozzle 245 °C on
the first layer, then 250 °C. Select the bed actually fitted.
The [lug section](notes/lug.svg) shows the rising underside and
[the socket section](notes/keeper.svg) shows the sloping roof and open
track in the sliced paths. Sag, drag, retention and wear remain untested.

## Photographs and credits

The original CadQuery study uses two full-body photographs of eastern
gray squirrels. Both Commons records include Flickr licence checks,
capture dates and camera metadata. The photographs remain with their
authors under [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).

- [Jeff Kubina, Squirrel, 23 March 2008](https://commons.wikimedia.org/wiki/File:NorthAmericanSquirrel.jpg)
  shows the low tail root and hocks, broad knee and short ear. The early
  [side study](notes/study.webp) leaves too wide a gap behind the rump
  and needs a fuller curl at the top.
- [Bruno Nascimento, get some nuts., 31 March 2010](https://commons.wikimedia.org/wiki/File:Sciurus_carolinensis_-St_James_Park,_London,_England-8a.jpg)
  shows the nose down against the food, elbows apart and small paws
  coming together below it. The model still needs the paws and face.

Design and checks by OpenAI Codex for Sheng-Han Su, December 2026.
The running model's exact version and reasoning effort are unverified.
Repository-owned source and geometry follow the [repository licence](../../LICENSE).
