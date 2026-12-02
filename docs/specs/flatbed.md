# Flatbed Truck (FLAT)
The Flatbed Truck: the same FH16 8x4 (TRUCK) with a wooden deck and, as a shop choice, side walls with a tailgate or
sliding stakes, both worked on X by the game's folding. The data is in `flatbedTruck.xml` and `flatbedTruck.i3d`;
the small specialization `flatbedBody` in `scripts/FlatbedBody.lua` only sets up Universal Autoload (UAL).

## Body
- **FLAT-010** The Flatbed Truck is of the type `flatbedPro` and built from `flatbedTruck.i3d`, which loads the
  mod's weathered deck textures (`flatbedDeckWeathered_diffuse.dds`, `flatbedDeckWeathered_normal.dds`).
- **FLAT-020** The specialization `flatbedBody` has no prerequisites, listens only to `onPreLoad` and adds no keys,
  events or functions: the tailgate has no key of its own since 1.4.0.1.
- **FLAT-030** It registers the savegame key `vehicles.vehicle(?).<mod name>.flatbedBody#tailgateOpen` (default
  false) so that savegames from 1.4.0.0 still load; the value is not used.

## Side walls or stakes
- **FLAT-100** The shop offers the configuration "Body sides" with "Side walls" (the default, saveId `boards`) and
  "Sliding stakes" (saveId `stakes`), both at no cost.
- **FLAT-110** Both work on the game action `IMPLEMENT_EXTRA2` (X) through the game's folding, start closed and
  can't be opened by an AI helper.
- **FLAT-120** Side walls: X lowers the walls with the animation `flatbedBoards`: the three boards on each side swing
  180 degrees outward and down in 1.5 seconds, and the tailgate swings 180 degrees down in 1.2 seconds with them; the
  help texts are "Lower side walls" and "Raise side walls".
- **FLAT-130** Sliding stakes: X gathers the stakes with the animation `additionalForks`: stakes 1, 3 and 5 on each
  side slide 1.13 m forward in 0.7 seconds, next to stakes 2, 4 and 6; the help texts are "Gather stakes" and "Spread
  stakes". The stakes count as turned on only when fully gathered (fold limits 0.9 to 1).
- **FLAT-140** Each side option shows only its own parts (`OPTION_BOARDS` or `OPTION_STAKES`) and turns on only its
  own collisions: side walls three boards and four posts on each side and the tailgate, stakes six stakes on each
  side.
- **FLAT-150** The walls, the tailgate and the stakes move, sound and look right in the game. [manual]

## Loading
- **FLAT-200** Nine tension belts run across the deck (`flatbedBeltStart01` to `flatbedBeltStart09`, ending at
  `flatbedBeltEnd01` to `flatbedBeltEnd09`), fixed to the main component, started from the trigger
  `flatbedBeltTrigger`, default height 2.2 m.
- **FLAT-210** The deck (`Structural deck`), its floor collision (`flatbedColFloor`) and the belt trigger are centered
  at z -1.925, where the Universal Autoload loading area is (UAL-050).

## Lights
- **FLAT-300** The body has 13 lamps, mapped as `flatbedLamp01` to `flatbedLamp13`: eight amber side markers (01 to
  08) and the two red rear lamps (12, 13) light with the lights; the red rear lamps are also the brake lights, the
  amber rear lamps 10 and 11 the left and right turn lights, and lamp 09 the reverse light.
- **FLAT-310** On the Flatbed the truck's back lights sit further back (z -3.994; Box Truck -2.702) and the rear
  license plate is centered at the back of the deck (`0 0.985 -5.405`; Box Truck `0.925 0.909 -4.113`), in every
  wheel configuration.

## Tires
- **FLAT-400** Besides the standard "8×4 Tag" (TRUCK-200), the shop offers ten off-road tire options: Continental
  OffRoad HCS, Mitas AC 70G and Mitas AR-01 in 445/65 R22.5 (+4,000 each), and Trelleborg Twin Radial, Trelleborg
  T404, Trelleborg T421, BKT Ridemax FL 693 M, Michelin CargoXBib, Michelin CargoXBib HD and Alliance Flotation 328 in
  500/60 R22.5 (+6,000 each).
- **FLAT-410** An off-road option puts its tire on all eight wheels. On the two driven axles they are singles: no
  twin tire, the game's truck hub (`hubTrucks.i3d`) as the inner rim, and an x offset of 0.1525 m instead of the
  twins' -0.03 m. Everything else stays as in the standard configuration: the chassis changes, the mass, the wheels'
  suspension and steering.
