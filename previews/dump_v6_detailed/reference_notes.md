# Dump body v6: reference study and scope

2026-12-12 (Codex). User authorized proper modeling, reference photography and screen control for this task. Work remains a new, numbered preview until visual review; no ZIP, upload, version change or shop integration requested.

## References inspected

- Base-game `data/vehicles/fliegl/asw271/asw271.i3d`: zincGalvanized material uses its three zinc detail maps, a dedicated normal map and vehicle mask. Matching color alone does not match the asset's quality. Its visible panel stiffeners, hinges, small fasteners and material separation establish the quality target.
- Existing Volvo FH16 chassis/cab: retained without remodeling. Match its edge highlights and believable hardware scale rather than changing its design.
- Fliegl DK/DDK operating instructions, section 8.1: formed side panels and optional extension walls. Section 5 describes side-specific central locking and tip bearing pins. These inform original hardware modeling; the ASW itself is a push-off trailer, not a three-way tipping mechanism.
- Manufacturer reference: https://fliegl-agrartechnik.de/fileadmin/datenblaetter_user/EN/Product%20line%20-%20Tippers/Trailers/Previous%20series/Three-way%20tipper%20DK%20%26%20DDK/Operating%20instructions%20three-way%20tipper%20DK%20%26%20DDK_EN_1.1.pdf

## Modeling decisions

Retain v3 envelope, standard/high variants, underfloor ram and top-hinged moving groups. Add formed hat-section wall stiffeners, returned rails, radiused edges, weighted normals, interleaved hinge barrels with pins, lower catches and linkage, corner reinforcement, headboard stiffeners, canopy gussets, frame web plates, mounting bolts, and amber reflectors. Preserve the Volvo rear lamps. Original preview files remain intact.

Surface scale is world-projected consistently at 0.5 UV units per meter. A separate unique atlas will carry body-specific AO; the physical UVs continue to drive the galvanized detail maps. Shader source confirms vmask R = scratches, G = global AO, B = dirt. Hardware and articulation need visual checking on the actual chassis before final acceptance.

## Limits

This is an authored model and visual preview, not a functional vehicle. Tipping is posed for inspection; gameplay hydraulics, fill volumes, lighting integration, collision meshes and multiplayer remain future integration work. Do not claim game verification from editor pictures.
