local hide = {effect=true, particle=true, fillVolume=true, emitter=true, Norm=true, exactFillRootNode=true, colPart=true}
local function walk(n)
  local nm = getName(n)
  for k in pairs(hide) do if string.find(nm, k) then setVisibility(n, false) end end
  for i = 0, getNumOfChildren(n) - 1 do walk(getChildAt(n, i)) end
end
walk(ASW)
setTranslation(ASW, -5.6, 0, -1.5)
print("[DUMP] ASW cleaned and moved")
