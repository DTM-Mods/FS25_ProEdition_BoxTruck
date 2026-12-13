from pathlib import Path
import re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2]
path=R/'modDesc.xml';text=path.read_text(encoding='utf-8')
if '<type name="dumpTruckPro"' not in text:
    (R/'source/dump_runtime/modDesc_before.xml').write_text(text,encoding='utf-8')
    text=text.replace('<version>1.5.4.5</version>','<version>1.6.0.0</version>')
    text=text.replace('    </specializations>','        <specialization name="dumpTruckBody" className="DumpTruckBody" filename="scripts/DumpTruckBody.lua" />\n    </specializations>')
    text=text.replace('    </vehicleTypes>','''        <type name="dumpTruckPro" parent="tractor" className="Vehicle" filename="$dataS/scripts/vehicles/Vehicle.lua">
            <specialization name="fillVolume" />
            <specialization name="dischargeable" />
            <specialization name="trailer" />
            <specialization name="dumpTruckBody" />
        </type>
    </vehicleTypes>''')
    text=text.replace('        <storeItem xmlFilename="flatbedTruck.xml" />','        <storeItem xmlFilename="flatbedTruck.xml" />\n        <storeItem xmlFilename="dumpTruck.xml" />')
    labels=[('configuration_dumpSize','Capacity','Kapazität'),('configuration_dumpSmall','Small','Klein'),('configuration_dumpLarge','Large','Groß'),('configuration_dumpBucketColor','Bucket color','Muldenfarbe')]
    text=text.replace('    </l10n>',''.join('        <text name="%s"><en>%s</en><de>%s</de></text>\n'%row for row in labels)+'    </l10n>')
    for lang,block,summary,changes in [
        ('en','Dump Truck Pro Edition\nCategory: Pro Edition Trucks\nPrice: $175,000\nPower: 425 - 600 hp\nMax. speed: 90 kph',
         'Dump Truck: Small (25,000 L) or Large (50,000 L) bulk body, rear/left/right tipping, and one Bucket color choice using the existing truck palette. The large body has fixed upper sides and opening lower doors.',
         '- Added Dump Truck beside Box Truck and Flatbed, with Small/Large body selection.\n- Added one paint choice for the whole bucket, using the existing color palette.'),
        ('de','Dump Truck Pro Edition\nShopkategorie: Pro Edition Trucks\nPreis: 175.000 €\nLeistung: 425 - 600 PS\nHöchstgeschwindigkeit: 90 km/h',
         'Kipper: Kleine (25.000 l) oder große (50.000 l) Mulde, Kippen nach hinten/links/rechts und eine Muldenfarbe aus der vorhandenen LKW-Farbpalette. Beim großen Aufbau bleiben die oberen Seiten fest; nur die unteren Klappen öffnen sich.',
         '- Kipper neben Kofferaufbau und Pritsche ergänzt, mit kleinem oder großem Aufbau.\n- Eine gemeinsame Muldenfarbe aus der vorhandenen Farbpalette ergänzt.')]:
        pattern=r'(<'+lang+r'><!\[CDATA\[)(.*?)(\]\]></'+lang+r'>)'
        match=re.search(pattern,text,re.S);assert match
        old=match.group(2);body=old.split('Changelog ')[0].rstrip();blocks=body.split('\n\n');blocks.insert(2,block)
        new='\n\n'.join(blocks)+'\n\n'+summary+'\n\nChangelog 1.6.0.0:\n'+changes
        text=text[:match.start(2)]+new+text[match.end(2):]
    ET.fromstring(text);path.write_text(text,encoding='utf-8')
md=ET.parse(path).getroot()
sheet=R/'modhub/README.md';s=sheet.read_text(encoding='utf-8')
s=re.sub(r'(?m)^\| Version \|.*$', '| Version | `1` `6` `0` `0` |',s)
for lang,heading in [('en','Description English'),('de','Description German')]:
    desc=md.find('description/'+lang).text;desc='\n\n'.join(desc.strip().split('\n\n')[:-1])
    # Changelog has no blank line inside its single block.
    s=re.sub(r'(?ms)(^## '+re.escape(heading)+r'\n```text\n).*?(\n```)',lambda m:m.group(1)+desc+m.group(2),s)
sheet.write_text(s,encoding='utf-8')
patch=R/'PATCH_NOTES.md';s=patch.read_text(encoding='utf-8')
if '## 1.6.0.0' not in s:
    s=s.replace('# Patch notes','# Patch notes\n\n## 1.6.0.0 — 2026-12-12 — Dump Truck\n\n- Added Dump Truck as a third entry beside Box Truck and Flatbed in Pro Edition Trucks.\n- Choose Small or Large in its Body size option; the matching body, capacity, fill volume and discharge setup change together.\n- Kept the existing engine, wheel, cab and paint options. One Bucket color choice paints the entire bucket using the existing truck palette.\n- Small has the full-length taper and cab shield. Large has fixed upper sides and lower doors hinged along the split.\n- Added native rear, left and right tipping, load bounds and body collisions. Taller cab/roof options use a raised shield.\n- Untested in game: store purchase/configuration, filling/unloading, collisions, save/reload and multiplayer. No ZIP or installation made.')
    patch.write_text(s,encoding='utf-8')
readme=R/'README.md';s=readme.read_text(encoding='utf-8').replace('Two trucks in the shop','Three trucks in the shop')
if '**Dump Truck**' not in s:
    insertion='**Dump Truck**: choose **Small** (25,000 L) or **Large** (50,000 L) in its **Capacity** option. One **Bucket color** choice paints the complete bucket from the same palette as the truck. Includes the cab shield, a side taper on Small that ends at the second hinge, and fixed upper sides with opening lower doors on Large. Base price $175,000; Large adds $15,000. Rear, left and right tipping use the native trailer controls. This addition is **untested in game**.\n\n'
    s=s.replace('Price $175,000 (Box Truck)',insertion+'Price $175,000 (Box Truck)',1)
readme.write_text(s,encoding='utf-8')
print('CATALOG_UPDATED',md.findtext('version'),'three store items; matching palette; no package')
