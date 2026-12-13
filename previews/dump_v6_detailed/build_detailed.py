"""Detailed original three-way body, preview v6. Run Blender -b -P this file.
Retains v3 dimensions, moving roots and galvanized finish; no runtime integration.
"""
import bpy, math, runpy, sys, json
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
src=(ROOT/'previews/dump_v3_underfloor_ram/build_dump_v3.py').read_text()
src=src[:src.index("sys.argv = ['export_body.py'")]
sys.argv=['build','--',str(HERE/'dumpDetailed.i3d')]
exec(compile(src, str(ROOT/'previews/dump_v3_underfloor_ram/build_dump_v3.py'),'exec'),globals())

def rod(name,parent,a,b,r,material=GALV,n=16):
    a,b=g(*a),g(*b); d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d.length,location=(a+b)/2)
    ob=bpy.context.object; ob.name=name
    ob.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    ob.data.materials.append(material); reparent(ob,parent)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return ob

def hose(name,parent,points,r=.012):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
    for p,co in zip(sp.bezier_points,points):p.co=g(*co);p.handle_left_type='AUTO';p.handle_right_type='AUTO'
    ob=bpy.data.objects.new(name,cu);bpy.context.scene.collection.objects.link(ob);cu.materials.append(DARK)
    reparent(ob,parent);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    bpy.ops.object.convert(target='MESH');ob.select_set(False)
    return ob

