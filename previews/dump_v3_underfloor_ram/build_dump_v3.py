"""Dump body mock-up v3 (v2 with the ram moved under the floor), fitted to the bare FH16 8x4 Tag (source/base_chassis/baseChassis.i3d). PREVIEW ONLY.

Run: blender.exe -b -P build_dump_v3.py -- <out.i3d>
Game coordinates (truck root; x left, y up, z forward). Two bodies (std 1.25 m / high 1.66 m walls) on one
tipping subframe, each body root at the rear pivot so GIANTS Editor Lua can pose rear and side tips:
  dump_<v>          root at rear pivot (0, 1.40, -4.40)
  wallL_<v>/wallR_<v>  top-hinged side walls (hinge = node origin)
  gate_<v>          top-hinged tailgate (hinge = node origin)
  ramTop_<v>        upper ball joint of the ram, under the body floor
  ramBarrel/ramRod  underfloor ball-head ram, origin at the lower ball, axis local +Z (posed by Lua)
"""
import bpy, bmesh, math, sys, runpy
from pathlib import Path
from mathutils import Vector

OUT = sys.argv[sys.argv.index('--') + 1]
BT = Path(__file__).resolve().parents[2]

g = lambda x, y, z: Vector((x, -z, y))           # game -> Blender

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)


def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    return m


PAINT, DARK, GALV = mat('door', (0.9, 0.9, 0.88)), mat('steelDark', (0.02, 0.02, 0.02)), mat('galvanized', (1, 1, 1))


def reparent(ob, parent):
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy(); ob.parent = parent; ob.matrix_world = mw


def empty(name, pos, parent=None):
    ob = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(ob)
    ob.location = g(*pos)
    if parent:
        reparent(ob, parent)
    return ob


