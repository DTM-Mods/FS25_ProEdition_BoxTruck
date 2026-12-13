"""v15 (Claude, 2026-12-12): ram U-joints at both ends (user: "needs a flange and a joint, a pivot, maybe a U-joint").
Starts from the v14 blend (v14 is not changed).
Bottom: chassis clevis pin LEFT-RIGHT (existing tippingSubframe ears) -> cross -> pin at right angles through a fork
on the ram barrel. Top: bucket clevis pin LEFT-RIGHT -> cross -> pin at right angles through a fork on ramStage5.
Top pivot lowered 0.10 m (body local 0,-0.10,4) so the forks clear the floor plate. Ram nodes keep their meshes;
the barrel starts 0.08 m from the bottom pivot and stage 5 ends 0.08 m short of the top pivot (rest length 1.011 m =
0.85 barrel + 2 x 0.08). Usage: blender -b -P build_v15.py -- [rest|back|left]  (saves dumpDetailed.blend at rest)."""
import bpy,bmesh,math,sys
from mathutils import Vector,Matrix
from pathlib import Path
H=Path(__file__).resolve().parent
pose=(sys.argv[sys.argv.index('--')+1:] or ['rest'])[0] if '--' in sys.argv else 'rest'
bpy.ops.wm.open_mainfile(filepath=str(H.parent/'dump_v14_large_gate_flush/dumpDetailed.blend'))
S=Matrix(((1,0,0),(0,0,-1),(0,1,0)))            # game -> blender
def g(v):return S@Vector(v)
def frame(o,X,Y,Z):                             # game frame -> blender world matrix for an i3d-style object
    M=Matrix.Identity(4);cols=[g(X),g(-Vector(Z)),g(Y)]
    for i in range(3):
        for j in range(3):M[j][i]=cols[i][j]
    M.translation=g(o);return M
def nrm(v):v=Vector(v);return v/v.length
P0=Vector((0,1.15,.6));P=Vector((0,1.4,-4.4));TOP=Vector((0,-.10,4));FORK=.08
MAT={m.name:m for m in bpy.data.materials}
# ---------- mesh builders in a LOCAL i3d frame (x, y up, z) ----------
def newobj(name,parent,mat):
    me=bpy.data.meshes.new(name);ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    ob.parent=parent;ob.matrix_parent_inverse=Matrix.Identity(4);me.materials.append(MAT[mat]);return ob,me
