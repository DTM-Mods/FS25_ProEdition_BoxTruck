# Dump truck v8: shields on both buckets — 2026-12-12 (Codex)

User correction: cab-covering lip belongs on BOTH versions. On the small bucket, retain the lower body, bring the shield over/down, and add a welded side plate at about45degrees. No new clarification was necessary; continued the ongoing authorized modeling/screen task.

New preview: `previews/dump_v8_both_shields/`. v7 stays intact. Small body now has the same top y4.10, clipped-corner roof footprint and downturned edge returns as v7 high. Its headboard rises to shield underside y4.06. Low walls/tailgate still top out at y2.81 (1.25m walls above y1.56floor). Each side has an 8mm triangular cheek, spanning from (y2.825,z.165) to (y4.06,z1.40), giving an exact1:1/45degree rising edge. Modeled rounded diagonal edge and3mm headboard/shield weld fillets. The cheek is on the fixed body; a15mm gap at the low side-wall top keeps it distinct from the opening wall. The headboard/side cheeks are fixed, the original low wall hinges still move.

Same cab coverage as v7: z1.40..4.27, full width2.57, clipped front corners .40m. Same current Sleeper cab preview; the v7 caveat for the hidden taller Globetrotter XL roof still applies. No comprehensive cab/chassis collision certification or gameplay testing.

Verification: `validation_report.json` has no errors for XML, references, binary shapes, UV ordering/ranges, finite vertices and required articulation nodes. Model15mesh objects,51,800vertices,101,608triangles across both variants plus shared parts. `check_scope.py` compares world-space vertex geometry against v7 for every mesh except the intentionally changed low-body fixed assembly:14protected meshes,0changed. Thus high body, low walls/tailgate, ram and subframe geometry are unchanged. UV atlases rebaked/repacked for the new geometry.

Editor pictures:01small front,02small side,03cheek closeup,04small rear,05large front,06small rear tipped,07small side tipped. Review sheets `both_versions.png` and `small_side_plate.png`. Open automatically in existing VS Code, not embedded in chat. Editor minimized with scratch scene preserved.

Build background Blender: `build_v8.py`, `finish_surfaces.py`, `validate_asset.py`, `check_scope.py`. v8 builder reuses prior v7/v6 builders in memory and adds low-body shield geometry before bevels/UV/export; no earlier files overwritten. No shipping mod edits, version bump, ZIP, installation, upload or commit. Shipping1.5.4.5 remains unchanged. User visual acceptance pending.
