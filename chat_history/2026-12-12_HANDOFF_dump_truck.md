# HANDOFF: Dump Truck Pro Edition, state as of 2026-12-12

**Final capacities (user correction): Small 25,000 L / Large 50,000 L.** Supersedes earlier sizes. Runtime XML, builders, texts/specs and tests updated; 1,911 checks pass. See `2026-12-12_final_dump_capacities.md`. Geometry unchanged; no package/install/upload.

**Latest addition (Codex):** Fliegl ASW 271 unloading stream, particles and dust installed on all six dump outlets. See `2026-12-12_fliegl_dumping_effects.md`. Engine/source checks pass; live gameplay effects untested. Source remains unreleased 1.6.0.0, no ZIP/install/upload.

**CURRENT SOURCE STATE (Codex): 1.6.0.0**, Dump Truck registered as third shop entry, with Small/Large and a single whole-bucket paint selector from the existing palette. Existing truck options retained. Read `2026-12-12_dump_store_1.6.0.0.md` and `../source/dump_runtime/README.md`. Source checks passed; game testing outstanding. No ZIP/install/upload/commit.

**Latest preview (Codex): v11**, large sides split at the user's green line: UPPER FIXED, LOWER ONLY opens from mid-wall hinges. Small bucket retains v10 full taper. Read `2026-12-12_dump_v11_large_lower_doors.md`; images/model at `previews/dump_v11_large_lower_doors/`. Earlier previews/shipping source preserved.

**Latest mock-up (Codex): v10**, small bucket triangles taper continuously to the rear. Read `2026-12-12_dump_v10_full_taper.md`; preview at `previews/dump_v10_full_taper/`. Earlier versions and shipping source preserved, no integration/packaging authorized.

**Latest comparison mock-up (Codex): v9**, extending the small bucket's triangular side plates to the bucket midpoint. User asked only to see it; approval pending. Read `2026-12-12_dump_v9_halfway_mockup.md`. v8 and all shipping files are preserved.

**Current preview (Codex): v8**, following the user's correction that BOTH buckets need the cab shield. Small body retains low walls/tailgate and gains welded45degree side cheeks. Read `2026-12-12_dump_v8_both_shields.md`; previews at `previews/dump_v8_both_shields/`. Earlier previews and shipping files preserved.

**Latest update (Codex):** User requested a cab-covering shield and matching taller walls/tailgate. New v7 preview is at `previews/dump_v7_cab_shield/`; read `2026-12-12_dump_v7_cab_shield.md` for current dimensions, verification and limits. v6 and shipping files are preserved.

**Later update (Codex, 2026-12-12):** The user subsequently authorized proper modeling and screen use. Detailed v6 asset and editor previews are now complete for visual review. Read `2026-12-12_dump_v6_detailed_model.md` for the latest state; the original mock-up history below is preserved. Shipping files remain unchanged.

Read this first if you are picking up the dump truck. It covers everything done and decided with the user (PropaineX)
on 2026-12-12. Running log of the same session: `2026-12-12_dump_truck_start.md` (more detail, same facts).
Earlier plan for all three trucks: `2026-11-06_HANDOFF_flatbed_and_dump_plan.md` (its zip/upload and folder-name
notes are OUT OF DATE; follow the current rules below).

## Where things stand (one paragraph)

The dump truck exists only as **preview mock-ups**. No shipping mod file has been changed, the version is still
**1.5.4.5**, nothing is zipped, nothing is committed. A bare cab-and-chassis base file was made (for the user only)
and the dump body has been mocked up on it in GIANTS Editor through five versions. The last two open questions
are: **does the user OK the design (v3 geometry) and the Fliegl gray (v5 "C")?** The user's last message was a
question about why the mock-up looks flat (answered: it is a block mock-up without bevels, UVs, normal map or
vmask; a real body needs proper modeling). **Do not build anything until the user says go.**

## Rules that matter for this work (from the user; full list in `C:\Users\groov\.claude\CLAUDE.md`)

- **Don't change files while the user is only asking or discussing.** "I'm just asking" = answer only.
  Make only the change asked for, on exactly the part named.
