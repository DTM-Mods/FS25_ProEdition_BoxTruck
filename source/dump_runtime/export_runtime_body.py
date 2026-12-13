"""Export the approved v11 visuals with runtime fill bounds, collisions and references."""
import bpy,bmesh,sys,runpy,math,json,shutil,xml.etree.ElementTree as ET
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[2];OUT=R/'assets/dumpTruck';OUT.mkdir(exist_ok=True)
APPROVED=R/'previews/dump_v11_large_lower_doors'
bpy.ops.wm.open_mainfile(filepath=str(APPROVED/'dumpDetailed.blend'))
g=lambda x,y,z:Vector((x,-z,y))
bpy.data.materials['door']['materialSlotName']='dumpBucket_color_mat'
# Keep the reviewed guard and provide a raised variant for taller roof accessories.
# Separate existing loose manufactured pieces; preserve their baked UV channels.
for variant in ['std','high']:
    original=bpy.data.objects['detailMesh_dump_'+variant]
    before=set(bpy.data.objects)
    bpy.ops.object.select_all(action='DESELECT');original.select_set(True);bpy.context.view_layer.objects.active=original
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='LOOSE');bpy.ops.object.mode_set(mode='OBJECT')
    parts=list((set(bpy.data.objects)-before)|{original});guard=[];fixed=[]
    for part in parts:
        coords=[part.matrix_world@v.co for v in part.data.vertices]
        ymin,ymax=min(c.z for c in coords),max(c.z for c in coords)
        zmin,zmax=min(-c.y for c in coords),max(-c.y for c in coords)
        cheek=variant=='std' and ymin>=2.80 and ymax>3.94 and zmax<=1.415
        head=zmin>=1.375 and zmax<=1.515 and ymax>3.90
        roof=zmin>=1.375 and ymin>=3.39 and ymax>3.90
        if cheek or head or roof:
            attr=part.data.attributes.new('guardRaiseFactor','FLOAT','POINT')
            for v,c in zip(part.data.vertices,coords):
                attr.data[v.index].value=max(0,min(1,(c.z-2.825)/(4.10-2.825))) if cheek else max(0,min(1,(c.z-1.56)/(4.10-1.56))) if head else 1
            guard.append(part)
        else:fixed.append(part)
    assert guard and fixed
    def join_parts(items,name):
        bpy.ops.object.select_all(action='DESELECT')
        for item in items:item.select_set(True)
        bpy.context.view_layer.objects.active=items[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;return o
    join_parts(fixed,'detailMesh_dump_'+variant)
    normal=join_parts(guard,'dumpGuardNormalMesh_'+variant)
    root=bpy.data.objects['dump_'+variant]
    for label,ob in [('Normal',normal),('Raised',normal.copy())]:
        if label=='Raised':
            ob.data=normal.data.copy();bpy.context.scene.collection.objects.link(ob);ob.name='dumpGuardRaisedMesh_'+variant
            inv=ob.matrix_world.inverted();attr=ob.data.attributes['guardRaiseFactor']
            for v in ob.data.vertices:
                co=ob.matrix_world@v.co;co.z+=.90*attr.data[v.index].value;v.co=inv@co
        group=bpy.data.objects.new('dumpGuard'+label+'_'+variant,None);bpy.context.scene.collection.objects.link(group)
        bpy.context.view_layer.update();mw=group.matrix_world.copy();group.parent=root;group.matrix_world=mw
        bpy.context.view_layer.update();mw=ob.matrix_world.copy();ob.parent=group;ob.matrix_world=mw
m=bpy.data.materials.new('runtimeBounds');m.diffuse_color=(.1,.1,.1,1)
collisions=[]
def parent_keep(o,p):
    bpy.context.view_layer.update();mw=o.matrix_world.copy();o.parent=p;o.matrix_world=mw
def marker(name,pos,parent,rot=None):
    o=bpy.data.objects.new(name,None);bpy.context.scene.collection.objects.link(o);o.location=g(*pos);parent_keep(o,parent)
    return o
def bounds(name,parent,x0,x1,y0,y1,z0,z1,variant,collision=False):
    origin=g(0,y0,(z0+z1)/2)
    verts=[g(x,y,z)-origin for x in [x0,x1] for y in [y0,y1] for z in [z0,z1]]
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
    mesh.materials.append(m);o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o);o.location=origin;parent_keep(o,parent)
    o['i3D_nonRenderable']=True;o['i3D_collision']=collision
    if not collision:o['i3D_cpuMesh']=True
    if collision:
        o['i3D_compoundChild']=True;o['i3D_density']=.001;o['i3D_collisionFilterGroup']='0x10004';o['i3D_collisionFilterMask']='0xfe3ffb83'
        collisions.append((name,variant))
    return o
