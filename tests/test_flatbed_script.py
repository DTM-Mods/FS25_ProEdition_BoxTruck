"""Offline tests of scripts/FlatbedBody.lua (docs/specs/flatbed.md FLAT-020/030 and the Flatbed's part of
docs/specs/ual.md, with the pickup zones of both trucks): the mod's real scripts run in Lua 5.1 (lupa) with engine
stubs (tests/harness.py).
Usage: python tests/test_flatbed_script.py        exit code 0 = all passed"""
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import check, lua_list, new_lua, read, run_tests, MOD_NAME  # noqa: E402

PRELUDE = r'''
function newUal(opts)
    opts = opts or {}
    return {ALL = opts.all, VEHICLE_CONFIGURATIONS = {},
        OPTIONS_DEFAULTS = {{id = "isCurtainTrailer", default = false}, {id = "enableSideLoading", default = false},
            {id = "autoCollectionMode", default = true}, {default = 5}},
        LOADING_AREA_DEFAULTS = {{id = "width", default = 1}, {id = "length", default = 1}, {id = "height", default = 1},
            {id = "offset", default = {0, 0, 0}}, {id = "noLoadingIfFolded", default = true}}}
end
function flatbed(ual, file)
    return {configFileName = file, specializations = {{}, ual},
        specializationNames = {"FS25_BoxTruck_ProEdition.flatbedBody", "FS25_UAL.universalAutoload"}}
end
SCALES, TRANS = {}, {}
function setScale(n, x, y, z) SCALES[n] = {x, y, z} end
function getScale(n) local s = SCALES[n] or {1, 1, 1}; return s[1], s[2], s[3] end
function setTranslation(n, x, y, z) TRANS[n] = {x, y, z} end
function truckWithTriggers(specKey, extended)
    local t = {spec_universalAutoload = {loadVolume = {width = 2.44, length = 6.7, height = 2.2},
        extendPickupRange = extended,
        triggers = {leftPickupTrigger = {node = "L" .. tostring(specKey)}, rightPickupTrigger = {node = "R" .. tostring(specKey)},
            rearTrigger = {node = "B" .. tostring(specKey)}}}}
    if specKey ~= nil then t[specKey] = {} end
    return t
end
'''


def lua_state():
    lua = new_lua()
    lua.execute(PRELUDE)
    return lua


def test_specialization():
    lua = lua_state()
    g = lua.globals()
    check(g.FlatbedBody.prerequisitesPresent(lua.table_from([])) is True, "FLAT-020 the prerequisites are always met")
    vt = lua.eval("newVehicleType()")
    g.FlatbedBody.registerEventListeners(vt)
    check(lua_list(vt.listeners) == ["onPreLoad"], "FLAT-020 it listens only to onPreLoad")
    for name in ("registerFunctions", "registerOverwrittenFunctions", "onRegisterActionEvents", "onLoad", "onReadStream",
                 "onWriteStream", "saveToXMLFile", "setFlatbedTailgate"):
        check(g.FlatbedBody[name] is None, "FLAT-020 FlatbedBody has no %s" % name)
    check(g.EVENT_CLASSES.FlatbedTailgateEvent is None and g.FlatbedTailgateEvent is None,
          "FLAT-020 no event class of its own")
    code = "\n".join(line.split("--")[0] for line in read("scripts/FlatbedBody.lua").splitlines())
    for word in ("addActionEvent", "InputAction", "InitEventClass", "streamWrite", "broadcastEvent"):
        check(word not in code, "FLAT-020 the script has no %s (no keys or events)" % word)


def test_legacy_save_key():
    lua = lua_state()
    g = lua.globals()
    lua.execute("SCHEMA = {}")
    g.FlatbedBody.initSpecialization()
    got = [(e.type, e.path, e.default) for e in lua_list(g.SCHEMA)]
    check(got == [("BOOL", "vehicles.vehicle(?).%s.flatbedBody#tailgateOpen" % MOD_NAME, False)],
          "FLAT-030 the 1.4.0.0 savegame key tailgateOpen is registered, default false (%s)" % got)
    check(not re.search(r"getValue|setValue", read("scripts/FlatbedBody.lua")), "FLAT-030 the value is not used")


