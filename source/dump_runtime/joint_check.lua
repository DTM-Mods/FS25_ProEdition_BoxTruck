local root=loadI3DFile([[C:/Users/groov/OneDrive/Documents/My Games/FarmingSimulator2025/MOD PROJECTS/FS25_BoxTruck/assets/dumpTruck/body.i3d]],false,false,false)
link(getRootNode(),root)
local function find(n,name) if getName(n)==name then return n end for i=0,getNumOfChildren(n)-1 do local r=find(getChildAt(n,i),name) if r then return r end end end
local function chk(tag) local s5=find(root,"ramStage5");local ct=find(root,"ramCrossTop");local b=find(root,"ramBarrel");local cb=find(root,"ramCrossBottom")
 local ax,ay,az=localToWorld(s5,0,0,0.93);local bx,by,bz=getWorldTranslation(ct);local px,py,pz=localDirectionToWorld(s5,1,0,0);local qx,qy,qz=localDirectionToWorld(ct,0,1,0)
 local cx,cy,cz=localToWorld(b,0,0,-0.08);local dx,dy,dz=getWorldTranslation(cb);local ex,ey,ez=localDirectionToWorld(b,1,0,0);local fx,fy,fz=localDirectionToWorld(cb,0,1,0)
 print(string.format("[DUMP_JOINT] %s top gap %.4f pinDot %.4f | bottom gap %.4f pinDot %.4f",tag,math.sqrt((ax-bx)^2+(ay-by)^2+(az-bz)^2),math.abs(px*qx+py*qy+pz*qz),math.sqrt((cx-dx)^2+(cy-dy)^2+(cz-dz)^2),math.abs(ex*fx+ey*fy+ez*fz))) end
chk("rest")
do local n=find(root,"dump_std");setTranslation(n,0.000000,1.400000,-4.400000);setRotation(n,-0.872665,0.000000,0.000000) end
do local n=find(root,"dump_high");setTranslation(n,0.000000,1.400000,-4.400000);setRotation(n,-0.872665,0.000000,0.000000) end
do local n=find(root,"ramBarrel");setTranslation(n,0.000000,1.214806,0.553094);setRotation(n,3.141593,-0.944282,1.570796) end
do local n=find(root,"ramStage1");setTranslation(n,0.000000,1.701151,0.201083);setRotation(n,3.141593,-0.944282,1.570796) end
do local n=find(root,"ramStage2");setTranslation(n,0.000000,2.187495,-0.150929);setRotation(n,3.141593,-0.944282,1.570796) end
do local n=find(root,"ramStage3");setTranslation(n,0.000000,2.673839,-0.502940);setRotation(n,3.141593,-0.944282,1.570796) end
do local n=find(root,"ramStage4");setTranslation(n,0.000000,3.160184,-0.854951);setRotation(n,3.141593,-0.944282,1.570796) end
do local n=find(root,"ramStage5");setTranslation(n,0.000000,3.646528,-1.206963);setRotation(n,3.141593,-0.944282,1.570796) end
do local n=find(root,"ramCrossBottom");setTranslation(n,0.000000,1.150000,0.600000);setRotation(n,0.944282,-0.000000,0.000000) end
do local n=find(root,"ramCrossTop");setTranslation(n,0.000000,4.399899,-1.752245);setRotation(n,0.944282,-0.000000,0.000000) end
chk("Back full")
do local n=find(root,"dump_std");setTranslation(n,0.351472,2.248528,-4.400000);setRotation(n,0.000000,0.000000,-0.785398) end
do local n=find(root,"dump_high");setTranslation(n,0.351472,2.248528,-4.400000);setRotation(n,0.000000,0.000000,-0.785398) end
do local n=find(root,"ramBarrel");setTranslation(n,0.015371,1.206271,0.545252);setRotation(n,2.948252,-0.799115,1.570796) end
do local n=find(root,"ramStage1");setTranslation(n,0.032711,1.269751,0.483490);setRotation(n,2.948252,-0.799115,1.570796) end
do local n=find(root,"ramStage2");setTranslation(n,0.050052,1.333230,0.421729);setRotation(n,2.948252,-0.799115,1.570796) end
do local n=find(root,"ramStage3");setTranslation(n,0.067392,1.396710,0.359967);setRotation(n,2.948252,-0.799115,1.570796) end
do local n=find(root,"ramStage4");setTranslation(n,0.084732,1.460190,0.298205);setRotation(n,2.948252,-0.799115,1.570796) end
do local n=find(root,"ramStage5");setTranslation(n,0.102072,1.523669,0.236444);setRotation(n,-2.771710,-0.746621,0.785398) end
do local n=find(root,"ramCrossBottom");setTranslation(n,0.000000,1.150000,0.600000);setRotation(n,0.799115,-0.000000,0.000000) end
do local n=find(root,"ramCrossTop");setTranslation(n,0.280761,2.177817,-0.400000);setRotation(n,0.746621,-0.000000,-0.785398) end
chk("Left full")
