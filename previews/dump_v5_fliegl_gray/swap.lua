function loadDump(path)
  if DUMP ~= nil then delete(DUMP) end
  DUMP = loadI3DFile(path, false, false, false); link(getRootNode(), DUMP)
  local function walk(n) BASE[getName(n)] = n; for i = 0, getNumOfChildren(n) - 1 do walk(getChildAt(n, i)) end end
  if BASE ~= nil then walk(DUMP) end
  print("[DUMP] loaded " .. path)
end
loadDump("C:/Users/groov/GE_work/dump_v5/dump_v5_C.i3d")
ASW = loadI3DFile("G:/SteamLibrary/steamapps/common/Farming Simulator 25/data/vehicles/fliegl/asw271/asw271.i3d", false, false, false)
link(getRootNode(), ASW); setTranslation(ASW, 5.2, 0, -1.5)
print("[DUMP] ASW 271 reference loaded")
