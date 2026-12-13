# Dump truck v7 cab shield — 2026-12-12 (Codex)

User asked to bring the front lip up and over the cab, give it a shape like three sides of an octagon, then raise walls/tailgate to that height. Asked which view they meant; user said to use judgment and make it fit/look good. Chosen interpretation: a flat cab shield with two clipped front corners, making three leading facets in plan. No further shape approval was required before creating the requested numbered preview.

## Current preview

`previews/dump_v7_cab_shield/` contains the editable Blender model, binary I3D/shapes, new baked maps and mipmapped DDS textures, reproducible builders, asset validator and seven editor pictures. v6 is intact. Only the high variant changed: floor y1.56, wall height2.54, top y4.10. Tailgate and walls now meet the top of the cab shield. Standard variant remains the v6 size.

Cab shield footprint: back z1.40, front z4.27; full half-width1.285; front corners clipped .40m so front face half-width .885. Plate y4.06..4.10; downturned edge returns reach y3.98; two longitudinal ribs and triangular headboard braces support the overhang. Existing v6 material/detail/hardware retained and surfaces rebaked. Front wall's old taller lip was removed to create a continuous top line.

Measured in existing GIANTS Editor scratch scene: `roofSleeperPart_fh16` sampled max world y3.734104, z2.116947..3.176581. The visible current cab uses the Sleeper roof. Hidden `roofGlobetrotterXLPart_fh16` sampled max y4.189551; **this preview is not clearance-approved for that taller roof configuration**. Future integration must adapt/restrict the shield for taller roofs. Measurements came from `getShapeVertexPositions` + `localToWorld`; skinned `exterior` vertex positions are not a useful full cab envelope. Do not claim comprehensive cab collision certification.

Verified: XML, referenced files, external shapes, finite geometry, UV order and range, moving nodes all passed (`validation_report.json`, errors empty). 15 mesh objects, 49,944 vertices, 97,952 triangles across both variants and shared pieces. Editor inspection covers front/top/side/rear and high variant rear/left tip poses. No functional vehicle integration, shipping edit/version bump, ZIP, installation or upload; gameplay untested. Prior source version remains 1.5.4.5.

Preview files: `01_front_shield.png`, `02_side_height.png`, `03_raised_tailgate.png`, `04_shield_top.png`, `05_rear_tipped.png`, `06_side_tipped.png`, `07_shield_closeup.png`; review layouts `comparison_v6_v7.png` and `cab_shield_views.png`. Open in existing VS Code via `code -r`, never embed in chat. Editor minimized with scratch work preserved.

Build: Blender background `build_v7.py`, then `finish_surfaces.py`, then `validate_asset.py`. `build_v7.py` reuses the v6 builder through an in-memory source transformation, changes only high height and shield geometry, and writes to v7 based on its own `__file__`. Parent directories must remain in place. `finish_surfaces.py` is the corrected v6 UV/bake pipeline copied locally; DDS converter is the shared tool. Native PowerShell may report Blender stderr deprecation warnings as errors even when Blender completes; inspect `SURFACES_COMPLETE` and validation reports.

Editor runtime lacks Lua `io`; print measurements to editor log rather than using `io.open`. Foreground helper sometimes fails to activate a minimized window on the first try; it correctly stops without sending input. Reobserve before retry. `editor_step.ps1` uses AppActivate + foreground assertion; GUI commands must run on interactive desktop with escalation. Same ongoing modeling-task screen permission used; no new permission prompt.