def pressed(name,parent,s,y0,y1,z0,z1):
    # Closed pressed hat-section: sloped shoulders, broad crown, welded feet.
    cross=[(-.068,0),(-.044,.006),(-.026,.041),(.026,.041),(.044,.006),(.068,0),(.068,-.007),(-.068,-.007)]
    verts=[(s*(HALF_IN+.024+d),y,z0+zz) for y in (y0,y1) for zz,d in cross]
    faces=[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
    return mesh_obj(name,verts,faces,(s*(HALF_IN+.024),y0,z0),PAINT,parent)

# Remove the squared mockup details that are replaced below.
for ob in list(bpy.data.objects):
    if any(ob.name.startswith(p) for p in ('wallRib','wallHinge','gateHingeBar','gateLock','gateRib','frontRib')):
        bpy.data.objects.remove(ob,do_unlink=True)

for v,H in [('std',1.25),('high',1.66)]:
    T=FLOOR+H;root=bpy.data.objects['dump_'+v];gate=bpy.data.objects['gate_'+v]
    # Six pressed stiffeners on each side; rails have real returned lips.
    for s,nm in [(1,'L'),(-1,'R')]:
        wall=bpy.data.objects['wall'+nm+'_'+v]
        for i in range(7):
            z=REAR+.29+i*(5.43/6)
            pressed(f'pressed_{nm}{i}_{v}',wall,s,FLOOR+.105,T-.105,z,z)
        for y in (FLOOR+.095,T-.10):
            box(f'railReturn_{nm}_{y}_{v}',wall,*sorted([s*1.25,s*1.292]),y,y+.018,REAR+.09,FRONT-.06)
        # Fixed upper hinge arms and interleaved moving knuckles, all coaxial.
        for i,z in enumerate([REAR+.22,-2.57,-.62,FRONT-.20]):
            x=s*(HALF_OUT-.01);y=T
            box(f'hingeArm_{nm}{i}_{v}',root,*sorted([s*1.245,s*1.33]),T-.16,T+.02,z-.06,z+.06,DARK)
            rod(f'hingePin_{nm}{i}_{v}',root,(x,y,z-.12),(x,y,z+.12),.018,GALV)
            for j in (-1,1):rod(f'hingeBarrel_{nm}{i}{j}_{v}',wall,(x,y,z+j*.052-.025),(x,y,z+j*.052+.025),.032,PAINT)
            rod(f'hingeCap_{nm}{i}_{v}',root,(x,y,z+.115),(x,y,z+.13),.027,GALV,6)
        for i,z in enumerate([REAR+.30,-1.55,FRONT-.28]):
            # Lower hooked catches, pivot and a central locking shaft.
            box(f'latchShoe_{nm}{i}_{v}',root,*sorted([s*1.27,s*1.335]),FLOOR-.075,FLOOR+.10,z-.065,z+.065,DARK)
            rod(f'latchPivot_{nm}{i}_{v}',root,(s*1.335,FLOOR+.01,z),(s*1.36,FLOOR+.01,z),.026,GALV,6)
            box(f'latchTongue_{nm}{i}_{v}',wall,*sorted([s*1.255,s*1.30]),FLOOR+.02,FLOOR+.15,z-.028,z+.028)
        rod(f'lockingShaft_{nm}_{v}',root,(s*1.31,FLOOR-.07,REAR+.20),(s*1.31,FLOOR-.07,FRONT-.22),.018,DARK)
        hose(f'lockHandle_{nm}_{v}',root,[(s*1.31,FLOOR-.07,.88),(s*1.40,FLOOR-.07,.88),(s*1.40,FLOOR+.10,.88)],.016)
        # Amber reflectors and backing plates, distinct from the Volvo's rear lamps.
        for i,z in enumerate([-4.08,-1.55,.90]):
            box(f'markerBacking_{nm}{i}_{v}',root,*sorted([s*1.29,s*1.31]),FLOOR-.07,FLOOR+.015,z-.09,z+.09,DARK)
            amber=bpy.data.materials.get('amber') or mat('amber',(.95,.22,.008))
            box(f'amberReflector_{nm}{i}_{v}',root,*sorted([s*1.31,s*1.317]),FLOOR-.051,FLOOR-.008,z-.07,z+.07,amber)
        # Floor edge rub rail and corner cap plates.
        box(f'edgeRail_{nm}_{v}',root,*sorted([s*1.20,s*1.30]),FLOOR-.06,FLOOR-.015,REAR,FRONT,DARK)
        for z in [REAR+.06,FRONT-.07]:
            box(f'cornerPlate_{nm}_{z}_{v}',root,*sorted([s*1.285,s*1.303]),FLOOR+.02,FLOOR+.30,z-.045,z+.045)
    # Tailgate frame, pressed recesses, real hinges and catches.
    for x in [-1.13,1.13]:
        box(f'gateUpright_{x}_{v}',gate,x-.045,x+.045,FLOOR+.04,T-.055,REAR-.078,REAR-.03)
        for y in [FLOOR+.09,T-.13]:
            rod(f'gateBolt_{x}_{y}_{v}',gate,(x,y,REAR-.083),(x,y,REAR-.093),.014,GALV,6)
    for y in [FLOOR+.08,FLOOR+H*.5,T-.08]:
        box(f'gateChannel_{y}_{v}',gate,-1.17,1.17,y-.035,y+.035,REAR-.075,REAR-.03)
    for x in [-.90,.90]:
        box(f'gateHingeEar_{x}_{v}',root,x-.06,x+.06,T-.18,T+.055,REAR-.09,REAR+.025,DARK)
        rod(f'gatePivot_{x}_{v}',root,(x-.13,T,REAR-.02),(x+.13,T,REAR-.02),.022,GALV)
        rod(f'gateKnuckle_{x}_{v}',gate,(x-.075,T,REAR-.02),(x+.075,T,REAR-.02),.036,PAINT)
        box(f'gateCatch_{x}_{v}',root,x-.065,x+.065,FLOOR-.03,FLOOR+.14,REAR-.115,REAR-.065,DARK)
    # Front headboard ribs and overhang return, with triangular canopy end gussets.
    for x in [-1.07,-.54,0,.54,1.07]:
        box(f'headboardRib_{x}_{v}',root,x-.035,x+.035,FLOOR+.07,T+.17,FRONT,FRONT+.045)
    box(f'canopyReturn_{v}',root,-1.285,1.285,T+.17,T+.245,FRONT+.15,FRONT+.18)
    for s in [-1,1]:
        x=s*1.265
        mesh_obj(f'canopyGusset_{s}_{v}',[(x-.009,T+.20,FRONT),(x-.009,T+.20,FRONT+.17),(x-.009,T+.04,FRONT),(x+.009,T+.20,FRONT),(x+.009,T+.20,FRONT+.17),(x+.009,T+.04,FRONT)],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],(x,T,FRONT),PAINT,root)
    # Underbody web plates, mounting bolt heads and longitudinal floor welds.
    for s in [-1,1]:
        for i,z in enumerate([-4.28,-3.25,-2.25,-1.25,-.25,.75,1.28]):
            box(f'web_{s}{i}_{v}',root,*sorted([s*.44,s*.65]),1.405,1.475,z-.035,z+.035,DARK)
            rod(f'webBolt_{s}{i}_{v}',root,(s*.48,1.46,z),(s*.51,1.46,z),.018,GALV,6)
    for x in [-.81,0,.81]:rod(f'floorSeam_{x}_{v}',root,(x,FLOOR+.001,REAR+.03),(x,FLOOR+.001,FRONT-.07),.0018,PAINT,8)

