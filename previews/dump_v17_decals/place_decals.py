"""Preview v17: decals on the v16 dump bodies (both sizes, both sides, tailgates) and renders.
blender -b -P place_decals.py -- <v16 blend> <outdir>
Each decal is a flat quad 2 mm off its panel (ray cast onto the panel; all four corners checked), parented to the part it
sits on (side walls and tailgates move). UVs come from regions.json of make_decals.py. Saves <outdir>/dumpDecals.blend."""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Matrix

EMBED = globals().get('EMBED')          # set by source/dump_runtime/export_runtime_body.py: add to the open file
if EMBED:
    out = EMBED
else:
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]
    bpy.ops.wm.open_mainfile(filepath=src)
O = bpy.data.objects
REG = json.load(open(os.path.join(out, 'regions.json')))
ATL = REG['size']; REG = REG['regions']
OFF = 0.002
TAPE_H = 0.05; TAPE_PERIOD = 1.3716      # 2 in tape; one atlas strip = 3 periods of 7 in red + 11 in white


def G(v):  # game -> blender
    return Vector((v[0], -v[2], v[1]))


def Gi(v):  # blender -> game
    return Vector((v[0], v[2], -v[1]))


mat = bpy.data.materials.new('dumpDecals')
mat.use_nodes = True
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
tex = nt.nodes.new('ShaderNodeTexImage')
tex.image = bpy.data.images.load(os.path.join(out, 'dumpDecals_diffuse.png'))
tex.interpolation = 'Cubic'
nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
bsdf.inputs['Roughness'].default_value = 0.42
try:
    mat.surface_render_method = 'DITHERED'
except Exception:
    pass

report = []
STATS = {'perPart': {}, 'maxGap': 0.0, 'count': 0}


def surface(target, c, n):
    """game point on the target mesh, ray cast from outside along -n"""
    o = O[target]
    inv = o.matrix_world.inverted()
    org = inv @ G(Vector(c) + Vector(n) * 0.4)
    d = (inv.to_3x3() @ G(-Vector(n))).normalized()
    ok, loc, nor, _ = o.ray_cast(org, d)
    return Gi(o.matrix_world @ loc) if ok else None


def decal(name, parent, target, region, centre, n, width, height, right=None, u_range=(0.0, 1.0), off=OFF):
    n = Vector(n).normalized()
    up = Vector((0, 1, 0))
    r = Vector(right) if right else up.cross(n)
    r.normalize()
    upv = n.cross(r).normalized()
    c = Vector(centre)
    hit = surface(target, c, n)
    if hit is None:
        report.append('MISS %s' % name); return
    depth = (hit - c).dot(n)
    c = c + n * (depth + off)
    corners = [c + r * sx * width / 2 + upv * sy * height / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    worst = 0.0
    for k in corners:
        h = surface(target, k, n)
        if h is None:
            worst = 9; continue
        worst = max(worst, abs((k - h).dot(n) - off))
    st = STATS['perPart'].setdefault(parent, {'labels': 0, 'tapeM': 0.0})
    if region == 'tape':
        st['tapeM'] = round(st['tapeM'] + width, 4)
    elif region.startswith('serial'):
        st['serials'] = st.get('serials', 0) + 1
    else:
        st['labels'] += 1
    STATS['maxGap'] = round(max(STATS['maxGap'], worst), 4); STATS['count'] += 1
    report.append('%-24s %-10s gap %.4f m%s' % (name, parent, worst, '  <-- NOT FLAT' if worst > 0.003 else ''))
    x0, y0, x1, y1 = REG[region]
    ua = x0 + (x1 - x0) * u_range[0]; ub = x0 + (x1 - x0) * u_range[1]
    uvs = [(ua / ATL, 1 - y1 / ATL), (ub / ATL, 1 - y1 / ATL), (ub / ATL, 1 - y0 / ATL), (ua / ATL, 1 - y0 / ATL)]
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(G(k)) for k in corners]
    f = bm.faces.new(vs)
    lay = bm.loops.layers.uv.new('UVMap')
    for loop, uv in zip(f.loops, uvs):
        loop[lay].uv = uv
    bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    p = O[parent]
    ob.parent = p
    ob.matrix_parent_inverse = p.matrix_world.inverted()


def tape(name, parent, target, start, end, n, right_dir):
    """red/white tape from start to end (game points on the centre line), in whole/partial atlas strips"""
    s = Vector(start); e = Vector(end)
    L = (e - s).length; dirv = (e - s).normalized()
    k = 0; pos = 0.0
    while pos < L - 1e-4:
        seg = min(TAPE_PERIOD, L - pos)
        c = s + dirv * (pos + seg / 2)
        decal('%s_%d' % (name, k), parent, target, 'tape', c, n, seg, TAPE_H, right=dirv * right_dir, u_range=(0, seg / TAPE_PERIOD))
        pos += seg; k += 1


