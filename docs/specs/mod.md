# Mod package (MOD)
What modDesc.xml tells the game about the mod and what the built zip contains. The mod adds three trucks on the
game's Volvo FH16 8x4 Tag, a curtain-sider (Box Truck) and a flatbed and a dump truck, with three small specializations and a script
for their own shop tile.

## modDesc
- **MOD-010** The mod list shows the title "Box Truck Pro Edition" (German "Kofferaufbau-LKW Pro Edition") and the
  author "DTM Mods, PropaineX".
- **MOD-020** modDesc.xml has descVersion 116 (the current game version; GIANTS TestRunner 0.9.24 accepts only 116).
- **MOD-030** The mod declares multiplayer support (`<multiplayer supported="true">`), so it runs on a dedicated
  server.
- **MOD-040** The mod icon is `icon_BoxTruck.dds`: 512x512, DXT1, without mipmaps.
- **MOD-050** The mod adds exactly three store items, in this order: `boxTruck.xml` (Box Truck) and `flatbedTruck.xml`
  (Flatbed Truck), then `dumpTruck.xml` (Dump Truck).
- **MOD-060** The mod loads `scripts/ProEditionStoreCategory.lua` as an extra source file and registers three
  specializations: `boxTruckBody` (class `BoxTruckBody` from `scripts/BoxTruckBody.lua`) and `flatbedBody` (class
  `FlatbedBody` from `scripts/FlatbedBody.lua`), plus `dumpTruckBody` (class `DumpTruckBody` from `scripts/DumpTruckBody.lua`).
- **MOD-070** The mod registers three vehicle types, inheriting the game's `tractor` type (class Vehicle from
  `$dataS/scripts/vehicles/Vehicle.lua`): `boxTruckPro` with `tensionBelts` and `boxTruckBody`, and `flatbedPro`
  with `tensionBelts`, `foldable` and `flatbedBody`. `boxTruck.xml` uses `boxTruckPro`, `flatbedTruck.xml` uses
  `flatbedPro`. `dumpTruckPro` adds `fillVolume`, `dischargeable`, `trailer` and `dumpTruckBody`; its inherited fuel fill units keep their original indices.
- **MOD-080** The mod brings no input bindings, actions or console commands of its own: its keys are game actions
  (BODY-100, FLAT-110).

## Texts
- ~~**MOD-100**~~ Retired in 1.6.0.1, replaced by MOD-110. (Was: modDesc.xml holds 23 texts, each in English and
  German; every text used is the mod's or the game's, and each of the 23 is used.)
- **MOD-110** modDesc.xml holds 24 texts (1.6.0.1 adds `configuration_colorGalvanized`, DUMP-190), each in English and
  German. Every `$l10n_` text the vehicle XMLs use and every text the scripts ask `g_i18n` for is either one of them or
  the game's own (`configuration_`, `function_`, `typeDesc_`, `unit_`, `info_`, `ui_` texts the game has), and each of
  the 24 is used by a vehicle XML or a script.

## Description
- **MOD-200** The English and the German description start with GIANTS' template for each truck, the Box Truck first
  ("FH16 Box Truck") and then the Flatbed ("Flatbed Truck Pro Edition"), the names the shop shows (STORE-010,
  STORE-100); each block has the lines category, price, power and maximum speed in this order.
- **MOD-210** The template's figures match the vehicle data: English "Category: Pro Edition Trucks", "Price:
  $175,000" and "$155,000", "Power: 425 - 600 hp", "Max. speed: 90 kph"; German "Shopkategorie: Pro Edition Trucks",
  "Preis: 175.000 €" and "155.000 €", "Leistung: 425 - 600 PS", "Höchstgeschwindigkeit: 90 km/h" (the shop prices,
  the weakest and the strongest engine, the engines' top speed).
- **MOD-220** The English description names the four engines (FH425 City Hauler, FH515 Regional Hauler, FH585 Long
  Hauler, FH600 Heavy Hauler), the rear barn doors, the 9 tension belts, the plain white paint option, the five
  curtain designs (plain white, ProEdition, Krone, Farming Simulator League, GIANTS) and the controls X (rear doors;
  on the Flatbed side walls or stakes), Z (open or close the selected curtain) and U (select the left or right
  curtain).
- **MOD-230** The load space is about 6.8 x 2.48 m with 2.55 m inside height on the Box Truck, and the Flatbed's deck
  is 6.85 x 2.55 m, as the description says (the size of the models is only in the binary `.shapes` files). These are
  the inside of the box; Universal Autoload's loading area (UAL-040) is a little smaller on purpose and is not what
  the description gives. [manual]
- **MOD-240** Both descriptions end with the changelog of the current version: the last paragraph starts with
  "Changelog <version>:" for the version in modDesc.xml.
- **MOD-250** No modder name (PropaineX, Fennell) appears in the title, the descriptions, the texts, the shop
  section and tile titles or the shop names of the vehicle XMLs; the author field is the only place.

## The zip
- **MOD-300** The build's zip is named `FS25_BoxTruck_ProEdition.zip` (build.yml `zip-name`), the name players and
  savegames already know; the repository name differs.
- **MOD-310** The zip leaves out `boxTruckStickers_diffuse.dds` (`.modignore`); none of the mod's i3d files uses it.
- **MOD-320** Every file that modDesc.xml, the vehicle XMLs, the i3d files and the scripts name without `$data` exists
  in the mod and is shipped: the three i3d files and their `.shapes` files, the textures, the curtain shader
  `shaders/curtainShapeShader.xml`, the shop images, the icon and the three scripts.
- **MOD-330** Every `.dds` the mod ships is block-compressed (DXT1, DXT5 or a DX10 header), not raw RGBA.

## Documentation (not in the zip)
- **MOD-400** The ModHub upload sheet `modhub/README.md` gives the version of modDesc.xml (its Version field, one box
  per number), and its English and German descriptions are modDesc's descriptions without the changelog paragraph.
- **MOD-410** The README's player section says what the mod does now: the shop path "Pro Edition > Pro Edition
  Trucks" (SHOP-010; there is no "PropaineX Pro Edition" section), the price of each truck (STORE-030, STORE-110)
  and the Flatbed's tailgate moving with the side walls on X (no key of its own since 1.4.0.1, FLAT-020); its
  developer section says Universal Autoload's loading area is set on every load (UAL-020), not only without a saved
  one.
