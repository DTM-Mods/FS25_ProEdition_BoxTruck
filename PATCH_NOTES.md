<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/patch-notes.jpg" alt="Patch notes" width="100%">
</p>

# Patch notes

## 1.6.0.1 — 2026-12-12

- Fixed: nothing could fill the Dump Truck (silo spouts, augers, harvesters). Its fill root had no collision, so the game logged "Missing collision group bit 30 (FILLABLE)". Each body now has a kinematic fill box with the FILLABLE bit, like base-game trailers.
- Dump Truck: Sleeper roof only. The Globetrotter XL roof option and the roof presets are removed; saved trucks keep their Sleeper roof (saveId 2). The raised cab guard is now used only for the larger aero parts or a safety frame.
- Dump Truck price: the Small body is included in the truck price; the Large body now adds $15,000 (was $6,000) (DUMP-130).
- Dump Truck Small body: the side taper now ends at the second top hinge (counted front to back, z -0.62) instead of running the full length (v13 model; DUMP-140 replaces DUMP-030).
- Dump Truck unloads 50% faster: 2,100 L/s instead of 1,400 L/s on every tip side and both sizes (DUMP-150).
- Dump Truck ram: U-joints at both ends (DUMP-160). Bottom: left-right pin through new profiled chassis lugs (the old square ear blocks and half-length pin stub are gone; cross plate lowered 2.5 cm), spider cross, second pin through a flanged fork on the barrel. Top: left-right pin through new lugs under the bucket floor, spider cross, second pin through a rod-end fork on the top stage. Top pivot 10 cm lower (body 0,-0.10,4) so the forks clear the floor plate. The crosses move in all three tip animations; ram poses come from `source/dump_runtime/ram_kinematics.py`. Checked in the GIANTS engine: pins meet the cross centres at rest, full rear and full left tip.
- Large body tailgate flush with the side walls; side plates reach the corner posts (DUMP-170, v14).
- Body shading re-baked (v16): no more black patches; ambient occlusion lifted to a natural range (bucket average 0.79, Fliegl ASW ~0.72) (DUMP-180).
- New Bucket color "Galvanized" (base-game zincGalvanized, no tint, the Fliegl ASW 271 finish), added at the end of the list so saved trucks keep their color, and made the default (DUMP-190, replaces DUMP-090). One new text: MOD-110 replaces MOD-100.
- Ram rods (the five telescopic stages): base-game chrome material with the default normal map and vmask instead of the galvanized spangle and the body's baked atlas (DUMP-200). Barrel stays dark painted, pins galvanized.
- Shop: the Dump Truck's "Body size" option is now called Capacity (DUMP-210, DUMP-020 retired) and sits second, directly under Engine setup (DUMP-220): `ProEditionStoreCategory.lua` moves that one row after the game builds the list, for the Dump Truck only.
- Dump body safety decals (DUMP-230, preview v17): ANSI-style DANGER crush / WARNING stay clear / WARNING power lines / CAUTION lower body labels, pinch point and grease labels, data plate (left), red/white DOT-C2 tape on the bottom rails and tailgate, "STAY BACK 200 FT" tailgate lettering. One shape per side wall and tailgate (they move with them), alpha-blended vehicleShader decal material, `assets/dumpTruck/dumpDecals_diffuse.dds` (BC3). Drawn by `previews/dump_v17_decals/make_decals.py`; placed by `place_decals.py`, called from `export_runtime_body.py`.
- Data plate serial number per truck (DUMP-250, DUMP-230 retired -> DUMP-240): ten serial stickers `dumpSerial1..10_<size>` over the plate's serial line; `DumpTruckBody` picks one at random for a new truck (or an owned truck without one), saves it as `#serial` and sends it to joining players in 4 bits.
- Load weight in the bucket (DUMP-260): the game puts fill mass at the component's center of mass (chassis z 1.55, ~70% of a load on the front axle). `DumpTruckBody` overwrites `updateMass` and, on the server, moves the main component's center of mass to the mass-weighted mix of the XML value and the load center (fill box bottom center + half the fill height, through the body so it follows tipping). Front springs unchanged.

## 1.6.0.0 — 2026-12-12 — Dump Truck

