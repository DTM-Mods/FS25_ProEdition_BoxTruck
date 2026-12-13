import bpy, json, math, xml.etree.ElementTree as ET
from pathlib import Path
H=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(H/'dumpDetailed.blend'))
meshes=[o for o in bpy.data.objects if o.type=='MESH']
errors=[]
for o in meshes:
    names=[u.name for u in o.data.uv_layers]
    if names!=['surfaceUV','bakeAtlas','normalAtlas']:errors.append([o.name,'UV order',names])
    if any(not math.isfinite(c) for v in o.data.vertices for c in v.co):errors.append([o.name,'nonfinite coordinate'])
    for u in o.data.uv_layers[1:]:
        if any(not(-.001<=c<=1.001) for l in u.data for c in l.uv):errors.append([o.name,'atlas outside range'])
for name in ['dump_std','dump_high','gate_std','gate_high','wallL_std','wallR_std','ramTop_std','ramBarrel']+['ramStage'+str(i) for i in range(1,6)]:
    if not bpy.data.objects.get(name):errors.append([name,'missing articulated node'])
t=ET.parse(H/'dumpDetailed.i3d');r=t.getroot()
base=Path('G:/SteamLibrary/steamapps/common/Farming Simulator 25/data')
for f in r.find('Files'):
    n=f.get('filename');p=base/n[6:] if n.startswith('$data/') else H/n
    if not p.exists() and not (p.suffix=='.png' and p.with_suffix('.dds').exists()):errors.append([n,'missing reference'])
if not (H/r.find('Shapes').get('externalShapesFile')).exists():errors.append(['missing shapes'])
report={'mesh_objects':len(meshes),'vertices':sum(len(o.data.vertices) for o in meshes),'triangles':sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in meshes),'uv_channels':['physical surface','AO atlas','normal atlas'],'errors':errors,'checks':'XML, referenced files, shapes, UV order/range, finite geometry, moving node names','gameplay':'UNTESTED; visual preview only'}
(H/'validation_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if errors:raise RuntimeError('Asset validation failed')
