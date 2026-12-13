"""Renders of the v17 decal preview. blender -b -P render_v17.py -- <dumpDecals.blend> <outdir>"""
import bpy, sys, mathutils
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.open_mainfile(filepath=src); sc = bpy.context.scene
def G(v): return mathutils.Vector((v[0], -v[2], v[1]))
def chain(o):
    while o is not None:
        yield o; o = o.parent
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (0.62, 0.68, 0.75, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.2; so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (0.9, 0.25, 2.4)
# ground
me = bpy.data.meshes.new('g'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
gm = bpy.data.materials.new('ground'); gm.use_nodes = True
next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (0.32, 0.30, 0.27, 1)
me.materials.append(gm); g = bpy.data.objects.new('ground', me); sc.collection.objects.link(g)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
views = [  # name, size, eye (game), target (game), lens
    ('small_rear_left', 'std', (5.2, 3.0, -10.0), (0.6, 2.1, -2.2), 35),
    ('small_left_front', 'std', (5.0, 2.4, 3.5), (1.0, 2.1, -1.0), 35),
    ('small_rear', 'std', (0.6, 2.3, -9.0), (0.0, 2.2, -4.6), 40),
    ('large_rear_left', 'high', (5.2, 3.3, -10.0), (0.6, 2.5, -2.2), 35),
    ('large_right_rear', 'high', (-5.2, 2.8, -9.0), (-0.6, 2.4, -2.0), 35),
    ('large_rear', 'high', (0.6, 2.8, -10.0), (0.0, 2.8, -4.6), 40),
    ('closeup_rear_labels', 'std', (2.9, 2.3, -4.2), (1.25, 2.25, -3.2), 45),
    ('closeup_front_labels', 'std', (3.0, 2.2, 0.9), (1.25, 2.15, 0.0), 45),
]
for name, size, eye, tgt, lens in views:
    other = 'high' if size == 'std' else 'std'
    for o in bpy.data.objects:
        if o.name in ('ground', 'sun', 'c'): continue
        o.hide_render = any(p.name.endswith('_' + other) for p in chain(o))
    cd.lens = lens
    cam.location = G(eye); d = G(tgt) - G(eye)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = '%s/%s.png' % (out, name); bpy.ops.render.render(write_still=True)
    print('RENDERED', name)