- **Visual changes: preview first, wait for OK.** Never overwrite an earlier preview; new numbered version each time
  (next one is `dump_v6_...`). Open every picture in VS Code yourself:
  `code -r "<path>"` (code.cmd: `C:/Users/groov/AppData/Local/Programs/Microsoft VS Code/bin/code.cmd`).
- **Ask before taking the screen, EVERY task.** Driving GIANTS Editor = screen control. A yes covers that one
  request only (the user said yes four times today, each asked separately). Headless Blender needs no asking.
- GIANTS Editor: only scratch copies (`C:\Users\groov\GE_work\...`), close it when done. The game may be running:
  never close the game. `Library\_FS25Knowledge\tools\ge10\mockup\ge_open.ps1` KILLS any running editor, so the
  run scripts check first that no editor is open.
- **Don't zip or upload until told**, and then build with
  `python -I "MOD PROJECTS\Library\_FS25Knowledge\tools\build_zip.py" <modFolder> <out.zip>` straight to the place
  the user names. Version bump before zipping (dump truck = new feature = **1.6.0.0**), tell the user the number.
- ModHub guidelines supersede other rules (see CLAUDE.md). American spelling. Last line of every reply when done or
  waiting: `Awaiting command.` Refer to the user as "the user"/they.
- After each task add what you learned to `MOD PROJECTS\Library\_FS25Knowledge\FS25_Universal_Knowledge.md` (signed).

## Decisions made by the user

| Item | Decision |
|---|---|
| Loads | All bulk goods (grain, gravel, lime, fertilizer, potatoes, beets, chips, silage...) |
| Tipping | **3-way**: rear, left, right |
| Body size | **Shop choice of both**: standard (~18 m3) or high (~24 m3) |
| Tailgate | Hinged at the top, swings open as the body tips |
| Side walls | Top-hinged like the gate: Claude's assumption, shown in every mock-up, **not explicitly confirmed** |
| Ram | User asked to see the underfloor ram (v3) after spotting the v2 front ram clipping; liked enough to move on to color, not formally approved |
| Fifth wheel | "Just leave the fifth wheel alone." It is part of the FH16 skinned exterior mesh anyway |
| Rear lights on bare chassis | Game's own FH16 lights |
| Color | User asked "Can we use this gray?" (base-game Fliegl ASW 271). v5 "C" matches. **Not yet confirmed** |
| Shop | Third store item in the same mod, tile "Pro Edition Trucks" (from the 2026-11-06 plan) |

## Files made today (none ship: `source/` is a build_zip dev folder; `previews/` is excluded too)

- `source/base_chassis/make_base_chassis.py` -> `baseChassis.i3d` + `.shapes`: bare FH16 8x4 Tag (flatbedTruck.i3d
  minus `flatbedBody`, default shop configuration baked in, game's rear lights on at the game's 8x4 Tag spot:
  backlights `0 0 -2.702`, plate `0.925 0.909 -4.113`). For the user to look at and to fit bodies on.
  Previews `previews/base_chassis_v1/`.
- `previews/dump_v1_mockup.py`: 2D Pillow drawing, written but never run (superseded).
- `previews/dump_v2_onchassis/`: first 3D body (Blender) on the base, front-mounted ram. **Ram clips** through the
  body front on the rear tip. Kept as a record.
- `previews/dump_v3_underfloor_ram/`: **current geometry**. `build_dump_v3.py` (Blender -b; exports with the mod's
  `source/export_body.py`), `poses.lua` (GE pose function `dpose(variant, 'rest'|'rear'|'left'|'right', degrees)`),
  `shots.txt`, captures 01..09.
- `previews/dump_v4_gray/`: v3 in two plain grays (A metallic paint, B satin paint). Superseded by v5.
- `previews/dump_v5_fliegl_gray/`: v3 in the Fliegl ASW 271 finishes, rendered next to the real ASW 271.
  **C = zincGalvanized = match.** D = silverScratched = olive, rejected. `recolor_v5.py`, `swap.lua`, `aswfix.lua`.

## Current design numbers (v3; Claude's proposal, truck root coordinates: x left, y up, z forward, ground y -0.30)

