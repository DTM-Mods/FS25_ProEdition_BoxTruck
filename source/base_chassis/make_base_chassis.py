"""Bare cab-and-chassis base file: the FH16 8x4 Tag the bodies get bolted on, with no body at all.

For PropaineX only: not a shop item, not shipped (source/ is a dev folder for build_zip.py).
Open source/base_chassis/baseChassis.i3d in GIANTS Editor to see it; build new bodies on it.

Made from flatbedTruck.i3d:
- the whole flatbedBody group is removed (deck, headboard, sides, belts, body collisions, our rear light bar/underrun);
- the default shop configuration of flatbedTruck.xml (Sleeper roof, Aero Parts None, Volvo mudflaps, 8x4 Tag,
  first option where no default is set) is baked into node visibility/translation/rotation, so the editor shows
  the truck as it would leave the shop instead of every configuration at once;
- the game's own FH16 rear light bracket (backlight_static + glass), hidden on our bodies, is shown again at the
  end of the frame.

Run: python -I source/base_chassis/make_base_chassis.py
"""
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SRC_I3D, SRC_XML = ROOT / 'flatbedTruck.i3d', ROOT / 'flatbedTruck.xml'
NAME = 'baseChassis'
NODE_TAGS = {'TransformGroup', 'Shape', 'Light', 'Camera', 'ReferenceNode', 'Dynamic', 'AudioSource'}

tree = ET.parse(SRC_I3D)
root = tree.getroot()
scene = root.find('Scene')


def kids(e):
    return [c for c in e if c.tag in NODE_TAGS]


def resolve(path):
    top, _, rest = path.partition('>')
    n = kids(scene)[int(top)]
    for i in filter(None, rest.split('|')):
        n = kids(n)[int(i)]
    return n


parent = {c: p for p in root.iter() for c in p}
body = next(e for e in scene.iter() if e.get('name') == 'flatbedBody')
in_body = set(body.iter())

veh = ET.parse(SRC_XML).getroot()
nodes = {m.get('id'): resolve(m.get('node')) for m in veh.find('i3dMappings')}

# bake the default configuration (inactive changes first, then the chosen one, like the game)
changed = 0
for group in veh.iter():
    if not group.tag.endswith('Configurations'):
        continue
    configs = [c for c in group if c.tag.endswith('Configuration')]
    if not configs:
        continue
    chosen = next((c for c in configs if c.get('isDefault') == 'true'), configs[0])
    for active in (False, True):
        for c in configs:
            if (c is chosen) != active:
                continue
            for oc in c.findall('objectChange'):
                n = nodes.get(oc.get('node'))
                if n is None or n in in_body:
                    continue
                suf = 'Active' if active else 'Inactive'
                v = oc.get('visibility' + suf)
                if v is not None:
                    if v == 'false':
                        n.set('visibility', 'false')
                    else:
                        n.attrib.pop('visibility', None)
                    changed += 1
                for attr in ('translation', 'rotation'):
                    v = oc.get(attr + suf)
                    if v is not None:
                        n.set(attr, v)
                        changed += 1

# the game's own rear lights at the frame end: shown again, and back where the game's FH16 8x4 Tag puts them
# (fh16.xml wheelConfiguration "8x4 Tag"; our bodies push them 1.29 m further back to the longer body end)
for nm in ('backlight_static', 'backlightGlass_static'):
    n = next(e for e in scene.iter() if e.get('name') == nm)
    n.attrib.pop('visibility', None)
nodes['backlights'].set('translation', '0 0 -2.702')
nodes['licensePlateBack'].set('translation', '0.925 0.909 -4.113')

# remove the body
parent[body].remove(body)

# file references: relative to the mod root -> relative to this folder
for f in root.find('Files'):
    fn = f.get('filename')
    if not fn.startswith('$'):
        f.set('filename', '../../' + fn)

root.find('Shapes').set('externalShapesFile', NAME + '.i3d.shapes')
ET.indent(tree, '  ')
tree.write(OUT / (NAME + '.i3d'), encoding='iso-8859-1', xml_declaration=True)
shutil.copyfile(ROOT / 'flatbedTruck.i3d.shapes', OUT / (NAME + '.i3d.shapes'))
left = sum(1 for e in scene.iter() if e.tag in NODE_TAGS)
print(f'{NAME}.i3d written: {left} nodes ({len([x for x in in_body if x.tag in NODE_TAGS])} body nodes removed), '
      f'{changed} default-configuration changes baked')
