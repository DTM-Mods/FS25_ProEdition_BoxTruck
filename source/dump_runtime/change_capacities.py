"""Apply the user's 50/37 capacity increase, keeping the existing body geometry."""
from pathlib import Path
from fractions import Fraction
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2]
ratio=Fraction(50,37);small=25000;large=50000
files=['dumpTruck.xml','modDesc.xml','README.md','modhub/README.md','docs/specs/dump.md',
       'tests/test_dump.py','source/dump_runtime/build_vehicle.py','source/dump_runtime/export_runtime_body.py',
       'source/dump_runtime/prepare_engine_check.py','source/dump_runtime/update_catalog.py','source/dump_runtime/README.md']
for name in files:
    p=R/name;s=p.read_text(encoding='utf-8')
    if name=='dumpTruck.xml':
        s=s.replace('capacity="18000"',f'capacity="{small}"').replace('capacity="37000"',f'capacity="{large}"')
    elif p.suffix=='.py':
        s=re.sub(r'(?<!\d)18000(?!\d)',str(small),s)
        s=re.sub(r'(?<!\d)37000(?!\d)',str(large),s)
    s=s.replace('18,000 L',f'{small:,} L').replace('37,000 L',f'{large:,} L')
    s=s.replace('18.000 l','25.000 l').replace('37.000 l','50.000 l')
    p.write_text(s,encoding='utf-8')
manifest=R/'source/dump_runtime/body_manifest.json';data=json.loads(manifest.read_text());data['sizes']={'Small':small,'Large':large};manifest.write_text(json.dumps(data,indent=2))
p=R/'PATCH_NOTES.md';s=p.read_text(encoding='utf-8');line='- Set Large capacity to 50,000 L and scaled Small by the same 50/37 ratio to 25,000 L (user rounded choice).'
if line not in s:s=s.replace('- Choose Small or Large',line+'\n- Choose Small or Large',1)
p.write_text(s,encoding='utf-8')
v=ET.parse(R/'dumpTruck.xml').getroot();actual=[int(c.find('fillUnits')[-1].get('capacity')) for c in v.findall('fillUnit/fillUnitConfigurations/fillUnitConfiguration')]
assert actual==[small,large],actual
print('CAPACITIES',actual,'ratio',str(ratio),'small exact',float(18000*ratio))
