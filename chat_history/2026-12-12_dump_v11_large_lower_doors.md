# Dump truck v11: lower-only large side doors — 2026-12-12 (Codex)

User supplied a marked picture of the large bucket and confirmed: hinges belong on the green line; ONLY the portion below that line opens. Upper side wall stays fixed. This applies to both large-body sides. Do not return to whole-wall opening for the large body. Tailgate was not included in this change request.

New preview `previews/dump_v11_large_lower_doors/` retains the v10 small body with its full-length taper. Large side walls now have a fixed upper assembly (`fixedUpperL_high`, `fixedUpperR_high`) and separate lower doors (`wallL_high`, `wallR_high`). Split/hinge height y 2.65 approximates the user's green line; floor y 1.56, body top y 4.10. Thus lower panels are about 1.09 m tall; upper fixed sides about 1.45 m tall. Door pivots are x +/-1.31, y 2.65, z -1.55. Both assemblies parent directly to `dump_high`; upper sides move with the tipping body but do not swing with the discharge doors.

Removed former roof-height side hinge hardware. New four-hinge row on each split, with fixed upper brackets/pins and moving lower leaves/knuckles. Upper/lower pressed stiffeners and rails are separate across a 24 mm seam. Existing lower catches remain; low-door catch tongues were rebuilt. Large tailgate and its hinges remain unchanged, as do the small version, frame and ram. This is preview articulation, not a functional game vehicle or latch/physics simulation.

Verification: XML, references, shapes, UV ordering/ranges, finite vertices and moving node checks passed (`validation_report.json`, errors empty). `check_split.py` verified both lower pivots at y 2.65, lower geometry only y 1.56..2.682 (hinge knuckles included), and zero upper-side movement when either door rotates 30 and 60 degrees. 12 protected mesh geometries match v10 world-space vertices; no unexpected changes. `split_verification.json` has no errors. Final asset: 17 meshes, 58,392 vertices, 114,664 triangles across both variants/shared pieces.

Build background Blender: `build_v11.py`, `finish_surfaces.py`, `validate_asset.py`, `check_split.py`. Builder reuses v8 source, applies v10 full-taper endpoint and adds only the large side split before bevel/UV/export. Surface atlases rebaked and DDS mip chains regenerated.

Editor captures: `01_large_closed.png`, `02_side_closed.png`, `03_lower_door_open.png` (left lower door 60 degrees, body level), `04_hinge_closeup.png`, `05_left_tip.png` (body 45 degrees, only lower door counter-rotates), `06_small_preserved.png`. `large_lower_door_closed_open.png` shows identical-camera closed/open poses. Open pictures in existing VS Code pane. Editor minimized with scratch scene preserved.

No shipping mod edits, version change, ZIP, install, upload or commit. Gameplay and physical latch/collision behavior untested. Prior preview folders remain intact. User visual acceptance pending. Existing taller hidden cab-roof clearance caveat remains.
