# Dump truck: start (2026-12-12), PAUSED at the user's request

The user asked for a dump/tipper version of the truck. It follows the 2026-11-06 handoff plan: a third store item,
"Dump Truck Pro Edition", in the "Pro Edition Trucks" tile, on the same FH16 8x4 Tag cab and chassis.

## The user's answers (2026-12-12)

- Loads: all bulk goods (grain, gravel, lime, fertilizer, potatoes, beets, chips, silage...).
- Tipping: 3-way (rear, left, right).
- Size: shop choice of both: standard sides (~18 m3) or high ag sides (~24 m3).
- Tailgate: hinged at the top, swings open as the body tips (side walls the same, Claude's assumption, not confirmed).

## Where it stopped

- Written, NOT run yet: `previews/dump_v1_mockup.py` (Pillow, same scale/cab as the flatbed mock-ups).
  Run: `python -I previews/dump_v1_mockup.py previews/dump_v1_mockup.png`, then open it with `code -r`.
- Mock-up numbers (Claude's proposal, not approved): body z 1.45 to -4.85 (6.30 m outside, 6.20 x 2.36 m inside),
  floor 1.55, walls 1.25 m (18.3 m3) or 1.65 m (24.1 m3), rear pivot near z -4.75, rear tip ~50 deg, side tip ~45 deg.
- No mod files changed. Nothing zipped or uploaded. Version not bumped (it will be a minor bump, 1.6.0.0, when built).

## Next

Wait for the user's notes, then show the mock-up and wait for OK before building anything.

## Bare cab-and-chassis base file (done 2026-12-12, before the dump)

User: "the main truck, the frame that we're bolting everything on", for the user only (not a shop item, not in game).
- `source/base_chassis/baseChassis.i3d` + `.shapes`, made by `source/base_chassis/make_base_chassis.py` from
  flatbedTruck.i3d: flatbedBody removed, default shop configuration baked in, game's own FH16 rear lights shown at the
  game's 8x4 Tag position (backlights z -2.702, plate 0.925 0.909 -4.113). `source/` never ships (build_zip DEV_DIRS).
- Fifth wheel stays (user: "just leave the fifth wheel alone"); it is part of the skinned exterior mesh anyway.
- Previews: `previews/base_chassis_v1/01..05_*.png` (GIANTS Editor, scratch copy in C:\Users\groov\GE_work\baseChassis\v3).
- The dump mock-up (`previews/dump_v1_mockup.py`) is still unrun; next bodies get fitted on this base.

## Dump mock-up v2 on the bare chassis (2026-12-12), waiting for the user's OK

- `previews/dump_v2_onchassis/build_dump_v2.py` (Blender -b, exports with source/export_body.py) + poses.lua/shots.txt
  (GIANTS Editor poses), 9 captures 01..09 in the same folder. Preview only, no mod files changed.
- Sizes (Claude's proposal): frame top 1.18, tipping subframe rails x +-0.42 to y 1.40, rear pivot (0, 1.40, -4.40),
  side pivots x +-1.20; floor top 1.56 (crossmembers clear tire tops 1.40); body z 1.45 to -4.55 (6.0 m), 2.45 m inside;
  walls 1.25 m (about 18 m3, top 2.56 m above ground) or 1.66 m (about 24 m3, top 2.97 m); cab-guard lip over the front
  wall; front-mounted ram base (0, 1.05, 1.58) to the front wall; top-hinged side walls and tailgate hang plumb when tipped.
  Body painted the box truck's white (0.90 0.90 0.88). Rear tip 50 deg, side tip 45 deg.

## Dump mock-up v3: underfloor ram (2026-12-12), waiting for the user's OK

- User spotted the v2 front ram clipping through the body front on the rear tip (confirmed by geometry: it entered the
  underside ~0.3 m behind the front wall at 50 deg). v3 = v2 with a central underfloor ball-head ram instead:
  lower ball (0, 1.15, 0.60) in a cradle between the frame rails, upper ball under the floor at z -0.40;
  ~1.0 m collapsed, ~4.2 m at 50 deg rear tip, ~1.5 m at 45 deg side tip; stays under the body in every pose.
- `previews/dump_v3_underfloor_ram/` (build_dump_v3.py, poses.lua, shots.txt, 01..09 captures). v2 kept unchanged.
- Not measured: exact clearance to the driveshaft under the cradle (looks clear in the captures).

## Dump mock-up v4: gray body (2026-12-12), waiting for the user's pick

- User asked for the body not white, "like a soft metal gray". `previews/dump_v4_gray/recolor_v4.py` repaints only
  the body paint material of the v3 body: A = game calibratedMetallicPaint (metallicPaint_* detail maps, clear coat
  0.5/0.85) colorScale 0.30 0.31 0.32 (darker metallic); B = calibratedPaint colorScale 0.36 0.37 0.38 (lighter satin).
  Captures A1-A3 / B1-B3 (rest rear 3/4, rest front 3/4, rear tip close-up).

## Dump mock-up v5: the Fliegl ASW 271 gray (2026-12-12), waiting for the user's OK

- User showed the base-game Fliegl ASW 271 shop picture: "Can we use this gray?". Its body (asw271_vis) uses
  zincGalvanized + silverScratched + silverBumpy materials (no colorScale on the first two). Rendered both candidates
  on the v3 body next to the real ASW 271 in GE: C = zincGalvanized (zincGalvanized_* detail maps, no colorScale/clear coat)
  matches the ASW panels; D = silverScratched came out olive on our body (it needs the ASW's own vmask), rejected.
- `previews/dump_v5_fliegl_gray/` (recolor_v5.py, swap.lua, aswfix.lua, shots2.txt, C1-C3 / D1-D3).

## Handoff

Full handoff for the next agent: `2026-12-12_HANDOFF_dump_truck.md`.

## Handoff

Full handoff for the next agent: `2026-12-12_HANDOFF_dump_truck.md`.
