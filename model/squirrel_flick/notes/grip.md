# Hold the stem while the body stays down

[Try the lift](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick.html#remove&at=1&look=root) · [Check the lower pocket](https://arthow4n.github.io/vibe-modelling-3d/reviews/squirrel-flick-f8e95f0e1c20.html#view=seat&sample=8) · [Print the short trial](../trial.step)

Place the animal on its feet, nose to the left. Brace across the
shoulders. Approach the folded brush from above, thumb on the near
side. Pinch across the stem below the first bearing. Keep that pinch
as you lift the toe clear, draw back, reinsert and lower. Open the
fingers before lifting your hand away. Leave the left hand on the
shoulders until the brush settles.

| Approach | Close | Lift from the other side |
| --- | --- | --- |
| ![Open hand over the folded brush](approach.webp) | ![Thumb low on the broad stem](pinch.webp) | ![Far finger on the flat side](lift.webp) |
| Out | Out from behind | Open after refitting |
| ![Draw the brush straight back](out.webp) | ![Toe still pointing down](far.webp) | ![Right hand clear of the seated brush](release.webp) |

This is a kinematic study of **removal and refitting only**. The brace
is already in place. The folded stops are assumed to stay loaded during
the short move. The loose tail stays in hand. A long first approach,
setting the brush down separately, moving a finger to a new link and
picking up the animal are outside this check. When playing, steady the
stem and turn one pair at a time. If necessary lay the loose brush flat
to try the bends. Stop if your fingers would enter a closing seam.

## Compare the gesture

| Recorded example | Same division of work on Flick |
| --- | --- |
| ![Carton held at both ends](../../sunglasses_wrap/notes/recordings/036-3-007_cam1-55.jpg) | ![Brace and reach](pinch.webp) 036/003 · 007_cam1 · 55. One hand steadies the carton while the other finds the opening. The squirrel needs a pinch across the stem, with the other fingers clear of the tip. |
| ![Cap held while the container stays upright](../../dental_pods/notes/recordings/036-12-009_cam1-48.jpg) | ![Toe lifted](lift.webp) 036/012 · 009_cam1 · 48. One hand holds the container, the other works the closure. The toy needs a short vertical lift first. |
| ![Cap in one hand after removal](../../dental_pods/notes/recordings/036-12-009_cam1-104.jpg) | ![Both pieces retained](far.webp) 036/012 · 009_cam1 · 104. Keep hold of the loose part. The brush has much more leverage than the cap. |

Existing stills by Rao Fu and colleagues, [GigaHands dataset](https://huggingface.co/datasets/freddie007/GigaHands/tree/0908ac4be5688d8c5c881807348e872c3e67cba9),
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
Numbers are subject/sequence, camera and source frame.
[Carton attribution and changes](../../sunglasses_wrap/notes/recordings/ATTRIBUTION.md) ·
[Cap attribution and changes](../../dental_pods/notes/recordings/ATTRIBUTION.md) ·
[WebXR hands, MyoSim and Reach&Grasp credits](../../../README.md#hand-models-in-interactive-reviews).
These recordings illustrate hand roles. No one has been recorded handling Flick.

## A check on both hands

I started from [Lookout's pinch](../../squirrel_lookout/notes/grip.md).
Moving those hands onto a lower stem initially put fingers through the
table and a thumb into the body. Several solutions that reached all
four targets made the skin near the right index knuckle cross itself.
A later feasible pair put a thumb and an index joint at their native
stops. Both hands also exceeded the finger coordination review threshold
at all 93 samples.

I moved the brace roughly half a millimetre higher, left room at the
thumb and index limits and adjusted the unused fingers with the
[measured coordination preference](../../../examples/fit/coordination.md).
The [saved starting pose](hold.json) has one torso, looking along +Y.
The table ends 80 mm in front of the origin on the approach side. The
forearm can pass below the height of the table **outside its edge**.
Keep this distinction in mind on a deep worktop.

[grip.py](../grip.py) solves both native arms and replays the
[rendered poses](../grip.mjs) through the shared scene and contact
checks. The fingers close at setting 11. The stem lifts at 14 and
reaches full withdrawal at 21. Refit ends at 31 and the open hand
leaves by 42. Each run also checked 50 intermediate poses, with a
largest surface step below 3.57 mm. At every loaded setting the moving
pads must stay on opposite sides of the stem near Z = 39–40 mm in
the seated reference frame. The fixed pads stay on opposite shoulders
near Z = 18 mm. The three upper pieces follow the stem. The table,
whole squirrel, neighbouring fingers, skin, wrists and both arms
participate in the checks.

| Shoulders above table | Peak loaded right wrist flexion | Smallest right wrist margin | Left wrist margin | Native body clearance |
| --- | --- | --- | --- | --- |
| [260 mm, illustrated](hold-260.json) | 23.31° | 4.03° | 1.90° | 1.86 mm |
| [340 mm, lower table](hold-340.json) | 7.43° | 9.57° | 2.87° | 0.30 mm |

The higher table leaves more space in the native arm check. The lower
table buys wrist travel. In both positions the supporting thumb and
index have at least 2.57° to their native limits and the moving pair
2.29°. Both coordination scores stay below 4.92, compared with a review
threshold of 6.76. None of this establishes comfort.

At most 0.184 mm of pad closure was needed on the stem and 0.151 mm on
the body, inside a declared 0.26 mm allowance. The closest conservative
hand bound to the scene is only 0.056 mm. Material drift stayed below
0.000014 mm through the loaded move in the ideal animation. That number
describes numerical registration. Skin deformation, friction, grip
effort and actual stability are unknown. The same check rejected opening
the thumb too early, closing it into the stem or shifting the stem
0.06 mm relative to the fingers.

```sh
./execute.py --threads 1 model/squirrel_flick/grip.py
```

This regenerates both reports and the six tabletop illustrations. Check
the actual sides of the thumb and index finger against the small trial
before relying on this grip.
