# Dump truck v9: halfway cheek mock-up — 2026-12-12 (Codex)

User asked to see a mock-up of the small bucket's triangular side pieces extending halfway back. This is a comparison preview only, not approval to integrate the design or alter shipping files.

`previews/dump_v9_halfway_cheeks/` preserves v8 and changes the rear tip of both fixed small-body cheek plates from z .165 to z -1.55, the midpoint of the 6 m bucket envelope (front z 1.45, rear z -4.55). The plate still starts at the raised headboard z 1.40, y 4.06 and tapers down to y 2.825. The diagonal is now about 22.7 degrees, replacing the former 45-degree slope for this mock-up. Diagonal edge trim follows the longer edge. Shield, headboard, low side walls/tailgate, large body, subframe and ram retain v8 geometry.

Build with background Blender `build_v9.py`, then `finish_surfaces.py`. The wrapper changes only the cheek endpoint expression in the inherited v8 builder. Surface maps are rebaked for the stretched geometry. Asset validation passed with no errors; protected-geometry comparison with v8 passed: all 14 protected meshes unchanged. Final asset: 15 meshes, 51,672 vertices, 101,352 triangles across both variants and shared pieces. Reports: `validation_report.json`, `scope_report.json`.

Pictures use the same side camera as v8: `01_small_front.png`, `02_halfway_side.png`, `03_triangle_closeup.png`. `comparison_short_vs_halfway.png` shows v8 and v9 side by side. Preview images open in the existing VS Code pane. No shipping changes, version bump, ZIP, install, upload or commit. Gameplay untested. Taller cab configuration caveat from v7 remains.
