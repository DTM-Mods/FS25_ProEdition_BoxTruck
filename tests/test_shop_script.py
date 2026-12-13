"""Offline tests of scripts/ProEditionStoreCategory.lua (docs/specs/shop.md): the mod's real scripts run in Lua 5.1
(lupa) with a stub StoreManager; XMLFile.load answers from the real modDesc.xml's <storeCategories>.
Usage: python tests/test_shop_script.py        exit code 0 = all passed"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import check, lua_list, new_lua, run_tests, MOD_DIR, MOD_NAME  # noqa: E402

PRELUDE = r'''
SM_LOG = {}
function newStore(winston, existing)
    local sm = {categoryTypesByName = {}, cats = {}}
    if winston then sm.categoryTypesByName.WINSTON9587MODS = {} end
    if existing then for k, v in pairs(existing) do sm.cats[k] = v end end
    function sm:loadCategoryType(xmlFile, key, dir)
        table.insert(SM_LOG, "type " .. key .. " " .. xmlFile:getString(key .. "#name") .. " " .. xmlFile:getString(key .. "#title")
            .. " after " .. tostring(xmlFile:getString(key .. "#insertAfter")))
        self.categoryTypesByName[xmlFile:getString(key .. "#name")] = {}
    end
    function sm:loadCategoryFromXML(xmlFile, key, dir, env)
        table.insert(SM_LOG, "tile " .. xmlFile:getString(key .. "#name") .. " in " .. xmlFile:getString(key .. "#type") .. " " .. dir .. " " .. env)
        self.cats[xmlFile:getString(key .. "#name")] = xmlFile:getString(key .. "#type")
    end
    function sm:addCategory(name, title, image, typ, dir, after)
        table.insert(SM_LOG, table.concat({"add", name, title, image, typ, dir, after}, "|"))
        self.cats[name] = typ
    end
    function sm:getCategoryByName(n) return self.cats[n] end
    return sm
end
function loadItem(sm, file, baseDir, env) return StoreManager.loadItem(sm, file, baseDir, env, "extra") end
'''


def lua_state():
    lua = new_lua()
    lua.execute(PRELUDE)
    return lua


def run(lua, code):
    lua.execute("SM_LOG = {}; SHOP_CALLS = {}; XML_LOADS = {}; XML_DELETED = 0")
    lua.execute(code)
    g = lua.globals()
    return lua_list(g.SM_LOG), [lua_list(c) for c in lua_list(g.SHOP_CALLS)]


def test_wrappers():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local sm = newStore(false)
        SHOP_CALLS = {}
        local a = StoreManager.loadMapData(sm, "m1", "m2")
        local b = StoreManager.loadItem(sm, "data/x.xml", "", "env", "e1")
        return {a, b, SHOP_CALLS} end)()''')
    calls = [lua_list(c) for c in lua_list(r[3])]
    check(r[1] == "mapResult" and r[2] == "itemResult", "SHOP-100 both wrappers return the game's result")
    check(calls == [["loadMapData", "m1", "m2"], ["loadItem", "data/x.xml", "", "env", "e1"]],
          "SHOP-100 both wrappers pass all arguments on (%s)" % calls)


def test_own_section():
    lua = lua_state()
    log, calls = run(lua, r'''
        SM = newStore(false)
        StoreManager.loadMapData(SM)
        BEFORE = #SM_LOG
        loadItem(SM, "data/vehicles/x.xml", "data/", nil)
        loadItem(SM, "other.xml", "C:/mods/Other/", "Other")
        AFTER_OTHERS = #SM_LOG
        loadItem(SM, "boxTruck.xml", "C:/mods/FS25_BoxTruck_ProEdition/", "FS25_BoxTruck_ProEdition")
        loadItem(SM, "flatbedTruck.xml", "C:/mods/FS25_BoxTruck_ProEdition/", "FS25_BoxTruck_ProEdition")''')
    g = lua.globals()
    check(g.BEFORE == 0 and g.AFTER_OTHERS == 0, "SHOP-110 items of the game or other mods don't register the tile")
    want = ["type modDesc.storeCategories.storeType(0) PROPAINEX Pro Edition after DRIVABLES",
            "tile PROEDITIONTRUCKS in PROPAINEX %s %s" % (MOD_DIR, MOD_NAME)]
    check(log == want, "SHOP-140 without Winston9587: own section from modDesc, then the tile into it (%s)" % log)
    item_calls = [c for c in calls if c[0] == "loadItem"]
    check([c[1] for c in item_calls] == ["data/vehicles/x.xml", "other.xml", "boxTruck.xml", "flatbedTruck.xml"],
          "SHOP-110 every item still loads")
    check(g.XML_DELETED == 1, "SHOP-110 modDesc is read once and closed")


def test_registered_before_item():
    lua = lua_state()
    r = lua.eval(r'''(function()
        local sm = newStore(false); StoreManager.loadMapData(sm)
        SM_LOG = {}
        -- the game's loadItem (the stub) notes whether the tile is there when it runs
        HOOK_SEEN = nil
        local before = SHOP_ITEM_PEEK
        SHOP_ITEM_PEEK = function() HOOK_SEEN = sm.cats.PROEDITIONTRUCKS end
        loadItem(sm, "boxTruck.xml", "x/", "FS25_BoxTruck_ProEdition")
        SHOP_ITEM_PEEK = before
        return {HOOK_SEEN, #SM_LOG} end)()''')
    check(r[1] == "PROPAINEX" and r[2] == 2, "SHOP-110 the tile exists when the first item of the mod loads")
    # by base directory alone
    log, _ = run(lua, r'''SM = newStore(false); StoreManager.loadMapData(SM)
        loadItem(SM, "boxTruck.xml", "C:/mods/FS25_BoxTruck_ProEdition/", "someOtherEnv")''')
    check(len(log) == 2, "SHOP-110 the mod's folder alone also registers the tile")


def test_once_per_map():
    lua = lua_state()
    log, _ = run(lua, r'''SM = newStore(false); StoreManager.loadMapData(SM)
        loadItem(SM, "boxTruck.xml", "", "FS25_BoxTruck_ProEdition")
        SM.cats = {}; SM.categoryTypesByName = {}
        loadItem(SM, "flatbedTruck.xml", "", "FS25_BoxTruck_ProEdition")
        N1 = #SM_LOG
        StoreManager.loadMapData(SM)
        loadItem(SM, "boxTruck.xml", "", "FS25_BoxTruck_ProEdition")''')
    g = lua.globals()
    check(g.N1 == 2, "SHOP-120 later items of the mod don't register again")
    check(len(log) == 4, "SHOP-120 a new map (loadMapData) registers again")


def test_beside_winston():
    lua = lua_state()
    log, _ = run(lua, r'''SM = newStore(false); StoreManager.loadMapData(SM)
        SM.categoryTypesByName.WINSTON9587MODS = {}   -- Winston's own loadMapData hook runs after ours
        loadItem(SM, "boxTruck.xml", "", "FS25_BoxTruck_ProEdition")''')
    want = ["add|PROEDITIONTRUCKS|converted(Pro Edition Trucks,%s)|store_boxTruck.dds|WINSTON9587MODS|%s|WINSTON9587MODS"
            % (MOD_NAME, MOD_DIR)]
    check(log == want, "SHOP-130 with Winston9587's section the tile goes after his tile, no own section (%s)" % log)


def test_existing():
    lua = lua_state()
    log, _ = run(lua, r'''SM = newStore(false, {PROEDITIONTRUCKS = "SOMEWHERE"}); SM.categoryTypesByName.PROPAINEX = {}
        StoreManager.loadMapData(SM)
        loadItem(SM, "boxTruck.xml", "", "FS25_BoxTruck_ProEdition")''')
    check(log == [], "SHOP-140 an existing section isn't created again; SHOP-150 an existing tile isn't added again (%s)"
          % log)
    log, _ = run(lua, r'''SM = newStore(true, {PROEDITIONTRUCKS = "SOMEWHERE"})
        StoreManager.loadMapData(SM)
        loadItem(SM, "boxTruck.xml", "", "FS25_BoxTruck_ProEdition")''')
    check(log == [], "SHOP-150 beside Winston9587 an existing tile isn't added again")


def test_moddesc_unreadable():
    lua = lua_state()
    r = lua.eval(r'''(function()
        XML_FAIL = true; SM_LOG = {}; SHOP_CALLS = {}
        local sm = newStore(false); StoreManager.loadMapData(sm)
        local ok, res = pcall(loadItem, sm, "boxTruck.xml", "", "FS25_BoxTruck_ProEdition")
        XML_FAIL = false
        return {ok, res, #SM_LOG, SHOP_CALLS[#SHOP_CALLS][1]} end)()''')
    check(r[1] is True and r[2] == "itemResult" and r[3] == 0 and r[4] == "loadItem",
          "SHOP-160 an unreadable modDesc registers nothing and the item still loads")
    r = lua.eval(r'''(function()
        XML_FAIL = true; SM_LOG = {}; XML_LOADS = {}
        local sm = newStore(false); StoreManager.loadMapData(sm)
        loadItem(sm, "boxTruck.xml", "", "FS25_BoxTruck_ProEdition")
        XML_FAIL = false
        loadItem(sm, "flatbedTruck.xml", "", "FS25_BoxTruck_ProEdition")
        local sameMap = #SM_LOG
        StoreManager.loadMapData(sm)
        loadItem(sm, "boxTruck.xml", "", "FS25_BoxTruck_ProEdition")
        return {sameMap, #SM_LOG} end)()''')
    check(r[1] == 2 and r[2] == 2,
          "SHOP-160 after a failed read the next item of the mod tries again and registers the tile (%s)"
          % list(r.values()))


ROWS = r'''
function rows(list) local t = {} for _, n in ipairs(list) do table.insert(t, {name = n, texts = {n}}) end return t end
function names(list) local t = {} for _, o in ipairs(list) do table.insert(t, o.name) end return table.concat(t, ",") end
function configure(item, sets)
    SCS_BUILD = function(self) for _, s in ipairs(sets) do table.insert(self.configSelection.options, rows(s)) end end
    local screen = {}
    local r = ShopConfigScreen.processStoreItemConfigurations(screen, item, "veh", "sale")
    local out = {}
    for _, list in ipairs(screen.configSelection.options) do table.insert(out, names(list)) end
    return r, table.concat(out, " | ")
end
DUMP = {xmlFilename = MOD_DIR .. "dumpTruck.xml", customEnvironment = MOD_NAME}
UP = {xmlFilename = string.upper(MOD_DIR .. "dumpTruck.xml"), customEnvironment = MOD_NAME}
'''


def configure(lua, item, sets):
    lua.globals().SETS = lua.table_from([lua.table_from(s) for s in sets])
    return lua.eval("{configure(%s, SETS)}" % item)


def test_capacity_under_engine():
    lua = lua_state()
    lua.execute(ROWS)
    r = configure(lua, "DUMP", [["motor", "wheel", "design", "design2", "fillUnit", "design3"]])
    check(r[2] == "motor,fillUnit,wheel,design,design2,design3",
          "DUMP-220 Capacity comes second, directly under Engine setup; the rest keep their order (%s)" % r[2])
    check(r[1] == "configResult", "DUMP-220 the screen's own result is returned")
    r = configure(lua, "DUMP", [["motor", "fillUnit", "wheel"], ["wheel", "design", "motor", "fillUnit"]])
    check(r[2] == "motor,fillUnit,wheel | wheel,design,motor,fillUnit",
          "DUMP-220 every configuration set: in place stays, otherwise directly under Engine setup (%s)" % r[2])
    r = configure(lua, "DUMP", [["design", "wheel", "fillUnit"]])
    check(r[2] == "fillUnit,design,wheel", "DUMP-220 no Engine setup row: Capacity comes first (%s)" % r[2])
    r = configure(lua, "DUMP", [["motor", "wheel", "design"]])
    check(r[2] == "motor,wheel,design", "DUMP-220 no Capacity row: nothing added or moved (%s)" % r[2])
    r = configure(lua, "UP", [["motor", "wheel", "fillUnit"]])
    check(r[2] == "motor,fillUnit,wheel", "DUMP-220 the path match ignores letter case (%s)" % r[2])
    others = (("our Box Truck", '{xmlFilename = MOD_DIR .. "boxTruck.xml", customEnvironment = MOD_NAME}'),
              ("a game vehicle", '{xmlFilename = "data/vehicles/x/dumpTruck.xml"}'),
              ("another mod's dumpTruck.xml", '{xmlFilename = "C:/mods/Other/dumpTruck.xml", customEnvironment = "Other"}'))
    for label, item in others:
        r = configure(lua, item, [["motor", "wheel", "fillUnit"]])
        check(r[2] == "motor,wheel,fillUnit", "DUMP-220 %s keeps the game's order (%s)" % (label, r[2]))
    ok = lua.eval(r'''(function()
        SCS_BUILD = function(self) self.configSelection = nil end
        local a = ShopConfigScreen.processStoreItemConfigurations({}, DUMP)
        SCS_BUILD = function(self) self.configSelection.options = {{"x", 5}, rows({"wheel", "fillUnit"})} end
        local s = {}
        local b = ShopConfigScreen.processStoreItemConfigurations(s, DUMP)
        local c = ShopConfigScreen.processStoreItemConfigurations({}, nil)
        return a == "configResult" and b == "configResult" and c == "configResult"
            and names(s.configSelection.options[2]) == "fillUnit,wheel" end)()''')
    check(ok is True, "DUMP-220 no option list, odd rows or no store item: no error, the screen's result is returned")


def main():
    return run_tests(globals(), "test_shop_script")


if __name__ == "__main__":
    sys.exit(main())
