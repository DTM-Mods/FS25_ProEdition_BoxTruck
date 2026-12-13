local dir='C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/FS25_BoxTruck/previews/dump_v11_large_lower_doors/'
loadDump(dir..'dumpDetailed.i3d')
local P={0,1.40,-4.40};local RB={0,1.15,.60}
function detailPose(v,mode,deg)
  local other=v=='std' and 'high' or 'std'
  setVisibility(BASE['dump_'..other],false);setVisibility(BASE['dump_'..v],true)
  local root=BASE['dump_'..v];local a=math.rad(deg or 0)
  setTranslation(root,P[1],P[2],P[3]);setRotation(root,0,0,0)
  for _,n in ipairs({'gate_','wallL_','wallR_'}) do setRotation(BASE[n..v],0,0,0) end
  if mode=='rear' then
    setRotation(root,-a,0,0);setRotation(BASE['gate_'..v],a,0,0)
  elseif mode=='left' or mode=='right' then
    local px=mode=='left' and 1.20 or -1.20;local th=mode=='left' and -a or a
    setTranslation(root,px-px*math.cos(th),P[2]-px*math.sin(th),P[3]);setRotation(root,0,0,th)
    setRotation(BASE[(mode=='left' and 'wallL_' or 'wallR_')..v],0,0,-th)
  end
  local ax,ay,az=localToWorld(BASE['ramTop_'..v],0,0,0)
  local dx,dy,dz=ax-RB[1],ay-RB[2],az-RB[3];local L=math.sqrt(dx*dx+dy*dy+dz*dz)
  for i=0,5 do
    local n=BASE[i==0 and 'ramBarrel' or 'ramStage'..i];local offset=i*(L-.85)/5
    setTranslation(n,RB[1]+dx/L*offset,RB[2]+dy/L*offset,RB[3]+dz/L*offset)
    setDirection(n,dx/L,dy/L,dz/L,1,0,0)
  end
  clearSelection();print('[DETAIL] '..v..' '..mode..' ram '..L)
end
local function clean(n)
  for i=0,getNumOfChildren(n)-1 do clean(getChildAt(n,i)) end
  if getHasClassId(n,ClassIds.LIGHT_SOURCE) or getHasClassId(n,ClassIds.CAMERA) then setVisibility(n,false) end
  if getName(n)=='mudMesh' then setVisibility(n,false) end
end
clean(getRootNode())
for _,name in ipairs({'BaseSun','BaseFill'}) do
  local function find(n)
    if getName(n)==name then setVisibility(n,true);setTranslation(n,-100,40,-100) end
    for i=0,getNumOfChildren(n)-1 do find(getChildAt(n,i)) end
  end
  find(getRootNode())
end
detailPose('high','rest',0)
setVisibility(ASW,false); bview(9,6,10,0,2.7,.5,40)





