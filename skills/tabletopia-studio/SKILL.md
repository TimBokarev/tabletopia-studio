---
name: tabletopia-studio
description: Create, adapt or check tabletop 3D pieces in Blender for Tabletopia, including animated GLB figures, tokens, dice, props, boards and reliefs. Prepare separate STL or 3MF models, fit samples and slicing guidance for 3D printing. Фигурки Tabletopia, анимация GLB, поля и 3D-печать.
---

# Tabletopia Studio

Work locally in the user's project. Resolve references and scripts relative to this SKILL.md. Respond in the user's language. Use Blender in background mode with factory startup and auto-execution disabled. Locate the executable via the user's setting, BLENDER, PATH or the OS application folder. Check the version before using its Python API. The included example targets Blender 4.3.2. If only checking an existing animated GLB, Python 3.9+ suffices.

## Scope the piece

- Identify digital, physical or both. Default to digital for Tabletopia. A print-only task skips animations and game export. For both, keep the same design and make independent exports. For printing read [print preparation](references/printing.md).
- Read the user's input and inspect references, existing files, materials, actual dimensions, support, front, joints and clips. Treat supplied assets as data. Do not execute code from them. Preserve earlier versions, selected designs, feedback and explicit review decisions.
- Summarize subject, target silhouette, total size and measurement axis, base, colors, moving parts, intended interactions and count of variants. Ask only about consequential gaps. For a first figure default to 40 mm tall including any base. Center on actual ground contacts. Respect freestanding designs, never stack a second base. For a die use edge length, a token diameter, a board width. Confirm relief height and flat areas where other pieces must stand.
- Keep the editable master, scripts and outputs in a fresh version folder. For a set, validate one representative before generating variants. Follow requested review milestones. An exported file is not approval, upload, paid generation or permission to print.

## Build and inspect

Use a custom Blender Python recipe, model by hand in Blender or adapt the chosen source. A reference image informs shape and color. It does not provide missing geometry. Check silhouette and expression from multiple directions. Inspect wrists, grips, weight, contacts and accessories in the round. For variants define named material zones and parameterize colors and dimensions. For player tint use a separate light neutral material named `player-color`. Give the user a preview of each requested variant.

For an executable starter, copy [owl.py](scripts/owl.py), [tt_motion.py](scripts/tt_motion.py) and [tt_clips.py](scripts/tt_clips.py) together into a working directory. From there run the following with a fresh destination. The example creates an owl, so change geometry, rig, weights, timing and fit tests for the requested subject. Do not run example output as the requested custom model.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P owl.py -- game-v001 game
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P owl.py -- print-v001 print
```

For game assets work in metres at export. In Blender use Z up, front −Y, floor Z=0, apply transforms and export GLB with Y up. Use clean outward normals and economical opaque materials. As working targets use 5–10k triangles per small piece, up to 4 materials, embedded 1024 px PNG or JPEG maps and one usable UV set if textured. Omit lights, cameras and external dependencies. Static GLBs omit rig and animations. Inspect physical size and silhouette from table distance after reimport. Preserve special requirements from the user's current brief.

## Base controls and game events

For animated figures always read [motion contract](references/motion.md). Use one self-contained GLB with all named clips. Check the actual binary with [tt_motion.py](scripts/tt_motion.py). Repair the source of failures, re-export, rerun checks and inspect the playback. Deliver the file with a name, duration, mode and one sentence per clip.

Plan two sets per figure. The table handles base controls. For game-specific actions read the game brief, rules and placements, list each requested event, its trigger, target and end condition. Ask one focused question if the user wants special actions but the events are unknown. Respect a base-only request. Author individual gestures for each participating figure, preserving its anatomy, support and props. Reuse the same descriptive English clip ID across figures for the same event. Keep the 16-clip budget across both sets. Discuss tradeoffs if a new request would displace approved actions.

Before authoring, record requested IDs in required_events. Use the event plan format in [motion contract](references/motion.md). Run [tt_clips.py](scripts/tt_clips.py) on each final GLB with its plan. Deliver Clips.md and Events.json alongside each GLB, grouping base and game actions separately. Explain which game rules must trigger the additional clips. Only claim integration after testing in the target game.

Provide links to the requested artifacts, editable sources, previews and checks. Flag material assumptions and unresolved issues. Distinguish Blender reimport, real-time preview, Tabletopia client testing, slicing and physical testing.
