"""Dump mock-up v5: the v3 body in the two candidate finishes of the base-game Fliegl ASW 271 body
(data/vehicles/fliegl/asw271/asw271.i3d, materials asw271_zincGalvanized_mat / asw271_silverScratched_mat: detail maps
only, no colorScale or clear coat, as the ASW has them). Only the body paint material ('door') changes.
Run: python -I recolor_v5.py <dump_v3.i3d> <out folder>   -> dump_v5_C.i3d (zinc galvanized) / dump_v5_D.i3d (silver scratched)."""
import sys, shutil, xml.etree.ElementTree as ET
from pathlib import Path
src, out = Path(sys.argv[1]), Path(sys.argv[2])
M = '$data/shared/detailLibrary/metallic/'
FINISH = {
    'C': (M + 'zincGalvanized_diffuse.png', M + 'zincGalvanized_normal.png', M + 'zincGalvanized_specular.png'),
    'D': (M + 'silverScratched_diffuse.png', '$data/shared/detailLibrary/flat_normal.png', M + 'silverScratched_specular.png'),
}
shutil.copyfile(src.with_name(src.name + '.shapes'), out / (src.name + '.shapes'))
for key, maps in FINISH.items():
    t = ET.parse(src); r = t.getroot(); files = r.find('Files')
    nid = [max(int(f.get('fileId')) for f in files) + 1]
    def fid(path):
        for f in files:
            if f.get('filename') == path: return f.get('fileId')
        ET.SubElement(files, 'File', fileId=str(nid[0]), filename=path); nid[0] += 1; return str(nid[0] - 1)
    m = next(m for m in r.find('Materials') if m.get('name') == 'door')
    for c in m.findall('CustomParameter'):
        if c.get('name') != 'lightIds0': m.remove(c)
    for c, path in zip(m.findall('Custommap'), maps):
        c.set('fileId', fid(path))
    r.find('Shapes').set('externalShapesFile', src.name + '.shapes')
    t.write(out / ('dump_v5_%s.i3d' % key), encoding='iso-8859-1', xml_declaration=True)
    print(key, [c.get('name') for c in m])
