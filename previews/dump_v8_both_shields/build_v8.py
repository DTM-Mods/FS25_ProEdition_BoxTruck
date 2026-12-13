"""v8: preserve v7 high body; add matching shield to low body with 45-degree cheeks."""
from pathlib import Path
PREVIOUS=Path(__file__).resolve().parent.parent/'dump_v7_cab_shield'
v7=(PREVIOUS/'build_v7.py').read_text()
small=r'''
# The lower bucket keeps its original walls and tailgate. Only its headboard and
# cab shield rise; welded triangular cheeks return to the low body at 45 degrees.
T=4.10
LOW=2.81
root=bpy.data.objects['dump_std']
for ob in list(bpy.data.objects):
    if ob.name.endswith('_std') and ob.name.startswith(('canopy_','canopyReturn_','canopyGusset_')):
        bpy.data.objects.remove(ob,do_unlink=True)
for ob in list(bpy.data.objects):
    if ob.name=='frontWall_std' or (ob.name.startswith('headboardRib_') and ob.name.endswith('_std')):
        inv=ob.matrix_world.inverted()
        oldtop=LOW+.22 if ob.name=='frontWall_std' else LOW+.17
        newtop=T-.04 if ob.name=='frontWall_std' else T-.09
        for vert in ob.data.vertices:
            co=ob.matrix_world@vert.co
            if abs(co.z-oldtop)<.001:co.z=newtop
            vert.co=inv@co
# Same cab coverage, clipped front corners, edge folds and ribs as the high body.
verts=[(x,y,z) for y in [T-.04,T] for x,z in outline]
faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
mesh_obj('cabShieldRoof_std',verts,faces,(0,T,1.40),PAINT,root)
for i in range(1,6):edge_return('shieldFold%d_std'%i,outline[i],outline[(i+1)%n])
for x in [-.72,.72]:
    box('shieldUnderrib_%s_std'%x,root,x-.027,x+.027,T-.095,T-.04,1.45,4.10)
for x in [-1.10,1.10]:
    vs=[(x+dx,y,z) for dx in [-.012,.012] for y,z in [(T-.65,1.45),(T-.04,1.45),(T-.04,2.13)]]
    mesh_obj('shieldBrace_%s_std'%x,vs,[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],(x,T,1.45),PAINT,root)
# Eight-mm triangular steel plate on each side; rising diagonal is exactly 1:1.
# Leave a 15-mm gap to the moving low side-wall top: these cheeks attach to the
# headboard/shield and must not be welded to an opening side wall.
cheekBottom=LOW+.015
cheekTop=T-.04
cheekFront=1.40
cheekRear=cheekFront-(cheekTop-cheekBottom)
for s in [-1,1]:
    x=s*1.221
    vs=[(x+dx,y,z) for dx in [-.004,.004] for y,z in [(cheekBottom,cheekRear),(cheekBottom,cheekFront),(cheekTop,cheekFront)]]
    mesh_obj('welded45Cheek_%s_std'%s,vs,[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],(x,LOW,cheekFront),PAINT,root)
    # Rolled edge along the exposed diagonal and weld fillet at the headboard.
    rod('cheek45Edge_%s_std'%s,root,(x,cheekBottom+.008,cheekRear+.008),(x,cheekTop-.008,cheekFront-.008),.011,PAINT,12)
    rod('cheekHeadboardWeld_%s_std'%s,root,(x-s*.006,cheekBottom+.012,cheekFront),(x-s*.006,cheekTop-.012,cheekFront),.003,PAINT,8)
    rod('shieldHeadboardWeld_%s_std'%s,root,(s*.05,T-.041,1.44),(s*1.20,T-.041,1.44),.003,PAINT,8)
'''
v7=v7.replace("code=code.replace('# Smooth radiused edges, stable weighted normals, and physical UV density.'",'shield += '+repr(small)+"\ncode=code.replace('# Smooth radiused edges, stable weighted normals, and physical UV density.'")
exec(compile(v7,str(PREVIOUS/'build_v7.py'),'exec'),globals())
