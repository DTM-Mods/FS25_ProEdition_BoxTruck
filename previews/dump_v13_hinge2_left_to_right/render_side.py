"""Headless side render of the small bucket from a .blend (same camera for every file).
blender -b -P render_side.py -- <file.blend> <out.png>"""
import bpy, sys, mathutils
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
# show only the small (std) body plus shared parts; hide everything of the large (high) body
def chain(o):
    while o is not None:
        yield o
        o = o.parent
for o in bpy.data.objects:
    names = [p.name for p in chain(o)]
    hide = any(n.endswith('_high') or n == 'dump_high' for n in names)
    o.hide_render = hide
    o.hide_viewport = hide
vis = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render]
pts = [o.matrix_world @ mathutils.Vector(c) for o in vis for c in o.bound_box]
mn = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
c = (mn + mx) / 2
size = mx - mn
# side = look along the narrowest horizontal axis
side_axis = 0 if size.x < size.y else 1
cam_data = bpy.data.cameras.new('sideCam'); cam_data.type = 'ORTHO'
cam_data.ortho_scale = size[1 - side_axis] * 1.08
cam = bpy.data.objects.new('sideCam', cam_data); sc.collection.objects.link(cam)
loc = c.copy(); loc[side_axis] += 20
cam.location = loc
import math
# camera on +X looking at -X, Z up (Blender: rotation 90, 0, 90 degrees)
cam.rotation_euler = (math.radians(90), 0, math.radians(90))
sc.camera = cam
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'
sh.show_shadows = False
sc.render.resolution_x, sc.render.resolution_y = 1800, 700
sc.render.film_transparent = False
sc.world.color = (0.55, 0.55, 0.55) if sc.world else None
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDERED', out, 'axis', side_axis, 'bbox', tuple(round(v, 2) for v in mn), tuple(round(v, 2) for v in mx))
