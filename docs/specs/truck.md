# Truck (TRUCK)
The cab and chassis both trucks share: the game's Volvo FH16 8x4 Tag, with its engines, wheels, cab options,
colors, lights and AI setup, kept as the game has them. The body on the back is in BOX (Box Truck) and FLAT
(Flatbed Truck).

## Vehicle
- **TRUCK-010** Both trucks are the game's Volvo FH16: map hotspot `TRUCK`, schema overlay `TRUCK`, the game's FH16
  sounds (`$data/vehicles/volvo/fh16/sounds/fh16.xml`, volume factor 0.8), and their i3d files load the cab and
  chassis from `$data/vehicles/volvo/fh16/`.
- **TRUCK-020** Their size is 2.65 m wide, 9.88 m long and 4.25 m high, with a length offset of -0.41 m.
- **TRUCK-030** They have two physics components, the main one (4,264 kg, center of mass `0 0.8 1.55`) and the front
  axle (1,000 kg), joined by the axle joint `componentJointAxle`. The 8x4 Tag chassis sets the main component to
  5,250 kg with its center of mass at `0 0.8464 0.6`, in every wheel configuration.
- **TRUCK-040** The cab, chassis, engines, tanks, lights, cameras, dashboards, wipers, suspension, AI, wear and every
  cab option and color are the same on both trucks: those blocks are identical in `boxTruck.xml` and
  `flatbedTruck.xml` (all but the aero parts default, TRUCK-310, the lights the flatbed adds, FLAT-300, where the
  back lights and the rear plate sit, FLAT-310, and the Flatbed's other wheels, FLAT-400).
- **TRUCK-050** The cab has three cameras, the outdoor camera (rotatable, 5.6 to 40 m away) and the driver's and the
  passenger's indoor cameras, and one passenger seat (`seatPassenger`, leaving the truck at `exitPointPassenger`).

## Engines and tanks
- **TRUCK-100** The shop offers four engines: FH425 City Hauler (425 hp, included), FH515 Regional Hauler (515 hp,
  +15,000), FH585 Long Hauler (585 hp, +20,000) and FH600 Heavy Hauler (600 hp, +25,000), each with its own fuel
  consumption configuration (1 to 4).
- **TRUCK-110** Every engine drives at most 90 km/h forward and 15 km/h in reverse, runs from 550 to 2,200 rpm and has
  the game's powershift transmission (axle ratio 11).
- **TRUCK-120** The tanks hold 755 l of diesel, 64 l of DEF and 4,000 l of air; none of them shows in the shop or on
  the HUD as cargo.
- **TRUCK-130** The engine takes 3 seconds to start.

## Wheels and steering
- **TRUCK-200** The standard wheel configuration "8×4 Tag" (Continental, saveId `CONTINENTAL_8X4_TAG`, no extra cost)
  has Continental Hybrid HT3 385/65 R22.5 tires on the front and the tag axle and Continental Hybrid HD3
  315/80 R22.5 twin tires (`configId dual`) on the two driven axles; all eight leave tire tracks. It is the only
  wheel configuration of the Box Truck (the Flatbed's others: FLAT-400).
- **TRUCK-210** Steering is Ackermann steering around `steeringCenterNode` with rotation speed 38 and at most 45
  degrees.

## Cab options
- **TRUCK-300** Roof: Globetrotter XL (+5,000) or Sleeper (the default, no cost); the shop offers them as the
  configuration sets "Globetrotter XL" and "Sleeper".
- **TRUCK-310** Aero parts: none (no cost), design 1 (+2,000), design 2 (+5,000) or all (+7,000). The Box Truck
  starts with all, the Flatbed with none.
- **TRUCK-320** Front guard: without, or one of three designs at +2,500 each.
- **TRUCK-330** Safety frame: without (no cost), design 1 (+1,000), design 2 (+1,600) or design 3 (+2,000).
- **TRUCK-340** Mudflaps: none (no cost), warning signs (+200) or VOLVO (the default, no cost).
- **TRUCK-350** Mirrors: design 1 (+1,000), design 2 (+500), design 3 (+500) or none (no cost).
- **TRUCK-360** Front mounting: no, or yes (+250), which shows the safety grid.

## Colors
- **TRUCK-400** The cab color offers the game's default palette in metallic paint (`calibratedMetallicPaint`) plus
  Volvo purple, red, BM green, yellow and gray, and "White (body)" (`0.90 0.90 0.88`, plain `calibratedPaint`, the
  white of the curtain body); Volvo green is listed but can't be chosen. It paints the cab's main color slots.
- **TRUCK-410** The grill color offers the same palette with black (`metalPaintedBlack`) as the default; the bullbar
  color is chrome or black; the rims are chrome (+1,000), the original finish, white or black.

## Lights, plates, AI and wear
- **TRUCK-500** The lights are the game's FH16 lights: low beams (2), high beams with back, brake, turn, reverse and
  interior lights (13), four beacon lights and twelve shared lights; license plates front and back.
- **TRUCK-510** An AI helper can drive the truck: agent front wheels `wheelFrontLeft` and `wheelFrontRight`, a
  collision trigger the size of the truck, agent height 4.3 m.
- **TRUCK-520** It wears with duration 480 (work x5, field x2) and gets dirty with duration 90 (work x3, field x2); a
  wash takes duration 1.
- **TRUCK-530** The trucks drive, steer, light up and sound like the game's FH16, with a working cab and
  dashboard. [manual]

## Data integrity
- **TRUCK-600** Every node name the two vehicle XMLs use (node, linkNode, repr, driveNode, start and end nodes,
  reference points and frames, triggers, wheel nodes and the like) has an i3d mapping.
- **TRUCK-610** Every i3d mapping points to an existing node of its i3d; the node has the mapping's name, except the
  Flatbed's 13 lamp mappings (FLAT-300).
