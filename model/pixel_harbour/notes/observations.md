# What a working grip actually does

[First touch on the comparison ring](contact.md) · [Earlier examples](control.md) · [Measurements](observations.json)

The owner reaches down from the USB end with the camera end low in the pocket. The middle finger can approach diagonally and curl under a ring at an unplanned swivel angle. The ring can be slightly raised. The finger opens it and takes the load as the phone comes out. This works in the owner's hands. The hardware, first contact, motion and forces have no matching recording here.

## A real opening with support

[Watch the outer rim from 4.8 seconds](https://m.media-amazon.com/images/S/vse-vms-transcoding-artifact-us-east-1-prod/db102799-8eb7-4ed0-91e4-7d1323c18f51/default.vertical.jobtemplate.mp4.480.mp4#t=4.8,7.5) on the [Syncwire adhesive grip](https://www.syncwire.com/products/adhesive-phone-grip-single-ring-stand). A single visible fingertip comes in from outside at frames 118–126. The rim rises, the finger comes away by 142 and the loop stays up. The case stays supported on a surface. The image does not resolve nail versus pulp, hidden contacts or the initial clearance.

| Frame | 116 | 124 | 132 | 136 | 144 | 158 | 176 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Opposite rim minus hinge, horizontal pixels | 180 | 178 | 141 | 31 | −36 | −35 | 179 |

At the height of the hinge, read the two rim centre lines in the 480 × 854 frame. Subtraction follows the hinge as the case shifts. The opposite side ends up to the left of the hinge and later returns. Even moving both picks independently by eight pixels preserves those signs. That perturbation tests the reading. It gives no depth, hinge angle or force. The finger changes direction on the return. There is no withdrawal or phone load test in this sequence.

## What supplies the reaction in other demonstrations?

Frame numbers start at zero in decoded order. The three Syncwire MP4s below and the opening above use 24,000/1,001 frames per second.

| See the movement | What another contact does |
| --- | --- |
| [Dual ring](https://www.syncwire.com/products/magnetic-phone-grip-dual-ring-stand) · [Finger inside the ring](https://m.media-amazon.com/images/S/vse-vms-transcoding-artifact-us-east-1-prod/f8b7ae31-7f24-40fa-b53a-c65518bdf6c8/default.vertical.jobtemplate.mp4.480.mp4) | A finger starts inside the recess. The ring comes over it at 38–80. Other digits already brace both phone edges. This is a different joint and a visible target. |
| [Single ring](https://www.syncwire.com/products/magnetic-phone-grip-single-ring-stand) · [Lift, turn and catch](https://m.media-amazon.com/images/S/vse-vms-transcoding-artifact-us-east-1-prod/f035cc5e-646a-4cef-9793-2bfd88ae9df1/default.vertical.jobtemplate.mp4.480.mp4#t=12.4,15.5) | At 299–320 a pinch reorients a raised loop over a supporting palm. The palm withdraws at 323–326. The phone hangs and spins at 335–353. The palm returns at 356–362. This is real load transfer after a different start. |
| [Same listing, phone tipped over](https://m.media-amazon.com/images/S/vse-vms-transcoding-artifact-us-east-1-prod/50d19cc2-5cec-44e7-be72-3026d354555f/default.jobtemplate.mp4.480.mp4#t=0.4,1.8) | The hand holds the phone edges at 12–20. The ring swings out at 22–26 as the back tips down. No driving finger is visible at the rim. Ring motion alone cannot establish finger drive. |
| [Sinjimoru M-Ringo](https://sinjimoru.cafe24.com/product/detail.html?product_no=727) · [Attachment and handoff](https://sinjimoru.diskn.com/상세페이지/08_맥세이프/M-링고/02.gif) | A cut at 25 skips to a raised loop. A finger enters at 26–31, the other hand leaves at 34–35 and the phone turns through 42. The thumb and adjacent fingers stay available. |
| [Ohsnap press and slide](https://ohsnap.com/pages/snap-4-tutorial) · [Maker clip](https://cdn.shopify.com/videos/c/o/v/b3f76cf131d24c6b93679fba2471193c.mp4) | At 24 fps a supported press around 36 precedes a cap spanning two fingers by 72. At 288–396 the user turns the grip before the single-finger entry. |
| [Standing pocket draw](https://coverr.co/videos/young-man-takes-phone-out-of-pocket-and-answers-call) · [360p preview](https://cdn.coverr.co/videos/coverr-a-man-takes-the-phone-out-of-pocket-and-answers-the-call/360p.mp4) | The cloth hides first contact at 0–10. The fingers spread at 12–24 and the wrist turns at 26–32. No visible opening ring. [FlyGrip](https://shop.flygrip.com/pages/flygrip-benefits) describes withdrawing with the grip closed. |

Opening on a table, hanging from a pinch and reaching into a pocket cannot be joined into a successful trial. These observations justify checking the contact side, phone attitude and support separately. The footage belongs to its respective creators. Only links and observations are retained.

## A separate measured lift

[Luciw, Jarocka and Edin](https://doi.org/10.1038/sdata.2014.47) recorded finger forces and object motion in the WAY project (FP7-ICT-288551). Use the [NEMAR v1.0.9 conversion](https://data.nemar.org/nm000979/v1.0.9/README.md), first run, first lift. This is a thumb and index pinch on sandpaper contact plates, mass label 330 g. It tests the distinction between touching and supporting a load.

| Phase | Samples at 500 Hz, stop excluded | Combined upward force | Height signal |
| --- | ---: | ---: | ---: |
| Before contact | 1600–1750 | −0.001 N | 33.45 |
| Both touching, before loading | 1802–1842 | −0.231 N | 33.46 |
| Loading | 1842–1996 | 2.333 N | 33.46 |
| Lift-off vicinity | 1996–2011 | 3.763 N | 33.54 |
| Suspended | 2500–3000 | 3.472 N | 39.39 |
| Back on table, still grasped | 3608–3735 | 1.239 N | 33.47 |
| Released | 3750–3950 | 0.001 N | 33.45 |

From [first contact at sample 1796 to lift-off at 1996](https://data.nemar.org/nm000979/v1.0.9/sub-01/eeg/sub-01_task-graspandlift_run-01_events.tsv) took **400 ms**. The two mean forces during the suspended interval were 1.774 and 1.698 N. Together they exceed the nominal 3.237 N weight by 0.235 N. Either plate alone falls short. The residual is left visible. These data do not establish exact static balance or a phone weight.

For each interval average FX1 and FX2 separately, add them for lift and average Pz1 for height. Use the physical channel ranges in the [recording](https://data.nemar.org/nm000979/v1.0.9/sub-01/eeg/sub-01_task-graspandlift_run-01_eeg.bdf). [Pz1 has no declared unit](https://data.nemar.org/nm000979/v1.0.9/sub-01/eeg/sub-01_task-graspandlift_run-01_channels.tsv). Preserve the source scale. [Source data](https://doi.org/10.6084/m9.figshare.c.988376) and [converted data](https://data.nemar.org/nm000979/v1.0.9/dataset_description.json) are [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Only mechanical summaries and public event indices are used.

## Which measurements transfer?

- [Roda-Sales and colleagues, Tables 3–5](https://pmc.ncbi.nlm.nih.gov/articles/PMC9541616/#table-3) measured nine people with instrumented gloves. The middle finger's distal bend per degree of middle joint bend ran from 0.56 to 0.97 in free motion, mean 0.75. Even the manipulation fit missed the distal angle by 13.19° on average during manipulation. Use the three slopes as local perturbations before contact. They cannot reconstruct a loaded finger. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [Seo and Armstrong, Table 1](https://stacks.cdc.gov/view/cdc/215047/cdc_215047_DS1.pdf#page=5) measured mean coefficients of 0.9 and 0.4 on aluminium cylinders of radius 11 mm at mean normal loads of 1.4 and 10.2 N. The proxy tube radius is 2.3 mm. Their pilot's 0.25–1.1 mm skin movements on aluminium were **along** the surface. They give no normal allowance to fill a gap. [Optical measurements under shear](https://pubmed.ncbi.nlm.nih.gov/26888949/) show strain travelling across the pad. A sliding direction and the best possible static traction are different tests.
- [Phone reach measurements](https://www.mmi.ifi.lmu.de/pubdb/publications/pub/le2018fingersrange/le2018fingersrange.pdf) study use while keeping a grip. [ContactOpt](https://arxiv.org/abs/2104.07267) can fit likely hand contacts with mesh overlap. [Force inference from vision](https://www.cv-foundation.org/openaccess/content_cvpr_2015/papers/Pham_Towards_Force_Sensing_2015_CVPR_paper.pdf) uses tracked hand and object motion. Here the contact is hidden, the object can move against cloth and the resistance is unknown. A first-contact search can test the existing approach without inventing those inputs.
