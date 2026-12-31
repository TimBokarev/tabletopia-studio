# Tabletopia Studio

The new Tabletopia [https://studio.tabletopia.com/]([url](https://studio.tabletopia.com/)) supports **custom 3D game pieces, character animation and sound effects**. Pick up a figure and it can wobble in your hand. Click it and it can wave. Put it back on the board and the table plays a placement sound.

Tabletopia Studio is a **Codex skill for game designers**. Give Codex a sketch, a character sheet or a written description. It uses Blender on your computer to build the model, rig it and export one animated GLB per piece. You can also ask for a separate model for 3D printing.

![Five Fogbrew figures celebrate a stronger poker hand, then react to a weaker one. Puff raises his mug, Dewdrop spreads her eyes and Luma lifts her lantern.](docs/images/fogbrew-reactions.gif)

*Dewdrop, Sprig, Puff, Chock and Luma from Fogbrew. This silent preview plays two clips from the finished GLBs in Blender. The figures are scaled for comparison.*

[Get started](#get-started) · [See the reference and result](#from-reference-to-3d-model) · [Animation names](#the-four-base-animations) · [GLB limits](#animated-glb-requirements) · [Try the example](#try-the-included-example)

## Get started

You need Codex with access to a local project folder and [Blender](https://www.blender.org/download/). The example was tested with Blender 4.3.2. The standalone GLB checks run on Python 3.9 or later with no additional packages.

**Install from GitHub.** In Codex, send this request using an account with access to the repository.

```text
$skill-installer Install https://github.com/TimBokarev/tabletopia-studio/tree/main/skills/tabletopia-studio
```

<details>
<summary>Install from a ZIP instead</summary>

Download and unzip the repository. Copy the entire [skills/tabletopia-studio](skills/tabletopia-studio) folder into `.agents/skills/` in your project. You should end up with `.agents/skills/tabletopia-studio/SKILL.md`. To use the skill across projects, copy it into `~/.agents/skills/` instead. Keep a backup of any previous installation.

</details>

Start a new chat in your project and type `$tabletopia-studio`. If it does not appear, restart Codex. You can describe your piece in everyday language. Codex writes the Blender scripts for you.

## From reference to 3D model

**1. Give Codex the design.** Save [Puff's reference sheet](docs/images/puff-reference.webp) in your project and attach it to the chat. The front view shows the proportions and colors. The side and rear views show how the paws grip the mug and how the coat fits over the boots.

![Original reference sheet of Puff, a black cat in a brown coat carrying a yellow mug, seen from the front, side and rear.](docs/images/puff-reference.webp)

**2. Describe how the piece should behave.** Include the total height, how it stands and the events you want it to react to. For example, try this prompt with the reference above.

```text
$tabletopia-studio Build Puff from the attached reference sheet.
Make him 40 mm tall including his ears, standing on his boots without a base.
Keep both paws on the mug. Show me the front, side and back before rigging.

Add the four base animations. On click, have him lift his mug and perk up
his ears. Give him three game reactions. Follow his die during a roll,
toast a stronger hand and lower his ears for a weaker hand.

Deliver the editable Blender file, one animated GLB, a clip list and an
event map. Check the exported model from above at tabletop size.
```

**3. Review the actual geometry.** Codex uses the reference to guide the shape, materials and pose. A single picture leaves some choices open, so check the other angles before committing to the rig. Look at the mug handle, the contact between paws and cup, and whether both boots sit flat.

![Three Blender renders of the exported Puff GLB showing the front, side and rear of the same mesh.](docs/images/puff-model.webp)

*The finished Puff model, rendered from the exported GLB. It stands 40 mm tall and uses 5,124 triangles, 8 joints and 13 clips in a 3.67 MB file.*

## The four base animations

Tabletopia reads the clip names inside the GLB and uses the matching actions automatically. **Only `idle-loop` is required.** For an interactive character, the skill prepares all four by default.

| Clip name | When it plays | What the player should see |
| --- | --- | --- |
| `idle-loop` | At rest | Quiet breathing or a small shift of weight. The first frame is the neutral standing pose. |
| `held-loop` | While a player carries the piece | Legs swing or wings flutter. The table handles the lift and travel. |
| `click-once` | Once per click | A clear 1–2 second gesture, such as a bow, a salute or a raised mug. |
| `hover-loop` | While the pointer rests on the piece | The figure notices the player, looks up or leans closer. |

Use one clip per role. The table also recognizes `carry-loop` for holding and `tap-once` for clicking. Avoid variants such as `holding-loop`, `clicked-once` and `hovering-loop`.

## Reactions to game events

A game can give the same event a different performance for each character. In Fogbrew, five characters each watch a particular die. On a reroll, only the characters whose dice move should react. When a player commits a hand, the whole group responds to the result.

| Game cue | Clip name | Example performance |
| --- | --- | --- |
| A character's die starts rolling | `watch-die-once` · 2.4 s | Sprig turns away from the kettle to watch the die while keeping both hands on the spoon. |
| The hand beats the previous best this round | `better-hand-once` · 2.2 s | Puff raises his mug and Luma lifts her lantern. |
| The hand falls short | `worse-hand-once` · 2.6 s | Puff lowers his ears and Dewdrop lets her eyes droop. |

These names belong to this game. **The game rules decide when and for whom to play each extra clip.** In this example, a tie or the first hand of a round leaves the figures at idle. Tell Codex how your game handles those cases.

**Sound** comes from the table. For example, the table plays sounds when dice roll and land. The GLB contains the character's movement. You do not need to embed audio in the model.

## Animated GLB requirements

Export **one self-contained GLB 2.0 file per figure** with its mesh, materials, textures, skeleton and all clips. Embed the resources so the figure loads without external files.

| Property | Target or limit |
| --- | --- |
| Size | Aim for 4 MB or less. Maximum 40 MB. |
| Mesh | Up to 100,000 triangles. |
| Textures | Aim for 1,024 pixels per side. Maximum 4,096 pixels per side. Use embedded PNG or JPEG for the included validator. |
| Skeleton | One skeleton with up to 64 joints. |
| Clips | Up to 16 total, including the base actions. With all four base clips you have room for 12 more. |
| Duration | Up to 5 seconds per clip. Keep the click response between 1 and 2 seconds. |
| Keyframes | Bake with linear interpolation at up to 60 keys per second, at most 301 keys per channel including both endpoints. |
| Animation channels | Up to 3,072 across the file. A joint's translation, rotation and scale each count separately in each clip. |

- **Orientation and movement.** Export in metres with +Y up, the front facing +Z and the feet on the floor at the origin. Keep the root over the same spot. A vertical hop should land where it started.
- **Animation data.** Animate joint translation, rotation and scale only. Prefer rotation and remove constant channels. Omit morph targets, material animation, visibility changes and cubic spline curves.
- **Clip names.** Start with a lowercase letter. Use lowercase English letters, digits and hyphens. End every name with `-loop` or `-once`.
- **Start and end poses.** Match a loop's last frame exactly to its first. Every one-shot starts and ends in the neutral pose from the first frame of `idle-loop`.
- **Readability.** Check the figure from above at playing size. A 40 mm character may need a 20–30° lean or a raised arm for a gesture to read clearly. Keep idle calmer than every reaction.

## What you get

| File | How to use it |
| --- | --- |
| `.blend` | Edit the master model and rig in Blender. |
| `.glb` | Use the animated piece on the table. Keep a static export separately if you requested one. |
| `Clips.md` | Review the base actions and game reactions by name, duration, playback mode and intent. |
| `Events.json` | Match triggers to target figures and clip names when implementing your rules. This file documents the mapping and does not run the game. |

The included checks read the exported GLB and compare its clips with the requested events. Review the motion in your game as well, especially transitions, grip, foot contact and timing with other pieces.

### Want a physical miniature too?

Ask for the final height, material and assembly style you want. For example, try “Make a separate 80 mm, one-piece STL of Puff for an FDM printer. Keep the boots flat and check the mug handle thickness.” The skill can also guide 3MF preparation and test fits. Check the exported part in your slicer before printing. See the [printing guide](skills/tabletopia-studio/references/printing.md).

## Try the included example

The repository includes an editable owl courier example. The Fogbrew images above illustrate a separate project. Run these commands from the repository root, replacing `blender` with its executable path if needed. Use a fresh output directory for each run.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P skills/tabletopia-studio/scripts/owl.py -- owl-game game
python3 skills/tabletopia-studio/scripts/tt_motion.py owl-game/owl.glb
python3 skills/tabletopia-studio/scripts/tt_clips.py owl-game/owl.glb owl-game/plan.json owl-report
```

Open `owl-game/owl.blend` to inspect the rig. The animated GLB includes the four base clips and `parcel-delivered-once`. The last command checks the event plan and writes a fresh clip sheet and event map.

To build and reimport a separate 80 mm STL, run the print example.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P skills/tabletopia-studio/scripts/owl.py -- owl-print print
```

[Animation and event guide](skills/tabletopia-studio/references/motion.md) · [Codex skills](https://developers.openai.com/codex/skills/) · [Plugin packaging](https://developers.openai.com/plugins/build/plugins)