def test_ual_flatbed_entry():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local ual = newUal({all = "ALLX"})
        ual.VEHICLE_CONFIGURATIONS["FS25_BoxTruck_ProEdition/flatbedTruck.xml"] = {old = {loadArea = {{width = 2.38}}}}
        FlatbedBody.onPreLoad(flatbed(ual, "C:/mods/FS25_BoxTruck_ProEdition/flatbedTruck.xml"), nil)
        local out = {entry = ual.VEHICLE_CONFIGURATIONS["FS25_BoxTruck_ProEdition/flatbedTruck.xml"]}
        local u2 = newUal(); FlatbedBody.onPreLoad(flatbed(u2, "E:/x/flatbedTruck.xml"), nil)
        out.outside = u2.VEHICLE_CONFIGURATIONS["E:/x/flatbedTruck.xml"]
        local u3 = newUal(); FlatbedBody.onPreLoad(flatbed(u3, nil), nil)
        local n = 0; for _ in pairs(u3.VEHICLE_CONFIGURATIONS) do n = n + 1 end
        out.noPath = n
        local u4 = newUal(); u4.OPTIONS_DEFAULTS = nil; FlatbedBody.onPreLoad(flatbed(u4, "C:/mods/a.xml"), nil)
        local n4 = 0; for _ in pairs(u4.VEHICLE_CONFIGURATIONS) do n4 = n4 + 1 end
        local u5 = newUal(); u5.LOADING_AREA_DEFAULTS = nil; FlatbedBody.onPreLoad(flatbed(u5, "C:/mods/a.xml"), nil)
        local n5 = 0; for _ in pairs(u5.VEHICLE_CONFIGURATIONS) do n5 = n5 + 1 end
        out.partial = n4 + n5
        local okNone = pcall(function() FlatbedBody.onPreLoad({configFileName = "C:/mods/a.xml"}, nil) end)
        local plain = {configFileName = "C:/mods/a.xml", specializations = {{}}, specializationNames = {"x.flatbedBody"}}
        out.none = okNone and FlatbedBody.getUal(plain) == nil
        return out end)()''')
    entry = r.entry
    check(entry is not None and list(entry.keys()) == ["ALLX"],
          "UAL-020 the Flatbed's entry replaces the old one, for all configurations")
    cfg = entry["ALLX"]
    check(cfg.selectedConfigs == "ALLX", "UAL-020 selectedConfigs is Universal Autoload's ALL")
    check(r.outside is not None and list(r.outside.keys()) == ["ALL"],
          "UAL-010 a path outside the mods folder is used as it is; UAL-020 'ALL' by default")
    check(r.noPath == 0, "UAL-010 a Flatbed without a path gets no entry")
    check(r.partial == 0, "UAL-002 the Flatbed needs OPTIONS_DEFAULTS and LOADING_AREA_DEFAULTS")
    check(r.none is True, "UAL-001 a Flatbed without Universal Autoload is left alone")
    check(cfg.isCurtainTrailer is False and cfg.enableSideLoading is False and cfg.autoCollectionMode is True,
          "UAL-030 the Flatbed keeps every option at Universal Autoload's default")
    a = lua_list(cfg.loadArea)
    check(len(a) == 1 and a[0].width == 2.44 and a[0].length == 6.70 and a[0].height == 2.20,
          "UAL-050 the Flatbed's loading area is 2.44 x 6.70 x 2.20 m")
    check(lua_list(a[0].offset) == [0, 1.625, -1.925], "UAL-050 the Flatbed's loading area offset is 0 1.625 -1.925")
    check(a[0].noLoadingIfFolded is True, "UAL-050 every other area value is Universal Autoload's default")


def test_pickup_hook():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local ual = newUal(); local calls = 0
        local orig = function(vehicle, a, b) calls = calls + 1; ORIG_ARGS = {a, b}; return "origResult" end
        ual.updateLoadingTriggers = orig
        FlatbedBody.onPreLoad(flatbed(ual, "C:/mods/FS25_BoxTruck_ProEdition/flatbedTruck.xml"), nil)
        local hooked = ual.updateLoadingTriggers
        FlatbedBody.onPreLoad(flatbed(ual, "C:/mods/FS25_BoxTruck_ProEdition/flatbedTruck.xml"), nil)
        FlatbedBody.hookPickupZones(ual)
        local out = {wrapped = hooked ~= orig, once = ual.updateLoadingTriggers == hooked}
        local other = truckWithTriggers(nil)
        out.result = ual.updateLoadingTriggers(other, "x", "y"); out.calls = calls; out.args = ORIG_ARGS
        local noFn = newUal(); noFn.updateLoadingTriggers = "not a function"
        FlatbedBody.hookPickupZones(noFn)
        out.noFn = noFn.updateLoadingTriggers == "not a function" and noFn.flatbedProPickupHooked == nil
        out.otherUntouched = other.spec_universalAutoload.triggers.leftPickupTrigger.sizeX == nil and SCALES["Lnil"] == nil
        return out end)()''')
    check(r.wrapped is True and r.once is True, "UAL-200 updateLoadingTriggers is wrapped once")
    check(r.result == "origResult" and r.calls == 1 and lua_list(r.args) == ["x", "y"],
          "UAL-200 the original runs first with its arguments and its result is returned")
    check(r.noFn is True, "UAL-200 nothing is wrapped when updateLoadingTriggers isn't a function")
    check(r.otherUntouched is True, "UAL-230 other vehicles' pickup zones stay as Universal Autoload made them")


