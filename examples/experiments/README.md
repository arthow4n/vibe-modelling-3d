# Try the risky part first

**A float needed a larger cut. A phone study needed a narrower claim.**
Both use the [ordinary evaluator](../../execution/README.md#try-to-disprove-a-design).
The first needs no CAD or pictures. The second uses existing instrument
readings only. **Keep Pixel stopped. Do not print.**

## How small can the level marker be?

A foam disc carries a marker on a dye bath. A loose guide keeps it level.
It must settle with 3 mm of dry height above the liquid. The proposed
44 mm cut in 12 mm sheet gives **4.414 mm** at nominal load. Will it
still work when the adhesive is heavy and the sheet runs thin?

```sh
./evaluate_model.py examples/experiments/level.py --summary --report .execution/level.json
./evaluate_model.py examples/experiments/level.py --probe '{"marker_g":12,"bath_g_cm3":1.025,"foam_kg_m3":72.5,"thickness_mm":11.5,"cut_mm":0}' --summary
```

[Start with the unmodified size](https://github.com/arthow4n/vibe-modelling-3d/blob/42582a870060c8c9758cffdc466bbc432f26ba98/examples/experiments/level.py).
The brief came after the shared search was frozen at `b9462e33`. A separate
agent supplied dimensions and a goal without a solution. We set aside a
first brief too similar to the rotating jig. The float was new to the
implementer. No answer or failure location was given to the search.
After the trial, tests prompted fixes to the treatment of known failures,
missing readings and unsigned instrument counts. Replaying all 2,395
design and condition pairs and 15 held-out readings gave the same
measurements, failures and choice.

| Change from nominal | Dry height at Ø44 | Decision |
| --- | ---: | --- |
| Load 10.5 → 12 g alone | 3.452 mm | Keep testing |
| Sheet 12 → 11.5 mm alone | 3.950 mm | Keep testing |
| Both | **2.987 mm** | Change the cut |
| Same sheet, load 11.8125 g | 3.107 mm | A lighter marker can mask the problem |

At this diameter in 1.025 g/cm³ liquid each additional gram costs 0.642 mm
of height. The last row is the suggested intermediate probe. The initial
run found 63 misses in 405 settings. No images or CAD were used.

[Compare whole-millimetre cuts](level.py) on the same settings. The upper
end of the search supplies a reference for minimizing diameter. It adds
no product requirement. Each cut sees all 479 settings discovered across
the alternatives, including the original failure and nominal control.

| Nominal cut | Worst dry height | Misses | At the original two-factor failure |
| --- | ---: | ---: | ---: |
| 44 mm | 2.299 mm | 116 | 2.987 mm |
| 45 mm | 2.661 mm | 27 | 3.325 mm |
| 46 mm | 2.999790 mm | 1 | 3.642 mm |
| **47 mm** | **3.317 mm** | **0** | **3.939 mm** |
| 48 mm | 3.614 mm | 0 | 4.217 mm |

**Choose 47 mm on this grid.** The three reserved settings gave 3.361,
5.062 and 4.014 mm. An extra check after selection gave 3.568 mm at
11.91 g, 0.998 g/cm³ liquid, 83 kg/m³ foam, 11.53 mm thickness and
−0.42 mm diameter error. The larger cut also worked.

An independent capacity check at 3 mm freeboard puts the nominal diameter
boundary at 46.00064 mm for 12 g, 0.99 g/cm³, 90 kg/m³, 11.5 mm and a
−0.5 mm cut. Keep the unrounded miss. Its size is below practical measuring
precision. This uses static displacement, with the half-density and neutral
unloaded discs as controls. To check absorption and guide drag, load a thin,
dense 46.5 mm actual disc to 12 g in the lightest bath. Wet it, depress
it slightly, release and measure the settled dry height from both directions.

## Can the recorded probe enter and leave?

[Open the numbered pair](views/01.png) before reading on. The camera end
points down. The real task is to find the grip by feel from the USB end,
lift, put the phone back and release with the same hand.

```sh
p=examples/experiments/pickup.py
./evaluate_model.py "$p" --compare local --compare whole --first-look --summary
./evaluate_model.py "$p" --compare after --summary --report .execution/side.json
./evaluate_model.py "$p" --probe '{"phase":"loaded return","mouth_mm":-58,"front_mm":46.25}' --summary
```

**First reading.** In both overhead views the blue end sits inside the
gold loop. In 02 the blue shape extends toward the camera end of the
phone. The thick runners leave the middle open. The obvious reach from
above has no visible place for the wrist or cloth. I expected the hoop
could catch locally but could not tell whether the shaft would clear the
pocket lip. A side view showing the shaft entirely behind a front through
entry and return would contradict that concern.

In the [SYANTO draw](https://camp-fire.jp/projects/814369/view) the hand
approaches from above and the fingers spread outside the seam. In the
[separate return](https://static.camp-fire.jp/uploads/editor_uploaded_image/image/4441487/detail_43826_17248443025290.gif?auto=format&fit=max&ref=ix_tag)
the camera end enters first and the exposed tab falls outside as the hand
leaves. The [hip mount](https://camp-fire.jp/projects/792739/view) leaves
the side unobstructed. None shows a hidden grip opening under load.
Compare the archived [arms and pocket](../../model/pixel_harbour/notes/contact-far.webp),
[neighbouring fingers](../../model/pixel_harbour/notes/contact-front.webp)
and [opposite side](../../model/pixel_harbour/notes/contact-palm.webp).
Those hands are a different study. There is no measured wrist in this replay.

### What changes in profile?

[Tip alone](views/before.png) · [Include the recorded stem](views/after.png) ·
[Follow the entire transfer](views/transfer.png) · [Calculation](pickup.py)

[![Four matched times. The blue shaft crosses the red line before touch and during return.](views/after.png)](views/after.png)

The red line is a **hypothetical** flat front at Z = 40 mm beginning at
the guide mouth Y = −58 mm. It applies no force. The two boards change
only how much of the archived probe we test. Both use the same path,
camera and scale. The full probe extends 13 mm toward the cameras and
21 mm out from the back. Its implied hand is on the wrong side for
straight entry. A curling finger could follow another path.

| Available height minus required height | Tip alone | With stem |
| --- | ---: | ---: |
| First contact, 616.4 ms | +25.52 mm | +4.52 mm |
| Loaded return, 3980 ms | +14.13 mm | **−6.87 mm** |
| Worst of 571 saved frames | +5.80 mm | **−16.70 mm** |

At 3980 ms the same stem misses by 0.62 mm with a front at 46.25 mm
and clears by 0.13 mm at 47 mm. Those two probes bracket one pose.
The full stroke needs 56.70 mm at this mouth. The earlier broad survey
included 20–60 mm. The replay focuses on 40–60 mm and three mouth
positions. In five tip-only checks the tip never reached the tested
half-space. No height was inferred there. The [regression](../../tests/test_execution_pilots.py)
also intersects the displayed solids independently.

Only the blue probe is driven. At first contact the normal moment closes
the loop (−2.29 N·mm) while the net moment opens it (+0.58 N·mm). At
1582 ms the hoop supplies 3.05 N upwards and the guides have unloaded.
The block swings free, then comes back. By 4799.8 ms the hoop supplies
zero and the guide takes 2.92 N. The recorded 12.82 N peak still exceeds
the 12 N comparison limit. [Read the original controls](../../model/pixel_pickup/notes/mechanics.md).

**Change the method.** Drop first-touch clearance as evidence of pocket
access. Retain the trace for contact mechanics. Its guides leave out the
front, while the probe lacks a hand. Neither this imposed path nor an
assumed rigid front determines what a person can do. A continuous side
view of the existing working grip, from before contact until the weight
returns to the pocket, could separate an outside catch from entry through
the ring. Keep the wrist, other fingers and seam in view. No new grip,
trajectory, print or change to the [existing decision](../../model/pixel_pickup/README.md).

[What the baseline missed, controls and independent replay](comparison.md)
