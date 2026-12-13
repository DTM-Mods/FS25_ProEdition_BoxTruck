"""Offline checks of the mod's data: modDesc.xml, boxTruck.xml, flatbedTruck.xml, the i3d files, the curtain
shader, the images and the build settings, against docs/specs (MOD, STORE, SHOP-010, TRUCK, BOX, FLAT).
Standard library only. Usage: python tests/test_data.py        exit code 0 = all passed"""
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import check, dds, l10n, path, read, run_tests, shipped, xml  # noqa: E402

MD = xml("modDesc.xml")
BOX = xml("boxTruck.xml")
FLAT = xml("flatbedTruck.xml")
BOX_I3D = xml("boxTruck.i3d")
FLAT_I3D = xml("flatbedTruck.i3d")
GATHERED = xml("gatheredCurtains.i3d")
EN = l10n("en")
DE = l10n("de")


def en(el):
    return el.find("en").text if el is not None and el.find("en") is not None else ""


def de(el):
    return el.find("de").text if el is not None and el.find("de") is not None else ""


def canon(e):
    return (e.tag, tuple(sorted(e.attrib.items())), (e.text or "").strip(), tuple(canon(c) for c in e))


def by_name(i3d):
    return {n.get("name"): n for n in i3d.find("Scene").iter() if n.get("name")}


def parents(i3d):
    return {c: p for p in i3d.find("Scene").iter() for c in p}


def anim(veh, name):
    found = [a for a in veh.iter("animation") if a.get("name") == name]
    return found[0] if found else None


def code(rel):
    """A Lua file without its comments."""
    return "\n".join(line.split("--")[0] for line in read(rel).splitlines())


def num(s):
    return [float(x) for x in s.split()]


# ------------------------------------------------------------------------------------------------------------ MOD
def test_moddesc():
    check(en(MD.find("title")) == "Box Truck Pro Edition" and de(MD.find("title")) == "Kofferaufbau-LKW Pro Edition",
          "MOD-010 the mod list title in English and German")
    check(MD.findtext("author") == "DTM Mods, PropaineX", "MOD-010 the author is 'DTM Mods, PropaineX'")
    check(MD.get("descVersion") == "116", "MOD-020 descVersion is 116")
    mp = MD.find("multiplayer")
    check(mp is not None and mp.get("supported") == "true", "MOD-030 multiplayer supported")
    icon = MD.findtext("iconFilename")
    check(icon == "icon_BoxTruck.dds", "MOD-040 the mod icon is icon_BoxTruck.dds")
    check(shipped(icon) and dds(icon)[:4] == (512, 512, 0, b"DXT1"), "MOD-040 the icon is 512x512 DXT1 without mipmaps")
    items = [e.get("xmlFilename") for e in MD.iter("storeItem")]
    check(items == ["boxTruck.xml", "flatbedTruck.xml", "dumpTruck.xml"], "MOD-050 three store items: Box, Flatbed, Dump")
    check([s.get("filename") for s in MD.iter("sourceFile")] == ["scripts/ProEditionStoreCategory.lua"],
          "MOD-060 the extra source file is scripts/ProEditionStoreCategory.lua")
    specs = [s.attrib for s in MD.findall("specializations/specialization")]
    check(specs == [{"name": "boxTruckBody", "className": "BoxTruckBody", "filename": "scripts/BoxTruckBody.lua"},
                    {"name": "flatbedBody", "className": "FlatbedBody", "filename": "scripts/FlatbedBody.lua"},
                    {"name": "dumpTruckBody", "className": "DumpTruckBody", "filename": "scripts/DumpTruckBody.lua"}],
          "MOD-060 the three truck body specializations")
    types = {t.get("name"): t for t in MD.findall("vehicleTypes/type")}
    check(sorted(types) == ["boxTruckPro", "dumpTruckPro", "flatbedPro"], "MOD-070 three vehicle types")
    for name, want in (("boxTruckPro", ["tensionBelts", "boxTruckBody"]),
                       ("flatbedPro", ["tensionBelts", "foldable", "flatbedBody"])):
        t = types.get(name)
        check(t is not None and t.get("parent") == "tractor" and t.get("className") == "Vehicle"
              and t.get("filename") == "$dataS/scripts/vehicles/Vehicle.lua"
              and [s.get("name") for s in t.findall("specialization")] == want,
              "MOD-070 %s = tractor + %s" % (name, " + ".join(want)))
    check(BOX.get("type") == "boxTruckPro" and FLAT.get("type") == "flatbedPro",
          "MOD-070 boxTruck.xml uses boxTruckPro, flatbedTruck.xml uses flatbedPro")
    check(MD.find("inputBinding") is None and MD.find("actions") is None,
          "MOD-080 no input bindings or actions of its own in modDesc")
    scripts = "".join(read(f) for f in ("scripts/BoxTruckBody.lua", "scripts/FlatbedBody.lua",
                                        "scripts/ProEditionStoreCategory.lua"))
    check("addConsoleCommand" not in scripts, "MOD-080 no console commands")
    used = set(re.findall(r"InputAction\.(\w+)", scripts)) | set(re.findall(r'action = "(\w+)"', scripts))
    used |= {e.get("foldInputButton") for e in FLAT.iter("foldingParts")}
    check(used == {"IMPLEMENT_EXTRA2", "IMPLEMENT_EXTRA4", "TOGGLE_TIPSIDE"},
          "MOD-080 the keys are the game actions IMPLEMENT_EXTRA2, IMPLEMENT_EXTRA4, TOGGLE_TIPSIDE (%s)" % used)


GAME_PREFIXES = ("configuration_", "function_", "typeDesc_", "unit_", "info_", "ui_")


def test_texts():
    names = [t.get("name") for t in MD.iter("text")]
    check(len(names) == 23 and len(set(names)) == 23, "MOD-100 modDesc holds 23 texts")
    check(all(EN[n] and DE[n] for n in names), "MOD-100 every text has English and German")
    used = set()
    for f in ("boxTruck.xml", "flatbedTruck.xml", "dumpTruck.xml"):
        used |= set(re.findall(r"\$l10n_(\w+)", read(f)))
    for f in ("scripts/BoxTruckBody.lua", "scripts/FlatbedBody.lua", "scripts/ProEditionStoreCategory.lua"):
        src = code(f)
        used |= set(re.findall(r'\b(?:open|close|select) = "(\w+)"', src))
        used |= set(re.findall(r'getText\("(\w+)"', src))
    missing = [k for k in used if k not in names and not (k.startswith(GAME_PREFIXES) and not k.startswith("action_"))]
    check(not missing, "MOD-100 every text the XMLs and scripts use is the mod's or the game's (missing: %s)" % missing)
    mod_like = [k for k in used if k not in names and ("boxTruck" in k or "flatbed" in k or "boxCurtain" in k
                                                       or "BoxWhite" in k)]
    check(not mod_like, "MOD-100 no mod text is missing from modDesc (%s)" % mod_like)
    unused = [n for n in names if n not in used]
    check(not unused, "MOD-100 every modDesc text is used (unused: %s)" % unused)


def description_blocks(text):
    return [b.strip().splitlines() for b in text.strip().split("\n\n")]


