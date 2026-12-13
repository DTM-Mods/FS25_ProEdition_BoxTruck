import bpy,json,math
from pathlib import Path
H=Path(__file__).resolve().parent
allowed={'detailMesh_dump_high','detailMesh_wallL_high','detailMesh_wallR_high'}
def protected(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    return {o.name:sorted(tuple(round(c,6) for c in o.matrix_world@v.co) for v in o.data.vertices)
            for o in bpy.data.objects if o.type=='MESH' and o.name not in allowed}
old=protected(H.parent/'dump_v10_full_taper/dumpDetailed.blend')
new=protected(H/'dumpDetailed.blend')
changed=[n for n in old if old[n]!=new.get(n)]
errors=[];rig={}
def coords(ob):return [(ob.matrix_world@v.co).copy() for v in ob.data.vertices]
for side in ['L','R']:
    door=bpy.data.objects['wall'+side+'_high'];upper=bpy.data.objects['fixedUpper'+side+'_high']
    upperMesh=bpy.data.objects['detailMesh_fixedUpper'+side+'_high']
    doorMesh=bpy.data.objects['detailMesh_wall'+side+'_high']
    pivot=door.matrix_world.translation
    if abs(pivot.z-2.65)>.00001:errors.append(side+' wrong hinge height')
    if door.parent.name!='dump_high' or upper.parent.name!='dump_high':errors.append(side+' incorrect fixed/moving hierarchy')
    rest=coords(upperMesh);doorRest=coords(doorMesh)
    lo,hi=min(v.z for v in doorRest),max(v.z for v in doorRest)
    if hi>2.69 or lo<1.55:errors.append(side+' door contains full-height geometry')
    for degrees in [30,60]:
        door.rotation_euler.y=math.radians(-degrees if side=='L' else degrees)
        bpy.context.view_layer.update()
        delta=max((a-b).length for a,b in zip(rest,coords(upperMesh)))
        travel=max((a-b).length for a,b in zip(doorRest,coords(doorMesh)))
        if delta>1e-6:errors.append(side+' upper moved with door')
        if travel<.1:errors.append(side+' lower door did not move')
    door.rotation_euler=(0,0,0);bpy.context.view_layer.update()
    rig[side]={'hinge_height':round(pivot.z,4),'door_min_y':round(lo,4),'door_max_y':round(hi,4),'upper_fixed_at_30_and_60_degrees':True}
if changed:errors.append('Protected meshes changed: '+', '.join(changed))
report={'protected_meshes':len(old),'changed_protected_meshes':changed,'rig':rig,'errors':errors,'scope':'Large side-wall split only; small full-taper body, both tailgates, ram and frame protected.'}
(H/'split_verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if errors:raise RuntimeError('Split wall verification failed')
