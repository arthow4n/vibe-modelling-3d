# Pixel 11 Pro XL charging spacers

Try one flat block between the bare phone and the same power bank. Does charging **stay on** for several minutes? The owner already has a working thin case and wants a wide first test. These are loose measuring pieces only. No case, attachment or wireless performance has been tested here.

[See the fit](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-spacers.html#5) · [See the plate](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-spacers.html#plate) · [Play all · Setup](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-spacers-d5dcdff4bd85.html#play=all) · [Inspect step · Contact](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-spacers-d5dcdff4bd85.html#view=sample&sample=8) · [How to use](https://arthow4n.github.io/vibe-modelling-3d/reviews/pixel-spacers.html#5&play=use)

## Print files

**[One plate STEP](pixel_spacers.step)** · Left to right [5 mm](spacer_5mm.step), [10 mm](spacer_10mm.step), [15 mm](spacer_15mm.step). Use the singles only for replacements. Keep the three solids together at 100%, flat as exported, rounded ends toward the front. Check the 238.5 × 120 mm group and 12 mm gaps in preview before printing.

- Use plain nonmetallic PETG for a stiff gauge. [QIDI Q2C](https://us.qidi3d.com/products/q2c), 0.4 mm nozzle, 0.20 mm throughout, two walls, 7% adaptive cubic, three bottom and five top layers, no supports. The [process](process.json) changes the repository Standard preset to 3 mm outer brims (0.1 mm gap) and 30/40 mm/s first layer walls/fill.
- **75.82 g · 2 h 2 min 14 s** estimated for all three. The slice assumes textured PEI at 80 °C and Generic PETG at 245 °C first, then 250 °C. Match the actual surface and filament. Clean and level the bed. The owner has seen adhesion problems across broad PETG prints. Watch all three first layers and stop for lifting. Let cool before removing. Trim brims and stray strands without changing either face.
- Check both sides on a flat surface. Reject rocking, ridges or bowed faces. Measure centre and corners lightly with calipers and record the range. Keep the pieces in order or identify by measurement. There are no surface labels.

## Test log

1. Remove tools, case and loose metal. Use a clean, flat, ventilated surface with the screen down. Check the bank's instructions first. Keep both devices horizontal, attended and free of pressure. Never suspend the phone. [Google safety guidance](https://support.google.com/product-documentation/answer/17033799?hl=en)
2. Start bare. Centre the transmitting and receiving coils using the device guides. Note the bank's position relative to the phone edges. Confirm start on the phone and several minutes of uninterrupted charging. Use the same bank, comparable battery levels, starting temperatures, screen load and duration each time. Let both cool between trials.
3. Lift the bank completely off and wait for disconnection before each test. Never slide a block into a live setup. Centre **one** block below the camera, rounded corners toward USB. Check that the bank can rest flat at the original alignment without touching the camera or tipping. Skip an unstable setup. Magnetic pull alone says nothing about charging. Never force alignment.
4. Try 5 mm first. Stop for unusual heat, warnings, interruption, sliding or failure to start. Repeat a stable result before moving up. If 5 mm fails, stop and decide later whether a smaller gap is useful. Record watts only if measured, including where measured. Check battery percentage before and after. An icon or bank LED alone cannot confirm a gain. If unclear, disconnect, let cool and repeat the bare control unless a safety warning occurred.

| Nominal mm | Actual range mm | Start | Stable minutes / battery change / repeat | Heat, errors, magnetic hold, measured W |
| --- | --- | --- | --- | --- |
| 0 bare | 0 | — | — | — |
| 5 | — | — | — | — |
| 10 | — | — | — | — |
| 15 | — | — | — | — |

Use the highest repeatably stable **measured** thickness less a margin for variation, alignment and flex as a provisional space budget only. A 15 mm success leaves the upper limit open. Wait for the owner's data before designing anything. TPU compression, charging and temperature still need separate checks.

## Why this range?

The added thickness is external. Both devices already enclose their coils. Their true separation and any extra air gaps are unknown.

- [TechGearLab](https://www.techgearlab.com/topics/electronics/best-wireless-charger?sort_field=5&specs=n#:~:text=Case%20Charging%20Thickness) used printed PLA spacers and a YBZ module. Apple MagSafe delivered 13.5 W at 2 mm and 8.7 W at 3 mm. Several other pads reached 4.2–4.6 mm at their 7.5 W cutoff. That makes even 5 mm an ambitious first step. The owner chose 10 and 15 mm as deliberately wide probes.
- [Anker Nano 5K A1665](https://www.anker.com/uk/products/a1665?variant=55756510888310) warns of charging and magnetic issues above 2.5 mm and excludes nonmagnetic cases. This applies to that product. [WPC](https://www.wirelesspowerconsortium.com/knowledge-base/qi-specification/) reserves the latest Qi specification for members. Neither supplies a universal spacer allowance.
- [STMicroelectronics UM3154, table 1](https://www.st.com/resource/en/user_manual/um3154-getting-started-with-the-stevalwlc38rx-wireless-power-receiver-evaluation-board-for-5-w-qi-bpp-and-15-w-qi-epp-applications-stmicroelectronics.pdf#page=3) ([mirror](https://device.report/m/f2b98abeff840659f6e6a8216a51bd639c6146cfcfeb405b9bd9a54ea3d7e8a5_optim.pdf#page=3)) reports 5 W at **3–13 mm between coils** on its WLC38RX and WBC86TX boards. Communication remained stable at 16 mm with output disabled. These board distances cannot predict usable external thickness on a phone.
- [A builder testing three cased phones through about 3 mm of walnut](https://www.reddit.com/r/woodworking/comments/1iicgbb) reported two easy starts and one needing repositioning. This anecdote lacks power and duration data. None of these trials identifies the owner's combination.

## Dimensions and evidence

[Google](https://support.google.com/pixelphone/answer/7158570?hl=en-GB) gives 162.7 × 76.5 × 8.5 mm. The [existing reconstruction](../pixel_11_pro_xl/README.md#reconstruction-evidence) estimates the bar ends 38.2 ± 1.8 mm from the top, leaving 124.5 mm to the bottom. The estimated 1.5 mm edge roll leaves a nominal 73.5 × 123 mm flat envelope with rounded lower corners. Each 71.5 × 120 mm block starts 2 mm below the bar and ends 2.5 mm inside the sides and bottom. Only the two bottom corners follow the inset R10. Check the actual camera root before use.

[CAD](pixel_spacers.py) · [STEP checks and review mesh](check.py) · [Setup](setup_view.py) · [Exchange and slice receipt](bed.json)

Each reimported sample has two flat 8,537.08 mm² faces. The whole lower face meets the model back. No overlap with the phone, camera or buttons at 22, 11 or 0 mm lift. The 5 mm setup also passed nine sampled poses. The bank is omitted. OrcaSlicer 2.4.2 centred the matching private mesh on one 270 × 270 mm bed without notices or automatic support paths. Outer walls run for 25, 50 and 75 consecutive layers with top surfaces at 5, 10 and 15 mm. Internal bridges close the sparse cores. Check actual top skin quality. GUI STEP import, adhesion, flatness and charging remain unverified.

```sh
P=.codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg
M=model/pixel_spacers
./evaluate_model.py "$M/pixel_spacers.py" --views none --slice --slice-keep-run --slice-bed 'Textured PEI Plate' --slice-printer "$P/qidi-q2c-0.4-nozzle.json" --slice-process "$M/process.json" --slice-filament "$P/generic-petg-qidi-q2c-0.4.json" --report /tmp/spacers.json
run=$(node -p "require('/tmp/spacers.json').slice.kept_run_directory")
./execute.py cad_inspection/exchange.py "$M/pixel_spacers.step" --mm .04 --fraction .002 --slice-run "$run" > "$M/bed.json"
./execute.py "$M/check.py"
./evaluate_model.py "$M/setup_view.py" --compare all --summary
```

## Print status

| Item | Status | Files | Remaining checks |
| --- | --- | --- | --- |
| Test pieces | Unknown · No print reported | [All three](pixel_spacers.step) | Dimensions, flatness and charging |
| Whole object | N/A | None | Measurement only |

## Credits

The owner selected the thicknesses and reported thin-case charging and PETG adhesion experience. OpenAI Codex Cloud, Astra Medium Standard as requested. Exact runtime model and effort unconfirmed. Phone reference credited in its linked record.
