# Shop section (SHOP)
Both trucks sit in their own shop tile "Pro Edition Trucks". modDesc.xml declares the tile and a section for it;
the game doesn't read that block of modDesc on its own, so `scripts/ProEditionStoreCategory.lua` registers them
while the shop loads. When Winston9587's store category mod is loaded, the tile goes into his section instead.

## modDesc
- **SHOP-010** modDesc.xml declares the section `PROPAINEX` titled "Pro Edition", placed after the game's
  `DRIVABLES` section, and the tile `PROEDITIONTRUCKS` titled "Pro Edition Trucks" in that section, with the image
  `store_boxTruck.dds`. Both trucks' shop category is that tile (STORE-010, STORE-100).

## Registering the tile
- **SHOP-100** The script wraps the game's `StoreManager.loadMapData` and `StoreManager.loadItem`: both pass all
  arguments on and return the game's result unchanged.
- **SHOP-110** The tile is registered when the shop loads the first item of this mod (its environment is this mod's
  name, or its base directory this mod's folder), before that item loads. Items of the game or of other mods don't
  register it.
- **SHOP-120** It is registered once per map: later items of this mod don't register it again, and loading a map
  (`loadMapData`) starts over.
- **SHOP-130** When Winston9587's section (`WINSTON9587MODS`) exists at that moment, the tile is added to his section,
  right after his tile `WINSTON9587MODS`, with its title from modDesc (converted for this mod by `g_i18n`), the image
  and this mod's folder; the mod's own section is not created.
- **SHOP-140** Without Winston9587's section, the mod's own section is created from modDesc (unless a section of that
  name exists already) and the tile is loaded from modDesc into it.
- **SHOP-150** A tile whose name the shop knows already is not added a second time.
- **SHOP-160** When modDesc.xml can't be read, nothing is registered and the item still loads; the next item of this
  mod tries again, so one failed read doesn't leave the tile missing for the rest of the map (up to 1.5.4.4 no
  item tried again until the next map was loaded).
- **SHOP-170** In the shop the tile shows the Box Truck image and holds both trucks, after the game's vehicle
  sections or beside Winston9587's tile. [manual]
