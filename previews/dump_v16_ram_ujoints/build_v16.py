"""v16 (Claude, 2026-12-12): ram U-joints for production (DUMP-160), on top of v14 (Large tailgate flush, DUMP-170).
User: "make it look real, like it's going to function, and look good. Not square Lego."
Bottom: chassis clevis (two profiled lugs with gussets and bosses, left-right pin with head and castle nut) ->
spider cross with bearing caps -> second pin through a flanged fork on the ram barrel.
Top: bucket clevis (two profiled lugs welded under the floor plate, gussets, bolted) -> spider cross -> second pin
through a fork on a rod-end on ram stage 5. Top pivot at body (0,-0.10,4). Ram ends 0.08 m from the pivots.
Joint parts stay separate nodes (finish_v16 does not join them). The ram meshes stay unposed (axis = local +Z, as
before); export_runtime_body.py sets the rest pose. blender -b -P build_v16.py"""
import bpy,bmesh,math
from mathutils import Vector,Matrix
from pathlib import Path
H=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(H.parent/'dump_v14_large_gate_flush/dumpDetailed.blend'))
MAT={m.name:m for m in bpy.data.materials}
P0=Vector((0,1.15,.6));TOPL=Vector((0,-.10,4.0));FORK=.08
EAR_IN,EAR_T=.13,.02            # clevis lug inner face and thickness (both ends)
YOKE_IN,YOKE_T=.062,.016        # ram fork arm inner face and thickness
CROSS_X=EAR_IN+.012;CROSS_Y=YOKE_IN+.010
def loc(v):return Vector((v[0],-v[2],v[1]))       # i3d/game local -> blender local
# ---------------------------------------------------------------- mesh builders (i3d-style local coords)
class Part:
    def __init__(s):s.bm=bmesh.new();s.smooth=set()
    def ngon(s,pts):
        vs=[s.bm.verts.new(loc(p)) for p in pts];return s.bm.faces.new(vs)
    def cyl(s,a,b,r,n=28,smooth=True,cap=True,r2=None):
        a,b=Vector(a),Vector(b);ax=(b-a).normalized();t=ax.orthogonal().normalized();u=ax.cross(t);r2=r if r2 is None else r2
        ring=lambda p,rr:[s.bm.verts.new(loc(p+rr*(math.cos(2*math.pi*k/n)*t+math.sin(2*math.pi*k/n)*u))) for k in range(n)]
        A,B=ring(a,r),ring(b,r2)
        for k in range(n):
            f=s.bm.faces.new([A[k],A[(k+1)%n],B[(k+1)%n],B[k]])
            if smooth:s.smooth.add(f)
        if cap:s.bm.faces.new(list(reversed(A)));s.bm.faces.new(B)
    def chamfered(s,a,b,r,ch,n=28):
        """cylinder with chamfered ends (a pin, boss or cap)"""
        a,b=Vector(a),Vector(b);d=(b-a).normalized()*ch
        s.cyl(a,a+d,r-ch,n,True,True,r);s.cyl(a+d,b-d,r,n,True,False);s.cyl(b-d,b,r,n,True,True,r-ch)
    def hexnut(s,a,b,r):s.cyl(a,b,r,6,False)
    def box(s,c,X,Y,Z,hx,hy,hz):
        c=Vector(c);X,Y,Z=Vector(X),Vector(Y),Vector(Z)
        v=[s.bm.verts.new(loc(c+i*hx*X+j*hy*Y+k*hz*Z)) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
        for f in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:s.bm.faces.new([v[i] for i in f])
    def slab(s,profile,origin,U,V,N,t):
        """extrude a 2D profile (list of (u,v)) along N by thickness t"""
        o,U,V,N=Vector(origin),Vector(U),Vector(V),Vector(N)
        A=[s.bm.verts.new(loc(o+p[0]*U+p[1]*V)) for p in profile];B=[s.bm.verts.new(loc(o+p[0]*U+p[1]*V+t*N)) for p in profile]
        s.bm.faces.new(A);s.bm.faces.new(list(reversed(B)))
        for k in range(len(A)):s.bm.faces.new([A[k],B[k],B[(k+1)%len(A)],A[(k+1)%len(A)]])
    def finish(s,name,parent,mat,bevel=.0025):
        bm=s.bm
        if bevel:
            flat=[e for e in bm.edges if not any(f in s.smooth for f in e.link_faces) and e.calc_face_angle(0)>math.radians(40)]
            if flat:bmesh.ops.bevel(bm,geom=flat,offset=bevel,segments=2,profile=.5,affect='EDGES',clamp_overlap=True)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        for f in bm.faces:f.smooth=f in s.smooth or len(f.verts)==4 and False
        me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
        for p,f in zip(me.polygons,range(len(me.polygons))):pass
        me.materials.append(MAT[mat])
        # surfaceUV (UV0): 1:1 box projection in metres, like the other parts
        uv=me.uv_layers.new(name='surfaceUV')
        for poly in me.polygons:
            n=poly.normal;ax=max(range(3),key=lambda i:abs(n[i]))
            for li in poly.loop_indices:
                co=me.vertices[me.loops[li].vertex_index].co;uu=[co[i] for i in range(3) if i!=ax];uv.data[li].uv=(uu[0],uu[1])
        ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
        ob.parent=parent;ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=Matrix.Identity(4)
        return ob
def lug(c_u,c_v,r,base_v,half_w,steps=18):
    """clevis lug profile: straight sides from a base line up to a round end of radius r around (c_u,c_v).
    The round end points away from the base."""
    sgn=1 if c_v>base_v else -1;pts=[(c_u-half_w,base_v),(c_u+half_w,base_v)]
    for k in range(steps+1):
        a=math.pi*k/steps;pts.append((c_u+r*math.cos(a),c_v+sgn*r*math.sin(a)))
    if sgn<0:pts=[pts[0],pts[1]]+pts[2:]
    return pts if sgn>0 else [pts[1],pts[0]]+pts[2:][::-1][::-1]
def ear_profile(cz,cy,r,base_y,half_w,steps=20):
    """profile in (z,y): base from (cz-half_w) to (cz+half_w) at base_y, round end around (cz,cy)"""
    up=cy>base_y;pts=[(cz+half_w,base_y)]
    for k in range(steps+1):
        a=math.pi*k/steps;pts.append((cz+r*math.cos(a),cy+(r*math.sin(a) if up else -r*math.sin(a))))
    pts.append((cz-half_w,base_y))
    return pts if up else pts[::-1]
X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
# ---------------------------------------------------------------- chassis: remove the old ears/stub, lower the plate
sub=bpy.data.objects['detailMesh_tippingSubframe'];mw=sub.matrix_world;inv=mw.inverted()
bm=bmesh.new();bm.from_mesh(sub.data);bm.verts.ensure_lookup_table();seen=set();kill=[]
PLATE_TOP=1.025
for v0 in list(bm.verts):
    if v0.index in seen:continue
    st=[v0];part=[]
    while st:
        v=st.pop()
        if v.index in seen:continue
        seen.add(v.index);part.append(v);st+=[e.other_vert(v) for e in v.link_edges]
    co=[mw@v.co for v in part];xs=[c.x for c in co];zs=[-c.y for c in co];ys=[c.z for c in co]
    stub=abs(min(xs)+.15)<.003 and abs(max(xs)+.10)<.003 and abs(min(ys)-1.13)<.003
    ear=len(part)==8 and abs(abs(min(xs)+max(xs))-.30)<.003 and abs(min(ys)-1.05)<.003 and abs(max(ys)-1.25)<.003
    if stub or ear:kill+=part
    if len(part)==8 and abs(min(xs)+.36)<.003 and abs(min(ys)-1.05)<.003 and abs(max(ys)-1.13)<.003:
        for v in part:w=mw@v.co;w.z=PLATE_TOP-.06 if w.z<1.09 else PLATE_TOP;v.co=inv@w
print('CHASSIS removed',len(kill),'verts (old ears + half pin)')
bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(sub.data);bm.free()
subroot=bpy.data.objects['tippingSubframe']
# chassis clevis (world = subframe frame; check it is identity)
assert (subroot.matrix_world.translation.length<1e-6),subroot.matrix_world
p=Part()
for s in(-1,1):
    x0=s*EAR_IN
    p.slab(ear_profile(P0.z,P0.y,.062,PLATE_TOP,.115),Vector((x0,0,0)),Z,Y,X*s,EAR_T)                 # lug
    p.chamfered((s*(EAR_IN+EAR_T),P0.y,P0.z),(s*(EAR_IN+EAR_T+.012),P0.y,P0.z),.045,.004)              # boss
    gx=s*(EAR_IN+EAR_T)
    p.slab([(0,PLATE_TOP),(.07,PLATE_TOP),(0,PLATE_TOP+.085)],Vector((gx,0,P0.z-.0075)),X*s,Y,Z,.015) # gusset
    for dz in(-.1,.1):p.hexnut((s*.29,PLATE_TOP,P0.z+dz),(s*.29,PLATE_TOP+.012,P0.z+dz),.017)         # plate bolts
    for dz in(-.1,.1):p.hexnut((s*.21,PLATE_TOP,P0.z+dz),(s*.21,PLATE_TOP+.012,P0.z+dz),.017)
p.finish('ramClevisBottom',subroot,'steelDark')
pin=Part();e=EAR_IN+EAR_T+.012
pin.chamfered((-e-.03,P0.y,P0.z),(e+.012,P0.y,P0.z),.024,.003)                                    # pin
pin.chamfered((e,P0.y,P0.z),(e+.016,P0.y,P0.z),.038,.004)                                        # head
pin.hexnut((-e,P0.y,P0.z),(-e-.018,P0.y,P0.z),.036)                                              # castle nut
pin.cyl((-e-.024,P0.y-.03,P0.z),(-e-.024,P0.y+.03,P0.z),.0035,8)                                  # split pin
pin.cyl((e+.016,P0.y,P0.z),(e+.026,P0.y,P0.z),.006,10);pin.cyl((e+.026,P0.y,P0.z),(e+.032,P0.y,P0.z),.008,10)  # grease nipple
pin.finish('ramPinBottom',subroot,'galvanized',bevel=0)
# ---------------------------------------------------------------- bucket clevis (body-local, both sizes)
for v in ['std','high']:
    root=bpy.data.objects['dump_'+v];PL=.03          # floor plate underside, body-local y
    p=Part()
    for s in(-1,1):
        p.slab(ear_profile(TOPL.z,TOPL.y,.058,PL,.09),Vector((s*EAR_IN,0,0)),Z,Y,X*s,EAR_T)
        p.chamfered((s*(EAR_IN+EAR_T),TOPL.y,TOPL.z),(s*(EAR_IN+EAR_T+.012),TOPL.y,TOPL.z),.042,.004)
        gx=s*(EAR_IN+EAR_T)
        for dz in(-.06,.06):p.slab([(0,PL),(.05,PL),(0,PL-.075)],Vector((gx,0,TOPL.z+dz-.006)),X*s,Y,Z,.012)
        for dz in(-.1,.1):p.hexnut((s*.175,PL,TOPL.z+dz),(s*.175,PL-.012,TOPL.z+dz),.016)
    p.finish('ramClevisTop_'+v,root,'steelDark')
    pin=Part();e=EAR_IN+EAR_T+.012
    pin.chamfered((-e-.03,TOPL.y,TOPL.z),(e+.012,TOPL.y,TOPL.z),.022,.003)
    pin.chamfered((e,TOPL.y,TOPL.z),(e+.015,TOPL.y,TOPL.z),.035,.004)
    pin.hexnut((-e,TOPL.y,TOPL.z),(-e-.017,TOPL.y,TOPL.z),.033)
    pin.cyl((-e-.023,TOPL.y-.028,TOPL.z),(-e-.023,TOPL.y+.028,TOPL.z),.0035,8)
    pin.finish('ramPinTop_'+v,root,'galvanized',bevel=0)
# ---------------------------------------------------------------- ram forks (ram-local: axis +Z, pin along local X)
def fork(name,parent,zp,zroot,direction,flange_r,flange_t,bolts):
    """arms run from the ram end (zroot) to the pivot (zp); direction = sign from root toward the pivot"""
    p=Part();d=direction
    for s in(-1,1):
        prof=[(.050,zroot),(-.050,zroot)]
        for k in range(21):
            a=math.pi*k/20;prof.append((-.042*math.cos(a),zp+d*.042*math.sin(a)))
        prof=[(.050,zroot)]+[(-.042*math.cos(math.pi*k/20)*-1,zp+d*.042*math.sin(math.pi*k/20)) for k in range(21)]+[(-.050,zroot)]
        p.slab(prof if d>0 else prof[::-1],Vector((s*YOKE_IN,0,0)),Y,Z,X*s,YOKE_T)
        p.chamfered((s*(YOKE_IN+YOKE_T),0,zp),(s*(YOKE_IN+YOKE_T+.009),0,zp),.034,.003)
    p.chamfered((0,0,zroot-d*flange_t),(0,0,zroot),flange_r,.004)                      # flange / rod-end base
    for k in range(bolts):
        a=2*math.pi*(k+.5)/bolts;r=flange_r-.016
        if abs(math.sin(a))*r>YOKE_IN-.01 and abs(math.sin(a))*r<YOKE_IN+YOKE_T+.01:continue
        p.hexnut((r*math.sin(a),r*math.cos(a),zroot),(r*math.sin(a),r*math.cos(a),zroot+d*.01),.011)
    return p
f=fork('ramForkBottom',None,-FORK,-.022,-1,.108,.022,8)
f.finish('ramForkBottom',bpy.data.objects['ramBarrel'],'steelDark')
f=fork('ramForkTop',None,.85+FORK,.872,1,.058,.022,0)
f.hexnut((0,0,.815),(0,0,.85),.048)                                                   # rod-end lock nut
f.cyl((0,0,.85),(0,0,.872),.05,28)
f.finish('ramForkTop',bpy.data.objects['ramStage5'],'steelDark')
for n,zp,par in [('ramForkPinBottom',-FORK,'ramBarrel'),('ramForkPinTop',.85+FORK,'ramStage5')]:
    pin=Part();e=YOKE_IN+YOKE_T+.009
    pin.chamfered((-e-.022,0,zp),(e+.008,0,zp),.017,.002)
    pin.chamfered((e,0,zp),(e+.012,0,zp),.027,.003)
    pin.hexnut((-e,0,zp),(-e-.014,0,zp),.025)
    pin.finish(n,bpy.data.objects[par],'galvanized',bevel=0)
# ---------------------------------------------------------------- spider crosses (local X = outer pin, Y = ram pin)
ramgrp=bpy.data.objects['ram']
for n in ['ramCrossBottom','ramCrossTop']:
    p=Part()
    p.box((0,0,0),X,Y,Z,.03,.03,.024)
    for ax,L in [(X,CROSS_X),(Y,CROSS_Y)]:
        for s in(-1,1):
            p.cyl(ax*s*.02,ax*s*(L-.022),.019,20)                                         # trunnion
            p.chamfered(ax*s*(L-.022),ax*s*L,.026,.003,24)                                # bearing cup
    p.cyl((0,0,.024),(0,0,.036),.005,10);p.cyl((0,0,.036),(0,0,.042),.007,10)             # grease nipple
    p.finish(n,ramgrp,'steelDark',bevel=.004)
# ramTop markers follow the new pivot
for v in ['std','high']:
    o=bpy.data.objects.get('ramTop_'+v)
    if o:o.location=loc(TOPL)
bpy.ops.wm.save_as_mainfile(filepath=str(H/'dumpDetailed.blend'))
print('V16_BUILT',[o.name for o in bpy.data.objects if o.name.startswith(('ramCross','ramFork','ramPin','ramClevis'))])
