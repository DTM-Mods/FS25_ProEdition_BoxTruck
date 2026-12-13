"""Shared helpers for the offline tests: paths, check(), the mod's data files, and a Lua 5.1 state (lupa) with
small stubs for the engine globals the scripts use and the mod's three real scripts loaded in modDesc order.
Not a test itself; the test_*.py files import it."""
import fnmatch
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True

try:
    import lupa.lua51 as lupa_rt
except ImportError:  # lupa built without Lua 5.1: the default runtime (5.4/5.5, stricter)
    import lupa as lupa_rt

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD_NAME = "FS25_BoxTruck_ProEdition"
MOD_DIR = "C:/mods/" + MOD_NAME + "/"
# GIANTS Lua knows `continue`; same transformation as .github/ci/fs25_mod.py (line numbers stay)
CONTINUE_RE = re.compile(r"(?<![\w.:'\"])continue(?![\w])")

FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


def path(*p):
    return os.path.join(PROJ, *p)


def read(name):
    with open(path(name), encoding="utf-8") as fh:
        return fh.read()


def xml(name):
    return ET.parse(path(name)).getroot()


def modignore():
    pats = []
    if os.path.isfile(path(".modignore")):
        for line in read(".modignore").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                pats.append(line)
    return pats


DEV_DIRS = ("source/", "reference/", "tools/", "tests/", "dev/", "docs/", "modhub/", "previews/", "chat_history/",
            "releases/", "screenshots/", ".github/")


def shipped(rel):
    """True when the file exists and the build doesn't leave it out (.modignore, development folders, .md)."""
    rel = rel.replace("\\", "/")
    return (os.path.isfile(path(rel)) and not rel.startswith(DEV_DIRS) and not rel.endswith(".md")
            and not any(fnmatch.fnmatch(rel, p) for p in modignore()))


def dds(rel):
    """(width, height, mipmaps, fourcc, dx10 format) of a .dds."""
    with open(path(rel), "rb") as fh:
        head = fh.read(148)
    assert head[:4] == b"DDS ", rel
    h = int.from_bytes(head[12:16], "little")
    w = int.from_bytes(head[16:20], "little")
    mips = int.from_bytes(head[28:32], "little")
    fourcc = head[84:88] if int.from_bytes(head[80:84], "little") & 0x4 else b""
    dx10 = int.from_bytes(head[128:132], "little") if fourcc == b"DX10" else None
    return w, h, mips, fourcc, dx10


def l10n(lang="en"):
    """The modDesc texts: {name: text}."""
    out = {}
    for t in xml("modDesc.xml").iter("text"):
        el = t.find(lang)
        out[t.get("name")] = el.text if el is not None else None
    return out


def lua_source(rel):
    return CONTINUE_RE.sub("do end", read(rel))


def script_order():
    """The mod's scripts in the order the game loads them: extra source files, then specializations."""
    md = xml("modDesc.xml")
    files = [s.get("filename") for s in md.iter("sourceFile")]
    files += [s.get("filename") for s in md.findall("specializations/specialization")]
    return files


