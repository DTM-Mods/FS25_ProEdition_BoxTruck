# Dump Truck (DUMP)

- **DUMP-010** A third store item, `dumpTruck.xml`, appears beside the existing Box Truck and Flatbed in `PROEDITIONTRUCKS`. Existing truck files and shop entries retain their behavior.
- **DUMP-020** Its configuration screen offers one Body size choice: Small or Large. A size change selects the matching body, fill capacity/volume and discharge references together. The choice persists through the game's configuration save/network handling.
- **DUMP-030** Small uses the reviewed full-length taper and cab shield. Large uses the reviewed full-height body and cab shield. Large upper sides remain fixed; only the lower doors open on their mid-height hinges.
- **DUMP-040** The existing cab/roof/accessory options remain available. The reviewed shield height is used for the default Sleeper; taller roof/aero/safety-frame selections use the raised guard variant. Cab paint, grille, bullbar and rim selectors remain independent.
- **DUMP-050** Native fill units accept BULK materials, with 25,000 L for Small and 50,000 L for Large; fill meshes stay within the body envelope.
- **DUMP-060** Native Trailer/Dischargeable provides rear, left and right tipping, using body/gate/side-door motions and a telescopic underfloor ram. Selected size does not change the available tip sides. [manual]
- **DUMP-070** New XML paths and model mappings resolve, animations reference existing nodes, both sizes switch correctly, and existing Box Truck/Flatbed regressions pass.
- **DUMP-080** Actual purchase, save/reload, filling, unloading, collision behavior and multiplayer require game testing; editor/source checks do not certify gameplay. [manual]
- **DUMP-090** One Bucket color selector paints all bucket panels, floor, shield and cheek plates together through one material slot. Its named colors, default-color availability and material templates copy the existing main-paint palette; there are no separate panel color choices.
- **DUMP-100** Both sizes use the Fliegl ASW 271's original main unloading particles, material stream and dust definitions/meshes on rear, left and right outlets. Only node references, outlet placement/orientation and width are adapted; manure-spreader effects are not included.
