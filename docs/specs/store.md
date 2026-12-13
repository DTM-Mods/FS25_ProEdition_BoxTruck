# Shop entries (STORE)
How the three trucks appear in the shop: name, brand, category, price and the specs the shop lists. The values live
in the `<storeData>` of `boxTruck.xml` and `flatbedTruck.xml`; the prices of the options are in TRUCK and FLAT.

## Box Truck
- **STORE-010** The shop lists the curtain-sider as "FH16 Box Truck", brand VOLVO, in the mod's own category
  `PROEDITIONTRUCKS` (the tile "Pro Edition Trucks", SHOP-010).
- **STORE-020** Its function line is the game's truck text (`$l10n_function_truck`) and its type name the game's
  truck type (`$l10n_typeDesc_truck`), so the game translates both.
- **STORE-030** The base price is 175,000 and the lifetime 600.
- **STORE-040** The shop's specs show power 600 hp (the strongest engine, TRUCK-100) and maximum speed 90 km/h
  (TRUCK-110).
- **STORE-050** The shop image is `store_boxTruck.dds`: 512x512, DXT5, without mipmaps. The shop shows the truck at
  rotation 0 with the translation offset `0 -0.306 0` and the rotation offset `0.005 0 0`.

## Flatbed Truck
- **STORE-100** The shop lists the flatbed as "Flatbed Truck Pro Edition", brand VOLVO, in the same category
  `PROEDITIONTRUCKS`, with the game's truck function line and type name.
- **STORE-110** The base price is 155,000 and the lifetime 600.
- **STORE-120** The shop's specs show power 600 hp and maximum speed 90 km/h, like the Box Truck.
- **STORE-130** The shop image is `store_flatbedTruck.dds`: 512x512, DXT5, without mipmaps, see-through background and the same dark PRO EDITION strip as the other two; same shop
  rotation and offsets as the Box Truck.

## Images
- **STORE-200** The shop images show each truck on a clean background, the Box Truck with its curtain body and the
  Flatbed with its deck. [manual]

## Dump Truck

See DUMP-010 through DUMP-090 in [dump.md](dump.md) for the third store entry, Small/Large body selection, retained cab/engine options and single whole-bucket paint selector.