- Added Dump Truck as a third entry beside Box Truck and Flatbed in Pro Edition Trucks.
- Set Large capacity to 50,000 L and rounded Small to 25,000 L as requested.
- Choose Small or Large in its Body size option; the matching body, capacity, fill volume and discharge setup change together.
- Kept the existing engine, wheel, cab and paint options. One Bucket color choice paints the entire bucket using the existing truck palette.
- Small has the full-length taper and cab shield. Large has fixed upper sides and lower doors hinged along the split.
- Added native rear, left and right tipping, load bounds and body collisions. Taller cab/roof options use a raised shield.
- Added the base-game Fliegl ASW 271's unloading material stream, particles and dust to rear, left and right dumping on both bucket sizes. Appearance is untested in game.
- Shop images: all three trucks now have the same see-through background and the same dark PRO EDITION strip (Box Truck had a red banner, Flatbed a gray background). Dump image re-cut without the glow under the tank or holes in the wall.
- Raised cab shield: its taller front collision is now set before the truck is added to physics, so it also applies on the host.
- Dump effects: the mod no longer ships a 5 MB copy of the whole Fliegl ASW 271 model; a 60 KB file holds just the three effect meshes (same meshes, nodes and settings).
- GIANTS TestRunner fixes: dump body meshes now have a 300 m draw distance (were unlimited), and its vmask texture is DXT1 instead of DXT5 (no transparency used). Remaining TestRunner notes are the same as earlier versions: the FH16 triangle count and the curtain shader (PC only).
- Untested in game: store purchase/configuration, filling/unloading, collisions, save/reload and multiplayer. No ZIP or installation made.

## 1.5.4.5

- Fixed: a missing curtain node (an open curtain pivot in the truck, or a gathered shape in gatheredCurtains.i3d) no longer stops the whole truck from loading; that curtain only loses its gathered look, and the log names the missing node.
- Fixed: the "Pro Edition Trucks" shop tile is no longer missing for the rest of the map when modDesc.xml can't be read once; the next item tries again.

## 1.5.4.4

- Description in GIANTS' ModHub layout (category, price, power and top speed of each truck at the top).
- Shop images without mipmaps, as ModHub wants.

## 1.5.4.3

- Updated for the current game version: modDesc descVersion 116 (the game build of 2026-10-27; GIANTS TestRunner 0.9.24 accepts only 116).

## 1.5.4.2
- Meets the GIANTS ModHub checks (TestRunner): textures and modDesc brought up to date, an unused texture is no longer shipped.

## 1.5.4.1

- The author now shows as **DTM Mods, PropaineX** in the mod list.

## 1.5.4.0
- Both trucks: with Universal Autoload, the zone they pick pallets up from beside the truck is now the same size as the Krone ProfiLiner's (14.6 m long, centered on the load area), so pulling up to a row of pallets reaches the same ones a ProfiLiner would. Each truck still holds only what fits on it.
- Flatbed: the black frame bar under the side walls no longer flickers with the gray deck-edge rail; it now shows cleanly all the way around.

## 1.5.3.0
- Flatbed: milk pallets and other euro pallets load across the deck again (two side by side) instead of long side front to back. The truck now always gives Universal Autoload its correct loading area, even when an older saved setting exists.

## 1.5.2.0
- Flatbed deck widened to 2.44 m, the same load width as the Krone ProfiLiner, so two euro pallets fit side by side. Belts, stakes and collisions moved to match.

## 1.5.1.0
- The "Pro Edition Trucks" shop tile now sits next to the other Pro Edition vehicle tiles.
- Flatbed: new weathered wooden deck.
- Flatbed: 10 off-road tire options in the shop (445/65 and 500/60 singles on the drive axles), plus the stock tires.

## 1.5.0.0
- Both trucks now show up in their own "Pro Edition Trucks" section in the shop.
- Flatbed: off-road single tire options added.

## 1.4.0.1
- Flatbed: the tailgate no longer has its own key. It opens and closes together with the side walls on X.

## 1.4.0.0 - 2026-11-06 - Flatbed Truck Pro Edition

Status: **Source build complete. Untested in game. Not packaged or uploaded.**

- Added Flatbed Truck Pro Edition as a separate shop vehicle beside the existing Box Truck, under PropaineX Pro Edition > Pro Edition Trucks.
- Uses the same Volvo FH16 8x4 Tag cab, engines, colors and cab options, with a 6.85 m by 2.55 m deck. Aero Parts defaults to None; the other choices remain available.
- Choose Side walls or Sliding stakes in the shop. X folds all six side boards outward and down, or slides stakes 1, 3 and 5 forward into pairs on both sides. The divider posts stay upright.
- The stakes use the Fliegl Timber Runner's native 0.7-second folding setup, adapted to our own nodes and travel distances.
- The side-wall version has a 30 cm diamond-pattern stainless tailgate. Left Alt + T opens and closes it independently. The stake version keeps an open rear.
- Added nine tension belts, body collision shapes, rear lamp controls, and a centered rear plate mount.
- Retained the round underrun tube with full-length red-and-white stripes rising outward from the bottom center. The stripes use the game's reflector shader; nighttime appearance still needs testing.
- Supports Universal Autoload when installed, with its own shop controls and Shift + R loading. Supplies a default loading area only when no saved configuration exists; existing custom settings and opt-outs are preserved.
- Added tailgate save/load and network state handling. The side animations use the game's native folding save/network support.
- Source, node, Lua, network-state and regression checks pass. Driving, actual loading, collision behavior, lighting and live multiplayer still need in-game testing. The 20-pallet milk layout remains a preview; no special pallet stacking override was added.
- Existing Box Truck XML, model, shapes and body script are unchanged by this build.
