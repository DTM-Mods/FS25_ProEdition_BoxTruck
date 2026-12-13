"""Rear-corner render of the Large (high) body. blender -b -P render_corner.py -- <file.blend> <out.png> <view>"""
import bpy,sys,math,mathutils
src,out,view=sys.argv[sys.argv.index('--')+1:][:3]
bpy.ops.wm.open_mainfile(filepath=src);sc=bpy.context.scene
def chain(o):
    while o is not None:
        yield o;o=o.parent
for o in bpy.data.objects:
    hide=any(n.endswith('_std') or n=='dump_std' for n in [p.name for p in chain(o)])
    o.hide_render=hide
cd=bpy.data.cameras.new('c');cd.lens=50 if view=='rear' else 70
cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(cam)
# Blender coords = (game x, -game z, game y)
eye,target={'rear':((4.2,9.0,5.6),(0.6,4.0,2.8)),'close':((2.6,6.0,4.6),(1.25,4.5,3.3))}[view]
cam.location=eye;d=mathutils.Vector(target)-mathutils.Vector(eye)
cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH';sh=sc.display.shading
sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_shadows=False
sc.render.resolution_x,sc.render.resolution_y=1100,900
if sc.world:sc.world.color=(0.55,0.55,0.55)
sc.render.filepath=out;bpy.ops.render.render(write_still=True);print('RENDERED',out)