for v,top in [('std',2.81),('high',4.10)]:
    root=bpy.data.objects['dump_'+v]
    bounds('dumpFill_'+v,root,-1.21,1.21,1.565,top-.025,-4.43,1.35,v)
    marker('dumpExactFill_'+v,(0,top+.10,-1.55),root)
    marker('dumpAim_'+v,(0,top+.10,-1.55),root)
    marker('dumpUnloadInfo_'+v,(0,1.57,-1.55),root)
    for mode,pos in [('Back',(0,1.58,-4.50)),('Left',(1.28,1.58,-1.55)),('Right',(-1.28,1.58,-1.55))]:
        marker('dumpDischarge'+mode+'_'+v,pos,root)
    bounds('dumpColFloor_'+v,root,-1.25,1.25,1.515,1.56,-4.53,1.43,v,True)
    bounds('dumpColFront_'+v,root,-1.28,1.28,1.56,4.06,1.40,1.45,v,True)
    gate=bpy.data.objects['gate_'+v]
    bounds('dumpColGate_'+v,gate,-1.22,1.22,1.56,top,-4.58,-4.53,v,True)
    for s,nm in [(1,'L'),(-1,'R')]:
        lo,hi=sorted([s*1.215,s*1.255])
        door=bpy.data.objects['wall'+nm+'_'+v]
        split=2.65 if v=='high' else top
        bounds('dumpColDoor'+nm+'_'+v,door,lo,hi,1.56,split-.012,-4.45,1.39,v,True)
        if v=='high':bounds('dumpColUpper'+nm+'_'+v,bpy.data.objects['fixedUpper'+nm+'_high'],lo,hi,split+.012,top,-4.45,1.39,v,True)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'source/dump_runtime/runtime_body.blend'))
sys.argv=['export_body.py','--',str(OUT/'body.i3d')]
runpy.run_path(str(R/'source/export_body.py'),run_name='__main__')
t=ET.parse(OUT/'body.i3d');r=t.getroot();files=r.find('Files')
def fid(path):
    for f in files:
        if f.get('filename')==path:return f.get('fileId')
    n=str(max([int(f.get('fileId')) for f in files]+[0])+1);ET.SubElement(files,'File',fileId=n,filename=path);return n
source=ET.parse(APPROVED/'dumpDetailed.i3d').getroot();sourceFiles={f.get('fileId'):f.get('filename') for f in source.find('Files')}
for material in r.find('Materials'):
    approved=next((m for m in source.find('Materials') if m.get('name')==material.get('name')),None)
    if approved is None:continue
    materialId=material.get('materialId');material.attrib.clear();material.attrib.update(approved.attrib);material.set('materialId',materialId)
    if material.get('customShaderId'):material.set('customShaderId',fid(sourceFiles[approved.get('customShaderId')]))
    for child in list(material):material.remove(child)
    import copy
    for child in approved:
        c=copy.deepcopy(child)
        if c.get('fileId'):c.set('fileId',fid(sourceFiles[c.get('fileId')]))
        material.append(c)
for node in r.find('Scene').iter():
    name=node.get('name','')
    if name=='dumpMockup':node.set('name','dumpBody')
    if name=='dump_high':node.set('visibility','false')
    if name.startswith('dumpGuardRaised_'):node.set('visibility','false')
    if name.startswith('dumpDischarge'):
        node.set('rotation','0 '+('180' if 'Back' in name else '90' if 'Left' in name else '-90')+' 0')
    if name.startswith('dumpFill_'):node.set('nonRenderable','true');node.attrib.pop('collision',None)
    if name=='ramBarrel' or name.startswith('ramStage'):
        i=int(name[-1]) if name.startswith('ramStage') else 0
        L=math.sqrt(1+.25**2);off=i*(L-.85)/5
        node.set('translation',f'0 {1.15+.25/L*off:.9f} {.6-1/L*off:.9f}')
        node.set('rotation',f'{-math.degrees(math.atan2(.25,1)):.9f} 180 0')
used={n.get('fileId') for n in r.iter() if n.tag!='File' and n.get('fileId')}
used|={n.get('customShaderId') for n in r.iter() if n.get('customShaderId')}
for f in list(files):
    if f.get('fileId') not in used:files.remove(f)
ET.indent(t);t.write(OUT/'body.i3d',encoding='iso-8859-1',xml_declaration=True)
shutil.copyfile(APPROVED/'dumpBody_normal.dds',OUT/'dumpBody_normal.dds')
# 2026-12-12 (Claude): vmask re-encoded DXT5 -> DXT1 (alpha was all 255; TestRunner DXTCheck), GIANTS textureTool
# bc1, mips max, linear. Same pixels (max 2 levels off). Source: textures/dumpBody_vmask.dds.
shutil.copyfile(Path(__file__).resolve().parent/'textures'/'dumpBody_vmask.dds',OUT/'dumpBody_vmask.dds')
(R/'source/dump_runtime/body_manifest.json').write_text(json.dumps({'collisions':collisions,'approved':'v11','sizes':{'Small':25000,'Large':50000}},indent=2))
print('DUMP_RUNTIME_BODY_READY',len(collisions),'collisions; approved materials retained')
