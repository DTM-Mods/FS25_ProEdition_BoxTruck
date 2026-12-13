local P = {0, 1.40, -4.40}
local RB = {0, 1.15, 0.60}
function dpose(v, mode, deg)
  local other = (v == 'std') and 'high' or 'std'
  setVisibility(BASE['dump_' .. other], false); setVisibility(BASE['dump_' .. v], true)
  local root = BASE['dump_' .. v]; local a = math.rad(deg or 0)
  setTranslation(root, P[1], P[2], P[3]); setRotation(root, 0, 0, 0)
  for _, n in ipairs({'gate_', 'wallL_', 'wallR_'}) do setRotation(BASE[n .. v], 0, 0, 0) end
  if mode == 'rear' then
    setRotation(root, -a, 0, 0); setRotation(BASE['gate_' .. v], a, 0, 0)
  elseif mode == 'left' or mode == 'right' then
    local px = (mode == 'left') and 1.20 or -1.20
    local th = (mode == 'left') and -a or a
    local dx, dy = P[1] - px, 0
    setTranslation(root, px + dx * math.cos(th) - dy * math.sin(th), P[2] + dx * math.sin(th) + dy * math.cos(th), P[3])
    setRotation(root, 0, 0, th)
    setRotation(BASE[((mode == 'left') and 'wallL_' or 'wallR_') .. v], 0, 0, -th)
  end
  local ax, ay, az = localToWorld(BASE['ramTop_' .. v], 0, 0, 0)
  local dx, dy, dz = ax - RB[1], ay - RB[2], az - RB[3]
  local L = math.sqrt(dx * dx + dy * dy + dz * dz)
  for _, n in ipairs({'ramBarrel', 'ramRod'}) do
    setTranslation(BASE[n], RB[1], RB[2], RB[3]); setDirection(BASE[n], dx / L, dy / L, dz / L, 1, 0, 0)
  end
  setScale(BASE.ramRod, 1, 1, L)
  clearSelection()
  print(string.format("[DUMP] %s %s %d ram %.2f m", v, mode, deg or 0, L))
end
