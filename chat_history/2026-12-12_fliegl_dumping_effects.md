# Fliegl dumping effects — 2026-12-12 (Codex)

User explicitly requested the dumping particles, material stream and smoke/dust directly from the Fliegl trailer used as the visual reference: base-game Fliegl ASW 271. Added to all three discharge directions on both bucket sizes, within the unreleased 1.6.0.0 source.

`source/dump_runtime/fliegl_effects.py` takes the first ASW 271 discharge node's `<effects>` verbatim except node references: TipEffect with ParticleEffect/unloadingParticle, unloading stream fadeTime .5 and extraDistance .3, unloadingSmoke fadeTime .5. Scene uses original grainNorm/shape29, smokeNorm/shape30 and particleEmitter/shape33, with their original materials and relative offsets. `assets/dumpTruck/aswUnloading.i3d` points to a local byte-identical copy of the game's `asw271.i3d.shapes`, named `aswUnloading.i3d.shapes`. Do not use `$data` in externalShapesFile: engine could not open it there. Six reference roots are attached to the body outlets, width-adapted and oriented for rear/left/right. Animation counterrotation keeps the active effect upright while tipping. Manure-spreader and small grain-door effects are not imported into the discharge setup.

The vehicle builder calls the effects setup before mapping generation, expands nested references for path validation, and assigns 18 unique effect aliases. Rebuilding the runtime body then vehicle reinstalls the effects; no Blender rebuild was necessary for this addition.

Verified in GIANTS engine: 368 mappings, 0 broken; all 18 effect meshes have vertex data; 14 bucket paint slots preserved; both fill planes still create successfully. 1,911 offline checks passed; DTM source checks 0 errors/0 warnings; strict spec coverage passed. Donor shape selection, effect parameters, all six outlet targets and preserved vehicle files are covered by regressions.

Actual particles running during gameplay, material appearance for different fill types and live dust visibility remain UNTESTED IN GAME. No ZIP, installation, upload, commit or push. User requested quicker, narrower work after earlier delay; avoid unrelated additions or repeated checks.