def test_description_template():
    d_en, d_de = en(MD.find("description")), de(MD.find("description"))
    b_en, b_de = description_blocks(d_en), description_blocks(d_de)
    box_name = BOX.findtext("storeData/name")
    flat_name = FLAT.findtext("storeData/name")
    check(b_en[0][0] == box_name and b_en[1][0] == flat_name and b_de[0][0] == box_name and b_de[1][0] == flat_name,
          "MOD-200 the description starts with the Box Truck's then the Flatbed's block, by shop name")
    keys_en = [[l.split(":")[0] for l in b[1:]] for b in b_en[:2]]
    keys_de = [[l.split(":")[0] for l in b[1:]] for b in b_de[:2]]
    check(keys_en == [["Category", "Price", "Power", "Max. speed"]] * 2,
          "MOD-200 each English block: category, price, power, max speed (%s)" % keys_en)
    check(keys_de == [["Shopkategorie", "Preis", "Leistung", "Höchstgeschwindigkeit"]] * 2,
          "MOD-200 each German block: category, price, power, max speed (%s)" % keys_de)
    hp = [int(m.get("hp")) for m in BOX.iter("motorConfiguration")]
    speeds = {m.find("motor").get("maxForwardSpeed") for m in BOX.iter("motorConfiguration")}
    speed = speeds.pop() if len(speeds) == 1 else None
    cat_title = MD.find("storeCategories/storeCategory").get("title")
    for i, veh in enumerate((BOX, FLAT)):
        price = int(veh.findtext("storeData/price"))
        check(b_en[i][1:] == ["Category: %s" % cat_title, "Price: ${:,}".format(price),
                              "Power: %d - %d hp" % (min(hp), max(hp)), "Max. speed: %s kph" % speed],
              "MOD-210 the English figures of %s match the data (%s)" % (veh.findtext("storeData/name"), b_en[i]))
        check(b_de[i][1:] == ["Shopkategorie: %s" % cat_title, "Preis: {:,} €".format(price).replace(",", "."),
                              "Leistung: %d - %d PS" % (min(hp), max(hp)), "Höchstgeschwindigkeit: %s km/h" % speed],
              "MOD-210 the German figures of %s match the data (%s)" % (veh.findtext("storeData/name"), b_de[i]))
    check(speed == "90" and (min(hp), max(hp)) == (425, 600), "MOD-210 the data behind it: 425-600 hp, 90 km/h")
    check([int(BOX.findtext("storeData/price")), int(FLAT.findtext("storeData/price"))] == [175000, 155000]
          and cat_title == "Pro Edition Trucks", "MOD-210 the prices 175,000 and 155,000, the tile Pro Edition Trucks")


def test_description_content():
    body = en(MD.find("description")).split("Changelog")[0]
    for words in ("FH425 City Hauler", "FH515 Regional Hauler", "FH585 Long Hauler", "FH600 Heavy Hauler",
                  "Rear barn doors", "9 tension belts", "Plain white paint option",
                  "plain white, ProEdition, Krone, Farming Simulator League, GIANTS",
                  "X = open/close rear doors (Flatbed: lower/raise the side walls or gather/spread the stakes)",
                  "Z = open/close the selected curtain", "U = select left or right curtain"):
        check(words in body, "MOD-220 the English description says '%s'" % words)
    version = MD.findtext("version")
    for lang, text in (("en", en(MD.find("description"))), ("de", de(MD.find("description")))):
        last = text.strip().split("\n\n")[-1]
        check(last.startswith("Changelog %s:" % version),
              "MOD-240 the %s description ends with the changelog of %s" % (lang, version))


def test_no_modder_names():
    texts = [en(MD.find("title")), de(MD.find("title")), en(MD.find("description")), de(MD.find("description"))]
    texts += [v for v in EN.values() if v] + [v for v in DE.values() if v]
    texts += [e.get("title") or "" for e in MD.find("storeCategories")]
    for veh in (BOX, FLAT):
        texts += [veh.findtext("storeData/name")]
        texts += [v for el in veh.iter() for k, v in el.attrib.items() if k in ("name", "title")]
    for name in ("PropaineX", "Propainex", "Fennell"):
        check(not any(name in t for t in texts), "MOD-250 no '%s' in the player's texts" % name)


def modhub_block(sheet, heading):
    m = re.search(r"(?ms)^## %s\n```text\n(.*?)\n```" % re.escape(heading), sheet)
    return m.group(1).strip() if m else None


def test_docs_modhub():
    sheet = read("modhub/README.md").replace("\r\n", "\n")
    m = re.search(r"(?m)^\| Version \| ((?:`\d+` ?)+)\|", sheet)
    boxes = re.findall(r"`(\d+)`", m.group(1)) if m else []
    version = MD.findtext("version")
    check(".".join(boxes) == version, "MOD-400 the ModHub sheet's version %s is modDesc's %s" % (boxes, version))
    for lang, heading, text in (("en", "Description English", en(MD.find("description"))),
                                ("de", "Description German", de(MD.find("description")))):
        want = "\n\n".join(text.strip().split("\n\n")[:-1]).strip()
        check(modhub_block(sheet, heading) == want,
              "MOD-400 the ModHub sheet's %s description is modDesc's without the changelog" % lang)


def test_docs_readme():
    readme = read("README.md").replace("\r\n", "\n")
    player, _, developer = readme.partition("<details>")
    section = MD.find("storeCategories/storeType")
    cat = MD.find("storeCategories/storeCategory")
    shop_path = "**%s > %s**" % (section.get("title"), cat.get("title"))
    check(shop_path == "**Pro Edition > Pro Edition Trucks**" and shop_path in player,
          "MOD-410 the README names the shop path %s" % shop_path)
    check("PropaineX Pro Edition" not in readme, "MOD-410 the README names no 'PropaineX Pro Edition' shop section")
    prices = "Price ${:,} (Box Truck) or ${:,} (Flatbed Truck)".format(
        int(BOX.findtext("storeData/price")), int(FLAT.findtext("storeData/price")))
    check(prices in player, "MOD-410 the README gives both prices: '%s'" % prices)
    check("Left Alt" not in readme, "MOD-410 the README gives the tailgate no key of its own (no Left Alt + T)")
    tailgate = [line for line in player.splitlines() if "tailgate" in line]
    check(len(tailgate) == 1 and "with the side walls on **X**" in tailgate[0],
          "MOD-410 the README's tailgate moves with the side walls on X (%s)" % tailgate)
    ual = [line for line in developer.splitlines() if "Universal Autoload" in line and "loading area" in line]
    check(len(ual) == 1 and "on every load" in ual[0] and "only when no saved" not in developer,
          "MOD-410 the README's developer notes set Universal Autoload's area on every load (%s)" % ual)


def all_files_named():
    refs = set()
    refs.add(MD.findtext("iconFilename"))
    refs |= {e.get("xmlFilename") for e in MD.iter("storeItem")}
    refs |= {e.get("filename") for e in MD.iter("sourceFile")}
    refs |= {e.get("filename") for e in MD.findall("specializations/specialization")}
    refs |= {e.get("image") for e in MD.iter("storeCategory")}
    for veh in (BOX, FLAT):
        refs.add(veh.findtext("base/filename"))
        refs.add(veh.findtext("storeData/image"))
        for el in veh.iter():
            for k, v in el.attrib.items():
                if k == "filename":
                    refs.add(v)
    for i3d in (BOX_I3D, FLAT_I3D, GATHERED):
        refs |= {f.get("filename") for f in i3d.iter("File")}
        refs.add(i3d.find("Shapes").get("externalShapesFile"))
    for src in ("scripts/BoxTruckBody.lua", "scripts/FlatbedBody.lua", "scripts/ProEditionStoreCategory.lua"):
        refs |= set(re.findall(r'"([\w/]+\.(?:i3d|xml|dds))"', code(src)))
    return {r for r in refs if r and not r.startswith("$")}


def test_zip():
    build = read(".github/workflows/build.yml")
    m = re.search(r"^\s*zip-name:\s*(\S+)", build, re.M)
    check(m is not None and m.group(1) == "FS25_BoxTruck_ProEdition", "MOD-300 build.yml zip-name is "
                                                                      "FS25_BoxTruck_ProEdition")
    check(os.path.isfile(path("boxTruckStickers_diffuse.dds")) and not shipped("boxTruckStickers_diffuse.dds"),
          "MOD-310 boxTruckStickers_diffuse.dds is left out of the zip")
    used = set()
    for i3d in (BOX_I3D, FLAT_I3D, GATHERED):
        used |= {f.get("filename") for f in i3d.iter("File")}
    check("boxTruckStickers_diffuse.dds" not in used, "MOD-310 no i3d uses boxTruckStickers_diffuse.dds")
    refs = all_files_named()
    need = {"boxTruck.i3d", "flatbedTruck.i3d", "gatheredCurtains.i3d", "boxTruck.i3d.shapes",
            "flatbedTruck.i3d.shapes", "gatheredCurtains.i3d.shapes", "shaders/curtainShapeShader.xml",
            "store_boxTruck.dds", "store_flatbedTruck.dds", "icon_BoxTruck.dds", "scripts/BoxTruckBody.lua",
            "scripts/FlatbedBody.lua", "scripts/ProEditionStoreCategory.lua"}
    check(need <= refs, "MOD-320 the named files include the i3d files, shapes, shader, images and scripts (%s)"
          % sorted(need - refs))
    for r in sorted(refs):
        check(shipped(r), "MOD-320 %s is named and shipped" % r)