def zones(lua, spec_key, extended=False, delta=None):
    return lua.eval(r'''(function(specKey, extended, delta)
        SCALES, TRANS = {}, {}
        local ual = newUal(); ual.updateLoadingTriggers = function() return true end; ual.TRIGGER_DELTA = delta
        FlatbedBody.hookPickupZones(ual)
        local t = truckWithTriggers(specKey, extended)
        ual.updateLoadingTriggers(t)
        local tr = t.spec_universalAutoload.triggers
        local L, R = tr.leftPickupTrigger, tr.rightPickupTrigger
        return {L = L, R = R, B = tr.rearTrigger, sL = SCALES[L.node], sR = SCALES[R.node], tL = TRANS[L.node],
            tR = TRANS[R.node]} end)''')(spec_key, extended, delta)


def test_pickup_sizes():
    lua = lua_state()
    for key, label in (("spec_%s.flatbedBody" % MOD_NAME, "Flatbed"), ("spec_%s.boxTruckBody" % MOD_NAME, "Box Truck")):
        z = zones(lua, key)
        L, R = z.L, z.R
        width = 1.66 * 2.44
        tx = 1.1 * (width + 2.44) / 2
        check(abs(L.sizeZ - 14.62) < 1e-9 and abs(R.sizeZ - 14.62) < 1e-9,
              "UAL-210 %s: the side pickup zones are 14.62 m long" % label)
        check(abs(L.sizeY - 7.5) < 1e-9 and abs(L.sizeX - width) < 1e-9,
              "UAL-210 %s: 7.5 m high and 1.66 x 2.44 m wide" % label)
        check(abs(z.tL[1] - tx) < 1e-9 and abs(z.tR[1] + tx) < 1e-9 and z.tL[2] == 0 and z.tL[3] == 0
              and z.tR[3] == 0, "UAL-210 %s: left at +1.1 x (width + 2.44) / 2, right at minus that, centered" % label)
        check([abs(z.sL[1] - (width - 0.2)) < 1e-9, abs(z.sL[2] - 7.3) < 1e-9, abs(z.sL[3] - 14.42) < 1e-9]
              == [True, True, True], "UAL-220 %s: the node is scaled to the size minus 2 x 0.1" % label)
        check(abs(L.width - width / z.sL[1]) < 1e-9 and abs(L.height - 7.5 / z.sL[2]) < 1e-9
              and abs(L.length - 14.62 / z.sL[3]) < 1e-9, "UAL-220 %s: size per scale unit recorded" % label)
        check(lua_list(L.offset) == [z.tL[1], 0, 0] and lua_list(R.offset) == [z.tR[1], 0, 0],
              "UAL-220 %s: the offsets are recorded" % label)
        check(z.B.sizeX is None, "UAL-210 %s: only the side zones change, not the rear trigger" % label)
    z = zones(lua, "spec_%s.flatbedBody" % MOD_NAME, True, 0.25)
    check(abs(z.L.sizeX - 3 * 2.44) < 1e-9, "UAL-210 3 x 2.44 m wide when the pickup range is extended")
    check(abs(z.sL[1] - (3 * 2.44 - 0.5)) < 1e-9, "UAL-220 Universal Autoload's own TRIGGER_DELTA is used")
    z = zones(lua, "spec_other.thing")
    check(z.L.sizeX is None and z.sL is None, "UAL-230 a vehicle of another mod keeps its pickup zones")
    r = lua.eval(r'''(function(key)
        SCALES, TRANS = {}, {}
        local ual = newUal(); ual.updateLoadingTriggers = function() return "r" end
        FlatbedBody.hookPickupZones(ual)
        local out = {}
        -- our truck before Universal Autoload has measured its load volume: zones untouched
        local t = truckWithTriggers(key); t.spec_universalAutoload.loadVolume = nil
        out.noVolume = {ual.updateLoadingTriggers(t), t.spec_universalAutoload.triggers.leftPickupTrigger.sizeX == nil
            and SCALES[t.spec_universalAutoload.triggers.leftPickupTrigger.node] == nil}
        -- without triggers: nothing to resize, no error
        local u = truckWithTriggers(key); u.spec_universalAutoload.triggers = nil
        out.noTriggers = {pcall(function() return ual.updateLoadingTriggers(u) end)}
        -- a side trigger without a node, the other one missing: left out, no error
        local w = truckWithTriggers(key)
        w.spec_universalAutoload.triggers.leftPickupTrigger.node = nil
        w.spec_universalAutoload.triggers.rightPickupTrigger = nil
        local ok = pcall(function() ual.updateLoadingTriggers(w) end)
        out.noNode = {ok, w.spec_universalAutoload.triggers.leftPickupTrigger.sizeX == nil}
        return out end)''')("spec_%s.flatbedBody" % MOD_NAME)
    check(lua_list(r.noVolume) == ["r", True],
          "UAL-210 our truck without a load volume keeps its pickup zones (%s)" % lua_list(r.noVolume))
    check(lua_list(r.noTriggers) == [True, "r"], "UAL-210 our truck without pickup triggers: nothing changes")
    check(lua_list(r.noNode) == [True, True],
          "UAL-220 a side trigger that is missing or has no node is left out (%s)" % lua_list(r.noNode))


def main():
    return run_tests(globals(), "test_flatbed_script")


if __name__ == "__main__":
    sys.exit(main())
