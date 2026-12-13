-- Configuration coordination only. Native Trailer/AnimatedVehicle handle tipping and networking.
-- DUMP-250: the data plate shows one of ten serial numbers, picked at random when the truck is created (or on the first
-- load of a truck saved before it had one), saved with the truck and sent to joining players.
DumpTruckBody = {}
DumpTruckBody.SPEC_NAME = (g_currentModName or "") .. ".dumpTruckBody"
DumpTruckBody.SPEC_TABLE_NAME = "spec_" .. DumpTruckBody.SPEC_NAME
DumpTruckBody.NUM_SERIALS = 10
DumpTruckBody.SERIAL_BITS = 4
-- DUMP-260: the bulk cargo's weight sits in the bucket, not at the chassis' center of mass (which the game uses for fill mass)
DumpTruckBody.CARGO_FILL_UNIT = 4
DumpTruckBody.FILL_HEIGHT = {std = 1.22, high = 2.51}     -- fill box height (dumpFill_<size>, origin at its bottom center)

function DumpTruckBody.prerequisitesPresent(specializations)
    return true
end

function DumpTruckBody.initSpecialization()
    Vehicle.xmlSchemaSavegame:register(XMLValueType.INT, "vehicles.vehicle(?)." .. DumpTruckBody.SPEC_NAME .. "#serial",
        "Data plate serial number 1.." .. DumpTruckBody.NUM_SERIALS)
end

function DumpTruckBody.registerOverwrittenFunctions(vehicleType)
    SpecializationUtil.registerOverwrittenFunction(vehicleType, "updateMass", DumpTruckBody.updateMass)
end

function DumpTruckBody.registerEventListeners(vehicleType)
    SpecializationUtil.registerEventListener(vehicleType, "onPreLoad", DumpTruckBody)
    SpecializationUtil.registerEventListener(vehicleType, "onPostLoad", DumpTruckBody)
    SpecializationUtil.registerEventListener(vehicleType, "onReadStream", DumpTruckBody)
    SpecializationUtil.registerEventListener(vehicleType, "onWriteStream", DumpTruckBody)
end

function DumpTruckBody:onPreLoad(savegame)
    -- One size choice controls all cargo systems, including older/incomplete saved configs.
    local size = self.configurations.fillUnit == 2 and 2 or 1
    self.configurations.fillVolume = size
    self.configurations.dischargeable = size
end

local function mappedNode(vehicle, name)
    local entry = vehicle.i3dMappings ~= nil and vehicle.i3dMappings[name] or nil
    if type(entry) == "table" then return entry.nodeId end
    return entry
end

local function getSpec(vehicle)
    local spec = vehicle[DumpTruckBody.SPEC_TABLE_NAME]
    if spec == nil then
        spec = {}
        vehicle[DumpTruckBody.SPEC_TABLE_NAME] = spec
    end
    return spec
end

local function validSerial(serial)
    return type(serial) == "number" and serial >= 1 and serial <= DumpTruckBody.NUM_SERIALS and serial == math.floor(serial)
end

-- shows serial sticker <serial> on both sizes' plates and hides the other nine
function DumpTruckBody.setSerial(vehicle, serial)
    if not validSerial(serial) then
        serial = math.random(1, DumpTruckBody.NUM_SERIALS)
    end
    getSpec(vehicle).serial = serial
    for _, variant in ipairs({"std", "high"}) do
        for i = 1, DumpTruckBody.NUM_SERIALS do
            local node = mappedNode(vehicle, "dumpSerial" .. i .. "_" .. variant)
            if node ~= nil and node ~= 0 then setVisibility(node, i == serial) end
        end
    end
end

