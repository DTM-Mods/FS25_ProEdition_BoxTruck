"""v14 (Claude, 2026-12-12): Large (high) body only. The tailgate edge reaches the outer wall line so the back
looks connected: every gate_high vertex with |x| > 1.08 moves 0.10 m outward (plate edge 1.185 -> 1.285 = corner
post outer face; edge uprights, bolts and cross-channels follow). The side plates/rails of the fixed upper sides
and lower doors that ended at z -4.46 now reach the corner post at -4.47 (closes the 1 cm slit).
Starts from the approved v13 blend; v13 is not changed. blender -b -P build_v14.py"""
import bpy
from pathlib import Path
H=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(H.parent/'dump_v13_hinge2_left_to_right/dumpDetailed.blend'))
moved={}
for ob in bpy.data.objects:
    if ob.type!='MESH' or not ob.name.endswith('_high'):continue
    mw=ob.matrix_world;inv=mw.inverted();n=0
    for v in ob.data.vertices:
        w=mw@v.co   # game x = w.x, game z = -w.y
        if ob.name=='detailMesh_gate_high' and abs(w.x)>1.08:
            w.x+=0.10 if w.x>0 else -0.10;v.co=inv@w;n+=1
        elif ob.name.startswith(('detailMesh_wallL','detailMesh_wallR','detailMesh_fixedUpper')) and abs(-w.y-(-4.46))<0.002:
            w.y=4.47;v.co=inv@w;n+=1
    if n:moved[ob.name]=n;ob.data.update()
print('MOVED',moved)
bpy.ops.wm.save_as_mainfile(filepath=str(H/'dumpDetailed.blend'))
