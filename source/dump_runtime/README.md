# Dump Truck source integration — 1.6.0.0

The user confirmed a third **Dump Truck** store entry beside Box Truck and Flatbed, with **Small / Large** inside the dump configurator. They also required all existing engine/paint options, the exact existing paint palette, and one color control for the whole bucket. This is now integrated into source, not packaged or installed.

Runtime: `dumpTruck.xml`, `dumpTruck.i3d`, `assets/dumpTruck/body.i3d` and its shapes/normal/vmask DDS, `scripts/DumpTruckBody.lua`, `store_dumpTruck.dds`; registered in `modDesc.xml` as 1.6.0.0. Existing Box/Flatbed XML, models, shapes and scripts match the original SHA-256 hashes in `original_vehicle_hashes.json`.

The dump truck reuses `flatbedTruck.i3d.shapes` for the untouched cab/chassis geometry. Its separate body reference contains the approved v11 visuals, preserving the small full-length taper and large lower-only side doors. Native fill-unit choice selects Small (25,000 L, $175,000) or Large (50,000 L, +$6,000). The original three fuel/DEF/air units remain indices 1–3; cargo is index 4. FillVolume and Dischargeable are native dependent configurations, coordinated again in onPreLoad for saved configs. Existing roof configuration sets remain independent.

One `designColor3` selector, **Bucket color**, copies every explicit color/template and `useDefaultColors` from the existing main paint palette. All bucket skins, floor, shield, side cheeks and tailgate share `dumpBucket_color_mat`; running gear and metal hinge/ram hardware retain their own materials. Blender material custom property `materialSlotName` exports the real slot names; do not rely only on material names. Engine verified 14 slot uses. Existing engine, cab, aero, safety frame, mirrors, wheel, grille, bullbar and rim options are retained.

The reviewed guard is used on the default Sleeper without roof accessories. A raised guard/front-headboard variant accommodates taller roof/aero/safety-frame configurations; selected from existing cab options by `DumpTruckBody:onPostLoad` (before physics is added, 2026-12-12), derived identically on clients from native saved configs. Body size and bucket paint remain independent. Collision behavior, guard/accessory physical clearance across all combinations and multiplayer are still untested in game; no comprehensive physical certification is claimed.

Native Trailer/AnimatedVehicle XML provides rear/left/right tipping, door counterrotation and six-stage ram movement. The large upper-side groups never appear as opening-door animation parts. All six discharge setups now use the Fliegl ASW 271's original main unloading material stream, particles and dust. `fliegl_effects.py` extracts the donor definitions and scene nodes, retaining the donor binary shapes locally because `$data` does not resolve in `externalShapesFile`. Only references, outlet placement/orientation and width are adapted. Effect roots counter-rotate with the tipping animation. Actual filling/unloading appearance, purchase/configuration UI, collision physics, saves and networking still need game testing.

Latest verification after adding effects: **1,911 offline checks passed**, real DTM checks **0 errors/0 warnings**, strict spec coverage **151 requirements / 142 covered / 9 manual**. Engine: **368 mappings / 0 broken**, **18 effect meshes loaded**, both fill planes created. See `effects_engine_validation.log` and `effects_regression.log`. Historical counts below describe the initial store-only integration.

Build/review commands:

1. Background Blender `export_runtime_body.py` adds fill bounds, collision primitives, fill/discharge markers and paint slots to the approved model. CPU fill meshes are essential: set `i3D_cpuMesh=True`, or `createFillPlaneShape` rejects them.
2. `python -I source/dump_runtime/build_vehicle.py` writes the third vehicle XML/model and mappings. `update_catalog.py` updates descriptions/labels/docs; `make_store_image.py` renders the existing approved screenshot into the store card.
3. `python tests/run_all.py`: **1,861 checks passed** (367 data, 160 Box, 52 Flatbed, 15 shop, 1,267 dump).
4. Real DTM CI spec coverage: **150 requirements, 141 covered, 9 manual, no uncovered requirements**. `check_working_tree.py` runs real `fs25_mod.py check` with a temporary Git index/object directory under this development folder so newly created files are checked without staging or changing the real Git index: **0 errors, 0 warnings**.
5. Shared builder `--list` only: **36 runtime files**, no ZIP created. `source/package_testing.py` now delegates explicit future packaging to the mandatory shared builder; no legacy hand-picked file list.
6. `prepare_engine_check.py` generates read-only engine checks. GE `-headless -runScriptCode 'source([[absolute/path/headless_check.lua]])'` verified **344 mappings, 0 broken, 14 bucket paint slots**, and successful fill-plane creation for both sizes. Save engine log evidence before another editor session overwrites it. The task-owned headless process may remain running; cleanup only a PID whose command line includes this exact headless check.

No ZIP, Local_testing/mods copy, server action, Git commit or push. The actual shop and gameplay remain untested; source/editor checks are not a substitute.

## 2026-12-12 review fixes (Claude)

- `assets/dumpTruck/aswUnloading.i3d(.shapes)`: re-saved in GIANTS Editor 10.0.14 with only the three effect meshes (60 KB, was a 5.2 MB byte copy of `asw271.i3d.shapes`). Source pair in `aswUnloading_small/`; `fliegl_effects.py` copies it instead of the donor shapes. Engine check after: 368 mappings / 0 broken / 18 effect meshes (`effects_small_engine_validation.log`).
- Body shapes get `clipDistance="300"` (set in `fliegl_effects.prepare`); `dumpBody_vmask.dds` is DXT1 from `textures/` (set in `export_runtime_body.py`).
- `DumpTruckBody` guard/collision setup runs in `onPostLoad` (before physics).
- GIANTS TestRunner 0.9.24 on the 38-file zip: all modules pass except the known FH16 triangle-count warnings (all three trucks) and the curtain custom shader (console only). Report in `testrunner/`. One earlier run had the editor crash once while loading body.i3d; the re-run loaded all 6 i3d files.
