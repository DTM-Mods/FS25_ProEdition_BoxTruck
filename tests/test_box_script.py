"""Offline tests of scripts/BoxTruckBody.lua (docs/specs/body.md, and the Box Truck's part of docs/specs/ual.md):
the mod's real scripts run in Lua 5.1 (lupa) with stubs for the engine (tests/harness.py). The truck's curtain nodes
and the gathered curtain asset are built from the real boxTruck.i3d and gatheredCurtains.i3d.
Usage: python tests/test_box_script.py        exit code 0 = all passed"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import check, lua_list, new_lua, run_tests, MOD_NAME  # noqa: E402

VEHICLE = r'''
DURATIONS = {boxRearDoors = 2000, boxCurtainLeft = 5200, boxCurtainRight = 5200}
PLAYS = {}
SEQ = {}
function basePlay(self, name, speed, animTime, noEventSend, allowSounds)
    table.insert(PLAYS, {name = name, speed = speed, time = animTime, noEventSend = noEventSend, sounds = allowSounds})
    table.insert(SEQ, "play " .. name)
    self.playing[name] = true
    self.spec_animatedVehicle.animations[name].currentSpeed = speed
    return "superResult"
end
BROADCASTS = {}
g_server = {broadcastEvent = function(self, event, sendLocal, ignoreConnection, ghostObject)
    table.insert(BROADCASTS, {event = event, sendLocal = sendLocal, ignore = ignoreConnection, ghost = ghostObject})
    table.insert(SEQ, "broadcast")
end}
function newTruck(opts)
    opts = opts or {}
    local v = {isServer = opts.server ~= false, isClient = opts.client ~= false,
        configurations = {design8 = opts.design}, i3dMappings = {}, xmlFile = "boxTruck.xml",
        spec_animatedVehicle = {animations = {}}, times = {}, playing = {}, setTimes = {}, raised = 0,
        configFileName = opts.configFileName, events = {}, cleared = 0, nextEventId = 100}
    v[BoxTruckBody.SPEC_TABLE_NAME] = {}
    for name, _ in pairs(DURATIONS) do
        if not (opts.missing and opts.missing[name]) then
            v.spec_animatedVehicle.animations[name] = {currentSpeed = 0}
        end
    end
    function v:getAnimationExists(n) return self.spec_animatedVehicle.animations[n] ~= nil end
    function v:getAnimationTime(n) return self.times[n] or 0 end
    function v:getAnimationDuration(n) return DURATIONS[n] end
    function v:getIsAnimationPlaying(n) return self.playing[n] or false end
    function v:setAnimationTime(n, t, update, send)
        table.insert(self.setTimes, {n, t, update, send}); self.times[n] = t; self.playing[n] = false
    end
    function v:playAnimation(name, speed, animTime, noEventSend, allowSounds)
        return BoxTruckBody.playAnimation(self, basePlay, name, speed, animTime, noEventSend, allowSounds)
    end
    function v:raiseActive() self.raised = self.raised + 1 end
    function v:clearActionEventsTable(t) self.cleared = self.cleared + 1; self.events = {} end
    function v:addActionEvent(t, action, target, cb, up, down, always, startActive, state)
        self.nextEventId = self.nextEventId + 1
        table.insert(self.events, {action = action, target = target, cb = cb, up = up, down = down,
            always = always, active = startActive, state = state, id = self.nextEventId})
        return true, self.nextEventId
    end
    for name, spec in pairs(CURTAIN_SPECS) do
        local n = buildTree(spec)
        v.i3dMappings[name] = {nodeId = n}
    end
    if opts.dropMapping ~= nil then v.i3dMappings[opts.dropMapping] = nil end
    BoxTruckBody.onLoad(v, nil)
    return v
end
function spec(v) return v[BoxTruckBody.SPEC_TABLE_NAME] end
function moving(v, name, speed, t) v.times[name] = t or v.times[name] or 0; v.playing[name] = true
    v.spec_animatedVehicle.animations[name].currentSpeed = speed end
function standing(v, name, t) v.times[name] = t; v.playing[name] = false end
function eventFor(v, action) for _, e in ipairs(v.events) do if e.action == action then return e end end end
function press(v, action) local e = eventFor(v, action); e.cb(v, action, 1, e.state, false) end
function visibleVariants(v, side)
    local out = {}
    for i, n in ipairs(spec(v).gatheredNodes[side]) do if n.visible then table.insert(out, i) end end
    return out
end
'''


def lua_state():
    lua = new_lua()
    lua.execute(VEHICLE)
    return lua


def test_specialization():
    lua = lua_state()
    g = lua.globals()
    check(g.BoxTruckBody.prerequisitesPresent(lua.table_from([g.AnimatedVehicle])) is True
          and g.BoxTruckBody.prerequisitesPresent(lua.table_from([])) is False,
          "BODY-001 the prerequisites are met only with AnimatedVehicle")
    vt = lua.eval("newVehicleType()")
    g.BoxTruckBody.registerEventListeners(vt)
    g.BoxTruckBody.registerOverwrittenFunctions(vt)
    check(sorted(lua_list(vt.listeners)) == sorted(["onPreLoad", "onLoad", "onPostLoad", "onReadStream",
                                                    "onWriteStream", "onRegisterActionEvents", "onUpdate", "onDelete"]),
          "BODY-002 the eight event listeners: %s" % lua_list(vt.listeners))
    check(list(vt.overwritten.keys()) == ["playAnimation"], "BODY-002 it overwrites playAnimation only")
    v = lua.eval("newTruck()")
    parts = [p.anim for p in lua_list(v[g.BoxTruckBody.SPEC_TABLE_NAME].parts)]
    check(parts == ["boxRearDoors", "boxCurtainLeft", "boxCurtainRight"],
          "BODY-003 three parts in order: rear doors, left curtain, right curtain")
    check([p.key for p in lua_list(v[g.BoxTruckBody.SPEC_TABLE_NAME].parts)] == ["rearDoors", "curtainLeft",
                                                                                  "curtainRight"],
          "BODY-003 the parts' savegame keys")
    lua.execute("LOG = {}")
    v = lua.eval("newTruck({missing = {boxCurtainRight = true}})")
    parts = [p.anim for p in lua_list(v[g.BoxTruckBody.SPEC_TABLE_NAME].parts)]
    warns = [e[2] for e in lua_list(g.LOG) if e[1] == "warning"]
    check(parts == ["boxRearDoors", "boxCurtainLeft"] and len(warns) == 1 and "boxCurtainRight" in warns[0],
          "BODY-003 a missing animation leaves its part out with a warning naming it (%s)" % warns)


def test_open_state():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local v = newTruck(); local door = spec(v).parts[1]; local out = {}
        standing(v, "boxRearDoors", 0); out[1] = BoxTruckBody.getIsOpen(v, door)
        standing(v, "boxRearDoors", 0.5); out[2] = BoxTruckBody.getIsOpen(v, door)
        standing(v, "boxRearDoors", 0.51); out[3] = BoxTruckBody.getIsOpen(v, door)
        moving(v, "boxRearDoors", 1, 0.0); out[4] = BoxTruckBody.getIsOpen(v, door)
        moving(v, "boxRearDoors", -1, 1.0); out[5] = BoxTruckBody.getIsOpen(v, door)
        moving(v, "boxRearDoors", 1, 0.2); out[6] = BoxTruckBody.getTargetTime(v, door)
        moving(v, "boxRearDoors", -1, 0.8); out[7] = BoxTruckBody.getTargetTime(v, door)
        standing(v, "boxRearDoors", 0.3); out[8] = BoxTruckBody.getTargetTime(v, door)
        return out end)()''')
    check([r[i] for i in range(1, 6)] == [False, False, True, True, False],
          "BODY-010 open = moving open, or standing above 0.5; moving closed = closed")
    check([r[6], r[7], r[8]] == [1, 0, 0.3], "BODY-010 a moving part's target is the end it moves to")


def test_keys():
    lua = lua_state()
    g = lua.globals()
    v = lua.eval("newTruck()")
    v.onRegisterActionEvents = None
    g.BoxTruckBody.onRegisterActionEvents(v, True, True)
    ev = lua_list(v.events)
    check([e.action for e in ev] == ["IMPLEMENT_EXTRA2", "IMPLEMENT_EXTRA4", "TOGGLE_TIPSIDE"],
          "BODY-100 three keys: rear doors X, curtain Z, select U (%s)" % [e.action for e in ev])
    check(all(e.up is False and e.down is True and e.always is False and e.active is True for e in ev),
          "BODY-100 every key acts on key press")
    check(all(g.INPUT.prios[e.id] == "GS_PRIO_NORMAL" for e in ev), "BODY-100 normal help text priority")
    check(v.cleared == 1, "BODY-100 the old keys are cleared first")
    check(lua.eval("function(v) return v.events[1].cb == BoxTruckBody.actionEventToggle and "
                   "v.events[2].cb == BoxTruckBody.actionEventToggleCurtain and "
                   "v.events[3].cb == BoxTruckBody.actionEventSelectCurtain and "
                   "v.events[1].state.anim == 'boxRearDoors' end")(v) is True,
          "BODY-100 X toggles the rear doors part, Z the selected curtain, U the selection")
    g.BoxTruckBody.onRegisterActionEvents(v, True, False)
    check(v.cleared == 2 and len(lua_list(v.events)) == 0, "BODY-100 no keys while the player isn't in the truck")
    c = lua.eval("newTruck({client = false})")
    g.BoxTruckBody.onRegisterActionEvents(c, True, True)
    check(c.cleared == 0 and len(lua_list(c.events)) == 0, "BODY-100 no keys on a dedicated server (not a client)")
    n = lua.eval("newTruck({missing = {boxCurtainLeft = true, boxCurtainRight = true}})")
    g.BoxTruckBody.onRegisterActionEvents(n, True, True)
    check([e.action for e in lua_list(n.events)] == ["IMPLEMENT_EXTRA2"], "BODY-100 without curtains only the X key")


def test_toggle():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local v = newTruck(); BoxTruckBody.onRegisterActionEvents(v, true, true)
        PLAYS = {}
        standing(v, "boxRearDoors", 0.25); press(v, "IMPLEMENT_EXTRA2")
        local open = PLAYS[1]
        standing(v, "boxRearDoors", 1); press(v, "IMPLEMENT_EXTRA2")
        local close = PLAYS[2]
        moving(v, "boxRearDoors", 1, 0.4); press(v, "IMPLEMENT_EXTRA2")
        local reverse = PLAYS[3]
        return {open, close, reverse} end)()''')
    o, c, rv = r[1], r[2], r[3]
    check(o.name == "boxRearDoors" and o.speed == 1 and o.time == 0.25 and o.noEventSend is False,
          "BODY-110 X opens closed doors from where they stand, with the game's event")
    check(c.name == "boxRearDoors" and c.speed == -1 and c.time == 1 and c.noEventSend is False,
          "BODY-110 X closes open doors")
    check(rv.speed == -1 and rv.time == 0.4, "BODY-110 X on opening doors turns them back")
    r = lua.eval(r'''(function()
        local v = newTruck(); BoxTruckBody.onRegisterActionEvents(v, true, true)
        PLAYS = {}
        press(v, "IMPLEMENT_EXTRA4")
        local first = PLAYS[1]
        press(v, "TOGGLE_TIPSIDE"); local sel = spec(v).curtainIndex
        press(v, "IMPLEMENT_EXTRA4")
        local second = PLAYS[2]
        press(v, "TOGGLE_TIPSIDE"); local back = spec(v).curtainIndex
        return {first, second, sel, back} end)()''')
    check(r[1].name == "boxCurtainLeft" and r[1].speed == 1 and r[1].noEventSend is False,
          "BODY-120 Z opens the left curtain first (selected at load), with the game's event")
    check(r[2].name == "boxCurtainRight", "BODY-120 after U, Z moves the right curtain")
    check(r[3] == 2 and r[4] == 1, "BODY-130 U switches the selection left, right, left")


def test_selection_is_local():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local v = newTruck(); BoxTruckBody.onRegisterActionEvents(v, true, true)
        local s1 = {}; BoxTruckBody.onWriteStream(v, s1, {})
        local x1 = {}; local xmlA = {setValue = function(self, k, val) x1[k] = val end}
        BoxTruckBody.saveToXMLFile(v, xmlA, "k", {})
        press(v, "TOGGLE_TIPSIDE")
        local s2 = {}; BoxTruckBody.onWriteStream(v, s2, {})
        local x2 = {}; local xmlB = {setValue = function(self, k, val) x2[k] = val end}
        BoxTruckBody.saveToXMLFile(v, xmlB, "k", {})
        local same = #s1 == #s2
        for i = 1, #s1 do if s1[i][2] ~= s2[i][2] then same = false end end
        local n1, n2 = 0, 0
        for k, val in pairs(x1) do n1 = n1 + 1; if x2[k] ~= val then same = false end end
        for k, val in pairs(x2) do n2 = n2 + 1 end
        return same and n1 == n2, #BROADCASTS end)()''')
    check(r[0] is True and r[1] == 0, "BODY-130 the curtain selection is neither saved nor sent")


def test_help_texts():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local v = newTruck(); BoxTruckBody.onRegisterActionEvents(v, true, true)
        local function t(a) return INPUT.texts[eventFor(v, a).id] end
        local out = {}
        out.door0, out.z0, out.u0 = t("IMPLEMENT_EXTRA2"), t("IMPLEMENT_EXTRA4"), t("TOGGLE_TIPSIDE")
        standing(v, "boxRearDoors", 1); standing(v, "boxCurtainLeft", 1)
        BoxTruckBody.updateActionTexts(v)
        out.door1, out.z1 = t("IMPLEMENT_EXTRA2"), t("IMPLEMENT_EXTRA4")
        press(v, "TOGGLE_TIPSIDE")
        out.z2, out.u2 = t("IMPLEMENT_EXTRA4"), t("TOGGLE_TIPSIDE")
        standing(v, "boxCurtainRight", 1); BoxTruckBody.updateActionTexts(v)
        out.z3 = t("IMPLEMENT_EXTRA4")
        -- another player closes the doors: refreshed on the next frame while the player is in the truck
        standing(v, "boxRearDoors", 0)
        BoxTruckBody.onUpdate(v, 16, false, true, false)
        out.door4 = t("IMPLEMENT_EXTRA2")
        standing(v, "boxRearDoors", 1)
        BoxTruckBody.onUpdate(v, 16, false, false, false)
        out.door5 = t("IMPLEMENT_EXTRA2")
        return out end)()''')
    check(r.door0 == "Open rear doors" and r.door1 == "Close rear doors",
          "BODY-140 X shows 'Open rear doors' / 'Close rear doors' (%s, %s)" % (r.door0, r.door1))
    check(r.z0 == "Open left curtain" and r.z1 == "Close left curtain",
          "BODY-140 Z shows the left curtain's text while it is selected (%s, %s)" % (r.z0, r.z1))
    check(r.u0 == "Select right curtain" and r.u2 == "Select left curtain",
          "BODY-140 U names the other curtain (%s, %s)" % (r.u0, r.u2))
    check(r.z2 == "Open right curtain" and r.z3 == "Close right curtain",
          "BODY-140 Z shows the right curtain's text while it is selected (%s, %s)" % (r.z2, r.z3))
    check(r.door4 == "Open rear doors", "BODY-150 the texts are refreshed every frame while the player is in the truck")
    check(r.door5 == "Open rear doors", "BODY-150 no refresh while the player isn't in the truck")


def test_savegame_schema():
    lua = lua_state()
    g = lua.globals()
    lua.execute("SCHEMA = {}")
    g.BoxTruckBody.initSpecialization()
    base = "vehicles.vehicle(?).%s.boxTruckBody#" % MOD_NAME
    got = [(e.type, e.path, e.default) for e in lua_list(g.SCHEMA)]
    want = [("FLOAT", base + "rearDoors", 0), ("FLOAT", base + "curtainLeft", 0), ("FLOAT", base + "curtainRight", 0),
            ("INT", base + "gatheredLeft", 1), ("INT", base + "gatheredRight", 1)]
    check(got == want, "BODY-200 the savegame keys, types and defaults (%s)" % got)


def test_save():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local v = newTruck()
        BoxTruckBody.setCurtainVariant(v, 1, 2); BoxTruckBody.setCurtainVariant(v, 2, 3)
        moving(v, "boxRearDoors", 1, 0.3); standing(v, "boxCurtainLeft", 0.4); moving(v, "boxCurtainRight", -1, 0.7)
        local out = {}
        BoxTruckBody.saveToXMLFile(v, {setValue = function(self, k, val) out[k] = val end}, "K", {})
        return out end)()''')
    check(dict(r.items()) == {"K#gatheredLeft": 2, "K#gatheredRight": 3, "K#rearDoors": 1, "K#curtainLeft": 0.4,
                              "K#curtainRight": 0},
          "BODY-210 saves the shapes and each part's position, a moving part at its end (%s)" % dict(r.items()))


def test_load():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local key = "vehicles.vehicle(3)"
        local p = key .. "." .. BoxTruckBody.SPEC_NAME
        local values = {[p .. "#gatheredLeft"] = 3, [p .. "#gatheredRight"] = 2, [p .. "#rearDoors"] = 1,
            [p .. "#curtainLeft"] = 0.6, [p .. "#curtainRight"] = 0}
        local xml = {getValue = function(self, k, default) local val = values[k]; if val == nil then return default end return val end}
        local v = newTruck(); v.setTimes = {}
        BoxTruckBody.onPostLoad(v, {xmlFile = xml, key = key, resetVehicles = false})
        local loaded = {variants = {spec(v).curtainVariants[1], spec(v).curtainVariants[2]}, sets = v.setTimes,
            vis = visibleVariants(v, 1)}
        local old = newTruck(); old.setTimes = {}
        BoxTruckBody.onPostLoad(old, {xmlFile = {getValue = function(self, k, d) return d end}, key = key})
        local reset = newTruck(); reset.setTimes = {}
        BoxTruckBody.setCurtainVariant(reset, 1, 3)
        BoxTruckBody.onPostLoad(reset, {xmlFile = xml, key = key, resetVehicles = true})
        local new = newTruck(); new.setTimes = {}
        BoxTruckBody.onPostLoad(new, nil)
        return {loaded = loaded, old = {spec(old).curtainVariants[1], spec(old).curtainVariants[2], old.setTimes},
            reset = {spec(reset).curtainVariants[1], #reset.setTimes},
            new = {spec(new).curtainVariants[1], spec(new).curtainVariants[2], #new.setTimes}} end)()''')
    sets = [(s[1], s[2], s[3], s[4]) for s in lua_list(r.loaded.sets)]
    check([r.loaded.variants[1], r.loaded.variants[2]] == [3, 2] and lua_list(r.loaded.vis) == [3],
          "BODY-220 loading sets the saved gathered shapes")
    check(sets == [("boxRearDoors", 1, True, False), ("boxCurtainLeft", 0.6, True, False),
                   ("boxCurtainRight", 0, True, False)],
          "BODY-220 loading puts every part at once at its saved position (%s)" % sets)
    old_sets = [(s[1], s[2]) for s in lua_list(r.old[3])]
    check(r.old[1] == 1 and r.old[2] == 1 and old_sets == [("boxRearDoors", 0), ("boxCurtainLeft", 0),
                                                            ("boxCurtainRight", 0)],
          "BODY-220 an older save without the values: closed, shape 1")
    check(r.reset[1] == 3 and r.reset[2] == 0, "BODY-220 with vehicles reset the save isn't read")
    check(r.new[1] == 1 and r.new[2] == 1 and r.new[3] == 0, "BODY-220 a new truck starts closed with shape 1")


def test_join_stream():
    lua = lua_state()
    r = lua.eval(r'''(function()
        STREAM_ERRORS = {}
        local server = newTruck()
        BoxTruckBody.setCurtainVariant(server, 1, 3); BoxTruckBody.setCurtainVariant(server, 2, 2)
        moving(server, "boxRearDoors", -1, 0.9); standing(server, "boxCurtainLeft", 1); moving(server, "boxCurtainRight", 1, 0.1)
        local s = {}; BoxTruckBody.onWriteStream(server, s, {})
        local client = newTruck({server = false}); client.setTimes = {}
        for _, g in ipairs(spec(client).gatheredNodes[1]) do for _, m in ipairs(g.children) do m.shaderLog = {} end end
        BoxTruckBody.onReadStream(client, s, {})
        local m = spec(client).gatheredNodes[1][1].children[1]
        return {stream = s, variants = {spec(client).curtainVariants[1], spec(client).curtainVariants[2]},
            sets = client.setTimes, shader = m.shader, errors = #STREAM_ERRORS} end)()''')
    stream = [tuple(lua_list(e)) for e in lua_list(r.stream)]
    check(stream == [("uint", 2, 2), ("uint", 1, 2), ("float", 0), ("float", 1), ("float", 1)],
          "BODY-300 join stream: two 2-bit shapes, then doors, left, right at their target (%s)" % stream)
    sets = [(s[1], s[2], s[3]) for s in lua_list(r.sets)]
    check([r.variants[1], r.variants[2]] == [3, 2] and sets == [("boxRearDoors", 0, True), ("boxCurtainLeft", 1, True),
                                                               ("boxCurtainRight", 1, True)],
          "BODY-300 the joining player shows the shapes and positions at once (%s)" % sets)
    check(r.errors == 0, "BODY-300 the read matches the written order and sizes")
    check(r.shader[1] == 1 and r.shader[2] == 1, "BODY-460 after joining the previous fraction equals the current one")


def test_variant_event():
    lua = lua_state()
    r = lua.eval(r'''(function()
        STREAM_ERRORS = {}
        local server = newTruck(); local client = newTruck({server = false})
        local ev = BoxTruckCurtainVariantEvent.new(server, 2, 3)
        local s = {}; ev:writeStream(s, {})
        s[1][2] = client
        local fromServer = {getIsServer = function() return true end}
        local fromClient = {getIsServer = function() return false end}
        BoxTruckCurtainVariantEvent.emptyNew():readStream(s, fromServer)
        local got = spec(client).curtainVariants[2]
        local other = newTruck({server = false})
        BoxTruckCurtainVariantEvent.new(other, 1, 2):run(fromClient)
        local ignored = spec(other).curtainVariants[1]
        local ok = pcall(function() BoxTruckCurtainVariantEvent.new(nil, 1, 2):run(fromServer) end)
        return {stream = s, got = got, ignored = ignored, ok = ok, errors = #STREAM_ERRORS,
            registered = EVENT_CLASSES.BoxTruckCurtainVariantEvent == BoxTruckCurtainVariantEvent} end)()''')
    stream = [(e[1], e[3]) for e in lua_list(r.stream)]
    vals = [e[2] for e in lua_list(r.stream)][1:]
    check(stream == [("node", None), ("uint", 1), ("uint", 2)] and vals == [1, 2] and r.errors == 0,
          "BODY-310 the event carries the truck, side-1 in 1 bit, shape-1 in 2 bits (%s %s)" % (stream, vals))
    check(r.got == 3, "BODY-310 a client shows the shape the server sends")
    check(r.ignored == 1, "BODY-310 the event does nothing when it doesn't come from the server")
    check(r.ok is True, "BODY-310 an event without a truck does nothing")
    check(r.registered is True, "BODY-310 the event class is registered with the game")


def test_gathered_load():
    lua = lua_state()
    g = lua.globals()
    r = lua.eval(r'''(function()
        I3D.loads = {}; I3D.released = {}; DELETED = {}
        local v = newTruck({design = 1})
        local out = {file = I3D.loads[1], deleted = DELETED[1] == I3D.lastRoot}
        for side, s in ipairs({"Left", "Right"}) do
            local pivot = v.i3dMappings["curtain" .. s .. "Open"].nodeId
            local names = {}
            for _, c in ipairs(pivot.children) do table.insert(names, c.name) end
            local origin = true
            for _, grp in ipairs(spec(v).gatheredNodes[side]) do
                if grp.parent ~= pivot or grp.translation == nil or grp.translation[1] ~= 0 or grp.translation[2] ~= 0
                    or grp.translation[3] ~= 0 then origin = false end
            end
            out[s] = {pivotVisible = pivot.visible, names = names, origin = origin, count = #spec(v).gatheredNodes[side]}
        end
        local request = spec(v).gatheredLoadRequest
        BoxTruckBody.onDelete(v); BoxTruckBody.onDelete(v)
        out.released = I3D.released; out.request = request
        return out end)()''')
    check(r.file == "C:/mods/%s/gatheredCurtains.i3d" % MOD_NAME, "BODY-400 loads the mod's gatheredCurtains.i3d")
    for s in ("Left", "Right"):
        side = r[s]
        names = lua_list(side.names)
        check(side.pivotVisible is True, "BODY-400 the %s open pivot is shown" % s)
        check(side.count == 3 and names[-3:] == ["gathered%s1" % s, "gathered%s2" % s, "gathered%s3" % s],
              "BODY-400 the three %s shapes are linked under the %s open pivot (%s)" % (s, s, names))
        check(side.origin is True, "BODY-400 the %s shapes sit at the pivot's origin" % s)
    check(r.deleted is True, "BODY-400 the loaded root is deleted after linking")
    check(lua_list(r.released) == [r.request] and r.request is not None,
          "BODY-400 the shared file is released once when the truck is deleted")
    lua.execute("LOG = {}; I3D.fail = true")
    r = lua.eval("(function() local ok, v = pcall(newTruck); return {ok, ok and #spec(v).gatheredNodes[1] or -1} end)()")
    errors = [e[2] for e in lua_list(g.LOG) if e[1] == "error"]
    check(r[1] is True and r[2] == 0 and errors == ["Box Truck: could not load gathered curtain variants"],
          "BODY-400 a missing file: an error in the log, no gathered shapes, no crash (%s)" % errors)
    lua.execute("I3D.fail = false")


def test_missing_nodes():
    lua = lua_state()
    # pcall only in the test: a load that errors shows up as ok == false
    r = lua.eval(r'''(function()
        local function try(opts)
            LOG = {}
            local ok, v = pcall(newTruck, opts)
            local warns = {}
            for _, e in ipairs(LOG) do if e[1] == "warning" then table.insert(warns, e[2]) end end
            local res = {ok = ok, err = ok and "" or tostring(v), warns = table.concat(warns, " | ")}
            if ok then
                res.left, res.right = #spec(v).gatheredNodes[1], #spec(v).gatheredNodes[2]
                res.leftClosed, res.rightClosed = #spec(v).closedCurtainSurfaces[1], #spec(v).closedCurtainSurfaces[2]
                local band = {}
                for side, s in ipairs({"Left", "Right"}) do
                    local closed = v.i3dMappings["curtain" .. s .. "Closed"]
                    local n = closed ~= nil and findNode(closed.nodeId, "curtain" .. s .. "Band") or nil
                    band[side] = n ~= nil and n.visible
                end
                res.leftBand, res.rightBand = band[1], band[2]
                res.updates = pcall(BoxTruckBody.updateCurtainShapes, v, true)
                res.variant = pcall(BoxTruckBody.setCurtainVariant, v, 1, 2) and pcall(BoxTruckBody.setCurtainVariant, v, 2, 3)
            end
            return res
        end
        local out = {}
        out[1] = try({dropMapping = "curtainLeftOpen"})
        out[2] = try({dropMapping = "curtainRightOpen"})
        local full = ASSET_SPEC
        local cut = {}
        for _, g in ipairs(full) do if g.name ~= "gatheredRight3" then table.insert(cut, g) end end
        ASSET_SPEC = cut
        out[3] = try(nil)
        ASSET_SPEC = full
        out[4] = try(nil)
        return out end)()''')
    rows = lua_list(r)
    left, right, group, fine = rows
    for row, s, other in ((left, "Left", "Right"), (right, "Right", "Left")):
        check(row.ok is True, "BODY-405 a truck without curtain%sOpen still loads (%s)" % (s, row.err))
        check("Box Truck: missing curtain open pivot 'curtain%sOpen'" % s in (row.warns or ""),
              "BODY-405 a missing curtain%sOpen logs a warning naming it (%s)" % (s, row.warns))
    check(left.ok is True and left.left == 0 and left.right == 3 and left.leftClosed == 0 and left.rightClosed == 9
          and left.leftBand is True and left.rightBand is False,
          "BODY-405 without the left pivot the left curtain's closed surfaces stay as in the i3d, the right side is set "
          "up as usual")
    check(right.ok is True and right.left == 3 and right.right == 0 and right.rightBand is True
          and right.leftBand is False,
          "BODY-405 without the right pivot the right curtain's closed surfaces stay as in the i3d, the left side is "
          "set up as usual")
    check(group.ok is True and "Box Truck: missing gathered curtain variant 'gatheredRight1..3'" in (group.warns or "")
          and group.left == 3 and group.right == 0 and group.rightBand is True,
          "BODY-405 an asset without one of the six groups still loads with a warning, only that side without "
          "gathered shapes (%s %s)" % (group.err, group.warns))
    check(all(x.updates is True and x.variant is True for x in (left, right, group)),
          "BODY-405 a truck with a side left out still updates its shapes and sets variants without errors")
    check(fine.ok is True and fine.warns == "" and fine.left == 3 and fine.right == 3,
          "BODY-405 the complete truck loads without warnings")


def test_hidden_surfaces():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local v = newTruck({design = 2})
        local out = {}
        for side, s in ipairs({"Left", "Right"}) do
            local closed = v.i3dMappings["curtain" .. s .. "Closed"].nodeId
            local pivot = v.i3dMappings["curtain" .. s .. "Open"].nodeId
            local hidden, shown = {}, {}
            for _, suffix in ipairs({"Cloth", "InnerLining", "ProEdition", "DesignKrone", "DesignFSL", "DesignGIANTS",
                    "Band", "Straps", "Buckles"}) do
                local n = findNode(closed, "curtain" .. s .. suffix)
                if n ~= nil and not n.visible then table.insert(hidden, suffix) end
            end
            for _, c in ipairs(closed.children) do if c.visible then table.insert(shown, c.name) end end
            local old = {findNode(pivot, "curtain" .. s .. "Gathered").visible, findNode(pivot, "curtain" .. s .. "GatheredStraps").visible}
            -- a shop configuration shows a print again: hidden again on the next frame
            local print = findNode(closed, "curtain" .. s .. "ProEdition"); print.visible = true
            BoxTruckBody.updateCurtainShapes(v)
            out[s] = {hidden = hidden, shown = shown, old = old, again = print.visible, count = #spec(v).closedCurtainSurfaces[side]}
        end
        return out end)()''')
    for s in ("Left", "Right"):
        side = r[s]
        check(len(lua_list(side.hidden)) == 9 and side.count == 9,
              "BODY-410 the nine closed %s surfaces are hidden (%s)" % (s, lua_list(side.hidden)))
        check(all(n.startswith("bodyDetail") for n in lua_list(side.shown)),
              "BODY-410 only the closed %s curtain's body details stay (%s)" % (s, lua_list(side.shown)))
        check(lua_list(side.old) == [False, False], "BODY-410 the old gathered %s meshes are hidden" % s)
        check(side.again is False, "BODY-410 a closed %s surface shown again is hidden on the next frame" % s)


def test_design_prints():
    lua = lua_state()
    expected = {1: [], 2: ["ProEdition"], 3: ["Krone"], 4: ["FSL"], 5: ["GIANTS"]}
    for design, want in expected.items():
        r = lua.eval(r'''(function(design)
            local v = newTruck({design = design}); local out = {}
            for side = 1, 2 do for _, grp in ipairs(spec(v).gatheredNodes[side]) do
                local shown = {}
                for _, c in ipairs(grp.children) do
                    if (c.name == "ProEdition" or c.name == "Krone" or c.name == "FSL" or c.name == "GIANTS") and c.visible then
                        table.insert(shown, c.name) end
                end
                table.insert(out, table.concat(shown, ","))
            end end
            return out end)''')(design)
        got = lua_list(r)
        check(len(got) == 6 and all(x == ",".join(want) for x in got),
              "BODY-420 design %d shows the print %s on every gathered shape (%s)" % (design, want, got))


def test_variant_visibility():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local v = newTruck(); local out = {}
        out.start = {visibleVariants(v, 1), visibleVariants(v, 2), spec(v).curtainVariants[1]}
        BoxTruckBody.setCurtainVariant(v, 1, 2); out.two = {visibleVariants(v, 1), visibleVariants(v, 2)}
        BoxTruckBody.setCurtainVariant(v, 2, 3); out.three = {visibleVariants(v, 1), visibleVariants(v, 2)}
        BoxTruckBody.setCurtainVariant(v, 1, 4); BoxTruckBody.setCurtainVariant(v, 1, 0); BoxTruckBody.setCurtainVariant(v, 3, 1)
        BoxTruckBody.setCurtainVariant(v, 0, 1)
        out.bad = {visibleVariants(v, 1), visibleVariants(v, 2), spec(v).curtainVariants[1], spec(v).curtainVariants[2]}
        return out end)()''')

    def lists(t):
        return [lua_list(x) for x in lua_list(t)]
    check([lua_list(r.start[1]), lua_list(r.start[2])] == [[1], [1]] and r.start[3] == 1, "BODY-430 shape 1 is shown on both sides at load")
    check(lists(r.two) == [[2], [1]], "BODY-430 choosing shape 2 on the left shows only that one, the right keeps 1")
    check(lists(r.three) == [[2], [3]], "BODY-430 each side shows exactly its own shape")
    check([lua_list(r.bad[1]), lua_list(r.bad[2]), r.bad[3], r.bad[4]] == [[2], [3], 2, 3],
          "BODY-430 a side other than 1 or 2 or a shape outside 1 to 3 is ignored")


def test_random_shape():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local rolls = {}
        math.random = function(a, b) table.insert(rolls, {a, b}); return 3 end
        local v = newTruck(); BROADCASTS = {}; SEQ = {}; PLAYS = {}
        local res = v:playAnimation("boxCurtainLeft", 1, 0, false, true)
        local out = {res = res, rolls = #rolls, range = rolls[1], variant = spec(v).curtainVariants[1],
            right = spec(v).curtainVariants[2], vis = visibleVariants(v, 1), seq = {SEQ[1], SEQ[2], SEQ[3]}, plays = PLAYS,
            ev = BROADCASTS[1]}
        -- again while opening: no new roll
        math.random = function(a, b) table.insert(rolls, {a, b}); return 1 end
        v:playAnimation("boxCurtainLeft", 1, 0.3, false)
        out.again = #rolls
        -- closing: no roll; opening a curtain that stands open: no roll
        v:playAnimation("boxCurtainLeft", -1, 0.5, false); out.closing = #rolls
        standing(v, "boxCurtainLeft", 1); v:playAnimation("boxCurtainLeft", 1, 1, false); out.open = #rolls
        -- the rear doors never roll
        v:playAnimation("boxRearDoors", 1, 0, false); out.doors = #rolls
        -- no speed given: the animation's current speed decides
        standing(v, "boxCurtainRight", 0); v.spec_animatedVehicle.animations.boxCurtainRight.currentSpeed = 1
        v:playAnimation("boxCurtainRight", nil, 0, false); out.nilSpeed = #rolls; out.rightNow = spec(v).curtainVariants[2]
        standing(v, "boxCurtainRight", 0); v.spec_animatedVehicle.animations.boxCurtainRight.currentSpeed = -1
        v:playAnimation("boxCurtainRight", nil, 0, false); out.nilClosing = #rolls
        -- reopened while closing: a fresh opening
        moving(v, "boxCurtainLeft", -1, 0.5); v:playAnimation("boxCurtainLeft", 1, 0.5, false); out.reopen = #rolls
        out.leftNow = spec(v).curtainVariants[1]
        -- a client never rolls or sends
        local c = newTruck({server = false}); BROADCASTS = {}
        c:playAnimation("boxCurtainLeft", 1, 0, false); out.client = #rolls; out.clientSent = #BROADCASTS
        out.clientPlayed = PLAYS[#PLAYS].name
        -- played before onLoad has set up the parts: passes straight through
        local early = newTruck(); early[BoxTruckBody.SPEC_TABLE_NAME] = {}
        local n = #rolls; BROADCASTS = {}; PLAYS = {}
        local ok, res = pcall(function() return early:playAnimation("boxCurtainLeft", 1, 0, false) end)
        out.early = {ok, res, #rolls - n, #BROADCASTS, PLAYS[1] and PLAYS[1].name}
        return out end)()''')
    check(r.res == "superResult" and r.plays[1].name == "boxCurtainLeft" and r.plays[1].speed == 1
          and r.plays[1].time == 0 and r.plays[1].noEventSend is False and r.plays[1].sounds is True,
          "BODY-440 the animation plays as the game's would (arguments and result passed through)")
    check(r.rolls == 1 and lua_list(r.range) == [1, 3], "BODY-440 opening picks a shape from 1 to 3 at random")
    check(r.variant == 3 and lua_list(r.vis) == [3] and r.right == 1,
          "BODY-440 the picked shape is shown on that side only")
    check(lua_list(r.seq) == ["broadcast", "play boxCurtainLeft"], "BODY-440 the shape is sent before the animation starts")
    ev = r.ev
    check(ev is not None and ev.event.side == 1 and ev.event.variant == 3 and ev.event.vehicle is not None
          and ev.ghost is not None, "BODY-440 the server sends the side and shape to every client")
    check(r.again == 1 and r.closing == 1 and r.open == 1, "BODY-440 no new shape while opening, closing or open")
    check(r.doors == 1, "BODY-440 the rear doors don't pick a shape")
    check(r.nilSpeed == 2 and r.rightNow == 1 and r.nilClosing == 2,
          "BODY-440 without a speed, the animation's current speed decides")
    check(r.reopen == 3 and r.leftNow == 1, "BODY-440 reopening a closing curtain picks a new shape")
    check(r.client == 3 and r.clientSent == 0 and r.clientPlayed == "boxCurtainLeft",
          "BODY-440 a client never picks or sends a shape (BODY-310), the animation still plays")
    check(lua_list(r.early) == [True, "superResult", 0, 0, "boxCurtainLeft"],
          "BODY-440 played before the parts are loaded, the animation plays as the game's, no shape is picked (%s)"
          % lua_list(r.early))


def test_curtain_shape():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local v = newTruck()
        local out = {}
        for _, elapsed in ipairs({0, 300, 600, 1199, 1200, 2600, 5200, 900, 0}) do
            v.times.boxCurtainLeft = elapsed / 5200
            BoxTruckBody.updateCurtainShapes(v)
            local all = true; local frac = nil
            for _, grp in ipairs(spec(v).gatheredNodes[1]) do for _, m in ipairs(grp.children) do
                if m.shader == nil or m.shader.name ~= "curtainShape" or m.shader.shared ~= false then all = false
                elseif frac == nil then frac = m.shader[1] elseif m.shader[1] ~= frac then all = false end
            end end
            local rightMesh = spec(v).gatheredNodes[2][1].children[1]
            table.insert(out, {elapsed, frac, all, rightMesh.shader and rightMesh.shader[1]})
        end
        return out end)()''')
    rows = [lua_list(x) for x in lua_list(r)]
    for elapsed, frac, all_meshes, right in rows:
        want = min(1.0, elapsed / 1200.0)
        check(frac is not None and abs(frac - want) < 1e-9,
              "BODY-450 at %d ms the left shape's fraction is %.3f (got %s)" % (elapsed, want, frac))
        check(all_meshes is True, "BODY-450 every mesh of all three left shapes gets the same curtainShape at %d ms"
              % elapsed)
        check(right == 0, "BODY-450 the right side stays closed while only the left curtain moves")


def test_shape_writes():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local v = newTruck()
        local m = spec(v).gatheredNodes[1][2].children[1]
        local out = {loadPrev = {m.shader[1], m.shader[2]}}
        m.shaderLog = {}
        v.times.boxCurtainLeft = 0; BoxTruckBody.updateCurtainShapes(v); out.still = #m.shaderLog
        v.times.boxCurtainLeft = 600 / 5200; BoxTruckBody.updateCurtainShapes(v)
        out.first = {m.shader[1], m.shader[2]}
        v.times.boxCurtainLeft = 900 / 5200; BoxTruckBody.updateCurtainShapes(v)
        out.second = {m.shader[1], m.shader[2]}
        BoxTruckBody.updateCurtainShapes(v); out.settle = {m.shader[1], m.shader[2]}
        local n = #m.shaderLog
        BoxTruckBody.updateCurtainShapes(v); BoxTruckBody.updateCurtainShapes(v); out.after = #m.shaderLog - n
        v.times.boxCurtainLeft = 300 / 5200; BoxTruckBody.updateCurtainShapes(v, true); out.reset = {m.shader[1], m.shader[2]}
        v.raised = 0; v.playing.boxCurtainLeft = true; BoxTruckBody.updateCurtainShapes(v); out.raisedPlaying = v.raised
        v.raised = 0; v.playing.boxCurtainLeft = false; BoxTruckBody.updateCurtainShapes(v); out.raisedStill = v.raised
        local p = newTruck(); BoxTruckBody.onPostLoad(p, nil)
        local pm = spec(p).gatheredNodes[2][3].children[2]
        out.postLoad = {pm.shader[1], pm.shader[2]}
        return out end)()''')
    check(lua_list(r.loadPrev) == [0, 0], "BODY-460 after loading the previous fraction equals the current one")
    check(r.still == 0, "BODY-460 nothing is written while the curtain stands still and has settled")
    check(lua_list(r.first) == [0.5, 0], "BODY-460 a change writes the fraction and the previous one")
    check(lua_list(r.second) == [0.75, 0.5], "BODY-460 the previous fraction is the last frame's")
    check(lua_list(r.settle) == [0.75, 0.75], "BODY-460 one more write when it stops, previous = current")
    check(r.after == 0, "BODY-460 no further writes once settled")
    check(lua_list(r.reset) == [0.25, 0.25], "BODY-460 a reset writes previous = current")
    check(r.raisedPlaying >= 1 and r.raisedStill == 0, "BODY-460 the truck stays active while a curtain animation plays")
    check(lua_list(r.postLoad) == [0, 0], "BODY-460 onPostLoad resets the shapes (previous = current)")


# ------------------------------------------------------------------------------------------------ Universal Autoload
UAL = r'''
function newUal(opts)
    opts = opts or {}
    local ual = {ALL = opts.all, VEHICLE_CONFIGURATIONS = {},
        OPTIONS_DEFAULTS = {{id = "isCurtainTrailer", default = false}, {id = "enableRearLoading", default = false},
            {id = "enableSideLoading", default = false}, {id = "autoCollectionMode", default = true}, {default = 9}},
        LOADING_AREA_DEFAULTS = {{id = "width", default = 1}, {id = "length", default = 1}, {id = "height", default = 1},
            {id = "offset", default = {0, 0, 0}}, {id = "noLoadingIfFolded", default = false}},
        calls = {}}
    function ual.setCurrentTipside(vehicle, side) table.insert(ual.calls, "tip " .. side); vehicle.spec_universalAutoload.currentTipside = side end
    function ual.setCurrentLoadside(vehicle, side) table.insert(ual.calls, "load " .. side); vehicle.spec_universalAutoload.currentLoadside = side end
    return ual
end
function withUal(v, ual)
    v.specializations = {{}, ual, {}}
    v.specializationNames = {"FS25_BoxTruck_ProEdition.boxTruckBody", "FS25_universalAutoload.universalAutoload", "x"}
    return v
end
'''


def ual_state():
    lua = lua_state()
    lua.execute(UAL)
    return lua


def test_ual_find_and_require():
    lua = ual_state()
    r = lua.eval(r'''(function()
        local ual = newUal({all = "ALL"})
        local v = withUal(newTruck({configFileName = "C:/mods/FS25_BoxTruck_ProEdition/boxTruck.xml"}), ual)
        local found = BoxTruckBody.getUal(v) == ual
        local plain = newTruck({configFileName = "C:/mods/FS25_BoxTruck_ProEdition/boxTruck.xml"})
        plain.specializations = {{}}; plain.specializationNames = {"FS25_BoxTruck_ProEdition.boxTruckBody"}
        local none = BoxTruckBody.getUal(plain) == nil
        BoxTruckBody.onPreLoad(plain, nil)
        local noSpecs = newTruck(); local noSpecsNil = BoxTruckBody.getUal(noSpecs) == nil
        BoxTruckBody.onPostLoad(plain, nil)
        local untouched = rawget(plain, "getTipState") == nil and rawget(plain, "getIsUnfolded") == nil
        -- missing tables: nothing filed
        local partial = newUal(); partial.LOADING_AREA_DEFAULTS = nil
        local v2 = withUal(newTruck({configFileName = "C:/mods/FS25_BoxTruck_ProEdition/boxTruck.xml"}), partial)
        BoxTruckBody.onPreLoad(v2, nil)
        local n = 0; for _ in pairs(partial.VEHICLE_CONFIGURATIONS) do n = n + 1 end
        local partial2 = newUal(); partial2.OPTIONS_DEFAULTS = nil
        BoxTruckBody.onPreLoad(withUal(newTruck({configFileName = "x.xml"}), partial2), nil)
        local n2 = 0; for _ in pairs(partial2.VEHICLE_CONFIGURATIONS) do n2 = n2 + 1 end
        local partial3 = newUal(); local vc = partial3.VEHICLE_CONFIGURATIONS; partial3.VEHICLE_CONFIGURATIONS = nil
        BoxTruckBody.onPreLoad(withUal(newTruck({configFileName = "x.xml"}), partial3), nil)
        local n3 = 0; for _ in pairs(vc) do n3 = n3 + 1 end
        return {found, none, noSpecsNil, untouched, n, n2, n3} end)()''')
    check(r[1] is True, "UAL-001 Universal Autoload is found by the '.universalAutoload' name in the specialization list")
    check(r[2] is True and r[3] is True and r[4] is True,
          "UAL-001 a truck without Universal Autoload is left alone")
    check(r[5] == 0 and r[6] == 0 and r[7] == 0,
          "UAL-002 nothing is filed without VEHICLE_CONFIGURATIONS, OPTIONS_DEFAULTS and LOADING_AREA_DEFAULTS")


def test_ual_entry():
    lua = ual_state()
    g = lua.globals()
    r = lua.eval(r'''(function()
        LOG = {}
        local ual = newUal({all = "ALL_CONFIGS"})
        ual.VEHICLE_CONFIGURATIONS["FS25_BoxTruck_ProEdition/boxTruck.xml"] = {mine = {loadArea = {{width = 1.1}}}}
        local v = withUal(newTruck({configFileName = "C:/mods/FS25_BoxTruck_ProEdition/boxTruck.xml"}), ual)
        BoxTruckBody.onPreLoad(v, nil)
        local out = {entry = ual.VEHICLE_CONFIGURATIONS["FS25_BoxTruck_ProEdition/boxTruck.xml"]}
        local ual2 = newUal()
        BoxTruckBody.onPreLoad(withUal(newTruck({configFileName = "D:/elsewhere/boxTruck.xml"}), ual2), nil)
        out.outside = ual2.VEHICLE_CONFIGURATIONS["D:/elsewhere/boxTruck.xml"]
        local ual3 = newUal()
        BoxTruckBody.onPreLoad(withUal(newTruck({}), ual3), nil)
        local n = 0; for _ in pairs(ual3.VEHICLE_CONFIGURATIONS) do n = n + 1 end
        out.noPath = n
        -- the area handed over is a copy: changing it doesn't change the script's table
        local area = out.entry.ALL_CONFIGS and out.entry.ALL_CONFIGS.loadArea[1]
        if area then area.offset[2] = 99 end
        out.constant = BoxTruckBody.UAL_LOADING_AREA.offset[2]
        return out end)()''')
    entry = r.entry
    keys = list(entry.keys()) if entry is not None else []
    check(keys == ["ALL_CONFIGS"], "UAL-020 the entry replaces the old one, filed for all configurations (%s)" % keys)
    check(r.outside is not None and list(r.outside.keys()) == ["ALL"],
          "UAL-010 a path outside the mods folder is used as it is; UAL-020 'ALL' when Universal Autoload has no ALL")
    check(r.noPath == 0, "UAL-010 a truck without a path gets no entry")
    cfg = entry["ALL_CONFIGS"]
    check(cfg.selectedConfigs == "ALL_CONFIGS", "UAL-020 selectedConfigs is Universal Autoload's ALL")
    check(cfg.isCurtainTrailer is True and cfg.enableRearLoading is True and cfg.enableSideLoading is True,
          "UAL-030 the Box Truck takes the ProfiLiner's options: curtain trailer, rear and side loading")
    check(cfg.autoCollectionMode is True, "UAL-030 every other option stays at Universal Autoload's default")
    areas = lua_list(cfg.loadArea)
    a = areas[0]
    check(len(areas) == 1 and a.width == 2.4548 and a.length == 6.5989 and a.height == 2.3696,
          "UAL-040 the Box Truck's loading area is 2.4548 x 6.5989 x 2.3696 m")
    check(a.offset is not None and [a.offset[1], 1.75, a.offset[3]] == [0, 1.75, -1.801] and r.constant == 1.75,
          "UAL-040 the loading area's offset is 0 1.75 -1.801 (a copy)")
    check(a.noLoadingIfFolded is False, "UAL-040 every other area value is Universal Autoload's default")
    infos = [e[2] for e in lua_list(g.LOG) if e[1] == "info"]
    check("Box Truck: Universal Autoload set up like the Krone ProfiLiner for 'FS25_BoxTruck_ProEdition/boxTruck.xml'"
          in infos, "UAL-060 the Box Truck logs its Universal Autoload setup (%s)" % infos)


def test_ual_box_state():
    lua = ual_state()
    r = lua.eval(r'''(function()
        local ual = newUal()
        local v = withUal(newTruck(), ual)
        v.spec_universalAutoload = {isAutoloadAvailable = true}
        BoxTruckBody.onPostLoad(v, nil)
        local out = {curtain = v.spec_universalAutoload.isCurtainTrailer}
        local Trailer_ = Trailer; Trailer = nil
        out.closed = v:getTipState()
        standing(v, "boxCurtainRight", 1); out.right = v:getTipState()
        standing(v, "boxCurtainRight", 0.995); moving(v, "boxCurtainRight", 1, 0.995); out.moving = v:getTipState()
        standing(v, "boxCurtainRight", 0.99); out.almost = v:getTipState()
        standing(v, "boxCurtainRight", 0); standing(v, "boxCurtainLeft", 1); out.left = v:getTipState()
        Trailer = {TIPSTATE_OPEN = "OPEN", TIPSTATE_CLOSED = "CLOSED"}
        out.gameOpen = v:getTipState(); standing(v, "boxCurtainLeft", 0); out.gameClosed = v:getTipState()
        Trailer = Trailer_
        out.doors0 = v:getIsUnfolded(); standing(v, "boxRearDoors", 1); out.doors1 = v:getIsUnfolded()
        local mine = function() return "mine" end
        local w = withUal(newTruck(), newUal()); w.spec_universalAutoload = {}
        w.getTipState = mine; w.getIsUnfolded = mine
        BoxTruckBody.onPostLoad(w, nil)
        out.kept = w.getTipState == mine and w.getIsUnfolded == mine
        return out end)()''')
    check(r.curtain is True, "UAL-100 the Box Truck counts as a curtain trailer")
    check([r.closed, r.right, r.moving, r.almost, r.left] == [0, 2, 0, 0, 2],
          "UAL-100 tip state open (2) only while a curtain is fully open and still (%s)"
          % [r.closed, r.right, r.moving, r.almost, r.left])
    check(r.gameOpen == "OPEN" and r.gameClosed == "CLOSED", "UAL-100 the game's Trailer tip states when they exist")
    check(r.doors0 is False and r.doors1 is True, "UAL-100 unfolded while the rear doors are fully open")
    check(r.kept is True, "UAL-100 functions the truck has already stay")


def test_ual_sides():
    lua = ual_state()
    r = lua.eval(r'''(function()
        local ual = newUal()
        local v = withUal(newTruck(), ual)
        v.spec_universalAutoload = {isAutoloadAvailable = true, currentTipside = "none", currentLoadside = "none"}
        BoxTruckBody.onPostLoad(v, nil)
        local out = {}
        local function step(label)
            ual.calls = {}
            BoxTruckBody.onUpdate(v, 16, false, false, false)
            out[label] = {v.spec_universalAutoload.currentTipside, v.spec_universalAutoload.currentLoadside, #ual.calls}
        end
        step("closed")
        standing(v, "boxRearDoors", 1); step("doors")
        standing(v, "boxCurtainLeft", 1); step("left")
        standing(v, "boxCurtainRight", 1); step("both_right_last")
        standing(v, "boxCurtainRight", 0); step("left_again")
        standing(v, "boxCurtainRight", 1); step("right_again")
        standing(v, "boxCurtainLeft", 0); step("left_closed"); standing(v, "boxCurtainLeft", 1); step("left_last")
        standing(v, "boxCurtainLeft", 0); step("right_only")
        standing(v, "boxCurtainRight", 0); standing(v, "boxRearDoors", 0); step("all_closed")
        step("unchanged")
        -- loaded with both open: the left counts as opened last
        local w = withUal(newTruck(), newUal())
        w.spec_universalAutoload = {isAutoloadAvailable = true}
        BoxTruckBody.onPostLoad(w, nil)
        standing(w, "boxCurtainLeft", 1); standing(w, "boxCurtainRight", 1)
        BoxTruckBody.onUpdate(w, 16, false, false, false)
        out.loaded = {w.spec_universalAutoload.currentTipside, w.spec_universalAutoload.currentLoadside}
        -- moving parts keep the truck active
        v.raised = 0; moving(v, "boxRearDoors", 1, 0.5); BoxTruckBody.onUpdate(v, 16, false, false, false)
        out.raisedMoving = v.raised
        v.raised = 0; standing(v, "boxRearDoors", 1); BoxTruckBody.onUpdate(v, 16, false, false, false)
        out.raisedStill = v.raised
        -- only the server
        local c = withUal(newTruck({server = false}), newUal())
        c.spec_universalAutoload = {isAutoloadAvailable = true}
        standing(c, "boxCurtainLeft", 1); BoxTruckBody.onUpdate(c, 16, false, false, false)
        out.client = c.spec_universalAutoload.currentLoadside
        return out end)()''')

    def row(k):
        return lua_list(r[k])
    check(row("closed")[:2] == ["none", "none"], "UAL-110 all closed: load side none; UAL-120 unload side none")
    check(row("doors")[:2] == ["none", "both"], "UAL-110 only the rear doors open: load side both")
    check(row("left")[:2] == ["left", "left"], "UAL-110 only the left curtain open: load left; UAL-120 unload left")
    check(row("both_right_last")[:2] == ["right", "both"],
          "UAL-110 both curtains open: load both; UAL-120 unload to the one opened last (right)")
    check(row("left_again")[:2] == ["left", "left"] and row("right_again")[:2] == ["right", "both"],
          "UAL-120 the right curtain reopened is the last opened")
    check(row("left_last")[:2] == ["left", "both"], "UAL-120 the left curtain reopened is the last opened")
    check(row("right_only")[:2] == ["right", "right"], "UAL-110 only the right curtain open: load right")
    check(row("all_closed")[:2] == ["none", "none"], "UAL-110 closing everything: none")
    check(row("unchanged")[2] == 0 and row("doors")[2] == 1 and row("both_right_last")[2] == 2,
          "UAL-130 Universal Autoload is only called when a side changes")
    check(lua_list(r.loaded) == ["left", "both"], "UAL-120 a savegame with both open starts with the left one")
    check(r.raisedMoving >= 1 and r.raisedStill == 0, "UAL-130 the truck stays active while a part moves")
    check(r.client is None, "UAL-110 only the server sets the sides")


def test_ual_unavailable():
    lua = ual_state()
    r = lua.eval(r'''(function()
        local out = {}
        for i, case in ipairs({"unavailable", "disabled", "noTipFn", "noLoadFn"}) do
            local ual = newUal()
            if case == "noTipFn" then ual.setCurrentTipside = nil end
            if case == "noLoadFn" then ual.setCurrentLoadside = nil end
            local v = withUal(newTruck(), ual)
            v.spec_universalAutoload = {isAutoloadAvailable = case ~= "unavailable", autoloadDisabled = case == "disabled"}
            standing(v, "boxCurtainLeft", 1)
            BoxTruckBody.onUpdate(v, 16, false, false, false)
            out[i] = #ual.calls + (v.spec_universalAutoload.currentLoadside and 100 or 0)
        end
        return out end)()''')
    check(lua_list(r) == [0, 0, 0, 0],
          "UAL-140 no change while Universal Autoload is unavailable, turned off or lacks its functions (%s)"
          % lua_list(r))


def test_box_hooks_pickup():
    lua = ual_state()
    r = lua.eval(r'''(function()
        local ual = newUal(); local orig = function() return "orig" end
        ual.updateLoadingTriggers = orig
        BoxTruckBody.onPreLoad(withUal(newTruck({configFileName = "C:/mods/FS25_BoxTruck_ProEdition/boxTruck.xml"}), ual), nil)
        return {ual.updateLoadingTriggers ~= orig, ual.flatbedProPickupHooked} end)()''')
    check(r[1] is True and r[2] is True, "UAL-200 the Box Truck's setup wraps updateLoadingTriggers too")


def main():
    return run_tests(globals(), "test_box_script")


if __name__ == "__main__":
    sys.exit(main())
