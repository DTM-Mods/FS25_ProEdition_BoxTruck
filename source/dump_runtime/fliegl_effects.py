"""Reuse the base-game ASW 271's actual unloading meshes and effect definitions."""
from pathlib import Path
import copy,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2]
DONOR=Path('G:/SteamLibrary/steamapps/common/Farming Simulator 25/data/vehicles/fliegl/asw271')
MODES=['Back','Left','Right'];VARIANTS=['std','high']
def prepare():
    donor=ET.parse(DONOR/'asw271.i3d').getroot()
    byname={n.get('name'):n for n in donor.find('Scene').iter()}
    out=ET.Element('i3D',name='aswUnloading',version='1.6')
    files=ET.SubElement(out,'Files');mats=ET.SubElement(out,'Materials')
    for m in donor.find('Materials'):
        if m.get('materialId') in ['1','17']:mats.append(copy.deepcopy(m))
    used={n.get('fileId') for n in mats.iter() if n.get('fileId')}
    for f in donor.find('Files'):
        if f.get('fileId') in used:files.append(copy.deepcopy(f))
    ET.SubElement(out,'Shapes',externalShapesFile='aswUnloading.i3d.shapes')
    root=ET.SubElement(ET.SubElement(out,'Scene'),'TransformGroup',name='aswUnloading',nodeId='1')
    for name in ['grainNormRot','smokeNorm','particleNode']:
        root.append(copy.deepcopy(byname[name]))
    # Keep the exact donor offsets relative to its main effects group.
    particle=root[2];particle.set('translation','0 -0.029940 0.052138')
    for i,n in enumerate(root.iter(),1):n.set('nodeId',str(i))
    target=R/'assets/dumpTruck/aswUnloading.i3d';ET.indent(out);ET.ElementTree(out).write(target,encoding='utf-8',xml_declaration=True)
    # 2026-12-12 (Claude): ship only the three effect meshes, not a copy of the whole 5 MB asw271.i3d.shapes.
    # aswUnloading_small/ = the i3d above opened and re-saved ("Save As") in GIANTS Editor 10.0.14: same nodes,
    # names, offsets and materials, shapeIds renumbered 1-3, 60 KB shapes file.
    small=Path(__file__).resolve().parent/'aswUnloading_small'
    for f in ['aswUnloading.i3d','aswUnloading.i3d.shapes']:shutil.copyfile(small/f,R/'assets/dumpTruck'/f)
    bodyfile=R/'assets/dumpTruck/body.i3d';t=ET.parse(bodyfile);body=t.getroot();bf=body.find('Files')
    match=next((f for f in bf if f.get('filename')=='aswUnloading.i3d'),None)
    if match is None:match=ET.SubElement(bf,'File',fileId=str(max(int(f.get('fileId')) for f in bf)+1),filename='aswUnloading.i3d')
    nextid=max(int(n.get('nodeId','0')) for n in body.find('Scene').iter())+1
    for v in VARIANTS:
        parent=next(n for n in body.find('Scene').iter() if n.get('name')=='dump_'+v)
        for child in list(parent):
            if child.get('name','').startswith('dumpEffects'):parent.remove(child)
        for mode in MODES:
            dn=next(n for n in parent if n.get('name')=='dumpDischarge'+mode+'_'+v)
            ET.SubElement(parent,'ReferenceNode',name='dumpEffects'+mode+'_'+v,referenceId=match.get('fileId'),referenceRuntimeLoaded='true',nodeId=str(nextid),translation=dn.get('translation'),rotation='0 '+str({'Back':0,'Left':-90,'Right':90}[mode])+' 0',scale=('0.96 1 1' if mode=='Back' else '2.28 1 1'))
            nextid+=1
    # 2026-12-12 (Claude): TestRunner EditorCheck flags shapes without clipDistance (engine default 1,000,000).
    # Rendered body shapes get 300 like the truck's own body parts; collisions (nonRenderable) are left alone.
    for n in body.find('Scene').iter('Shape'):
        if n.get('clipDistance') is None and n.get('nonRenderable')!='true':n.set('clipDistance','300')
    ET.indent(t);t.write(bodyfile,encoding='iso-8859-1',xml_declaration=True)
    return out
def attach_xml(vehicle):
    source=ET.parse(DONOR/'asw271.xml').getroot().find('dischargeable/dischargeNode/effects')
    for variant,c in zip(VARIANTS,vehicle.findall('dischargeable/dischargeableConfigurations/dischargeableConfiguration')):
        for mode,dn in zip(MODES,list(c)):
            fx=copy.deepcopy(source)
            renames={'particleEmitter':'dumpFxEmitter'+mode+'_'+variant,'grainNorm':'dumpFxGrain'+mode+'_'+variant,'smokeNorm':'dumpFxSmoke'+mode+'_'+variant,'dischargeNode':'dumpDischarge'+mode+'_'+variant}
            for n in fx.iter():
                for key,val in list(n.attrib.items()):
                    if val in renames:n.set(key,renames[val])
            dn.append(fx)
    # Keep the outlet meshes upright as the bucket tips; only its selected outlet runs.
    for mode in MODES:
        anim=next(a for a in vehicle.findall('animations/animation') if a.get('name')=='dumpTip'+mode)
        rotation={'Back':(50,0,0),'Left':(0,-90,45),'Right':(0,90,-45)}[mode]
        start=(0,rotation[1],0)
        for variant in VARIANTS:
            ET.SubElement(anim,'part',node='dumpEffects'+mode+'_'+variant,startTime='0',endTime='14' if mode=='Back' else '12',startRot=' '.join(map(str,start)),endRot=' '.join(map(str,rotation)))
if __name__=='__main__':prepare()
