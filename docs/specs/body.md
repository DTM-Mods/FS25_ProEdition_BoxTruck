# Box Truck script (BODY)
The specialization `boxTruckBody` in `scripts/BoxTruckBody.lua`. It gives the rear doors and the two curtains their
keys and help texts, saves their positions, sends them to players who join later, and drives the gathered curtain
shapes. The movements themselves are the animations of BOX. Its Universal Autoload part is in UAL.

## Specialization
- **BODY-001** The specialization needs the game's AnimatedVehicle: its prerequisites are met only when it is there.
- **BODY-002** It listens to `onPreLoad`, `onLoad`, `onPostLoad`, `onReadStream`, `onWriteStream`,
  `onRegisterActionEvents`, `onUpdate` and `onDelete`, and overwrites `playAnimation`.
- **BODY-003** It handles three parts, in this order: the rear doors (`boxRearDoors`), the left curtain
  (`boxCurtainLeft`) and the right curtain (`boxCurtainRight`). A part whose animation the vehicle doesn't have is
  left out, with a warning in the log that names the animation.

## Open and closed
- **BODY-010** A part counts as open when it is moving open (animation speed above 0), or, standing still, when its
  animation time is above 0.5. A part moving closed counts as closed.

## Keys and help texts
- **BODY-100** Only on a client, and only while the player sits in the truck, the script adds three keys, all on key
  press and with normal help text priority: the rear doors on the game action `IMPLEMENT_EXTRA2` (X), the selected
  curtain on `IMPLEMENT_EXTRA4` (Z) and the curtain selection on `TOGGLE_TIPSIDE` (U, as on the Krone ProfiLiner).
  It clears its old keys first. Without curtain parts it adds no curtain keys.
- **BODY-110** X closes the rear doors when they are open and opens them when they are closed, from where they
  stand, and the game sends the movement to the other players.
- **BODY-120** Z does the same for the selected curtain; the left curtain is selected when the truck loads.
- **BODY-130** U switches the selection between the left and the right curtain. The selection is only on this
  player's machine: it isn't saved or sent.
- **BODY-140** The help texts follow the state: X shows "Open rear doors" or "Close rear doors", Z "Open left
  curtain", "Close left curtain", "Open right curtain" or "Close right curtain" for the selected curtain, and U
  "Select right curtain" while the left one is selected and "Select left curtain" while the right one is.
- **BODY-150** The help texts are refreshed every frame while the player sits in the truck, so they are right also
  when another player moves a part.

## Savegame
- **BODY-200** The savegame keys are registered under `vehicles.vehicle(?).<mod name>.boxTruckBody`: `rearDoors`,
  `curtainLeft` and `curtainRight` (0 to 1, default 0) and `gatheredLeft` and `gatheredRight` (gathered shape 1 to
  3, default 1).
- **BODY-210** Saving writes the gathered shape of each side and the position of each part; a part that is moving is
  saved at the end it is moving to.
- **BODY-220** Loading a savegame puts the gathered shapes and every part at once at the saved values; values a save
  doesn't have (older versions) mean closed and shape 1. A new truck, or a savegame loaded with vehicles reset,
  starts with everything closed and shape 1.

## Multiplayer
- **BODY-300** A player who joins gets, in this order, the gathered shape of the left and of the right side (2 bits
  each, shape minus 1) and then the positions of the rear doors, the left curtain and the right curtain (float32
  each, a moving part at the end it is moving to), and shows them at once.
- **BODY-310** The gathered shape is chosen only on the server (BODY-440) and reaches the clients with the event
  `BoxTruckCurtainVariantEvent`: the truck, the side minus 1 in 1 bit and the shape minus 1 in 2 bits. A client
  shows the shape it receives; the event does nothing when it doesn't come from the server or names no truck.

## Gathered curtains
- **BODY-400** When the truck loads, the script loads the mod's `gatheredCurtains.i3d` (shared) and links the three
  gathered shapes of each side under that side's open curtain pivot (the i3d mappings `curtainLeftOpen` and
  `curtainRightOpen`), at the pivot's origin, and shows the pivot. When the truck is deleted it releases the file. If
  the file can't be loaded it logs an error and the truck has no gathered shapes.
- **BODY-405** A truck without the i3d mapping of an open curtain pivot, or a `gatheredCurtains.i3d` without one of
  its six groups (BOX-320), still loads: the script logs a warning that names what is missing ("Box Truck: missing
  curtain open pivot 'curtainLeftOpen'..." or "Box Truck: missing gathered curtain variant 'gatheredRight1..3'..."),
  that side gets no gathered shapes and its closed curtain surfaces are left as the i3d has them (BODY-410 doesn't
  hide them), and the other side is set up as usual. Up to 1.5.4.4 the truck stopped loading with an error.
- **BODY-410** It hides the closed curtain's cloth, inner lining, four prints, band, straps and buckles
  (`curtain<Side>Cloth`, `InnerLining`, `ProEdition`, `DesignKrone`, `DesignFSL`, `DesignGIANTS`, `Band`, `Straps`,
  `Buckles`) and the old gathered meshes (`curtain<Side>Gathered`, `curtain<Side>GatheredStraps`). The closed
  surfaces are hidden again every frame, so a shop configuration can't bring them back.
- **BODY-420** Each gathered shape shows the print of the chosen curtain design (BOX-020): ProEdition, Krone, FSL or
  GIANTS for designs 2 to 5, none for Plain white.
- **BODY-430** Of the three shapes of a side exactly one is visible: the side's chosen shape, shape 1 when the truck
  loads. A side other than 1 or 2, or a shape outside 1 to 3, is ignored.
- **BODY-440** When a curtain starts to open on the server (speed above 0, or, when no speed is given, the
  animation's current speed) and it isn't open or opening already, the server picks a shape from 1 to 3 at random for
  that side, shows it and sends it to every client, before the animation starts. Closing, or opening a curtain that
  is opening already, keeps the shape; the other side keeps its own. The animation itself plays as the game's would,
  also when it is played before the script has loaded the truck's parts (then no shape is picked).
- **BODY-450** The gathered shape follows the first 1.2 seconds of the curtain animation: the shader parameter
  `curtainShape` of every mesh of all three shapes of that side gets the fraction elapsed / 1.2 s (elapsed =
  animation time x duration), limited to 0 to 1, and the previous frame's fraction. After 1.2 seconds it stays
  gathered while the boards and posts move; closing runs it backwards the same way.
- **BODY-460** The parameter is written every frame the fraction changes and once more when it stops (so the
  previous fraction equals the current one), and with the previous fraction equal to the current one after loading,
  joining or a reset. While a curtain animation plays the truck stays active.
