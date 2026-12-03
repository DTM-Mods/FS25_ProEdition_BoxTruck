# Universal Autoload (UAL)
Universal Autoload is another mod; when a player has it, both trucks load and unload pallets with it, set up like
the game's Krone ProfiLiner. Without it nothing here happens. The code is in `scripts/BoxTruckBody.lua` (Box Truck)
and `scripts/FlatbedBody.lua` (Flatbed, and the pickup zones of both).

## Finding Universal Autoload
- **UAL-001** Both scripts find Universal Autoload in the vehicle's own specialization list: the specialization whose
  name ends with `.universalAutoload` (every mod has its own script environment, so its global isn't visible). A
  truck without it is left alone.
- **UAL-002** They set the truck up only when Universal Autoload has `VEHICLE_CONFIGURATIONS`, `OPTIONS_DEFAULTS` and
  `LOADING_AREA_DEFAULTS`; otherwise they change nothing.

## The truck's entry (before Universal Autoload sets the truck up)
- **UAL-010** The entry is filed under the vehicle XML's path below the mods folder (for example
  `FS25_BoxTruck_ProEdition/boxTruck.xml`); a path outside the mods folder is used as it is, and a truck without a
  path gets no entry.
- **UAL-020** The entry replaces whatever Universal Autoload's settings hold for the truck, on every load, for all
  configurations (`selectedConfigs` is Universal Autoload's `ALL`, or "ALL"), so an older saved loading area can't
  stay.
- **UAL-030** Every option starts at Universal Autoload's default. The Box Truck then takes the ProfiLiner's options:
  curtain trailer, rear loading and side loading on. The Flatbed keeps every option at the default.
- **UAL-040** The Box Truck's loading area is the load space: offset `0 1.75 -1.801`, width 2.4548 m, length
  6.5989 m, height 2.3696 m; every other area value is Universal Autoload's default.
- **UAL-050** The Flatbed's loading area, for both side options: offset `0 1.625 -1.925` (centered on the deck,
  FLAT-210), width 2.44 m (the clear width between the stakes, the Krone ProfiLiner's, so two euro pallets fit side
  by side), length 6.70 m, height 2.20 m; every other area value is Universal Autoload's default.
- **UAL-060** The Box Truck logs "Box Truck: Universal Autoload set up like the Krone ProfiLiner for '<entry name>'".

## Box Truck: curtains and doors
- **UAL-100** After loading, a Box Truck with Universal Autoload counts as a curtain trailer, and tells Universal
  Autoload its state like the ProfiLiner does: the tip state is open while either curtain is fully open (animation
  time above 0.99 and not moving), otherwise closed (the game's `Trailer.TIPSTATE_OPEN` and `TIPSTATE_CLOSED`, 2 and
  0 without them), and it counts as unfolded while the rear doors are fully open. Functions of those names the truck
  has already stay.
- **UAL-110** Every frame on the server Universal Autoload's load side follows the body: both sides when both
  curtains are open, the left or the right side when only that curtain is open, both when only the rear doors are
  open (its side triggers stay shut while the curtains are closed, so only the rear one picks up), none when all are
  closed.
- **UAL-120** The unload side is the open curtain; with both open it is the curtain opened last (the left one after
  loading a savegame with both open); with no curtain open it is none.
- **UAL-130** Universal Autoload's `setCurrentTipside` and `setCurrentLoadside` are only called when the side
  changes. While a door or a curtain is moving the truck stays active, so the side is set once it has stopped.
- **UAL-140** Nothing is changed while Universal Autoload is unavailable or turned off on the truck, or lacks those
  two functions.

## Pickup zones
- **UAL-200** Universal Autoload's `updateLoadingTriggers` is wrapped once (both trucks share the wrapper), and only
  when it is a function; the original runs first and its result is returned.
- **UAL-210** On the two trucks of this mod (a vehicle with the `flatbedBody` or the `boxTruckBody` specialization)
  that have pickup triggers and a load volume, the side pickup zones get the size of the Krone ProfiLiner's: 14.62 m
  long (13.4 m plus half of 2.44 m), 7.5 m high (3 x 2.50 m) and 1.66 x 2.44 m wide (3 x 2.44 m when the pickup
  range is extended), centered on the load area; the left zone sits at x = 1.1 x (width + 2.44) / 2, the right one
  at minus that.
- **UAL-220** The trigger node is scaled to that size minus twice Universal Autoload's `TRIGGER_DELTA` (0.1 when it
  has none), and the trigger records its size, its size per scale unit and its offset. A side trigger that is
  missing or has no node is left out; the rear trigger is never changed.
- **UAL-230** Other vehicles' pickup zones stay as Universal Autoload made them.
- **UAL-240** In the game, pulling up beside a row of pallets loads the same pallets a ProfiLiner would get, through
  an open curtain or the open rear doors, and unloads them to the open side. [manual]