def test_textures_compressed():
    files = []
    for root, dirs, names in os.walk(path()):
        rel_root = os.path.relpath(root, path()).replace("\\", "/")
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for n in names:
            rel = n if rel_root == "." else rel_root + "/" + n
            if n.endswith(".dds") and shipped(rel):
                files.append(rel)
    check(len(files) >= 15, "MOD-330 the shipped textures were found (%d)" % len(files))
    for f in files:
        fourcc = dds(f)[3]
        check(fourcc in (b"DXT1", b"DXT5", b"DX10", b"ATI1", b"ATI2", b"BC4U", b"BC5U"),
              "MOD-330 %s is block-compressed (%r)" % (f, fourcc))


# ---------------------------------------------------------------------------------------------------------- STORE
def test_store():
    for veh, name, price, image, label in ((BOX, "FH16 Box Truck", "175000", "store_boxTruck.dds", "STORE-0"),
                                           (FLAT, "Flatbed Truck Pro Edition", "155000", "store_flatbedTruck.dds",
                                            "STORE-1")):
        sd = veh.find("storeData")
        first = "STORE-010" if veh is BOX else "STORE-100"
        check(sd.findtext("name") == name and sd.findtext("brand") == "VOLVO"
              and sd.findtext("category") == "PROEDITIONTRUCKS",
              "%s the shop lists '%s', VOLVO, category PROEDITIONTRUCKS" % (first, name))
        fn = "STORE-020" if veh is BOX else "STORE-100"
        check([f.text for f in sd.iter("function")] == ["$l10n_function_truck"]
              and veh.findtext("base/typeDesc") == "$l10n_typeDesc_truck",
              "%s the game's truck function line and type name" % fn)
        pid = "STORE-030" if veh is BOX else "STORE-110"
        check(sd.findtext("price") == price and sd.findtext("lifetime") == "600",
              "%s price %s, lifetime 600" % (pid, price))
        sid = "STORE-040" if veh is BOX else "STORE-120"
        top = max(int(m.get("hp")) for m in veh.iter("motorConfiguration"))
        speeds = {m.find("motor").get("maxForwardSpeed") for m in veh.iter("motorConfiguration")}
        check(sd.findtext("specs/power") == "600" == str(top) and sd.findtext("specs/maxSpeed") == "90"
              and speeds == {"90"}, "%s specs: power 600 (strongest engine), max speed 90 (the engines')" % sid)
        iid = "STORE-050" if veh is BOX else "STORE-130"
        check(sd.findtext("image") == image and shipped(image), "%s the shop image is %s" % (iid, image))
        check(sd.findtext("rotation") == "0" and sd.findtext("shopTranslationOffset") == "0 -0.306 0"
              and sd.findtext("shopRotationOffset") == "0.005 0 0", "%s shop rotation 0 and offsets" % iid)
    check(dds("store_boxTruck.dds")[:4] == (512, 512, 0, b"DXT5"), "STORE-050 store_boxTruck.dds is 512x512 DXT5, "
                                                                  "no mipmaps")
    check(dds("store_flatbedTruck.dds")[:4] == (512, 512, 0, b"DXT5"),
          "STORE-130 store_flatbedTruck.dds is 512x512 DXT5 (see-through background), no mipmaps")


def test_shop_moddesc():
    types = [t.attrib for t in MD.findall("storeCategories/storeType")]
    cats = [c.attrib for c in MD.findall("storeCategories/storeCategory")]
    check(types == [{"name": "PROPAINEX", "title": "Pro Edition", "insertAfter": "DRIVABLES"}],
          "SHOP-010 the section PROPAINEX 'Pro Edition' after DRIVABLES (%s)" % types)
    check(cats == [{"type": "PROPAINEX", "name": "PROEDITIONTRUCKS", "title": "Pro Edition Trucks",
                    "image": "store_boxTruck.dds"}], "SHOP-010 the tile PROEDITIONTRUCKS 'Pro Edition Trucks' (%s)" % cats)
    check(BOX.findtext("storeData/category") == FLAT.findtext("storeData/category") == "PROEDITIONTRUCKS",
          "SHOP-010 both trucks are in the tile")


# ---------------------------------------------------------------------------------------------------------- TRUCK
def test_truck_vehicle():
    for veh, i3d, label in ((BOX, BOX_I3D, "Box Truck"), (FLAT, FLAT_I3D, "Flatbed")):
        base = veh.find("base")
        check(base.find("mapHotspot").get("type") == "TRUCK" and base.find("schemaOverlay").get("name") == "TRUCK",
              "TRUCK-010 %s: map hotspot and schema overlay TRUCK" % label)
        snd = base.find("sounds")
        check(snd.get("filename") == "$data/vehicles/volvo/fh16/sounds/fh16.xml" and snd.get("volumeFactor") == "0.8",
              "TRUCK-010 %s: the game's FH16 sounds at volume factor 0.8" % label)
        files = [f.get("filename") for f in i3d.iter("File")]
        check(sum(f.startswith("$data/vehicles/volvo/fh16/") for f in files) >= 10,
              "TRUCK-010 %s: the i3d loads the cab and chassis from $data/vehicles/volvo/fh16" % label)
        check(base.find("size").attrib == {"width": "2.65", "length": "9.88", "lengthOffset": "-0.41",
                                           "height": "4.25"}, "TRUCK-020 %s: size 2.65 x 9.88 x 4.25 m" % label)
        comps = base.findall("components/component")
        check([c.get("mass") for c in comps] == ["4264", "1000"] and comps[0].get("centerOfMass") == "0 0.8 1.55",
              "TRUCK-030 %s: main component 4,264 kg and the axle 1,000 kg" % label)
        joints = base.findall("components/joint")
        check(len(joints) == 1 and joints[0].get("node") == "componentJointAxle",
              "TRUCK-030 %s: one axle joint" % label)
        for wc in veh.findall("wheels/wheelConfigurations/wheelConfiguration"):
            mass = [(o.get("node"), o.get("massActive"), o.get("centerOfMassActive")) for o in wc.findall("objectChange")
                    if o.get("massActive")]
            check(mass == [("fh16_main_component1", "5250", "0 0.8464 0.6")],
                  "TRUCK-030 %s %s: the 8x4 Tag chassis makes the main component 5,250 kg at 0 0.8464 0.6"
                  % (label, wc.get("name")))


SHARED = ["annotation", "configurationSets", "designConfigurations", "design3Configurations", "design4Configurations",
          "design5Configurations", "design6Configurations", "design7Configurations", "licensePlates",
          "speedRotatingParts", "enterable", "motorized", "drivable", "fillUnit", "wipers", "cylindered", "suspensions",
          "ai", "dashboard", "foliageBending", "baseColorConfigurations", "designColorConfigurations",
          "designColor2Configurations", "rimColorConfigurations", "wearable", "washable"]


def test_cab():
    for veh, label in ((BOX, "Box Truck"), (FLAT, "Flatbed")):
        ent = veh.find("enterable")
        cams = ent.findall("cameras/camera")
        out = cams[0] if cams else None
        check([(c.get("node"), c.get("isInside")) for c in cams] == [("outdoorCamera", None), ("indoorCamera", "true")]
              and out.get("rotatable") == "true" and (out.get("transMin"), out.get("transMax")) == ("5.6", "40"),
              "TRUCK-050 %s: the outdoor camera (rotatable, 5.6 to 40 m) and the driver's indoor camera" % label)
        seats = ent.findall("passengerSeats/passengerSeat")
        check(len(seats) == 1 and seats[0].get("node") == "seatPassenger"
              and seats[0].get("exitPoint") == "exitPointPassenger"
              and [(c.get("node"), c.get("isInside")) for c in seats[0].findall("camera")]
              == [("indoorCameraPassenger", "true")],
              "TRUCK-050 %s: one passenger seat with its own indoor camera, leaving at exitPointPassenger" % label)
        check(veh.findtext("motorized/motorStartDuration") == "3000", "TRUCK-130 %s: the engine starts in 3 s" % label)


