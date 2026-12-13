import bpy,json
from pathlib import Path
H=Path(__file__).resolve().parent
def geometry(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    return {o.name:sorted(tuple(round(c,6) for c in (o.matrix_world@v.co)) for v in o.data.vertices)
            for o in bpy.data.objects if o.type=='MESH' and o.name!='detailMesh_dump_std'}
old=geometry(H.parent/'dump_v9_halfway_cheeks/dumpDetailed.blend')
new=geometry(H/'dumpDetailed.blend')
changed=[name for name in old if new.get(name)!=old[name]]
report={'protected_meshes':len(old),'changed_protected_meshes':changed,'scope':'Only the low-body fixed assembly may change; tall body, low walls/tailgate, ram and subframe remain v9 geometry.'}
(H/'scope_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if changed:raise RuntimeError('Unexpected geometry change')


