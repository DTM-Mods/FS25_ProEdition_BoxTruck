# Box Truck body (BOX)
The curtain-sider body of the Box Truck, in the style of the Krone ProfiLiner: rear barn doors, a curtain on each
side that gathers at the rear while the side boards fold away and the posts slide back, nine tension belts, and the
curtain designs. The data is in `boxTruck.xml`, `boxTruck.i3d` and `gatheredCurtains.i3d`; what the script does
with it is in BODY.

## Body
- **BOX-010** The Box Truck is of the type `boxTruckPro` and built from `boxTruck.i3d`.
- **BOX-020** The shop offers the configuration "Curtain design" with five options at no cost, in this order:
  "Plain white" (the default), "ProEdition", "Krone", "Farming Simulator League" and "GIANTS".
- **BOX-030** ProEdition shows its print on both curtains and both rear doors; Krone, Farming Simulator League and
  GIANTS show theirs on both curtains; Plain white shows no print.

## Rear doors
- **BOX-100** The rear barn doors open with the animation `boxRearDoors` in 2 seconds: the left door swings 100
  degrees one way, the right door 100 degrees the other way.

## Curtains
- **BOX-110** Each side has its own curtain animation, `boxCurtainLeft` and `boxCurtainRight`, 5.2 seconds long.
- **BOX-120** In the first 1.2 seconds the closed curtain shrinks along the body to 7.44 % of its length and is hidden
  from 1.15 to 1.2 seconds; the side collision swings out of the way (90 degrees) in the first 0.1 seconds.
- **BOX-130** From 1.2 to 3.0 seconds the twelve side boards of that side fold down one after the other and stow
  low on the body.
- **BOX-140** From 2.2 to 5.2 seconds the two posts of that side tilt and slide back: post 2 to z -5.05, then post 1
  to z -4.91.
- **BOX-150** The curtain animation plays the game's fabric sound (`fabricCover1`) when it starts, a wood sound
  (`palletsFillWood`) for each of the twelve boards (1.66 to 2.98 seconds) and the slide sound (`slideOpen`) for the
  posts.
- **BOX-160** The curtain animations don't switch the open curtain node (`curtainLeftOpen`, `curtainRightOpen`):
  the gathered curtain is always there and its shape follows the animation (BODY-450), so nothing pops at the end of
  the slide.
- **BOX-170** In the game the curtain gathers at the rear in one smooth motion with its print visible, the boards
  stow and the posts slide back; closing runs the same way backwards. [manual]

## Loading
- **BOX-200** Nine tension belts run across the load floor (`beltStart01` to `beltStart09`), fixed to the main
  component, started from the trigger `beltActivationTrigger`, default height 2.2 m.
- **BOX-210** The body has collisions for the floor, the front wall, the roof and each side; each side collision
  sits on its own pivot (`colSideLeftPivot`, `colSideRightPivot`), which the curtain animation turns.

## Curtain models
- **BOX-300** In `boxTruck.i3d` each closed curtain (`curtainLeftClosed`, `curtainRightClosed`) holds the cloth, the
  white inner lining, the four prints (ProEdition, Krone, FSL, GIANTS), the band, the straps and the buckles, under
  the names the script looks for (BODY-410); each open curtain pivot (`curtainLeftOpen`, `curtainRightOpen`) is
  hidden by default and holds the old gathered meshes `curtain<Side>Gathered` and `curtain<Side>GatheredStraps`.
- **BOX-310** The inner linings of the closed curtains use the material `boxTruckWhiteInnerLining`.
- **BOX-320** `gatheredCurtains.i3d` holds six groups, `gatheredLeft1` to `gatheredLeft3` and `gatheredRight1` to
  `gatheredRight3` (three gathered shapes per side), each with nine meshes: cloth, curtainBand, curtainStraps,
  curtainBuckles, whiteInnerLining and the prints ProEdition, Krone, FSL and GIANTS. Its meshes are in
  `gatheredCurtains.i3d.shapes`.
- **BOX-330** Every material of `gatheredCurtains.i3d` uses the mod's shader `shaders/curtainShapeShader.xml`; the
  white inner lining uses the game's white texture (`$data/shared/white_diffuse.png`) with no tint.
- **BOX-340** The shader has the parameter `curtainShape` (float4: the gathered fraction now and in the previous
  frame) and moves each vertex from its closed position to its gathered position by that fraction; the gathered
  position is stored in the mesh's third and fourth texture coordinates.
- **BOX-350** Each of the three gathered shapes looks different, and the prints, the lining, the straps and the
  buckles stay on the cloth throughout the motion. [manual]