def test_truck_shared():
    for tag in SHARED:
        b, f = BOX.find(tag), FLAT.find(tag)
        check(b is not None and f is not None and canon(b) == canon(f), "TRUCK-040 <%s> is the same on both trucks" % tag)
    bb = [c for c in BOX.find("base") if c.tag != "filename"]
    fb = [c for c in FLAT.find("base") if c.tag != "filename"]
    check([canon(c) for c in bb] == [canon(c) for c in fb], "TRUCK-040 <base> is the same apart from the i3d file")
    extra = ("defaultLights", "brakeLights", "turnLights", "reverseLights")
    check([canon(c) for c in BOX.find("lights")] == [canon(c) for c in FLAT.find("lights") if c.tag not in extra],
          "TRUCK-040 the lights are the same apart from the Flatbed's body lamps")
    strip = lambda e: [(c.tag, tuple(sorted((k, v) for k, v in c.attrib.items() if k != "isDefault")),
                        tuple(canon(x) for x in c)) for c in e]
    check(strip(BOX.find("design2Configurations")) == strip(FLAT.find("design2Configurations")),
          "TRUCK-040 the aero parts are the same apart from the default")
    moved = ("backlights", "licensePlateBack")
    keep = lambda wc: [canon(x) for x in wc if x.get("node") not in moved]
    check(keep(BOX.find("wheels/wheelConfigurations/wheelConfiguration"))
          == keep(FLAT.find("wheels/wheelConfigurations/wheelConfiguration"))
          and canon(BOX.find("wheels/ackermannSteeringConfigurations"))
          == canon(FLAT.find("wheels/ackermannSteeringConfigurations")),
          "TRUCK-040 the standard wheels and the steering are the same")


def test_engines():
    motors = BOX.findall("motorized/motorConfigurations/motorConfiguration")
    check([(m.get("name"), m.get("hp"), m.get("price"), m.get("consumerConfigurationIndex")) for m in motors]
          == [("FH425 City Hauler", "425", "0", "1"), ("FH515 Regional Hauler", "515", "15000", "2"),
              ("FH585 Long Hauler", "585", "20000", "3"), ("FH600 Heavy Hauler", "600", "25000", "4")],
          "TRUCK-100 four engines with power, price and consumer configuration")
    check(len(BOX.findall("motorized/consumerConfigurations/consumerConfiguration")) == 4,
          "TRUCK-100 four fuel consumption configurations")
    for m in motors:
        mo, tr = m.find("motor"), m.find("transmission")
        check(mo.get("maxForwardSpeed") == "90" and mo.get("maxBackwardSpeed") == "15" and mo.get("minRpm") == "550"
              and mo.get("maxRpm") == "2200", "TRUCK-110 %s: 90 km/h forward, 15 reverse, 550-2200 rpm" % m.get("name"))
        check(tr.get("name") == "$l10n_info_transmission_powerShift" and tr.get("axleRatio") == "11",
              "TRUCK-110 %s: powershift transmission, axle ratio 11" % m.get("name"))
    units = BOX.findall("fillUnit/fillUnitConfigurations/fillUnitConfiguration/fillUnits/fillUnit")
    check([(u.get("fillTypes"), u.get("capacity")) for u in units] == [("diesel", "755"), ("def", "64"),
                                                                        ("air", "4000")],
          "TRUCK-120 tanks: diesel 755, DEF 64, air 4000")
    check(all(u.get("showInShop") == "false" and u.get("showOnHud") == "false" for u in units),
          "TRUCK-120 the tanks don't show in the shop or on the HUD")


def test_wheels():
    wc = BOX.findall("wheels/wheelConfigurations/wheelConfiguration")
    check(len(wc) == 1, "TRUCK-200 the Box Truck has one wheel configuration")
    c = wc[0]
    check(c.get("name") == "8×4 Tag" and c.get("brand") == "CONTINENTAL" and c.get("saveId") == "CONTINENTAL_8X4_TAG"
          and c.get("price") in (None, "0"), "TRUCK-200 '8x4 Tag', Continental, no extra cost")
    wheels = c.findall("wheels/wheel")
    ht3 = "$data/shared/wheels/tires/continental/contiHybridHT3/385_65R22_5.xml"
    hd3 = "$data/shared/wheels/tires/continental/contiHybridHD3/315_80R22_5.xml"
    check([w.get("filename") for w in wheels] == [ht3, ht3, hd3, hd3, hd3, hd3, ht3, ht3],
          "TRUCK-200 HT3 385/65 on the front and tag axle, HD3 315/80 on the driven axles")
    check([w.get("configId") for w in wheels] == [None, None, "dual", "dual", "dual", "dual", None, None]
          and all(w.find("additionalWheel") is not None for w in wheels[2:6]),
          "TRUCK-200 the driven axles have twin tires")
    check(all(w.get("hasTireTracks") == "true" for w in wheels), "TRUCK-200 all eight wheels leave tire tracks")
    ack = BOX.find("wheels/ackermannSteeringConfigurations/ackermannSteering")
    check(ack.attrib == {"rotSpeed": "38", "rotMax": "45", "rotCenterNode": "steeringCenterNode"},
          "TRUCK-210 Ackermann steering around steeringCenterNode, speed 38, at most 45")


def options(veh, tag):
    return [(c.get("name"), c.get("price"), c.get("isDefault")) for c in veh.find(tag)]


def test_cab_options():
    check(options(BOX, "designConfigurations") == [("1", "5000", None), ("2", "0", "true")],
          "TRUCK-300 roof: Globetrotter XL +5,000, Sleeper the default at no cost")
    roof_vis = [[o.get("node") for o in c.findall("objectChange")][0] for c in BOX.find("designConfigurations")]
    sets = [s.get("name") for s in BOX.find("configurationSets")]
    check(roof_vis == ["roofGlobetrotterXL", "roofSleeper"] and sets == ["Globetrotter XL", "Sleeper"],
          "TRUCK-300 the roof configuration sets Globetrotter XL and Sleeper")
    d2 = "$l10n_configuration_"
    check(options(BOX, "design2Configurations") == [(d2 + "valueNone02", "0", None), (d2 + "valueDesign01", "2000", None),
                                                    (d2 + "valueDesign02", "5000", None), (d2 + "valueYes", "7000", "true")],
          "TRUCK-310 aero parts 0, 2,000, 5,000, 7,000; the Box Truck starts with all")
    check([c.get("isDefault") for c in FLAT.find("design2Configurations")] == ["true", None, None, None],
          "TRUCK-310 the Flatbed starts with no aero parts")
    check(options(BOX, "design3Configurations") == [(d2 + "valueWithout", None, None),
                                                    (d2 + "valueDesign01", "2500", None),
                                                    (d2 + "valueDesign02", "2500", None),
                                                    (d2 + "valueDesign03", "2500", None)],
          "TRUCK-320 front guard: without, or three designs at 2,500")
    check([p for _, p, _ in options(BOX, "design4Configurations")] == ["0", "1000", "1600", "2000"],
          "TRUCK-330 safety frame: 0, 1,000, 1,600, 2,000")
    check(options(BOX, "design5Configurations") == [(d2 + "valueNone02", "0", None), (d2 + "warningSigns", "200", None),
                                                    ("VOLVO", "0", "true")],
          "TRUCK-340 mudflaps: none, warning signs +200, VOLVO (default)")
    check([p for _, p, _ in options(BOX, "design6Configurations")] == ["1000", "500", "500", "0"],
          "TRUCK-350 mirrors: 1,000, 500, 500, none")
    d7 = BOX.find("design7Configurations")
    check(d7.get("isYesNoOption") == "true" and options(BOX, "design7Configurations")
          == [(d2 + "valueNo", None, None), (d2 + "valueYes", "250", None)]
          and [o.get("node") for o in d7[1].findall("objectChange")] == ["safetyGrid"],
          "TRUCK-360 front mounting: yes (+250) shows the safety grid")


