# Where the hands would go

**Unresolved.** The guide shows only the sculpture. The user would have to keep the feet planted, keep a grip on the brush as it leaves the socket, and let go of one part at a time. No hand animation is offered.

[Montessori cylinder exercises](https://montessori150.org/taxonomy/term/305) and [a small cylinder set](https://extrokids.com/products/extrokids-wooden-montessori-sensorial-material-family-set-mini-knobbed-cylinder-blocks-ekt1899) show a projecting grip taken from above with other fingers curled aside. The remaining block rests on a table. Here the wider moving part should provide the grip. The comparison does not establish how a hand can meet an inclined opening, how hard it can push or how the printed surface feels.

| Phase | Intended support and driver | What to watch |
| --- | --- | --- |
| First placement | Rest the body on both feet. Pick up the tail by its wide portion. | Keep fingers off the narrow waist and the ear tips. Pickup and setting down are omitted. |
| Fit | One hand steadies the shoulders. The other holds the thick sweep and slides the peaked stem down and in. | Align first. The hands may meet before the stop. There is no latch to click. |
| Fold and open | Keep the holding hand in place. Guide the brush inwards, then out and slightly down, keeping a component of pressure into the seat. | Do not pull up on the stem. An unbraced figure can tip. |
| Return | Ease the brush back to upright. Let it take its own weight before lifting the holding hand. | The return in the guide is imposed. Rebound and permanent set are unknown. |
| Remove and refit | Brace again. Draw the stem along its 34° slope, supporting the full brush after it clears. Keep the same grip to slide it back. | Stop at binding. Hold the free brush until it is seated or laid down. |

## Rejected placements

Before committing to the root, I rendered and inspected both hands with wrists, neighbouring fingers, elbows and table from two sides of the clay models. A low brace at Z = 20 mm on Sprig put the hand 22.9 mm through the table. On the lower drinking pose the corresponding grip went 14.7 mm through it. The raised brace at Z = 52 mm on Sprig cleared the table by about 10 mm but crossed the clay by roughly 3 mm. Holding the brush higher was more promising than holding it just above the root. Those were early vertical-lift studies. The finished removal is oblique.

The [repeatable static screen](../access.py) uses the [repository hand and arm models](../../../README.md#hand-models-in-interactive-reviews) against the final surfaces. The shoulder reference is (0, −420, 315) mm. In the first pair the hand near the shoulder cleared the desk by 14.2 mm and the hand near the tail by 31.3 mm. At the target pads the solver can reach the two sides. Sampling the rest of each rendered hand, edge midpoints and triangle centres exposed a **2.61 mm penetration of the brush**. Both native hand checks also found self-intersection. A fingertip-only reach would have missed that failure.

I then tested five higher positions for each hand separately. The search used an approximate distance field, included the table, neighbouring digits and native arm obstacles, and asked for the palmar side of both pads with 0.65 mm approach clearance. All ten missed the 0.135 mm fit tolerance. The smallest endpoint errors were 0.54 mm at the body and 1.59 mm at the brush. [The recorded placements](access.json) retain the failed targets. A missed target with one avatar is insufficient to rule out other grips. It also provides no evidence of sustained contact, friction, effortless handling or safe release. Withdrawing the brace in the [load calculation](load.md#why-the-waist-got-smaller) takes the required table reaction outside the footprint in all six force cases.

No physical trial is proposed. A later fit sample would have to retain the real oblique roof, lip, print orientations, basal stop and full straight key. A stub alone cannot answer whether the full raised brush stays seated or whether a person can bend and release it.
