function loadDump(path)
  if DUMP ~= nil then delete(DUMP) end
  DUMP = loadI3DFile(path, false, false, false); link(getRootNode(), DUMP)
  local function walk(n) BASE[getName(n)] = n; for i = 0, getNumOfChildren(n) - 1 do walk(getChildAt(n, i)) end end
  if BASE ~= nil then walk(DUMP) end
  print("[DUMP] loaded " .. path)
end
loadDump("C:/Users/groov/GE_work/dump_v4/dump_v4_A.i3d")