def test_colors():
    bc = BOX.find("baseColorConfigurations")
    opts = [c.attrib for c in bc.findall("baseColorConfiguration")]
    check(bc.get("useDefaultColors") == "true" and bc.get("defaultColorMaterialTemplateName") == "calibratedMetallicPaint",
          "TRUCK-400 the default palette in metallic paint")
    check([o.get("color") for o in opts] == ["VOLVO_GREEN1", "VOLVO_PURPLE1", "VOLVO_RED1", "VOLVO_BM_GREEN1",
                                             "VOLVO_YELLOW1", "VOLVO_GREY1", "0.90 0.90 0.88"],
          "TRUCK-400 plus the Volvo colors and the body white")
    check(opts[0].get("isSelectable") == "false" and all(o.get("isSelectable") is None for o in opts[1:]),
          "TRUCK-400 Volvo green can't be chosen")
    check(opts[6] == {"color": "0.90 0.90 0.88", "materialTemplateName": "calibratedPaint",
                      "name": "$l10n_configuration_colorBoxWhite"} and EN["configuration_colorBoxWhite"] == "White (body)",
          "TRUCK-400 'White (body)' is 0.90 0.90 0.88 in plain calibratedPaint")
    check([m.get("materialSlotName") for m in bc.findall("material")][0] == "fh16_main_color_mat",
          "TRUCK-400 it paints the cab's main color slot")
    dc = BOX.find("designColorConfigurations")
    dopts = [c.attrib for c in dc.findall("designColorConfiguration")]
    check(dc.get("title") == "$l10n_configuration_grillColor" and dopts[-1] == {"color": "metalPaintedBlack",
                                                                                "isDefault": "true"}
          and [m.get("materialSlotName") for m in dc.findall("material")] == ["fh16_grill_color_mat"],
          "TRUCK-410 grill color with black the default")
    check([c.get("materialTemplateName") for c in BOX.findall("designColor2Configurations/designColor2Configuration")]
          == ["chrome", "metalPaintedBlack"], "TRUCK-410 bullbar chrome or black")
    rims = [(c.get("materialTemplateName"), c.get("price")) for c in BOX.findall("rimColorConfigurations/"
                                                                                  "rimColorConfiguration")]
    check(rims == [("RIM_CONFIGURATION_CHROME", "1000"), ("RIM_DEFAULT", None), ("RIM_CONFIGURATION_WHITE", None),
                   ("RIM_CONFIGURATION_BLACK", None)], "TRUCK-410 rims chrome +1,000, original, white, black")


def test_lights_ai_wear():
    lights = BOX.find("lights")
    check(len(lights.findall("realLights/low/*")) == 2 and len(lights.findall("realLights/high/*")) == 13,
          "TRUCK-500 low beams (2) and high beams with the other lights (13)")
    high = [c.tag for c in lights.find("realLights/high")]
    check(all(t in high for t in ("brakeLight", "turnLightLeft", "turnLightRight", "reverseLight", "interiorLight")),
          "TRUCK-500 back, brake, turn, reverse and interior lights")
    check(len(lights.findall("beaconLights/beaconLight")) == 4 and len(lights.findall("sharedLight")) == 12,
          "TRUCK-500 four beacon lights and twelve shared lights")
    check([p.get("position") for p in BOX.findall("licensePlates/licensePlate")] == ["FRONT", "BACK"],
          "TRUCK-500 license plates front and back")
    ai = BOX.find("ai")
    check(ai.find("agent").get("frontWheelNodes") == "wheelFrontLeft wheelFrontRight"
          and ai.find("collisionTrigger").get("useSize") == "true", "TRUCK-510 AI agent and collision trigger")
    check(all(c.find("aiAgent").get("height") == "4.3" for c in BOX.iter("wheelConfiguration")),
          "TRUCK-510 AI agent height 4.3 m")
    w, d = BOX.find("wearable"), BOX.find("washable")
    check(w.attrib == {"wearDuration": "480", "workMultiplier": "5", "fieldMultiplier": "2"},
          "TRUCK-520 wear 480, work x5, field x2")
    check({k: d.get(k) for k in ("dirtDuration", "washDuration", "workMultiplier", "fieldMultiplier")}
          == {"dirtDuration": "90", "washDuration": "1", "workMultiplier": "3", "fieldMultiplier": "2"},
          "TRUCK-520 dirt 90, wash 1, work x3, field x2")


NODE_KEYS = ("node", "repr", "driveNode", "rotCenterNode", "linkNode", "rotateNode", "shadowFocusBox", "targetNode",
             "referenceNode", "directionReferenceNode", "exitPoint", "jointNode", "activationTrigger", "startNode",
             "endNode", "referencePoint", "referenceFrame", "frontWheelNodes", "rootNode", "nodeLeft", "nodeRight")


def resolve(i3d, p):
    top = list(i3d.find("Scene"))
    comp, rest = p.split(">")
    n = top[int(comp)] if int(comp) < len(top) else None
    for i in (rest.split("|") if rest else []):
        kids = list(n) if n is not None else []
        n = kids[int(i)] if int(i) < len(kids) else None
    return n


def test_mappings():
    for veh, i3d, label in ((BOX, BOX_I3D, "boxTruck"), (FLAT, FLAT_I3D, "flatbedTruck")):
        maps = {m.get("id"): m.get("node") for m in veh.iter("i3dMapping")}
        missing, used = [], 0
        for el in veh.iter():
            if el.tag == "i3dMapping" or el.tag in ("innerRim", "outerRim", "additionalWheel"):
                continue
            for k, v in el.attrib.items():
                if k in NODE_KEYS and not v.startswith("$") and not re.match(r"^[\d|>]+$", v):
                    for tok in v.split():
                        used += 1
                        if tok not in maps:
                            missing.append(tok)
        check(used > 400 and not missing, "TRUCK-600 %s: every node name has an i3d mapping (missing: %s)"
              % (label, missing[:10]))
        wrong, aliases = [], {}
        for name, p in maps.items():
            n = resolve(i3d, p)
            if n is None:
                wrong.append(name)
            elif n.get("name") != name:
                aliases[name] = n.get("name")
        check(len(maps) > 300 and not wrong, "TRUCK-610 %s: every mapping points to a node (wrong: %s)" % (label, wrong))
        want = {} if veh is BOX else {"flatbedLamp%02d" % i: None for i in range(1, 14)}
        check(sorted(aliases) == sorted(want), "TRUCK-610 %s: mapping names equal node names except the 13 lamps (%s)"
              % (label, sorted(aliases)))


# ------------------------------------------------------------------------------------------------------------ BOX
def test_box_body():
    check(BOX.get("type") == "boxTruckPro" and BOX.findtext("base/filename") == "boxTruck.i3d",
          "BOX-010 the Box Truck is a boxTruckPro from boxTruck.i3d")
    d8 = BOX.find("design8Configurations")
    check(d8.get("title") == "$l10n_configuration_boxCurtainDesign" and EN["configuration_boxCurtainDesign"]
          == "Curtain design", "BOX-020 the configuration 'Curtain design'")
    names = []
    for c in d8.findall("design8Configuration"):
        n = c.get("name")
        names.append(EN[n[6:]] if n.startswith("$l10n_") else n)
    check(names == ["Plain white", "ProEdition", "Krone", "Farming Simulator League", "GIANTS"],
          "BOX-020 five designs in order (%s)" % names)
    check([c.get("price") for c in d8.findall("design8Configuration")] == ["0"] * 5
          and [c.get("isDefault") for c in d8.findall("design8Configuration")] == ["true", None, None, None, None],
          "BOX-020 no cost, Plain white the default")
    shown = []
    for c in d8.findall("design8Configuration"):
        shown.append(sorted(o.get("node") for o in c.findall("objectChange")
                            if o.get("visibilityActive") == "true" and o.get("visibilityInactive") == "false"))
    check(shown == [[], ["curtainLeftProEdition", "curtainRightProEdition", "doorLeftProEdition", "doorRightProEdition"],
                    ["curtainLeftDesignKrone", "curtainRightDesignKrone"],
                    ["curtainLeftDesignFSL", "curtainRightDesignFSL"],
                    ["curtainLeftDesignGIANTS", "curtainRightDesignGIANTS"]],
          "BOX-030 each design shows its print on both curtains (ProEdition also on the doors) (%s)" % shown)


