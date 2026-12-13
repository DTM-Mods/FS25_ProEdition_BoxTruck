from pathlib import Path
import xml.etree.ElementTree as ET,json
R=Path(__file__).resolve().parents[2];O=R/'source/dump_runtime'
scene=ET.parse(O/'expanded_scene.xml').getroot();tags={'TransformGroup','Shape','ReferenceNode','Light','Camera'}
def resolve(path):
    comp,tail=path.split('>');n=list(scene)[int(comp)]
    for p in tail.split('|'):
        if p:n=[c for c in n if c.tag in tags][int(p)]
    return n
vehicle=ET.parse(R/'dumpTruck.xml').getroot()
rows=[]
for e in vehicle.find('i3dMappings'):
    p=e.get('node');n=resolve(p);rows.append('{'+','.join(json.dumps(x) for x in [e.get('id'),p,n.get('name')])+'}')
lua='''
local path=ROOT..'/dumpTruck.i3d'
if RUNTIME~=nil then delete(RUNTIME) end
RUNTIME=loadI3DFile(path,false,false,false);link(getRootNode(),RUNTIME)
RMAP={}
local function at(path)
 local ci,tail=string.match(path,'^(%d+)>(.*)$');local n=getChildAt(RUNTIME,tonumber(ci))
 for id in string.gmatch(tail,'%d+') do
  if tonumber(id)>=getNumOfChildren(n) then return nil end
  n=getChildAt(n,tonumber(id))
 end
 return n
end
local bad=0
for _,row in ipairs(ROWS) do
 local n=at(row[2])
 if n==nil or getName(n)~=row[3] then bad=bad+1;print('[DUMP_ENGINE_BAD] '..row[1]..' '..row[2]..' '..tostring(n and getName(n))) else RMAP[row[1]]=n end
end
local slots=0
local function walk(n)
 if getHasClassId(n,ClassIds.SHAPE) then
  for i=0,getNumOfMaterials(n)-1 do
   if getMaterialSlotName(n,i)=='dumpBucket_color_mat' then slots=slots+1 end
  end
 end
 for i=0,getNumOfChildren(n)-1 do walk(getChildAt(n,i)) end
end
walk(RUNTIME)
print('[DUMP_ENGINE] mappings '..#ROWS..' bad '..bad..' bucketSlots '..slots)
local effectMeshes=0
for name,n in pairs(RMAP) do
 if string.find(name,'dumpFx')==1 then
  local ok,count,vertices=pcall(getShapeVertexPositions,n)
  if ok and count~=nil and count>0 then effectMeshes=effectMeshes+1 else print('[DUMP_FX_BAD] '..name) end
 end
end
print('[DUMP_EFFECTS] loaded meshes '..effectMeshes)
for _,v in ipairs({'std','high'}) do
 local n=RMAP['dumpFill_'..v]
 if n then
  local plane=createFillPlaneShape(n,'runtimeFillCheck',v=='std' and 25000 or 50000,.1,12.5,12.5,.01,.5,.5,false,false)
  print('[DUMP_FILL] '..v..' '..tostring(plane))
  if plane~=nil and plane~=0 then setVisibility(plane,false);delete(plane) end
 end
end
for i=0,getNumOfChildren(getRootNode())-1 do
 local n=getChildAt(getRootNode(),i);local name=getName(n)
 if n~=RUNTIME and name~='BaseSun' and name~='BaseFill' and name~='BaseChassisReview' then setVisibility(n,false) end
end
local function config(v,raised,r,g,b)
 setVisibility(RMAP.dump_std,v=='std');setVisibility(RMAP.dump_high,v=='high')
 for _,variant in ipairs({'std','high'}) do
  setVisibility(RMAP['dumpGuardNormal_'..variant],not raised);setVisibility(RMAP['dumpGuardRaised_'..variant],raised)
 end
 local function paint(n)
  if getHasClassId(n,ClassIds.SHAPE) then
   for i=0,getNumOfMaterials(n)-1 do
    if getMaterialSlotName(n,i)=='dumpBucket_color_mat' then setShaderParameter(n,'colorScale',r,g,b,1,false,i) end
   end
  end
  for i=0,getNumOfChildren(n)-1 do paint(getChildAt(n,i)) end
 end
 paint(RUNTIME)
 setCamera(BASECAM);clearSelection()
end
runtimeConfig=config
config('std',false,.32,.008,.012)
bview(9,6,10,0,2.7,.5,40)
'''
lua='local ROOT='+json.dumps(R.as_posix())+'\nlocal ROWS={'+',\n'.join(rows)+'}\n'+lua
(O/'engine_check.lua').write_text(lua,encoding='utf-8')
# Isolate wheel preview indexing to this runtime vehicle.
wheels=(R/'source/preview_body_wheels.lua').read_text().replace('index(getRootNode())','index(RUNTIME)')
(O/'runtime_wheels.lua').write_text(wheels)
(O/'engine_check.lua').write_text(lua+'\nsource('+json.dumps((O/'runtime_wheels.lua').as_posix())+')\nlocal function clean(n) if getName(n)=="mudMesh" then setVisibility(n,false) end;for i=0,getNumOfChildren(n)-1 do clean(getChildAt(n,i)) end end;clean(RUNTIME)\n')
print('engine check prepared',len(rows),'mappings')
