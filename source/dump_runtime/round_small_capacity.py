from pathlib import Path
import json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2]
files=['dumpTruck.xml','modDesc.xml','README.md','modhub/README.md','PATCH_NOTES.md','docs/specs/dump.md',
       'tests/test_dump.py','source/dump_runtime/build_vehicle.py','source/dump_runtime/export_runtime_body.py',
       'source/dump_runtime/prepare_engine_check.py','source/dump_runtime/update_catalog.py','source/dump_runtime/README.md']
for name in files:
    p=R/name;s=p.read_text(encoding='utf-8').replace('24324','25000').replace('24,324','25,000').replace('24.324','25.000')
    s=s.replace('scaled Small by the same 50/37 ratio to 25,000 L (rounded to a whole liter)','rounded Small to 25,000 L as requested')
    p.write_text(s,encoding='utf-8')
p=R/'source/dump_runtime/body_manifest.json';d=json.loads(p.read_text());d['sizes']={'Small':25000,'Large':50000};p.write_text(json.dumps(d,indent=2))
# Keep the earlier capacity tool from reintroducing the superseded ratio result.
p=R/'source/dump_runtime/change_capacities.py';s=p.read_text().replace('small=round(18000*ratio);large=50000','small=25000;large=50000')
s=s.replace('24.324 l','25.000 l').replace('24,324 L (rounded to a whole liter)','25,000 L (user rounded choice)')
p.write_text(s)
v=ET.parse(R/'dumpTruck.xml').getroot();caps=[int(c.find('fillUnits')[-1].get('capacity')) for c in v.findall('fillUnit/fillUnitConfigurations/fillUnitConfiguration')]
assert caps==[25000,50000],caps
print('Final capacities:',caps)