def loc(v):return Vector((v[0],-v[2],v[1]))       # i3d local -> blender local
def add_box(bm,c,X,Y,Z,hx,hy,hz):
    c=Vector(c);X,Y,Z=Vector(X),Vector(Y),Vector(Z)
    vs=[bm.verts.new(loc(c+sx*hx*X+sy*hy*Y+sz*hz*Z)) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    for f in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
        try:bm.faces.new([vs[i] for i in f])
        except ValueError:pass
def add_cyl(bm,a,b,r,n=20):
    a,b=Vector(a),Vector(b);ax=(b-a).normalized();t=ax.orthogonal().normalized();u=ax.cross(t)
    ring=lambda p:[bm.verts.new(loc(p+r*(math.cos(2*math.pi*k/n)*t+math.sin(2*math.pi*k/n)*u))) for k in range(n)]
    A,B=ring(a),ring(b)
    for k in range(n):bm.faces.new([A[k],A[(k+1)%n],B[(k+1)%n],B[k]])
    bm.faces.new(list(reversed(A)));bm.faces.new(B)
def build(name,parent,mat,fn):
    ob,me=newobj(name,parent,mat);bm=bmesh.new();fn(bm)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();return ob
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
# ---------- pose maths (game coords) ----------
def body_state(mode,t):
    a=math.radians((50 if mode=='back' else 45)*t)
    if mode=='back':return P.copy(),Matrix.Rotation(-a,3,'X')
    px=1.2;phi=-a
    return Vector((px-px*math.cos(phi),1.4-px*math.sin(phi),-4.4)),Matrix.Rotation(phi,3,'Z')
def ram_frames(bodypos,R):
    target=bodypos+R@TOP;u=nrm(target-P0);L=(target-P0).length
    A=Vector(X);B=nrm(A.cross(u))                 # bottom: chassis pin x, ram pin B
    A2=R@Vector(X);C=nrm(A2.cross(u))             # top: bucket pin (body x), stage-5 pin C
    return target,u,L,A,B,A2,C
# ---------- chassis: lower the cross plate, remove the half pin stub, add the full left-right pin ----------
sub=bpy.data.objects['detailMesh_tippingSubframe'];mw=sub.matrix_world;inv=mw.inverted()
bm=bmesh.new();bm.from_mesh(sub.data);bm.verts.ensure_lookup_table();seen=set();kill=[]
for v0 in list(bm.verts):
    if v0.index in seen:continue
    st=[v0];part=[]
    while st:
        v=st.pop()
        if v.index in seen:continue
        seen.add(v.index);part.append(v);st+=[e.other_vert(v) for e in v.link_edges]
    co=[mw@v.co for v in part];xs=[c.x for c in co];zs=[-c.y for c in co];ys=[c.z for c in co]
    if abs(min(xs)+.15)<.003 and abs(max(xs)+.10)<.003 and abs(min(ys)-1.13)<.003:kill+=part          # half pin stub
    if abs(min(xs)+.36)<.003 and abs(min(ys)-1.05)<.003 and abs(max(ys)-1.13)<.003:                  # cross plate
        for v in part:w=mw@v.co;w.z=.99 if w.z<1.09 else 1.05;v.co=inv@w
bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(sub.data);bm.free()
def chassis(bm):
    add_cyl(bm,(-.205,1.15,.6),(.205,1.15,.6),.024)                 # left-right pin
    for s in(-1,1):add_cyl(bm,(s*.18,1.15,.6),(s*.205,1.15,.6),.042)   # pin head / castle nut
build('ramPinBottom',bpy.data.objects['tippingSubframe'] if 'tippingSubframe' in bpy.data.objects else None,'galvanized',lambda bm:chassis(bm))
# ---------- bucket clevis (both bodies), body-local coords ----------
for v in ['std','high']:
    root=bpy.data.objects['dump_'+v]
    def clevis(bm):
        c=TOP
        for s in(-1,1):
            add_box(bm,(s*.10,(1.43-1.4+c.y-.02)/2,c.z),X,Y,Z,.012,(1.43-1.4-c.y+.02)/2+.0,.055)   # ear plate down from the floor plate
            add_cyl(bm,(s*.088,c.y,c.z),(s*.112,c.y,c.z),.05)                                       # boss
        add_box(bm,(0,.03-.006,c.z),X,Y,Z,.13,.006,.07)                                              # doubler under the floor plate
    build('ramClevisTop_'+v,root,'steelDark',clevis)
    build('ramPinTop_'+v,root,'galvanized',lambda bm:[add_cyl(bm,(-.135,TOP.y,TOP.z),(.135,TOP.y,TOP.z),.022)]+[add_cyl(bm,(s*.112,TOP.y,TOP.z),(s*.135,TOP.y,TOP.z),.038) for s in(-1,1)])
# ---------- ram forks: barrel (local z 0 = barrel end, pivot at z -FORK) and stage 5 (pivot at z .85+FORK) ----------
def fork(bm,zp,zend,outward):
    for s in(-1,1):
        add_box(bm,(s*.058,0,(zp+zend)/2),X,Y,Z,.008,.04,abs(zend-zp)/2+.0)    # ear plates, pin along local X
        add_cyl(bm,(s*.05,0,zp),(s*.066,0,zp),.04)                              # ear boss
    add_cyl(bm,(0,0,zend),(0,0,zend+outward*.025),.075)                          # flange on the ram end
build('ramForkBottom',bpy.data.objects['ramBarrel'],'steelDark',lambda bm:fork(bm,-FORK,0,1))
build('ramForkTop',bpy.data.objects['ramStage5'],'steelDark',lambda bm:fork(bm,.85+FORK,.85,-1))
for n,zp in [('ramForkPinBottom',-FORK),('ramForkPinTop',.85+FORK)]:
    build(n,bpy.data.objects['ramBarrel' if 'Bottom' in n else 'ramStage5'],'galvanized',lambda bm,zp=zp:[add_cyl(bm,(-.074,0,zp),(.074,0,zp),.017)])
# ---------- crosses: own objects, local X = chassis/bucket pin, local Y = ram pin ----------
def cross(bm):
    add_box(bm,(0,0,0),X,Y,Z,.032,.032,.032)
    add_cyl(bm,(-.088,0,0),(.088,0,0),.021);add_cyl(bm,(0,-.05,0),(0,.05,0),.021)
crossB=build('ramCrossBottom',None,'steelDark',cross);crossT=build('ramCrossTop',None,'steelDark',cross)
# ---------- pose everything ----------
mode,t=('back',0) if pose=='rest' else (pose,1)
bodypos,R=body_state(mode,t);target,u,L,A,B,A2,C=ram_frames(bodypos,R)
for v in ['std','high']:
    o=bpy.data.objects['dump_'+v];M=Matrix.Identity(4);M3=S@R@S.inverted()
    for i in range(3):
        for j in range(3):M[i][j]=M3[i][j]
    M.translation=g(bodypos);o.matrix_world=M
run=L-2*FORK-.85
fb=frame(P0+FORK*u,B.cross(u).cross(u)*0+B,u.cross(B),u)   # barrel: X=B, Y=Z x X
fb=frame(P0+FORK*u,B,u.cross(B),u)
bpy.data.objects['ramBarrel'].matrix_world=fb
for i in range(1,5):bpy.data.objects['ramStage%d'%i].matrix_world=frame(P0+u*(FORK+i*run/5),B,u.cross(B),u)
bpy.data.objects['ramStage5'].matrix_world=frame(P0+u*(FORK+run),C,u.cross(C),u)
crossB.matrix_world=frame(P0,A,B,A.cross(B));crossT.matrix_world=frame(target,A2,C,A2.cross(C))
print('POSE',pose,'L %.3f run %.3f'%(L,run),'target',tuple(round(x,3) for x in target),'u',tuple(round(x,3) for x in u))
bpy.ops.wm.save_as_mainfile(filepath=str(H/('dumpDetailed.blend' if pose=='rest' else 'pose_%s.blend'%pose)))
