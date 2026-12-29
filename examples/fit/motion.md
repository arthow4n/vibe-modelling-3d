# Who moves the part?

Start with an uncaptioned view. Stop at first contact, maximum load,
any change of grip and final release. Point to what supports and drives
each moving piece. If you have to read the intended answer to see it,
open the palm side and the view along the joint. Then measure it.

[How an opening survived the old checks](../../model/sunglasses_wrap/notes/grip.md) ·
[A press and three lifts](../../model/dental_cup/action.mjs) ·
[Tests that break the grip](../../tests/action.test.mjs) ·
[The same release with and without gravity](../../tests/test_hinge_release.py)

## Before fitting the hand

1. **Observe the job.** Find a person doing the task with comparable size,
   resistance, support and access. Record the source, moment, visible
   contacts, uncertainty and differences. Look for an alternative grip or
   a counterexample. Keep source material under its actual licence. Prefer
   the owner's reports about their print to an analogy or a computed pass.
2. **Choose supports and a sequence.** For each phase record what is
   held, by what surface, which way it can load the part, what reacts
   that load and when it lets go. Include gravity, the contents and the
   next action. On a grip change, keep a support or explain the free
   motion. Try a simpler action if it needs an extra hand.
3. **Pose the body and digits together.** Establish the work height,
   facing, reach, nearby table and both shoulders. Separate measured
   dimensions from a trial setup. Start from the observed approach,
   adapt to the actual edge and let unoccupied fingers follow the grip.
   Try moving the object or changing hands before straining a joint.
   Show both arms and both sides of the loaded grip before polishing it.
4. **Try to disprove it.** Move a fingertip off the target without a
   collision. Delay the grasp by one step. Let the part slide past still
   fingers. Use the back of a finger. Keep a working comparison. A check
   that passes those failures cannot support the claim.

## Follow real triangles

Use the same state and world transforms as the review. Include separate
scene shifts. Keep vertex identities stable. [Test crossings, containment,
neighbours and native shapes](README.md) independently, including between
the two hands, against the work surface and along the arm.

- `inspectSurface(object).closest(patch,limit)` searches both meshes for
  nearest points on edges and faces. A miss returns `null`. It measures
  unsigned distance. Crossing a face can give zero too.
- `witness(hand,skin,digit,index,limit)` narrows this to a distal patch
  of the WebXR hand. It accepts `flesh` or `forearm` with the original
  vertex ids. Faces need at least half their mean binding weight on the
  distal bone. Check other surfaces separately for a lateral grip, hook
  or broad palm support. The closest point is only one possible contact.
- `pad(label,hit,{gap,palmar,alignment,region})` checks the claimed pad
  against object-specific criteria. `palmar` is the minimum signed mm
  from the distal axis toward flexion. `alignment` is the minimum cosine
  between that direction and the line from skin into the part. At zero
  gap the target's inward face normal supplies the line. `region(point,
  direction)` must accept the point on the correct feature. Name any
  allowed skin closure and test what changes when it shrinks.
- `follow(label,previous,next,{travelError,drive})` takes two
  `{hit,skin,object}` records. It transports both contact points with
  their triangles, then repeats from the other end. Set `travelError`
  in mm per interval to suit sampled rolling or a no-slip hold. For a
  direct push, `drive` is the minimum cosine of **both** displacements
  with the direction into the part. Omit it for frictional carriage,
  then test opposition, slip and the required wrench separately.

Check acquisition before any motion, every loaded interval and release
after seating. Cover boundaries and short events between key poses.
Declare which movements are prescribed, including any spring or gravity
phase. Refine near a small margin. Report the sample spacing and a known
miss. A distance check at isolated frames cannot establish continuous
contact, real grip strength, comfort or dynamic stability.

## Why combine these checks?

- [Westling and Johansson](https://pubmed.ncbi.nlm.nih.gov/6499981/)
  measured how grip and load forces coordinate through pickup and
  replacement. Their test object could change friction. A visually
  unchanged grip can require different pressure. Use [contact balance](../../physical_analysis/README.md#contact-balance)
  and vary friction or weight when it changes the choice.
- [Santello and colleagues](https://doi.org/10.1523/JNEUROSCI.18-23-10105.1998)
  measured coordinated movement of the fingers in imagined grasps.
  [AnimSchool's hand posing example](https://blog.animschool.edu/2018/07/17/hand-posing-101/)
  starts at the palm and larger knuckles. Both help organise a starting
  pose. Keep each imported degree of freedom available. A fixed DIP to
  PIP ratio can hide an impossible fit. [Measured wrist motions in 22 tasks](https://pubmed.ncbi.nlm.nih.gov/34049729/)
  also occupy only part of the full joint envelope.
- [ContactPose](https://contactpose.cc.gatech.edu/) pairs poses with
  thermal evidence of touched areas. [ContactOpt](https://arxiv.org/abs/2104.07267)
  shows how contact can refine an estimate. A heat mark lacks timing or
  force. A learned contact target can still be wrong for a new control.
  [ARCTIC](https://arctic.is.tue.mpg.de/) captures moving articulated
  objects. Its reconstructed contacts are useful for transitions, with
  model and registration uncertainty. [GigaHands](https://ivl.cs.brown.edu/research/gigahands.html)
  offers other angles and triangulated landmarks. Check the original
  frames where a finger disappears. Keep real observations separate
  from anything generated or optimised from them.

Run `node --test tests/action.test.mjs tests/contact.test.mjs` and
`node model/dental_cup/hands.mjs` from the repository root.