-- onPostLoad runs before the vehicle is added to physics (Vehicle.lua onFinishedLoading), so the raised
-- front collision scale is in place on the server too, not only on joining clients.
function DumpTruckBody:onPostLoad(savegame)
    local configs = self.configurations
    -- Sleeper roof only (no Globetrotter XL): the larger aero parts or a safety frame need the raised guard.
    local raised = (configs.design2 or 1) >= 3 or (configs.design4 or 1) > 1
    for _, variant in ipairs({"std", "high"}) do
        local normalNode = mappedNode(self, "dumpGuardNormal_" .. variant)
        local raisedNode = mappedNode(self, "dumpGuardRaised_" .. variant)
        if normalNode ~= nil and normalNode ~= 0 then setVisibility(normalNode, not raised) end
        if raisedNode ~= nil and raisedNode ~= 0 then setVisibility(raisedNode, raised) end
        local frontCollision = mappedNode(self, "dumpColFront_" .. variant)
        if frontCollision ~= nil and frontCollision ~= 0 then
            setScale(frontCollision, 1, raised and (1 + 0.9 / 2.54) or 1, 1)
        end
    end
    -- saved serial, or a random one for a new truck / a truck saved before it had one
    local serial = nil
    if savegame ~= nil and savegame.xmlFile ~= nil and savegame.key ~= nil then
        serial = savegame.xmlFile:getValue(savegame.key .. "." .. DumpTruckBody.SPEC_NAME .. "#serial")
    end
    DumpTruckBody.setSerial(self, serial)
end

function DumpTruckBody:saveToXMLFile(xmlFile, key, usedModNames)
    local serial = getSpec(self).serial
    if validSerial(serial) then
        xmlFile:setValue(key .. "#serial", serial)
    end
end

-- players joining a game get the server's serial
function DumpTruckBody:onReadStream(streamId, connection)
    DumpTruckBody.setSerial(self, streamReadUIntN(streamId, DumpTruckBody.SERIAL_BITS) + 1)
end

function DumpTruckBody:onWriteStream(streamId, connection)
    local serial = getSpec(self).serial
    if not validSerial(serial) then serial = 1 end
    streamWriteUIntN(streamId, serial - 1, DumpTruckBody.SERIAL_BITS)
end

-- DUMP-260: after the game sets the component masses, move the main component's center of mass to the mass-weighted mix of
-- the truck's own center of mass (the XML value, read before the first change) and the load's center in the bucket.
function DumpTruckBody:updateMass(superFunc, ...)
    local result = superFunc(self, ...)
    if not self.isServer or self.components == nil or self.components[1] == nil then
        return result
    end
    local component = self.components[1]
    local spec = getSpec(self)
    if spec.baseCenterOfMass == nil then
        spec.baseCenterOfMass = {getCenterOfMass(component.node)}
    end
    local base = spec.baseCenterOfMass
    local cargo = 0
    local fillType = self:getFillUnitFillType(DumpTruckBody.CARGO_FILL_UNIT)
    local level = self:getFillUnitFillLevel(DumpTruckBody.CARGO_FILL_UNIT) or 0
    if fillType ~= nil and fillType ~= FillType.UNKNOWN and level > 0 then
        local desc = g_fillTypeManager:getFillTypeByIndex(fillType)
        if desc ~= nil and desc.massPerLiter ~= nil then
            cargo = level * desc.massPerLiter
        end
    end
    local total = (component.defaultMass or 0) + self:getAdditionalComponentMass(component)
    local share = (total > 0 and cargo > 0) and math.min(cargo / total, 1) or 0
    local x, y, z = base[1], base[2], base[3]
    local size = self.configurations.fillUnit == 2 and "high" or "std"
    local fillNode = mappedNode(self, "dumpFill_" .. size)
    if share > 0 and fillNode ~= nil and fillNode ~= 0 then
        local capacity = self:getFillUnitCapacity(DumpTruckBody.CARGO_FILL_UNIT) or 0
        local fraction = capacity > 0 and math.min(level / capacity, 1) or 1
        local cx, cy, cz = localToLocal(fillNode, component.node, 0, fraction * DumpTruckBody.FILL_HEIGHT[size] / 2, 0)
        x = x + (cx - x) * share
        y = y + (cy - y) * share
        z = z + (cz - z) * share
    end
    setCenterOfMass(component.node, x, y, z)
    return result
end
