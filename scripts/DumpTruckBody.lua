-- Configuration coordination only. Native Trailer/AnimatedVehicle handle tipping and networking.
DumpTruckBody = {}

function DumpTruckBody.prerequisitesPresent(specializations)
    return true
end

function DumpTruckBody.registerEventListeners(vehicleType)
    SpecializationUtil.registerEventListener(vehicleType, "onPreLoad", DumpTruckBody)
    SpecializationUtil.registerEventListener(vehicleType, "onPostLoad", DumpTruckBody)
end

function DumpTruckBody:onPreLoad(savegame)
    -- One size choice controls all cargo systems, including older/incomplete saved configs.
    local size = self.configurations.fillUnit == 2 and 2 or 1
    self.configurations.fillVolume = size
    self.configurations.dischargeable = size
end

-- onPostLoad runs before the vehicle is added to physics (Vehicle.lua onFinishedLoading), so the raised
-- front collision scale is in place on the server too, not only on joining clients.
function DumpTruckBody:onPostLoad(savegame)
    local configs = self.configurations
    local raised = configs.design == 1 or (configs.design2 or 1) >= 3 or (configs.design4 or 1) > 1
    local function node(name)
        local entry = self.i3dMappings[name]
        if type(entry) == "table" then return entry.nodeId end
        return entry
    end
    for _, variant in ipairs({"std", "high"}) do
        local normalNode = node("dumpGuardNormal_" .. variant)
        local raisedNode = node("dumpGuardRaised_" .. variant)
        if normalNode ~= nil and normalNode ~= 0 then setVisibility(normalNode, not raised) end
        if raisedNode ~= nil and raisedNode ~= 0 then setVisibility(raisedNode, raised) end
        local frontCollision = node("dumpColFront_" .. variant)
        if frontCollision ~= nil and frontCollision ~= 0 then
            setScale(frontCollision, 1, raised and (1 + 0.9 / 2.54) or 1, 1)
        end
    end
end