# Six nested tubes, each .85 m long: extend by translation, never stretch metal.
bpy.data.objects.remove(bpy.data.objects['ramRod'],do_unlink=True)
for i,radius in enumerate([.086,.072,.058,.044,.030],1):
    cyl('ramStage'+str(i),ram,RAM_BASE,radius,.85,GALV,32)
# Hydraulic supply loop and fittings remain on the stationary cradle.
hose('hydraulicSupply',sub,[(-.38,1.20,.95),(-.26,1.10,.92),(-.16,1.10,.55),(-.10,1.15,.60)],.012)
rod('hydraulicUnion',sub,(-.10,1.15,.60),(-.15,1.15,.60),.021,GALV,6)

# Smooth radiused edges, stable weighted normals, and physical UV density.
meshes=[o for o in bpy.data.objects if o.type=='MESH']
for ob in meshes:
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True)
    if 'ram' not in ob.name.lower():
        bevel=ob.modifiers.new('Manufactured edge radius','BEVEL');bevel.width=.004 if 'Bolt' not in ob.name else .001
        bevel.segments=3;bevel.affect='EDGES'
        bpy.ops.object.modifier_apply(modifier=bevel.name)
    for p in ob.data.polygons:p.use_smooth=True
    wn=ob.modifiers.new('Face weighted corner normals','WEIGHTED_NORMAL');wn.keep_sharp=True;wn.weight=50
    bpy.ops.object.modifier_apply(modifier=wn.name)
    uv=ob.data.uv_layers.new(name='surfaceUV')
    # World-aligned box projection: consistent texel scale across every part.
    for poly in ob.data.polygons:
        axis=max(range(3),key=lambda i:abs(poly.normal[i]))
        axes=[i for i in range(3) if i!=axis]
        for li in poly.loop_indices:
            co=ob.matrix_world@ob.data.vertices[ob.data.loops[li].vertex_index].co
            uv.data[li].uv=(co[axes[0]]*.5,co[axes[1]]*.5)
    ob.select_set(False)

# Save editable authored asset before export helper changes materials.
for name,col,metal,rough in [('door',(.53,.57,.60,1),.72,.34),('steelDark',(.024,.031,.037,1),.55,.37),('galvanized',(.65,.69,.73,1),.85,.23),('amber',(.95,.22,.008,1),.1,.24)]:
    m=bpy.data.materials.get(name)
    if m:
        m.diffuse_color=col;m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=col;b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
        if name=='door':
            noise=m.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=155
            bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.0006
            m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],b.inputs['Normal'])
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'dumpDetailed.blend'))
stats={'mesh_objects':len(meshes),'vertices':sum(len(o.data.vertices) for o in meshes),'triangles':sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in meshes),'variants':['standard','high'],'status':'detailed preview; not integrated'}
(HERE/'geometry_report.json').write_text(json.dumps(stats,indent=2))
sys.argv=['export_body.py','--',str(HERE/'dumpDetailed.i3d')]
runpy.run_path(str(ROOT/'source/export_body.py'),run_name='__main__')
# Match the inspected ASW galvanized material, keeping physical scale UVs.
import xml.etree.ElementTree as ET
t=ET.parse(HERE/'dumpDetailed.i3d');r=t.getroot();files=r.find('Files')
def fid(path):
    for f in files:
        if f.get('filename')==path:return f.get('fileId')
    n=str(max(int(f.get('fileId')) for f in files)+1);ET.SubElement(files,'File',fileId=n,filename=path);return n
for m in r.find('Materials'):
    if m.get('name')=='door':
        for p in list(m.findall('CustomParameter')):
            if p.get('name')!='lightIds0':m.remove(p)
        for c,suffix in zip(m.findall('Custommap'),['diffuse','normal','specular']):c.set('fileId',fid('$data/shared/detailLibrary/metallic/zincGalvanized_'+suffix+'.png'))
t.write(HERE/'dumpDetailed.i3d',encoding='iso-8859-1',xml_declaration=True)
print('DETAILED_COMPLETE',stats)
