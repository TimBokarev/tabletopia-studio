# Tabletopia motion

Build one embedded GLB per animated piece. In glTF, +Y is up and +Z is forward. Put the feet at the origin on Y=0. Use a single skeleton of at most 64 joints. Bind it in a neutral standing pose identical to the first sample of idle-loop. Only animate joint translation, rotation or scale. Exclude morph targets, material animation and visibility switches. Favor rotations, keep translations for actual sliding parts or a vertical jump, and scale only when squash is intentional. Remove constant channels.

| Clip | Playback |
|---|---|
| idle-loop | Required. Quiet breathing, head movement or weight shift. |
| held-loop | While picked up. Swing the legs, wobble, look down. The client lifts and moves the piece. |
| click-once | One clear gesture in 1–2 seconds on a click. |
| hover-loop | Optional. Perk up and look toward the player. |

Use all four for interactive heroes by default. Import aliases carry-loop and tap-once in place of their respective roles only. Avoid holding, clicked and hovering. Use exactly one clip per role. Any additional reactions belong to game rules. Choose meaningful names like nod-once, cheer-once or sleep-loop. Use lowercase ASCII letters, digits and hyphens starting with a letter. Always end in -loop or -once.

A loop ends on exactly its own first sample. Match velocity across the seam visually. A one-shot starts and ends in the neutral idle pose, including every keyed transform. No horizontal root travel. A vertical hop returns to its takeoff point. Test return to idle, the transition out of a hold, and that releasing a drag does not trigger a click.

| Budget | Per file except where noted |
|---|---|
| Clips | 16 maximum, each ≤5 seconds |
| Keys | Bake LINEAR, ≤60 per second, ≤301 samples per channel including both endpoints |
| Channels | ≤3072 summed over clips, one per joint and transform path per clip |
| Geometry | ≤100,000 triangles |
| Textures | Aim for 1024 px, max 4096 px per dimension |
| Size | Aim for 4 MB, max 40 MB |

Use the validator on every output. Add --prop for animated scenery without click or held interactions.

```sh
python3 scripts/tt_motion.py piece.glb
```

This preflight targets ordinary dense GLB files with triangle primitives, a connected skin and embedded PNG/JPEG. It checks structure, budgets, names, interpolation, sample times, joint paths, local endpoints and horizontal root position. Treat unsupported encodings separately. It cannot certify skin deformation, orientation, support, readability or client behavior. Compare the actual skinned vertices and poses from front, side, rear and overhead. At board scale every reaction should be distinct from idle and from the others by silhouette alone. Try a 20–30° lean, raised limbs, a broad turn or a hop. Check floor contact, flight, hand-held props and landing. Deliver a clip sheet with exact names, seconds, loop/once and intent.

## Plan and verify game events

Write an event plan for every animated figure. Use one stable event ID per distinct reaction. The map below illustrates a minimal idle-only base plus one event. Add every other clip in the GLB to actions, including held, click and hover when present. Put all required event IDs in required_events before generation. For static scenery with animated details, set prop to true.

```json
{
  "required_events": ["idle", "delivery"],
  "actions": {
    "idle-loop": {"event":"idle","trigger":"At rest","target":"courier","description":"Breathes quietly."},
    "parcel-delivered-once": {"event":"delivery","trigger":"Parcel arrives","target":"courier","description":"Bows and spreads both wings."}
  }
}
```

Additional loops require a stop field with a meaningful end condition. Choose a loop if duration is controlled externally and the rules can stop it. For a known timeline, a one-shot can anticipate, follow and settle with the target. For a die roll, connect each figure to its own die. Start at roll onset and account for rerolls, held dice and the final bounce. For comparisons define whose perspective, when a result becomes final, what to compare against and what happens on a tie or missing prior result. Example names are watch-die-once, better-hand-once and worse-hand-once. These are choices for a particular game. The game must request the named clips. Test success, failure and no-action paths against actual exported files.

```sh
python3 scripts/tt_clips.py figure.glb plan.json new-report-directory
```

The check requires a fresh output folder, exact coverage, unambiguous event IDs, requested events, matching base roles and a description, trigger and target for every action. Clips.md and Events.json document the handoff. They do not execute rules.
