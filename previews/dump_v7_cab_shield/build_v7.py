"""v7: tall body with an original clipped-corner cab shield. v6 stays intact."""
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent/'dump_v6_detailed'
code=(BASE/'build_detailed.py').read_text()
code=code.replace("src=src[:src.index", "src=src.replace(\"('high', 1.66)\",\"('high', 2.54)\")\nsrc=src[:src.index")
code=code.replace("('high',1.66)","('high',2.54)")
shield=r'''
# Modify only the high variant. Shared chassis and standard body stay as v6.
T=4.10
root=bpy.data.objects['dump_high']
for ob in list(bpy.data.objects):
    if ob.name.endswith('_high') and ob.name.startswith(('canopy_','canopyReturn_','canopyGusset_')):
        bpy.data.objects.remove(ob,do_unlink=True)
# Headboard and its ribs end at the underside of the shield.
for ob in list(bpy.data.objects):
    if ob.name=='frontWall_high' or (ob.name.startswith('headboardRib_') and ob.name.endswith('_high')):
        inv=ob.matrix_world.inverted()
        for vert in ob.data.vertices:
            co=ob.matrix_world@vert.co
            co.z=min(co.z,T-.04)
            vert.co=inv@co
# Flat shield with three leading facets: clipped corners in plan.
outline=[(-1.285,1.40),(1.285,1.40),(1.285,3.87),(.885,4.27),(-.885,4.27),(-1.285,3.87)]
verts=[(x,y,z) for y in [T-.04,T] for x,z in outline]
n=len(outline)
faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
mesh_obj('cabShieldRoof_high',verts,faces,(0,T,1.40),PAINT,root)
# Folded edge returns give real thickness to the three front faces and sides.
def edge_return(name,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1];L=(dx*dx+dz*dz)**.5
    nx,nz=-dz/L*.012,dx/L*.012
    vs=[(x+ox,y,z+oz) for y in [T-.12,T-.035] for x,z in [a,b] for ox,oz in [(-nx,-nz),(nx,nz)]]
    mesh_obj(name,vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],(0,T,1.40),PAINT,root)
for i in range(1,6):edge_return('shieldFold%d_high'%i,outline[i],outline[(i+1)%n])
for x in [-.72,.72]:
    box('shieldUnderrib_%s_high'%x,root,x-.027,x+.027,T-.095,T-.04,1.45,4.10)
for x in [-1.10,1.10]:
    vs=[(x+dx,y,z) for dx in [-.012,.012] for y,z in [(T-.65,1.45),(T-.04,1.45),(T-.04,2.13)]]
    mesh_obj('shieldBrace_%s_high'%x,vs,[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],(x,T,1.45),PAINT,root)
'''
code=code.replace('# Smooth radiused edges, stable weighted normals, and physical UV density.',shield+'\n# Smooth radiused edges, stable weighted normals, and physical UV density.')
exec(compile(code,str(BASE/'build_detailed.py'),'exec'),globals())
