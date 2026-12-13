"""Dump mock-up v4: the v3 body (dump_v3.i3d) in two grays. Only the body paint material ('door') changes.
Run: python -I recolor_v4.py <dump_v3.i3d> <out folder>   -> dump_v4_A.i3d / dump_v4_B.i3d (share the v3 .shapes)."""
import sys, shutil, xml.etree.ElementTree as ET
from pathlib import Path
src, out = Path(sys.argv[1]), Path(sys.argv[2])
D = '$data/shared/detailLibrary/calibrated/'
SHADES = {
    'A': ('metallicPaint', '0.30 0.31 0.32', {'clearCoatIntensity': '0.5000', 'clearCoatSmoothness': '0.8500', 'smoothnessScale': '0.9000'}),
    'B': ('calibratedPaint', '0.36 0.37 0.38', {'clearCoatIntensity': '0.1000', 'clearCoatSmoothness': '0.2000', 'smoothnessScale': '0.8500'}),
}
shutil.copyfile(src.with_name(src.name + '.shapes'), out / (src.name + '.shapes'))
for key, (maps, color, extra) in SHADES.items():
    t = ET.parse(src); r = t.getroot(); files = r.find('Files')
    nid = max(int(f.get('fileId')) for f in files) + 1
    def fid(path):
        global nid
        for f in files:
            if f.get('filename') == path: return f.get('fileId')
        ET.SubElement(files, 'File', fileId=str(nid), filename=path); nid += 1; return str(nid - 1)
    m = next(m for m in r.find('Materials') if m.get('name') == 'door')
    for c in m.findall('CustomParameter'):
        if c.get('name') == 'colorScale': c.set('value', color)
        elif c.get('name') in extra: c.set('value', extra[c.get('name')])
    for c in m.findall('Custommap'):
        kind = {'detailDiffuse': 'diffuse', 'detailNormal': 'normal', 'detailSpecular': 'specular'}[c.get('name')]
        c.set('fileId', fid(D + maps + '_' + kind + '.png'))
    r.find('Shapes').set('externalShapesFile', src.name + '.shapes')
    t.write(out / ('dump_v4_%s.i3d' % key), encoding='iso-8859-1', xml_declaration=True)
    print(key, maps, color)