STUBS = r'''
g_currentModName = MOD_NAME
g_currentModDirectory = MOD_DIR
g_modsDirectory = "C:/mods/"
LOG = {}
function Class(members, base)
    setmetatable(members, {__index = base})
    return {__index = members}
end
Event = {new = function(mt) return setmetatable({}, mt) end}
EVENT_CLASSES = {}
function InitEventClass(cls, name) EVENT_CLASSES[name] = cls end
AnimatedVehicle = {name = "AnimatedVehicle"}
SpecializationUtil = {
    hasSpecialization = function(spec, list)
        for _, s in ipairs(list) do if s == spec then return true end end
        return false
    end,
    registerEventListener = function(vt, name, spec) table.insert(vt.listeners, name) end,
    registerOverwrittenFunction = function(vt, name, fn) vt.overwritten[name] = fn end,
    registerFunction = function(vt, name, fn) vt.functions[name] = fn end,
}
function newVehicleType() return {listeners = {}, overwritten = {}, functions = {}} end
XMLValueType = {FLOAT = "FLOAT", INT = "INT", BOOL = "BOOL", STRING = "STRING"}
SCHEMA = {}
Vehicle = {xmlSchemaSavegame = {register = function(self, t, p, desc, default)
    table.insert(SCHEMA, {type = t, path = p, default = default})
end}}
InputAction = {IMPLEMENT_EXTRA2 = "IMPLEMENT_EXTRA2", IMPLEMENT_EXTRA4 = "IMPLEMENT_EXTRA4",
    TOGGLE_TIPSIDE = "TOGGLE_TIPSIDE"}
GS_PRIO_NORMAL = "GS_PRIO_NORMAL"
TEXTS = {}
g_i18n = {
    getText = function(self, key) return TEXTS[key] or ("MISSING " .. key) end,
    convertText = function(self, text, modName) return "converted(" .. tostring(text) .. "," .. tostring(modName) .. ")" end,
}
INPUT = {texts = {}, prios = {}}
g_inputBinding = {
    setActionEventText = function(self, id, text) INPUT.texts[id] = text end,
    setActionEventTextPriority = function(self, id, prio) INPUT.prios[id] = prio end,
}
Logging = {
    xmlWarning = function(xmlFile, fmt, ...) table.insert(LOG, {"warning", string.format(fmt, ...)}) end,
    error = function(fmt, ...) table.insert(LOG, {"error", string.format(fmt, ...)}) end,
    info = function(fmt, ...) table.insert(LOG, {"info", string.format(fmt, ...)}) end,
}

-- scene graph
function node(name, visible)
    return {name = name, children = {}, visible = visible ~= false, shader = nil, shaderLog = {}}
end
function getName(n) return n.name end
function getNumOfChildren(n) return #n.children end
function getChildAt(n, i) return n.children[i + 1] end
function setVisibility(n, v) assert(n ~= nil, "setVisibility on nil"); n.visible = v end
function setTranslation(n, x, y, z) n.translation = {x, y, z} end
function link(parent, n)
    assert(parent.children ~= nil, "link needs a scene node, not an i3d mapping record")
    if n.parent ~= nil then
        for i, c in ipairs(n.parent.children) do if c == n then table.remove(n.parent.children, i) break end end
    end
    table.insert(parent.children, n)
    n.parent = parent
end
DELETED = {}
function delete(n) table.insert(DELETED, n) end
function setShaderParameter(n, name, x, y, z, w, shared)
    n.shader = {name = name, x, y, z, w, shared = shared}
    table.insert(n.shaderLog, {x, y})
end
function findNode(root, name)
    if root.name == name then return root end
    for _, c in ipairs(root.children) do
        local f = findNode(c, name)
        if f ~= nil then return f end
    end
end

-- gatheredCurtains.i3d, built from the real file by the Python side (ASSET_SPEC)
I3D = {loads = {}, released = {}, fail = false, nextId = 73}
function buildTree(spec)
    local n = node(spec.name, spec.visible)
    for _, c in ipairs(spec.children or {}) do link(n, buildTree(c)) end
    return n
end
g_i3DManager = {
    loadSharedI3DFile = function(self, filename, a, b)
        table.insert(I3D.loads, filename)
        if I3D.fail then return 0, nil end
        local root = node("asset")
        for _, c in ipairs(ASSET_SPEC) do link(root, buildTree(c)) end
        I3D.lastRoot = root
        I3D.nextId = I3D.nextId + 1
        return root, I3D.nextId
    end,
    releaseSharedI3DFile = function(self, id) table.insert(I3D.released, id) end,
}

-- network streams: a list of {kind, value, bits}
NetworkUtil = {
    writeNodeObject = function(s, obj) table.insert(s, {"node", obj}) end,
    readNodeObject = function(s) s.pos = (s.pos or 0) + 1; return s[s.pos][2] end,
}
STREAM_ERRORS = {}
function streamWriteUIntN(s, v, bits)
    if v < 0 or v >= 2 ^ bits or v ~= math.floor(v) then table.insert(STREAM_ERRORS, "uint " .. v .. "/" .. bits) end
    table.insert(s, {"uint", v, bits})
end
function streamReadUIntN(s, bits)
    s.pos = (s.pos or 0) + 1
    local e = s[s.pos]
    if e[1] ~= "uint" or e[3] ~= bits then table.insert(STREAM_ERRORS, "read uint" .. bits .. " got " .. e[1]) end
    return e[2]
end
function streamWriteFloat32(s, v) table.insert(s, {"float", v}) end
function streamReadFloat32(s)
    s.pos = (s.pos or 0) + 1
    local e = s[s.pos]
    if e[1] ~= "float" then table.insert(STREAM_ERRORS, "read float got " .. e[1]) end
    return e[2]
end

-- the shop (ProEditionStoreCategory.lua wraps these two at load time)
SHOP_CALLS = {}
StoreManager = {
    loadMapData = function(self, ...) table.insert(SHOP_CALLS, {"loadMapData", ...}); return "mapResult" end,
    loadItem = function(self, ...)
        if SHOP_ITEM_PEEK ~= nil then SHOP_ITEM_PEEK() end
        table.insert(SHOP_CALLS, {"loadItem", ...}); return "itemResult"
    end,
}
Utils = {overwrittenFunction = function(old, new) return function(self, ...) return new(self, old, ...) end end}
-- the configuration screen (ProEditionStoreCategory.lua wraps processStoreItemConfigurations): it builds
-- self.configSelection.options, one list of rows per configuration set; SCS_BUILD fills them in the tests
SCS_BUILD = nil
ShopConfigScreen = {processStoreItemConfigurations = function(self, storeItem, vehicle, saleItem)
    self.configSelection = {options = {}}
    if SCS_BUILD ~= nil then SCS_BUILD(self, storeItem, vehicle, saleItem) end
    return "configResult"
end}
XML_FAIL = false
XMLFile = {load = function(name, filename)
    if XML_FAIL then return nil end
    return MODDESC_XML(name, filename)
end}
'''


