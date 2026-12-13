"""blender -b -P render_joint.py -- <blend> <out.png> <bottom|top> <tx ty tz> (game coords of the joint)"""
import bpy,sys,mathutils
a=sys.argv[sys.argv.index('--')+1:];src,out,which=a[:3];tx,ty,tz=map(float,a[3:6])
bpy.ops.wm.open_mainfile(filepath=src);sc=bpy.context.scene
def chain(o):
    while o is not None:
        yield o;o=o.parent
for o in bpy.data.objects:o.hide_render=any(n.endswith('_high') for n in [p.name for p in chain(o)])
g=lambda x,y,z:mathutils.Vector((x,-z,y))
T=g(tx,ty,tz);off={'bottom':(.26,-.12,-.55),'top':(.55,-.42,.30)}[which]
eye=g(tx+off[0],ty+off[1],tz+off[2])
NEW=('ramPin','ramClevis','ramFork','ramCross')
for o in bpy.data.objects:
    o.color=(1,.55,.1,1) if o.name.startswith(NEW) else (.78,.78,.76,1)
cd=bpy.data.cameras.new('c');cd.lens=40;cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(cam)
cam.location=eye;cam.rotation_euler=(T-eye).to_track_quat('-Z','Y').to_euler();sc.camera=cam;cd.clip_start=.01
sc.render.engine='BLENDER_WORKBENCH';sh=sc.display.shading;sh.light='STUDIO';sh.color_type='OBJECT'
sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_shadows=False
sc.render.resolution_x,sc.render.resolution_y=800,700
if sc.world:sc.world.color=(.55,.55,.55)
sc.render.filepath=out;bpy.ops.render.render(write_still=True);print('RENDERED',out)
