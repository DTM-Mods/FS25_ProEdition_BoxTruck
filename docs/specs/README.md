# Specs

What this mod must do, as numbered requirements. The offline tests in `tests/` name the IDs they check;
`spec_coverage.py` lists the requirements no test covers (DTM-Mods/.github, `ci/README.md`, section "Specs").
Run everything with `python tests/run_all.py` from the mod's root.

New work starts here: change the spec first, then the code and the tests. A requirement that is dropped is
struck through and stays (`~~**BODY-012**~~ Retired in 1.6.0.0, replaced by BODY-031.`); its number is never used
again.

| File | Area | IDs |
|------|------|-----|
| [mod.md](mod.md) | The mod package: modDesc.xml (title, author, description, texts) and what the zip ships | `MOD-` |
| [store.md](store.md) | The three shop entries: name, brand, category, price, specs, images | `STORE-` |
| [shop.md](shop.md) | The shop section and tile "Pro Edition Trucks" and the script `scripts/ProEditionStoreCategory.lua` | `SHOP-` |
| [truck.md](truck.md) | The Volvo FH16 8x4 cab and chassis both trucks share: engines, wheels, cab options, colors, lights | `TRUCK-` |
| [box.md](box.md) | The curtain-sider body of the Box Truck: curtain designs, doors, curtains, belts, gathered curtains | `BOX-` |
| [body.md](body.md) | The script `scripts/BoxTruckBody.lua`: keys, savegame, multiplayer, gathered curtain shapes | `BODY-` |
| [flatbed.md](flatbed.md) | The Flatbed Truck: side walls or sliding stakes, tailgate, belts, lights, tires, `scripts/FlatbedBody.lua` | `FLAT-` |
| [dump.md](dump.md) | Dump Truck store entry, body sizes, retained options, bucket paint and native cargo setup | `DUMP-` |
| [ual.md](ual.md) | Universal Autoload (another mod, optional): loading area, curtain sides and pickup zones of both trucks | `UAL-` |

Tags at the end of a requirement: `[manual]` only checkable in the game (no test needed), `[todo]` planned, not built.

Written in American English, like everything the player reads (color, center, plow; cover crop, not `catch crop`):
the spec check reports British spellings and terms.

