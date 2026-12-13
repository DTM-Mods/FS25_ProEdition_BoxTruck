# Dump truck v10: full rear taper mock-up — 2026-12-12 (Codex)

User requested the small bucket's triangle panels taper all the way to the back, in one solid taper. Continued the existing visual mock-up task, with prior screen authorization; no shipping integration requested.

`previews/dump_v10_full_taper/` extends the two single-piece triangular cheek plates to z -4.46, the rear side-wall edge just ahead of the rear corner posts (outer body rear z -4.55). The top outline is one straight slope from headboard z 1.40 / y 4.06 to rear y 2.825, about 11.9 degrees. There is no intermediate step or kink; the diagonal edge trim follows the same continuous line. The low body walls/tailgate and cab shield retain v9 dimensions. Larger body remains unchanged. v9 is preserved for comparison.

Build: `build_v10.py` changes the inherited v8 cheek endpoint expression to `REAR+.09`, followed by `finish_surfaces.py`. New bakes/exports stay inside this numbered preview folder. Validation and scope-check JSON reports record results; protected-geometry comparison excludes only the intentionally changed low-body fixed assembly. Gameplay, comprehensive cab clearance and functional vehicle integration remain untested. The taller hidden cab-roof caveat from v7 still applies.

Verification passed: asset checks report no errors; all 14 protected meshes match v9 world-space vertex geometry. Final asset has 15 meshes, 51,672 vertices and 101,352 triangles across both variants and shared parts.

Review pictures: `01_small_front.png`, `02_full_taper_side.png`, `03_full_taper_closeup.png`; comparison `comparison_halfway_vs_full.png`, using identical side camera to v9. Open images in existing VS Code. No shipping source change, version bump, ZIP, install, upload or commit.