def mesh_obj(name, verts_game, faces, origin, m, parent):
    o = g(*origin)
    me = bpy.data.meshes.new(name)
    me.from_pydata([g(*v) - o for v in verts_game], [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.location = o
    reparent(ob, parent)
    return ob


def box(name, parent, x0, x1, y0, y1, z0, z1, m=PAINT):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return mesh_obj(name, v, f, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, parent)


def cyl(name, parent, base, r, length, m, n=20):
    v, f = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        v += [(base[0] + r * math.cos(a), base[1] + r * math.sin(a), base[2]),
              (base[0] + r * math.cos(a), base[1] + r * math.sin(a), base[2] + length)]
    for i in range(n):
        j = (i + 1) % n
        f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    f += [tuple(2 * i for i in range(n)), tuple(2 * i + 1 for i in range(n))]
    return mesh_obj(name, v, f, base, m, parent)


FRAME_TOP, PIVOT_Y = 1.18, 1.40
FRONT, REAR, PIVOT_Z = 1.45, -4.55, -4.40
FLOOR = 1.56
HALF_IN, HALF_OUT = 1.225, 1.285
RAM_BASE = (0.0, 1.15, 0.60)      # lower ball joint, in a cradle between the frame rails
RAM_TOP_Z = -0.40                  # upper ball joint under the floor (rest y 1.40)

top = empty('dumpMockup', (0, 0, 0))
# ---- fixed tipping subframe ----
sub = empty('tippingSubframe', (0, 0, 0), top)
for s, nm in ((1, 'L'), (-1, 'R')):
    box('subRail' + nm, sub, s * 0.37, s * 0.47, FRAME_TOP, PIVOT_Y, PIVOT_Z, 1.40, DARK)
    box('rearPivotBracket' + nm, sub, s * 0.33, s * 0.51, FRAME_TOP, PIVOT_Y + 0.04, PIVOT_Z - 0.09, PIVOT_Z + 0.09, DARK)
for z, nm in ((PIVOT_Z, 'Rear'), (1.22, 'Front')):
    box('sidePivotBeam' + nm, sub, -1.22, 1.22, PIVOT_Y - 0.10, PIVOT_Y, z - 0.06, z + 0.06, DARK)
    for s in (1, -1):
        box('sidePivotPin' + nm + ('L' if s > 0 else 'R'), sub, s * 1.17, s * 1.24, PIVOT_Y - 0.12, PIVOT_Y + 0.02,
            z - 0.08, z + 0.08, DARK)
box('ramCradle', sub, -0.36, 0.36, 1.05, 1.13, RAM_BASE[2] - 0.15, RAM_BASE[2] + 0.15, DARK)
for s in (1, -1):
    box('ramCradleCheek' + ('L' if s > 0 else 'R'), sub, s * 0.12, s * 0.18, 1.05, 1.25, RAM_BASE[2] - 0.10, RAM_BASE[2] + 0.10, DARK)
ram = empty('ram', (0, 0, 0), top)
cyl('ramBarrel', ram, RAM_BASE, 0.10, 0.85, DARK)
cyl('ramRod', ram, RAM_BASE, 0.065, 1.0, GALV)

# ---- bodies ----
for v, H in (('std', 1.25), ('high', 1.66)):
    T = FLOOR + H
    root = empty('dump_' + v, (0, PIVOT_Y, PIVOT_Z), top)
    for s, nm in ((1, 'L'), (-1, 'R')):
        box('sill' + nm + '_' + v, root, s * 0.37, s * 0.47, PIVOT_Y, FLOOR - 0.04, REAR, FRONT, DARK)
    z = REAR + 0.15
    k = 0
    while z < FRONT - 0.1:
        box('cross%02d_%s' % (k, v), root, -HALF_OUT + 0.02, HALF_OUT - 0.02, 1.47, FLOOR - 0.04, z - 0.04, z + 0.04, DARK)
        z += 0.50; k += 1
    box('floor_' + v, root, -HALF_IN - 0.025, HALF_IN + 0.025, FLOOR - 0.04, FLOOR, REAR, FRONT - 0.05)
    box('frontWall_' + v, root, -HALF_OUT, HALF_OUT, FLOOR - 0.04, T + 0.22, FRONT - 0.05, FRONT)
    box('canopy_' + v, root, -HALF_OUT, HALF_OUT, T + 0.22, T + 0.26, FRONT - 0.05, FRONT + 0.17)
    for i, y in enumerate((FLOOR + 0.35, FLOOR + H * 0.75)):
        box('frontRib%d_%s' % (i, v), root, -HALF_OUT + 0.05, HALF_OUT - 0.05, y, y + 0.08, FRONT, FRONT + 0.04)
    box('ramMount_' + v, root, -0.20, 0.20, 1.43, FLOOR - 0.04, RAM_TOP_Z - 0.14, RAM_TOP_Z + 0.14, DARK)
    empty('ramTop_' + v, (0, 1.40, RAM_TOP_Z), root)
    for s, nm in ((1, 'L'), (-1, 'R')):
        box('rearPost' + nm + '_' + v, root, s * (HALF_IN - 0.03), s * HALF_OUT, FLOOR - 0.04, T, REAR, REAR + 0.08)
        wall = empty('wall' + nm + '_' + v, (s * (HALF_OUT - 0.01), T, (FRONT + REAR) / 2), root)
        z0, z1 = REAR + 0.09, FRONT - 0.06
        box('wallPlate' + nm + '_' + v, wall, s * HALF_IN, s * (HALF_IN + 0.02), FLOOR, T, z0, z1)
        box('wallTopRail' + nm + '_' + v, wall, s * HALF_IN, s * HALF_OUT, T - 0.09, T, z0, z1)
        box('wallBottomRail' + nm + '_' + v, wall, s * HALF_IN, s * HALF_OUT, FLOOR, FLOOR + 0.09, z0, z1)
        for i in range(6):
            zr = z0 + 0.35 + i * (z1 - z0 - 0.7) / 5
            box('wallRib%d%s_%s' % (i, nm, v), wall, s * (HALF_IN + 0.02), s * (HALF_OUT - 0.005), FLOOR + 0.09,
                T - 0.09, zr - 0.04, zr + 0.04)
        for i in range(4):
            zh = z0 + 0.25 + i * (z1 - z0 - 0.5) / 3
            box('wallHinge%d%s_%s' % (i, nm, v), wall, s * (HALF_OUT - 0.03), s * (HALF_OUT + 0.025), T - 0.03,
                T + 0.05, zh - 0.06, zh + 0.06, DARK)
    gate = empty('gate_' + v, (0, T, REAR - 0.02), root)
    box('gatePlate_' + v, gate, -HALF_IN + 0.04, HALF_IN - 0.04, FLOOR - 0.02, T, REAR - 0.03, REAR)
    for i, y in enumerate((FLOOR + 0.05, FLOOR + H * 0.5, T - 0.08)):
        box('gateRib%d_%s' % (i, v), gate, -HALF_IN + 0.04, HALF_IN - 0.04, y, y + 0.08, REAR - 0.07, REAR - 0.03)
    box('gateHingeBar_' + v, gate, -HALF_IN, HALF_IN, T - 0.02, T + 0.05, REAR - 0.06, REAR + 0.01, DARK)
    for s in (1, -1):
        box('gateLock%s_%s' % ('L' if s > 0 else 'R', v), gate, s * (HALF_IN - 0.30), s * (HALF_IN - 0.12),
            FLOOR + 0.02, FLOOR + 0.12, REAR - 0.10, REAR - 0.03, DARK)

sys.argv = ['export_body.py', '--', OUT]
runpy.run_path(str(BT / 'source/export_body.py'), run_name='__main__')
print('DUMP_V3 exported', OUT)