def test_box_doors():
    a = anim(BOX, "boxRearDoors")
    parts = [(p.get("node"), p.get("startTime"), p.get("endTime"), p.get("startRot"), p.get("endRot"))
             for p in a.findall("part")]
    check(parts == [("rearDoorLeft", "0", "2", "0 0 0", "0 -100 0"), ("rearDoorRight", "0", "2", "0 0 0", "0 100 0")],
          "BOX-100 the rear doors swing 100 degrees each way in 2 seconds")


def test_box_curtains():
    for side in ("Left", "Right"):
        a = anim(BOX, "boxCurtain" + side)
        check(a is not None, "BOX-110 the animation boxCurtain%s exists" % side)
        parts = a.findall("part")
        check(max(float(p.get("endTime")) for p in parts) == 5.2, "BOX-110 boxCurtain%s is 5.2 s long" % side)
        closed = [p for p in parts if p.get("node") == "curtain%sClosed" % side]
        scale = [p for p in closed if p.get("endScale")]
        vis = [p for p in closed if p.get("endVisibility")]
        check(len(scale) == 1 and scale[0].get("startTime") == "0.0" and scale[0].get("endTime") == "1.2"
              and scale[0].get("endScale") == "1 1 0.0744", "BOX-120 the %s curtain shrinks to 7.44 %% in 1.2 s" % side)
        check(len(vis) == 1 and (vis[0].get("startTime"), vis[0].get("endTime"), vis[0].get("endVisibility"))
              == ("1.15", "1.2", "false"), "BOX-120 the closed %s curtain is hidden from 1.15 to 1.2 s" % side)
        col = [p for p in parts if p.get("node") == "colSide%sPivot" % side]
        check(len(col) == 1 and col[0].get("endTime") == "0.1" and abs(abs(num(col[0].get("endRot"))[2]) - 90) < 1e-9,
              "BOX-120 the %s side collision swings 90 degrees in 0.1 s" % side)
        boards = sorted({p.get("node") for p in parts if p.get("node", "").startswith("board" + side)})
        check(boards == ["board%s%02d" % (side, i) for i in range(1, 13)], "BOX-130 twelve %s side boards" % side)
        btimes = [float(p.get(k)) for p in parts if p.get("node", "").startswith("board" + side)
                  for k in ("startTime", "endTime")]
        check(min(btimes) == 1.2 and max(btimes) == 3.0, "BOX-130 the %s boards fold from 1.2 to 3.0 s" % side)
        ends = {}
        for p in parts:
            if p.get("node", "").startswith("board" + side) and p.get("endTrans"):
                ends[p.get("node")] = max(ends.get(p.get("node"), (0, None)), (float(p.get("endTime")),
                                                                                 num(p.get("endTrans"))))
        starts = sorted(min(float(p.get("startTime")) for p in parts if p.get("node") == b) for b in boards)
        check(len(set(starts)) == 12, "BOX-130 the %s boards start one after the other" % side)
        check(all(e[1][1] < 1.41 for e in ends.values()) and len(ends) == 12,
              "BOX-130 every %s board ends low on the body (below 1.41 m)" % side)
        posts = {}
        for p in parts:
            if p.get("node", "").startswith("post" + side) and p.get("endTrans"):
                posts[p.get("node")] = (p.get("startTime"), p.get("endTime"), num(p.get("endTrans"))[2])
        ptimes = [float(p.get(k)) for p in parts if p.get("node", "").startswith("post" + side)
                  for k in ("startTime", "endTime")]
        check(posts.get("post%s2" % side, (0, 0, 0))[2] == -5.05 and posts.get("post%s1" % side, (0, 0, 0))[2] == -4.91
              and min(ptimes) == 2.2 and max(ptimes) == 5.2
              and float(posts["post%s1" % side][0]) > float(posts["post%s2" % side][0]),
              "BOX-140 the %s posts tilt and slide back from 2.2 to 5.2 s: post 2 to -5.05, then post 1 to -4.91"
              % side)
        sounds = [(s.get("template"), s.get("startTime")) for s in a.findall("sound")]
        wood = sorted(float(t) for n, t in sounds if n == "palletsFillWood")
        check(("fabricCover1", "0.01") in sounds, "BOX-150 the %s curtain plays fabricCover1 when it starts" % side)
        check(len(wood) == 12 and wood[0] == 1.66 and wood[-1] == 2.98,
              "BOX-150 a palletsFillWood sound for each %s board, 1.66 to 2.98 s" % side)
        check(sum(n == "slideOpen" for n, _ in sounds) >= 2, "BOX-150 slideOpen for the %s posts" % side)
        check(not any(p.get("node") == "curtain%sOpen" % side for p in parts),
              "BOX-160 the %s curtain animation doesn't switch curtain%sOpen" % (side, side))


def test_box_loading():
    tb = BOX.find("tensionBelts/tensionBeltsConfigurations/tensionBeltsConfiguration/tensionBelts")
    belts = [(b.get("startNode"), b.get("endNode")) for b in tb.findall("tensionBelt")]
    check(belts == [("beltStart%02d" % i, "beltStart%02dEnd" % i) for i in range(1, 10)], "BOX-200 nine tension belts")
    check(tb.get("jointNode") == "fh16_main_component1" and tb.get("activationTrigger") == "beltActivationTrigger"
          and tb.get("defaultHeight") == "2.2", "BOX-200 on the main component, trigger beltActivationTrigger, 2.2 m")
    names = by_name(BOX_I3D)
    par = parents(BOX_I3D)
    cols = par[names["colFloor"]]
    check([c.get("name") for c in cols] == ["colFloor", "colFrontWall", "colRoof", "colSideLeftPivot",
                                            "colSideRightPivot"]
          and [c.get("name") for c in names["colSideLeftPivot"]] == ["colSideLeft"]
          and [c.get("name") for c in names["colSideRightPivot"]] == ["colSideRight"],
          "BOX-210 collisions floor, front wall, roof and each side on its own pivot")
    check(all(n.get("compoundChild") == "true" for n in (names["colFloor"], names["colFrontWall"], names["colRoof"],
                                                         names["colSideLeft"], names["colSideRight"])),
          "BOX-210 the body collisions are part of the truck's compound")
    turned = {p.get("node") for side in ("Left", "Right") for p in anim(BOX, "boxCurtain" + side).findall("part")}
    check({"colSideLeftPivot", "colSideRightPivot"} <= turned, "BOX-210 the curtain animations turn the side pivots")


