"""Export the approved v16 visuals + v17 safety decals (DUMP-230), (v13 Small taper DUMP-140, v14 Large tailgate DUMP-170, ram U-joints DUMP-160, lifted AO DUMP-180) with runtime fill bounds, collisions and references."""
import bpy,bmesh,sys,runpy,math,json,shutil,xml.etree.ElementTree as ET
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[2];OUT=R/'assets/dumpTruck';OUT.mkdir(exist_ok=True)
APPROVED=R/'previews/dump_v16_ram_ujoints'
taperRear=[]
sys.path.insert(0,str(Path(__file__).resolve().parent));import ram_kinematics as K
bpy.ops.wm.open_mainfile(filepath=str(APPROVED/'dumpDetailed.blend'))
# Measured for the tests (Claude, 2026-12-12): Large tailgate edge, Large side plates' rear end, bucket shading.
def wverts(name):
    o=bpy.data.objects[name];return [o.matrix_world@v.co for v in o.data.vertices]   # blender: game x, -z, y
gateHalf=max(abs(c.x) for c in wverts('detailMesh_gate_high'))
sideRear=min(-c.y for n in ['detailMesh_wallL_high','detailMesh_fixedUpperL_high'] for c in wverts(n) if 1.22<c.x<1.25)
vm=bpy.data.images.load(str(APPROVED/'dumpBody_vmask.png'));vm.colorspace_settings.name='Non-Color';VW,VH=vm.size;vpx=vm.pixels[:]
aoArea=aoSum=aoBlack=0.0
for ob in bpy.data.objects:
    if ob.type!='MESH' or 'bakeAtlas' not in ob.data.uv_layers:continue
    me=ob.data;uvd=me.uv_layers['bakeAtlas'].data
    for poly in me.polygons:
        if me.materials[poly.material_index].name!='door':continue
        uu=sum(uvd[i].uv[0] for i in poly.loop_indices)/poly.loop_total;vv=sum(uvd[i].uv[1] for i in poly.loop_indices)/poly.loop_total
        gg=vpx[(min(VH-1,int(vv*VH))*VW+min(VW-1,int(uu*VW)))*4+1];a=poly.area
        aoArea+=a;aoSum+=gg*a;aoBlack+=a if gg<.1 else 0
bucketAO={'mean':round(aoSum/aoArea,3),'blackShare':round(aoBlack/aoArea,4)}
# DUMP-230 (user 2026-12-12 "dress it up... warning labels... make it look real", preview v17 approved): safety decals,
# placed by the preview's own script on this file, then joined into one shape per moving part (both walls, tailgate).
DECALS=R/'previews/dump_v17_decals'
D=runpy.run_path(str(DECALS/'place_decals.py'),init_globals={'EMBED':str(DECALS)},run_name='dumpDecals')
decalStats=D['STATS']
for part in ['wall%s_%s'%(sd,sz) for sz in ('std','high') for sd in ('L','R')]+['gate_std','gate_high']:
    items=[o for o in bpy.data.objects if o.name.startswith('dc_') and not o.name.startswith('dc_serial') and o.parent is not None and o.parent.name==part]
    assert items,part
    bpy.ops.object.select_all(action='DESELECT')
    for item in items:item.select_set(True)
    bpy.context.view_layer.objects.active=items[0];bpy.ops.object.join();o=bpy.context.object;o.name='dumpDecals_'+part;o.data.name=o.name
    o.data.uv_layers.new(name='UVMap2',do_init=True)      # vmaskUV2: the default vmask is read through the second UV set
# DUMP-250: the ten serial stickers stay separate shapes (the truck script shows one)
for o in [o for o in bpy.data.objects if o.name.startswith('dc_serial')]:
    idx,size=o.name[len('dc_serial'):].split('_');o.name='dumpSerial%s_%s'%(idx,size);o.data.name=o.name
    o.data.uv_layers.new(name='UVMap2',do_init=True)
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
        if cheek:taperRear.append(zmin)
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
    # 2026-12-12 (Claude): the exact fill root must be a collision with FILLABLE (bit 30), or silos, augers and
    # harvesters can't find the truck (game log: "Missing collision group bit 30 (FILLABLE)"). Same flags as every
    # base-game exactFillRootNode: separate kinematic compound, group 0x40000000, mask 0x20000000. Box = load space.
    ef=bounds('dumpExactFill_'+v,root,-1.21,1.21,1.565,top-.025,-4.43,1.35,v)
    ef['i3D_cpuMesh']=False;ef['i3D_collision']=True;ef['i3D_kinematic']=True;ef['i3D_compound']=True
    ef['i3D_collisionFilterGroup']='0x40000000';ef['i3D_collisionFilterMask']='0x20000000'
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
    rest=K.ram('Back',0)
    if name in rest:   # DUMP-160: rest pose of the ram, its stages and both U-joint crosses
        pos,Rn=rest[name]
        node.set('translation',' '.join(f'{x:.9f}' for x in pos));node.set('rotation',' '.join(f'{x:.9f}' for x in K.euler(Rn)))