- FH16 frame rail top y 1.18, rails at x +-0.42; tire tops y 1.40; frame/rear lights end about z -4.15; cab back about z 1.71.
- Tipping subframe rails x +-0.37..0.47, y 1.18..1.40, z -4.40..1.40. Rear pivot (0, 1.40, -4.40). Side pivots at
  x +-1.20, y 1.40 (beams at z -4.40 and 1.22).
- Body z 1.45 to -4.55 (6.0 m outside), 2.45 m inside width, floor top y 1.56 (crossmembers clear the tires).
  Walls 1.25 m (std, about 18 m3, top 2.56 m above ground) or 1.66 m (high, about 24 m3, top 2.97 m).
  Cab-guard lip over the front wall. Rear tip 50 deg, side tip 45 deg.
- Underfloor ball-head ram: lower ball (0, 1.15, 0.60) in a cradle between the rails; upper ball under the floor at
  body z -0.40 (rest y 1.40). About 1.0 m collapsed, 4.2 m at full rear tip, 1.5 m at side tip.
  **Not measured:** exact clearance between the cradle and the driveshaft under it (looks clear).
- Fliegl gray (C): vehicleShader, detail maps `$data/shared/detailLibrary/metallic/zincGalvanized_{diffuse,normal,specular}.png`,
  no colorScale, no clear coat. Subframe/hinges/ram dark steel (metalPainted 0.02).

## How to make a GE preview again (what worked)

1. Body: `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P <build script> -- C:/Users/groov/GE_work/<v>/<name>.i3d`
   (meshes via from_pydata, export via runpy of `source/export_body.py`; output to the scratch folder).
2. Optional recolor: `python -I previews/dump_v5_fliegl_gray/recolor_v5.py <dump_v3.i3d> <out folder>`.
3. Ask the user for the screen. Then a run script like `C:\Users\groov\GE_work\dump_v5\run.ps1`: `ge_open.ps1` opens
   `C:\Users\groov\GE_work\baseChassis\v3\baseChassis_v3.i3d` (scratch copy of the base) and sources, in order:
   `source/preview_body_wheels.lua` (tires), the dump load/swap lua, `C:\Users\groov\GE_work\baseChassis\v3\fix.lua`
   (removes the vehicle's lights, adds own camera `bview(px,py,pz,tx,ty,tz,fov)` + 2 directional lights; the vehicle's
   outdoorCamera otherwise owns the viewport), then `poses.lua`. Each shot: paste `source("<shot.lua>")` into the
   script bar (click 1000,1320, Shift+Enter), then `tools\ge10\mockup\cap.ps1 <out.png>`.
4. Copy PNGs into a NEW `previews/dump_v<N>_.../` folder, open them with `code -r`, close the editor
   (CloseMainWindow, force only if a save prompt hangs on the scratch copy).
   The GE_work scratch folders are temporary; the scripts that matter are copied into `previews/`.

## Next steps (only after the user says go)

1. Get the user's OK on the v3 geometry, the top-hinged side walls and the Fliegl gray (or changes -> v6 preview).
2. Model the real body in Blender like the box/flatbed bodies (rounded edges, pressed/ribbed panels, proper UVs,
   own normal map and vmask/AO, lights, reflectors, decals); the user noticed the mock-up looks flat next to the ASW 271.
   Show a preview, wait for OK.
3. Build the store item (suggested, not decided): `dumpTruck.xml` + `dumpTruck.i3d` in the same mod, category
   `PROEDITIONTRUCKS`, base from `baseChassis`/flatbed (cab, chassis, engines, configs, Aero Parts), new vehicle type
   with fillUnit + dischargeable + trailer tipping (tip sides rear/left/right with their animations: body, gate,
   side walls, ram), a configuration for std/high walls (capacity + visibility), all bulk fill types. Measure the
   driveshaft clearance. Add tests/specs like the other trucks (`docs/specs`, `tests/run_all.py`), README, PATCH_NOTES,
   modDesc description (ModHub template, en + de), store image. Version 1.6.0.0.
4. GIANTS Editor check, then the user tests in game. Zip only when told, to the place named.