def test_box_curtain_models():
    names = by_name(BOX_I3D)
    mats = {m.get("materialId"): m.get("name") for m in BOX_I3D.iter("Material")}
    for side in ("Left", "Right"):
        closed = names["curtain%sClosed" % side]
        kids = {n.get("name") for n in closed.iter()}
        want = {"curtain%s%s" % (side, s) for s in ("Cloth", "InnerLining", "ProEdition", "DesignKrone", "DesignFSL",
                                                     "DesignGIANTS", "Band", "Straps", "Buckles")}
        check(want <= kids, "BOX-300 the closed %s curtain holds the nine surfaces (%s)" % (side, sorted(want - kids)))
        op = names["curtain%sOpen" % side]
        check(op.get("visibility") == "false" and [c.get("name") for c in op]
              == ["curtain%sGathered" % side, "curtain%sGatheredStraps" % side],
              "BOX-300 the %s open pivot is hidden and holds the old gathered meshes" % side)
        inner = names["curtain%sInnerLining" % side]
        check(mats.get(inner.get("materialIds")) == "boxTruckWhiteInnerLining",
              "BOX-310 the %s inner lining uses boxTruckWhiteInnerLining" % side)
    groups = list(GATHERED.find("Scene"))
    check(sorted(g.get("name") for g in groups) == sorted("gathered%s%d" % (s, i) for s in ("Left", "Right")
                                                          for i in (1, 2, 3)),
          "BOX-320 six groups, three gathered shapes per side")
    for g in groups:
        check(sorted(c.get("name") for c in g) == sorted(["cloth", "curtainBand", "curtainStraps", "curtainBuckles",
                                                          "whiteInnerLining", "ProEdition", "Krone", "FSL", "GIANTS"]),
              "BOX-320 %s has the nine meshes" % g.get("name"))
    check(GATHERED.find("Shapes").get("externalShapesFile") == "gatheredCurtains.i3d.shapes"
          and os.path.getsize(path("gatheredCurtains.i3d.shapes")) > 0, "BOX-320 its meshes are in the .shapes file")
    files = {f.get("fileId"): f.get("filename") for f in GATHERED.iter("File")}
    gm = {m.get("materialId"): m for m in GATHERED.iter("Material")}
    check(len(gm) >= 5 and all(files.get(m.get("customShaderId")) == "shaders/curtainShapeShader.xml"
                               for m in gm.values()), "BOX-330 every material uses shaders/curtainShapeShader.xml")
    for g in groups:
        inner = [c for c in g if c.get("name") == "whiteInnerLining"][0]
        m = gm[inner.get("materialIds")]
        tex = m.find("Texture")
        color = m.find("CustomParameter[@name='colorScale']")
        check(tex is not None and files.get(tex.get("fileId")) == "$data/shared/white_diffuse.png"
              and (color is None or color.get("value") == "1 1 1"),
              "BOX-330 the inner lining of %s is the game's white, untinted" % g.get("name"))


def test_shader():
    s = read("shaders/curtainShapeShader.xml")
    m = re.search(r'<Parameter name="curtainShape"[^>]*>', s)
    check(m is not None and 'type="float4"' in m.group(0), "BOX-340 the shader has the float4 parameter curtainShape")
    lerps = re.findall(r"lerp\(In\.position\.xyz, float3\(convertDefaultTexCoords\(In, object, In\.texCoords2\.xy\), "
                       r"convertDefaultTexCoords\(In, object, In\.texCoords3\.xy\)\.x\), object\.curtainShape\.(\w)\)", s)
    check(sorted(lerps) == ["x", "y"],
          "BOX-340 positions move from closed to the gathered position in texCoords2/3 by curtainShape.x (now) and .y "
          "(previous frame) (%s)" % lerps)


# ----------------------------------------------------------------------------------------------------------- FLAT
def test_flat_body():
    check(FLAT.get("type") == "flatbedPro" and FLAT.findtext("base/filename") == "flatbedTruck.i3d",
          "FLAT-010 the Flatbed is a flatbedPro from flatbedTruck.i3d")
    files = [f.get("filename") for f in FLAT_I3D.iter("File")]
    check("flatbedDeckWeathered_diffuse.dds" in files and "flatbedDeckWeathered_normal.dds" in files,
          "FLAT-010 the i3d loads the weathered deck textures")


def test_flat_sides():
    fc = FLAT.find("foldable/foldingConfigurations")
    confs = fc.findall("foldingConfiguration")
    check(fc.get("title") == "$l10n_configuration_flatbedSides" and EN["configuration_flatbedSides"] == "Body sides",
          "FLAT-100 the configuration 'Body sides'")
    check([(EN[c.get("name")[6:]], c.get("saveId"), c.get("price"), c.get("isDefault")) for c in confs]
          == [("Side walls", "boards", "0", "true"), ("Sliding stakes", "stakes", "0", None)],
          "FLAT-100 'Side walls' (default, boards) and 'Sliding stakes' (stakes), no cost")
    for c in confs:
        fp = c.find("foldingParts")
        check(fp.get("foldInputButton") == "IMPLEMENT_EXTRA2" and fp.get("startAnimTime") == "0"
              and fp.get("allowUnfoldingByAI") == "false",
              "FLAT-110 %s: X through the game's folding, starts closed, no AI unfolding" % c.get("saveId"))
    boards, stakes = confs
    fpb = boards.find("foldingParts")
    check([p.get("animationName") for p in fpb.findall("foldingPart")] == ["flatbedBoards"]
          and EN[fpb.get("posDirectionText")[6:]] == "Lower side walls"
          and EN[fpb.get("negDirectionText")[6:]] == "Raise side walls",
          "FLAT-120 side walls: flatbedBoards, 'Lower side walls' / 'Raise side walls'")
    a = anim(FLAT, "flatbedBoards")
    rows = {p.get("node"): (p.get("startTime"), p.get("endTime"), p.get("endRot")) for p in a.findall("part")}
    want = {"flatbedBoard%s%d" % (s, i): ("0", "1.5", "0 0 %s" % ("180" if s == "Left" else "-180"))
            for s in ("Left", "Right") for i in (1, 2, 3)}
    want["flatbedTailgate"] = ("0", "1.2", "-180 0 0")
    check(rows == want, "FLAT-120 three boards a side swing 180 degrees in 1.5 s, the tailgate 180 in 1.2 s (%s)" % rows)
    fps = stakes.find("foldingParts")
    check([p.get("animationName") for p in fps.findall("foldingPart")] == ["additionalForks"]
          and EN[fps.get("posDirectionText")[6:]] == "Gather stakes"
          and EN[fps.get("negDirectionText")[6:]] == "Spread stakes",
          "FLAT-130 stakes: additionalForks, 'Gather stakes' / 'Spread stakes'")
    check(fps.get("turnOnFoldMinLimit") == "0.9" and fps.get("turnOnFoldMaxLimit") == "1",
          "FLAT-130 the stakes count as on only when fully gathered (0.9 to 1)")
    a = anim(FLAT, "additionalForks")
    moves = {}
    for p in a.findall("part"):
        s, e = num(p.get("startTrans")), num(p.get("endTrans"))
        moves[p.get("node")] = (p.get("startTime"), p.get("endTime"), round(e[2] - s[2], 4), s[0] == e[0], s[1] == e[1])
    want = {"flatbedStake%s%d" % (s, i): ("0", "0.7", 1.13, True, True) for s in ("Left", "Right") for i in (1, 3, 5)}
    check(moves == want, "FLAT-130 stakes 1, 3 and 5 on each side slide 1.13 m forward in 0.7 s (%s)" % moves)
    names = by_name(FLAT_I3D)
    pos = {n.get("name"): num(n.get("translation", "0 0 0"))[2] for n in names["OPTION_STAKES"]}
    gaps = [round(pos["flatbedStakeLeft%d" % (i + 1)] - (pos["flatbedStakeLeft%d" % i] + 1.13), 3) for i in (1, 3, 5)]
    check(all(0 < g < 0.5 for g in gaps), "FLAT-130 the moved stakes end next to stakes 2, 4 and 6 (gaps %s)" % gaps)


def test_flat_option_parts():
    confs = FLAT.findall("foldable/foldingConfigurations/foldingConfiguration")
    for c, own in zip(confs, ("boards", "stakes")):
        vis = {o.get("node"): o.get("visibilityActive") for o in c.findall("objectChange") if o.get("visibilityActive")}
        check(vis == {"OPTION_BOARDS": "true" if own == "boards" else "false",
                      "OPTION_STAKES": "true" if own == "stakes" else "false"},
              "FLAT-140 %s shows only its own parts" % own)
        on = sorted(o.get("node") for o in c.findall("objectChange") if o.get("compoundChildActive") == "true")
        off = sorted(o.get("node") for o in c.findall("objectChange") if o.get("compoundChildActive") == "false")
        if own == "boards":
            want = sorted(["flatbedColBoard%s%d" % (s, i) for s in ("Left", "Right") for i in (1, 2, 3)]
                          + ["flatbedColPost%s%d" % (s, i) for s in ("Left", "Right") for i in (1, 2, 3, 4)]
                          + ["flatbedColTailgate"])
        else:
            want = sorted("flatbedColStake%s%d" % (s, i) for s in ("Left", "Right") for i in range(1, 7))
        check(on == want, "FLAT-140 %s turns on only its own collisions (%s)" % (own, on))
        check(len(on) + len(off) == 27 and not set(on) & set(off), "FLAT-140 %s turns the other option's off" % own)


