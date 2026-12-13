# v16 copy of the v13 finish_surfaces.py (Claude, 2026-12-12): U-joint parts stay separate nodes; vmask AO lifted (DUMP-180).
import bpy,sys,runpy,json
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;R=H.parents[1]
bpy.ops.wm.open_mainfile(filepath=str(H/'dumpDetailed.blend'))
# Primitive cylinders arrive with a default UVMap; remove it so every mesh has
# the same physical / AO / normal channel order before joining rigid pieces.
for o in bpy.data.objects:
    if o.type=='MESH':
        for layer in list(o.data.uv_layers):
            if layer.name!='surfaceUV':o.data.uv_layers.remove(layer)
# Consolidate rigid pieces under each existing moving root, preserving ram nodes.
groups={}
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name!='ramBarrel' and not o.name.startswith(('ramStage','ramCross','ramFork','ramPin','ramClevis')):
        groups.setdefault(o.parent,[]).append(o)
for parent,obs in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join()
    bpy.context.object.name='detailMesh_'+parent.name
obs=[o for o in bpy.data.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in obs:
    o.select_set(True);uv=o.data.uv_layers.new(name='bakeAtlas');o.data.uv_layers.active=uv
bpy.context.view_layer.objects.active=obs[0]
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.006)
bpy.ops.uv.pack_islands(margin=.006,rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=16
scene.render.bake.margin=8;scene.render.bake.use_clear=False
scene.world.color=(.6,.6,.6)
def bake(name,kind):
    im=bpy.data.images.new(name,width=2048,height=2048,alpha=False)
    im.colorspace_settings.name='Non-Color'
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        nd=m.node_tree.nodes.new('ShaderNodeTexImage');nd.name='BAKE_TARGET';nd.image=im;m.node_tree.nodes.active=nd
    for v in ['std','high']:
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs:
            other=('_high' in o.name) if v=='std' else ('_std' in o.name)
            o.hide_render=other
            o.select_set(not other)
        bpy.context.view_layer.objects.active=next(o for o in obs if o.select_get())
        bpy.ops.object.bake(type=kind)
    for o in obs:o.hide_render=False
    im.filepath_raw=str(H/(name+'.png'));im.file_format='PNG';im.save()
    return im
ao=bake('dumpBody_ao','AO')
normal=bake('dumpBody_normal','NORMAL')
px=np.empty(2048*2048*4,dtype=np.float32);ao.pixels.foreach_get(px);px=px.reshape(-1,4)
out=np.ones_like(px);out[:,0]=0;ao_=px[:,0]
# DUMP-180: texels the bake left at ~0 (rays starting inside touching parts) get open-panel shading; real AO is
# kept but lifted to 0.45..1.0 like base-game vehicles (Fliegl asw271_vmask median ~0.72).
out[:,1]=np.where(ao_<.05,.85,.45+.55*ao_);out[:,2]=.22
mask=bpy.data.images.new('dumpBody_vmask',width=2048,height=2048,alpha=False);mask.colorspace_settings.name='Non-Color'
mask.pixels.foreach_set(out.ravel());mask.filepath_raw=str(H/'dumpBody_vmask.png');mask.file_format='PNG';mask.save()
for o in obs:
    atlas=o.data.uv_layers['bakeAtlas'];uv=o.data.uv_layers.new(name='normalAtlas')
    for a,b in zip(atlas.data,uv.data):b.uv=a.uv
    o.data.uv_layers.active_index=0
for m in bpy.data.materials:
    if not m.use_nodes:continue
    uvn=m.node_tree.nodes.new('ShaderNodeUVMap');uvn.uv_map='bakeAtlas'
    tx=m.node_tree.nodes.new('ShaderNodeTexImage');tx.image=ao;m.node_tree.links.new(uvn.outputs['UV'],tx.inputs['Vector'])
    b=m.node_tree.nodes.get('Principled BSDF')
    if b:
        mix=m.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.6;mix.inputs[1].default_value=m.diffuse_color
        m.node_tree.links.new(tx.outputs['Color'],mix.inputs[2]);m.node_tree.links.new(mix.outputs[0],b.inputs['Base Color'])
bpy.ops.wm.save_as_mainfile(filepath=str(H/'dumpDetailed.blend'))
sys.argv=['export_body.py','--',str(H/'dumpDetailed.i3d')];runpy.run_path(str(R/'source/export_body.py'),run_name='__main__')
import xml.etree.ElementTree as ET
t=ET.parse(H/'dumpDetailed.i3d');r=t.getroot();files=r.find('Files')
def fid(path):
    for f in files:
        if f.get('filename')==path:return f.get('fileId')
    n=str(max(int(f.get('fileId')) for f in files)+1);ET.SubElement(files,'File',fileId=n,filename=path);return n
for m in r.find('Materials'):
    if m.get('name')=='amber':
        for child in list(m):m.remove(child)
        m.set('customShaderId',fid('$data/shaders/vehicleShader.xml'))
        ET.SubElement(m,'CustomParameter',name='colorScale',value='0.95 0.22 0.008')
        ET.SubElement(m,'Texture',fileId=fid('$data/shared/white_diffuse.png'))
        ET.SubElement(m,'Normalmap',fileId=fid('$data/shared/default_normal.png'))
        ET.SubElement(m,'Glossmap',fileId=fid('$data/shared/default_vmask.png'))
        for tag,suffix in [('detailDiffuse','diffuse'),('detailNormal','normal'),('detailSpecular','specular')]:
            path='$data/shared/detailLibrary/nonMetallic/reflector/reflector_'+suffix+'.png' if suffix!='normal' else '$data/shared/detailLibrary/flat_normal.png'
            ET.SubElement(m,'Custommap',name=tag,fileId=fid(path))
    if m.get('name')=='door':
        for p in list(m.findall('CustomParameter')):
            if p.get('name')!='lightIds0':m.remove(p)
        for c,suffix in zip(m.findall('Custommap'),['diffuse','normal','specular']):c.set('fileId',fid('$data/shared/detailLibrary/metallic/zincGalvanized_'+suffix+'.png'))
    if m.get('customShaderId'):
        m.set('customShaderVariation','vmaskUV2_normalUV3')
        m.find('Normalmap').set('fileId',fid('dumpBody_normal.png'))
        m.find('Glossmap').set('fileId',fid('dumpBody_vmask.png'))
import subprocess
converter=R.parent/'Library/_FS25Knowledge/tools/prx_build/png_to_dds.py'
for name in ['normal','vmask']:
    cmd=['python',str(converter),str(H/('dumpBody_'+name+'.png')),str(H/('dumpBody_'+name+'.dds'))]
    if name=='normal':cmd.append('--normal-rgb')
    subprocess.run(cmd,check=True)
for f in files:
    if f.get('filename') in ['dumpBody_normal.png','dumpBody_vmask.png']:
        f.set('filename',f.get('filename').replace('.png','.dds'))
t.write(H/'dumpDetailed.i3d',encoding='iso-8859-1',xml_declaration=True)
print('SURFACES_COMPLETE',len(obs))