# side bays (panel skin x 1.245, ribs at z -4.25 -3.35 -2.45 -1.55 -0.65 0.25 1.15), numbered from the rear
BAY = {1: -3.80, 2: -2.90, 3: -2.00, 4: -1.10, 5: -0.20, 6: 0.70}
for size in ('std', 'high'):
    label_y = 2.38 if size == 'std' else 2.22        # Large: on the lower doors (the upper sides are fixed and high)
    low_y = 1.86
    for side, sx in (('L', 1), ('R', -1)):
        wall = 'wall%s_%s' % (side, size); tgt = 'detailMesh_' + wall
        n = (sx, 0, 0)
        def at(z, y):
            return (sx * 1.245, y, z)
        # rear of each side: crush danger + stay clear; front: power lines + lower body; capacity notice in bay 5
        decal('dc_danger_%s_%s' % (side, size), wall, tgt, 'danger_crush', at(BAY[1], label_y), n, 0.55, 0.29)
        decal('dc_clear_%s_%s' % (side, size), wall, tgt, 'warning_clear', at(BAY[2], label_y), n, 0.55, 0.29)
        decal('dc_power_%s_%s' % (side, size), wall, tgt, 'warning_power', at(BAY[5], label_y), n, 0.55, 0.29)
        decal('dc_lower_%s_%s' % (side, size), wall, tgt, 'caution_lower', at(BAY[6], label_y), n, 0.55, 0.29)
        # pinch points next to the bottom hinge brackets (z -4.25, -1.55, 1.15), grease by the top hinges
        for i, z in enumerate((-4.25, -1.55, 1.15)):
            zz = z + 0.17 if i < 2 else z - 0.17
            decal('dc_pinch%d_%s_%s' % (i, side, size), wall, tgt, 'caution_pinch', at(zz, low_y), n, 0.11, 0.11)
        gy = 2.60 if size == 'std' else 2.45
        for i, z in enumerate((-4.25, -1.55, 1.15)):
            zz = z + 0.15 if i < 2 else z - 0.15
            decal('dc_grease%d_%s_%s' % (i, side, size), wall, tgt, 'grease', at(zz, gy), n, 0.085, 0.085)
        if side == 'L':
            decal('dc_plate_%s' % size, wall, tgt, 'data_plate', at(BAY[6] - 0.05, low_y + 0.02), n, 0.30, 0.18)
            # DUMP-250: ten serial stickers over the plate's serial line (plate px 205..480 x 126..160 of 500 x 300 = 0.30 x 0.18 m),
            # 1 mm over the plate; the truck script shows one. Left wall: reading right = -z.
            for i in range(10):
                decal('dc_serial%d_%s' % (i + 1, size), wall, tgt, 'serial%d' % i,
                      at(BAY[6] - 0.05 - 0.0555, low_y + 0.02 + 0.0042), n, 0.165, 0.0204, off=OFF + 0.001)
        # conspicuity tape on the bottom rail (outer face x 1.285), full length
        tape('dc_tape_%s_%s' % (side, size), wall, tgt, (sx * 1.285, 1.598, -4.44), (sx * 1.285, 1.598, 1.36), n, -sx)

    # tailgate: panel skin z -4.580, frame z -4.628; normal points to the rear (-z)
    gate = 'gate_' + size; tgt = 'detailMesh_' + gate
    n = (0, 0, -1)
    upper_c = 2.47 if size == 'std' else 3.40
    width = 1.90 if size == 'std' else 2.05
    decal('dc_stayback_%s' % size, gate, tgt, 'tailgate_text', (0, upper_c, -4.58), n, width, width * 296 / 2048)
    decal('dc_notice_%s' % size, gate, tgt, 'notice_capacity', (0, 1.93 if size == 'std' else 2.25, -4.58), n, 0.70, 0.24)
    tape('dc_gatetape_%s' % size, gate, tgt, (-(1.04 if size == 'std' else 1.14), 1.735, -4.58), ((1.04 if size == 'std' else 1.14), 1.735, -4.58), n, 1)
    fx = 1.125 if size == 'std' else 1.225
    top = 2.76 if size == 'std' else 3.98
    for s_, sx in (('L', 1), ('R', -1)):
        tape('dc_gatepost%s_%s' % (s_, size), gate, tgt, (sx * fx, 1.68, -4.628), (sx * fx, top, -4.628), n, 1)

print('\n'.join(report))
if not EMBED:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dumpDecals.blend'))
print('DECALS', sum(1 for o in O if o.name.startswith('dc_')))