def test_flat_loading():
    tb = FLAT.find("tensionBelts/tensionBeltsConfigurations/tensionBeltsConfiguration/tensionBelts")
    belts = [(b.get("startNode"), b.get("endNode")) for b in tb.findall("tensionBelt")]
    check(belts == [("flatbedBeltStart%02d" % i, "flatbedBeltEnd%02d" % i) for i in range(1, 10)],
          "FLAT-200 nine tension belts")
    check(tb.get("jointNode") == "fh16_main_component1" and tb.get("activationTrigger") == "flatbedBeltTrigger"
          and tb.get("defaultHeight") == "2.2", "FLAT-200 on the main component, trigger flatbedBeltTrigger, 2.2 m")
    names = by_name(FLAT_I3D)
    zs = [num(names[n].get("translation"))[2] for n in ("Structural deck", "flatbedColFloor", "flatbedBeltTrigger")]
    lua = read("scripts/FlatbedBody.lua")
    m = re.search(r"area\.offset[^=]*=\s*\{0,\s*([\d.]+),\s*(-?[\d.]+)\}", lua)
    check(zs == [-1.925] * 3 and m is not None and float(m.group(2)) == -1.925,
          "FLAT-210 the deck, its floor collision and the belt trigger are centered at z -1.925 like the loading area")


def test_flat_rear_positions():
    def moved(veh):
        out = []
        for wc in veh.findall("wheels/wheelConfigurations/wheelConfiguration"):
            out.append({o.get("node"): o.get("translationActive") for o in wc.findall("objectChange")
                        if o.get("node") in ("backlights", "licensePlateBack")})
        return out
    check(moved(BOX) == [{"backlights": "0 0 -2.702", "licensePlateBack": "0.925 0.909 -4.113"}],
          "FLAT-310 the Box Truck's back lights at z -2.702, its plate at 0.925 0.909 -4.113")
    flat = moved(FLAT)
    check(len(flat) == 11 and all(m == {"backlights": "0 0 -3.994", "licensePlateBack": "0 0.985 -5.405"} for m in flat),
          "FLAT-310 on the Flatbed, in every wheel configuration, back lights at z -3.994 and the plate centered at "
          "0 0.985 -5.405")


def test_flat_lights():
    l = FLAT.find("lights")
    maps = {m.get("id"): m.get("node") for m in FLAT.iter("i3dMapping")}
    names = {k: resolve(FLAT_I3D, v).get("name") for k, v in maps.items() if k.startswith("flatbedLamp")}
    check(sorted(names) == ["flatbedLamp%02d" % i for i in range(1, 14)], "FLAT-300 13 lamps flatbedLamp01 to 13")
    check(all(names["flatbedLamp%02d" % i].startswith("Amber side marker") for i in range(1, 9))
          and names["flatbedLamp09"] == "flatbedReverseLens"
          and names["flatbedLamp10"].startswith("Rear lamp amber") and names["flatbedLamp11"].startswith("Rear lamp amber")
          and names["flatbedLamp12"].startswith("Rear lamp red") and names["flatbedLamp13"].startswith("Rear lamp red"),
          "FLAT-300 the lamps are 8 side markers, the reverse lens, 2 amber and 2 red rear lamps (%s)" % names)
    check([d.get("node") for d in l.findall("defaultLights/defaultLight")]
          == ["flatbedLamp%02d" % i for i in range(1, 9)] + ["flatbedLamp12", "flatbedLamp13"],
          "FLAT-300 the side markers and the red rear lamps light with the lights")
    check([d.get("node") for d in l.findall("brakeLights/brakeLight")] == ["flatbedLamp12", "flatbedLamp13"],
          "FLAT-300 the red rear lamps are the brake lights")
    check([(d.tag, d.get("node")) for d in l.find("turnLights")] == [("turnLightLeft", "flatbedLamp10"),
                                                                   ("turnLightRight", "flatbedLamp11")],
          "FLAT-300 the amber rear lamps are the turn lights")
    check([d.get("node") for d in l.findall("reverseLights/reverseLight")] == ["flatbedLamp09"],
          "FLAT-300 lamp 09 is the reverse light")


OFFROAD = [("OffRoad HCS 445/65 R22.5", "CONTINENTAL", "4000", "continental/offRoadHCS/445_65R22_5"),
           ("AC 70G 445/65 R22.5", "MITAS", "4000", "mitas/AC70G/445_65R22_5"),
           ("AR-01 445/65 R22.5", "MITAS", "4000", "mitas/AR01/445_65R22_5"),
           ("Twin Radial 500/60 R22.5", "TRELLEBORG", "6000", "trelleborg/TwinRadial/500_60R22_5"),
           ("T404 500/60 R22.5", "TRELLEBORG", "6000", "trelleborg/T404/500_60R22_5"),
           ("T421 500/60 R22.5", "TRELLEBORG", "6000", "trelleborg/T421/500_60R22_5"),
           ("Ridemax FL 693 M 500/60 R22.5", "BKT", "6000", "bkt/ridemaxFL693M/500_60R22_5"),
           ("CargoXBib 500/60 R22.5", "MICHELIN", "6000", "michelin/cargoXBib/500_60R22_5"),
           ("CargoXBib HD 500/60 R22.5", "MICHELIN", "6000", "michelin/cargoXBibHD/500_60R22_5"),
           ("Flotation 328 500/60 R22.5", "ALLIANCE", "6000", "alliance/flotation328/500_60R22_5")]


def test_flat_tires():
    confs = FLAT.findall("wheels/wheelConfigurations/wheelConfiguration")
    check(len(confs) == 11 and confs[0].get("name") == "8×4 Tag", "FLAT-400 the standard 8x4 Tag plus ten options")
    got = [(c.get("name"), c.get("brand"), c.get("price")) for c in confs[1:]]
    check(got == [(n, b, p) for n, b, p, _ in OFFROAD], "FLAT-400 the ten off-road options, brands and prices (%s)" % got)
    stock = confs[0]
    stock_wheels = stock.findall("wheels/wheel")
    for c, (_, _, _, tire) in zip(confs[1:], OFFROAD):
        wheels = c.findall("wheels/wheel")
        check(len(wheels) == 8 and all(w.get("filename") == "$data/shared/wheels/tires/%s.xml" % tire for w in wheels),
              "FLAT-410 %s on all eight wheels" % c.get("name"))
        driven = wheels[2:6]
        check(all(w.find("additionalWheel") is None and w.get("configId") is None
                  and w.find("innerRim") is not None
                  and w.find("innerRim").get("filename") == "$data/shared/wheels/hubs/hubTrucks.i3d"
                  and w.find("physics").get("xOffset") == "0.1525" for w in driven),
              "FLAT-410 %s: singles on the driven axles, truck hub, x offset 0.1525" % c.get("name"))
        check(all(s.find("physics").get("xOffset") == "-0.03" for s in stock_wheels[2:6]),
              "FLAT-410 the standard twins sit at x offset -0.03")
        same_rest = all({k: v for k, v in a.find("physics").attrib.items() if k != "xOffset"}
                        == {k: v for k, v in b.find("physics").attrib.items() if k != "xOffset"}
                        for a, b in zip(stock_wheels, wheels))
        same_conf = [canon(x) for x in stock if x.tag != "wheels"] == [canon(x) for x in c if x.tag != "wheels"]
        same_front = all([canon(x) for x in a] == [canon(x) for x in b] and
                         {k: v for k, v in a.attrib.items() if k != "filename"}
                         == {k: v for k, v in b.attrib.items() if k != "filename"}
                         for a, b in zip(stock_wheels[:2] + stock_wheels[6:], wheels[:2] + wheels[6:]))
        check(same_rest and same_conf and same_front,
              "FLAT-410 %s keeps the chassis changes, mass, suspension and steering of the standard" % c.get("name"))


def main():
    return run_tests(globals(), "test_data")


if __name__ == "__main__":
    sys.exit(main())