def asset_spec(lua):
    """gatheredCurtains.i3d's scene as nested Lua tables {name, visible, children}."""
    root = xml("gatheredCurtains.i3d").find("Scene")

    def conv(el):
        kids = [conv(c) for c in el if c.get("name")]
        return lua.table_from({"name": el.get("name"), "visible": el.get("visibility") != "false",
                               "children": lua.table_from(kids)})
    return lua.table_from([conv(c) for c in root])


def i3d_subtree(i3d_name, node_name):
    """A node of an i3d and everything under it, as nested dicts {name, visible, children}."""
    scene = xml(i3d_name).find("Scene")
    found = [n for n in scene.iter() if n.get("name") == node_name]
    assert len(found) == 1, node_name

    def conv(el):
        return {"name": el.get("name"), "visible": el.get("visibility") != "false",
                "children": [conv(c) for c in el if c.get("name")]}
    return conv(found[0])


def to_lua(lua, value):
    if isinstance(value, dict):
        return lua.table_from({k: to_lua(lua, v) for k, v in value.items()})
    if isinstance(value, list):
        return lua.table_from([to_lua(lua, v) for v in value])
    return value


def new_lua():
    """A Lua 5.1 state with the stubs and the mod's real scripts loaded in modDesc order."""
    lua = lupa_rt.LuaRuntime(unpack_returned_tuples=True)
    g = lua.globals()
    g.MOD_NAME = MOD_NAME
    g.MOD_DIR = MOD_DIR
    lua.execute(STUBS)
    texts = l10n("en")
    for k, v in texts.items():
        g.TEXTS[k] = v
    g.ASSET_SPEC = asset_spec(lua)
    # curtain nodes of boxTruck.i3d (closed curtain and open pivot of each side), from the real file
    curtains = {}
    for side in ("Left", "Right"):
        for kind in ("Closed", "Open"):
            name = "curtain%s%s" % (side, kind)
            curtains[name] = to_lua(lua, i3d_subtree("boxTruck.i3d", name))
    g.CURTAIN_SPECS = lua.table_from(curtains)
    g.MODDESC_XML = make_moddesc_xml(lua)
    for rel in script_order():
        lua.execute(lua_source(rel))
    return lua


def make_moddesc_xml(lua):
    """XMLFile.load for modDesc.xml: answers iterator/getString from the real file's storeCategories."""
    md = xml("modDesc.xml")
    data = {}
    for tag in ("storeType", "storeCategory"):
        data["modDesc.storeCategories." + tag] = [dict(e.attrib) for e in md.findall("storeCategories/" + tag)]
    g = lua.globals()
    g.MODDESC_DATA = to_lua(lua, data)
    lua.execute(r'''
    XML_LOADS = {}
    function MODDESC_XML(name, filename)
        table.insert(XML_LOADS, filename)
        local f = {deleted = false}
        function f:iterator(p)
            local list = MODDESC_DATA[p] or {}
            local i = 0
            return function()
                i = i + 1
                if list[i] ~= nil then return i, p .. "(" .. (i - 1) .. ")" end
            end
        end
        function f:getString(key)
            local p, idx, attr = string.match(key, "^(.-)%((%d+)%)#(.+)$")
            local list = MODDESC_DATA[p]
            local e = list and list[tonumber(idx) + 1]
            return e and e[attr]
        end
        function f:delete() self.deleted = true; XML_DELETED = (XML_DELETED or 0) + 1 end
        return f
    end
    ''')
    return g.MODDESC_XML


def lua_list(t):
    return [t[i] for i in range(1, len(t) + 1)] if t is not None else []


def run_tests(module_globals, label):
    tests = [v for k, v in sorted(module_globals.items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        try:
            t()
        except Exception as e:  # a crash in one test is a failure, the others still run
            FAILS.append("%s crashed: %r" % (t.__name__, e))
            print("FAIL %s crashed: %r" % (t.__name__, e))
    print("%s: %d checks, %d failed" % (label, COUNT[0], len(FAILS)))
    return 1 if FAILS else 0
