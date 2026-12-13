"""Pose the v16 blend with source/dump_runtime/ram_kinematics.py, check clearances over all tips, optionally render.
blender -b -P pose_v16.py -- check            -> clearance report
blender -b -P pose_v16.py -- render <mode> <t> <bottom|top> <out.png>"""
import bpy,sys,math
from mathutils import Vector,Matrix
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parents[1]/'source/dump_runtime'))
import ram_kinematics as K
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(H/'dumpDetailed.blend'))
S=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
def bl(pos,R):
    """game node (translation, 3x3) -> blender world matrix for an object whose local axes follow i3d (x, y up, z)"""
    Rg=Matrix(R);Rb=S@Rg@S.inverted();M=Rb.to_4x4();M.translation=S@Vector(pos);return M
def pose(mode,t):
    pos,R,_=K.body(mode,t)
    for v in ['std','high']:bpy.data.objects['dump_'+v].matrix_world=bl(pos,R)
    for n,(p,Rn) in K.ram(mode,t).items():bpy.data.objects[n].matrix_world=bl(p,Rn)
    bpy.context.view_layer.update()
def verts(name):
    o=bpy.data.objects[name];mw=o.matrix_world
    return [Vector(((mw@v.co).x,(mw@v.co).z,-(mw@v.co).y)) for v in o.data.vertices]   # game coords
if args[0]=='check':
    worst={'top_plate':9,'top_ears':9,'bottom_plate':9,'bottom_ears':9}
    for mode in ['Back','Left','Right']:
        for k in range(21):
            t=k/20;pose(mode,t);pos,R,_=K.body(mode,t);Ri=Matrix(R).transposed()
            for n in ['ramForkTop','ramForkPinTop','ramStage5']:
                for w in verts(n):
                    l=Ri@(w-Vector(pos))                       # body-local
                    if abs(l.z-4)<.3:worst['top_plate']=min(worst['top_plate'],.03-l.y)
                    if abs(l.z-4)<.09 and l.y>-.2 and l.y<.03:worst['top_ears']=min(worst['top_ears'],.13-abs(l.x))
            for n in ['ramForkBottom','ramForkPinBottom','ramBarrel']:
                for w in verts(n):
                    if abs(w.z-.6)<.2 and abs(w.x)<.36:worst['bottom_plate']=min(worst['bottom_plate'],w.y-1.025)
                    if .485<w.z<.715 and w.y<1.22:worst['bottom_ears']=min(worst['bottom_ears'],.13-abs(w.x))
    print('CLEARANCE',{k:round(v,4) for k,v in worst.items()})
else:
    mode,t,which,out=args[1],float(args[2]),args[3],args[4];pose(mode,t)
    sc=bpy.context.scene
    def chain(o):
        while o is not None:
            yield o;o=o.parent
    for o in bpy.data.objects:
        o.hide_render=any(n.endswith('_high') for n in [p.name for p in chain(o)])
        m=o.active_material.name if o.type=='MESH' and o.active_material else ''
        o.color={'steelDark':(.16,.16,.17,1),'galvanized':(.72,.73,.74,1),'door':(.62,.61,.58,1)}.get(m,(.55,.55,.55,1))
    J=K.P0 if which=='bottom' else K.ram(mode,t)['ramCrossTop'][0]
    off={'bottom':(.30,-.10,-.50),'top':(.50,-.40,.30)}[which]
    T=S@Vector(J);eye=S@Vector(tuple(a+b for a,b in zip(J,off)))
    cd=bpy.data.cameras.new('c');cd.lens=38;cd.clip_start=.01;cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(cam)
    cam.location=eye;cam.rotation_euler=(T-eye).to_track_quat('-Z','Y').to_euler();sc.camera=cam
    sc.render.engine='BLENDER_WORKBENCH';sh=sc.display.shading;sh.light='STUDIO';sh.color_type='OBJECT'
    sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_shadows=True;sh.show_specular_highlight=True
    sc.render.resolution_x,sc.render.resolution_y=900,760
    if sc.world:sc.world.color=(.62,.64,.66)
    sc.render.filepath=out;bpy.ops.render.render(write_still=True);print('RENDERED',out)