# DUMP-200 (user 2026-12-12: rods "awful spotty... usually super smooth, shiny, chrome"): the five ram stages get the
# base game's chrome template with the default normal map and vmask, not the galvanized spangle and baked body atlas.
import copy as _copy
mats=r.find('Materials');galv=next(m for m in mats if m.get('name')=='galvanized');chrome=_copy.deepcopy(galv)
chrome.set('name','ramChrome');chrome.set('materialId',str(max(int(m.get('materialId')) for m in mats)+1))
for c in chrome.findall('Custommap'):
    c.set('fileId',fid({'detailDiffuse':'$data/shared/detailLibrary/metallic/clear_diffuse.png','detailNormal':'$data/shared/detailLibrary/flat_normal.png','detailSpecular':'$data/shared/detailLibrary/metallic/clear_specular.png'}[c.get('name')]))
chrome.find('Normalmap').set('fileId',fid('$data/shared/default_normal.png'));chrome.find('Glossmap').set('fileId',fid('$data/shared/default_vmask.png'))
chrome.find("CustomParameter[@name='colorScale']").set('value','1 1 1');mats.append(chrome)
for node in r.find('Scene').iter('Shape'):
    if node.get('name','').startswith('ramStage'):node.set('materialIds',chrome.get('materialId'))
# DUMP-230: the Box Truck's sticker recipe (export_body.py DECALS): alpha-blended vehicleShader, vmaskUV2, clip threshold 1
dec=next(m for m in mats if m.get('name')=='dumpDecals')
for k in list(dec.attrib):
    if k not in('name','materialId'):del dec.attrib[k]
for c in list(dec):dec.remove(c)
dec.set('customShaderId',fid('$data/shaders/vehicleShader.xml'));dec.set('customShaderVariation','vmaskUV2');dec.set('alphaBlending','true')
ET.SubElement(dec,'CustomParameter',name='alphaBlendingClipThreshold',value='1')
ET.SubElement(dec,'CustomParameter',name='lightIds0',value='1 1 1 1')
DL='$data/shared/detailLibrary/'
ET.SubElement(dec,'Custommap',name='detailDiffuse',fileId=fid(DL+'nonMetallic/plastic/plasticPainted_diffuse.png'))
ET.SubElement(dec,'Custommap',name='detailNormal',fileId=fid(DL+'flat_normal.png'))
ET.SubElement(dec,'Custommap',name='detailSpecular',fileId=fid(DL+'nonMetallic/plastic/plasticPainted_specular.png'))
ET.SubElement(dec,'Texture',fileId=fid('dumpDecals_diffuse.dds'))
ET.SubElement(dec,'Normalmap',fileId=fid('$data/shared/default_normal.png'))
ET.SubElement(dec,'Glossmap',fileId=fid('$data/shared/default_vmask.png'))
for node in r.find('Scene').iter('Shape'):
    if node.get('name','').startswith('dumpDecals_'):
        node.set('decalLayer','1');node.set('castsShadows','false');node.set('receiveShadows','true')
    if node.get('name','').startswith('dumpSerial'):   # DUMP-250: over the plate; #1 shows until the script picks one
        node.set('decalLayer','2');node.set('castsShadows','false');node.set('receiveShadows','true')
        if not node.get('name').startswith('dumpSerial1_'):node.set('visibility','false')
used={n.get('fileId') for n in r.iter() if n.tag!='File' and n.get('fileId')}
used|={n.get('customShaderId') for n in r.iter() if n.get('customShaderId')}
for f in list(files):
    if f.get('fileId') not in used:files.remove(f)
ET.indent(t);t.write(OUT/'body.i3d',encoding='iso-8859-1',xml_declaration=True)
shutil.copyfile(APPROVED/'dumpBody_normal.dds',OUT/'dumpBody_normal.dds')
# 2026-12-12 (Claude): vmask re-encoded DXT5 -> DXT1 (alpha was all 255; TestRunner DXTCheck), GIANTS textureTool
# bc1, mips max, linear. Same pixels (max 2 levels off). Source: textures/dumpBody_vmask.dds.
# 2026-12-12 (Claude): re-made from the v13 vmask.png the same way (DUMP-140), then from v16 (DUMP-180).
shutil.copyfile(Path(__file__).resolve().parent/'textures'/'dumpBody_vmask.dds',OUT/'dumpBody_vmask.dds')
# DUMP-230: decal sheet -> BC3 (alpha) with mipmaps, sRGB, GIANTS textureTool
import subprocess
subprocess.run(['C:/Program Files/GIANTS Software/GIANTS_Editor_10.0.14/tools/textureTool.exe','-sourceFiles',str((DECALS/'dumpDecals_diffuse.png').resolve()),
    '-targetFile',str((OUT/'dumpDecals_diffuse.dds').resolve()),'-format','bc3','-arch','dds','-quality','standard','-numMipmaps','max',
    '-colorSpace','srgb','-disableCacheServer','-silent','-overwriteNonGenerated'],check=True)
(R/'source/dump_runtime/body_manifest.json').write_text(json.dumps({'collisions':collisions,'approved':'v16','smallTaperFrom':'v13','smallTaperRearZ':round(min(taperRear),3),'largeGateHalfWidth':round(gateHalf,4),'largeSideRearZ':round(sideRear,4),'bucketAO':bucketAO,'decalsFrom':'v17','decals':decalStats,'serials':json.load(open(DECALS/'regions.json'))['serials'],'sizes':{'Small':25000,'Large':50000}},indent=2))
print('DUMP_RUNTIME_BODY_READY',len(collisions),'collisions; approved materials retained')
