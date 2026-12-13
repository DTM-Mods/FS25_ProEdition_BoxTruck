from pathlib import Path
import xml.etree.ElementTree as ET
h=Path(__file__).resolve().parent
t=ET.parse(h/'dumpDetailed.i3d')
for f in t.getroot().find('Files'):
    if f.get('filename') in ['dumpBody_normal.png','dumpBody_vmask.png']:f.set('filename',f.get('filename').replace('.png','.dds'))
t.write(h/'dumpDetailed.i3d',encoding='iso-8859-1',xml_declaration=True)
