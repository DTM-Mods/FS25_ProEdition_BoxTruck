"""Build a third FH16 shop vehicle, retaining the existing cab/configuration data."""
from pathlib import Path
import copy,json,math,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];OUT=R/'source/dump_runtime'
TAGS={'TransformGroup','Shape','Light','Camera','ReferenceNode'}
import runpy,sys
sys.path.insert(0,str(OUT));import ram_kinematics as K   # DUMP-160 ram + U-joint poses
effects=runpy.run_path(str(OUT/'fliegl_effects.py'))
effect_asset=effects['prepare']()
body=ET.parse(R/'assets/dumpTruck/body.i3d').getroot()
base=ET.parse(R/'flatbedTruck.i3d');ir=base.getroot();scene=ir.find('Scene')
parents={c:p for p in scene.iter() for c in p}
old=next(n for n in scene.iter() if n.get('name')=='flatbedBody');component=parents[old]
position=list(component).index(old);component.remove(old)
files=ir.find('Files');refid=str(max(int(f.get('fileId')) for f in files)+1)
ET.SubElement(files,'File',fileId=refid,filename='assets/dumpTruck/body.i3d')
ref=ET.Element('ReferenceNode',name='dumpBody',referenceId=refid,referenceRuntimeLoaded='true',nodeId=str(max(int(n.get('nodeId','0')) for n in scene.iter())+1))
component.insert(position,ref)
for n in scene.iter():
    if n.get('name') in ['backlight_static','backlightGlass_static']:n.attrib.pop('visibility',None)
    if n.get('name')=='backlights':n.set('translation','0 0 -2.702')
    if n.get('name')=='licensePlateBack':n.set('translation','0.925 0.909 -4.113')
# Reuse the unchanged FH16/flatbed binary shapes. The new body is a separate reference.
ir.find('Shapes').set('externalShapesFile','flatbedTruck.i3d.shapes')
ET.indent(base);base.write(R/'dumpTruck.i3d',encoding='iso-8859-1',xml_declaration=True)
# Expand our own reference for mapping generation without writing duplicate child nodes.
expanded=copy.deepcopy(ir.find('Scene'))
refx=next(n for n in expanded.iter() if n.get('name')=='dumpBody')
bodyroot=body.find('Scene')[0]
for n in bodyroot:refx.append(copy.deepcopy(n))
for refnode in list(expanded.iter('ReferenceNode')):
    if refnode.get('name','').startswith('dumpEffects'):
        for child in effect_asset.find('Scene')[0]:refnode.append(copy.deepcopy(child))
def paths(scene):
    bypath={};byname={}
    def walk(n,path):
        bypath[path]=n;byname.setdefault(n.get('name'),[]).append(path)
        for i,c in enumerate(x for x in n if x.tag in TAGS):walk(c,path+('' if path.endswith('>') else '|')+str(i))
    for i,n in enumerate(x for x in scene if x.tag in TAGS):walk(n,str(i)+'>')
    return bypath,byname
allpaths,names=paths(expanded)
v=ET.parse(R/'flatbedTruck.xml').getroot();v.set('type','dumpTruckPro')
v.find('storeData/name').text='Dump Truck Pro Edition';v.find('storeData/image').text='store_dumpTruck.dds';v.find('storeData/price').text='175000'
v.find('base/filename').text='dumpTruck.i3d';v.find('base/size').set('height','5.30')
for tag in ['foldable','tensionBelts']:
    e=v.find(tag)
    if e is not None:v.remove(e)
for p in list(v.iter()):
    for e in list(p):
        if any(val.startswith('flatbed') or val.startswith('OPTION_') for key,val in e.attrib.items() if key in ['node','linkNode','activationTrigger']):p.remove(e)
anims=v.find('animations')
for a in list(anims):
    if a.get('name','').startswith('flatbed') or a.get('name')=='additionalForks':anims.remove(a)
for e in v.findall('.//wheelConfiguration/objectChange'):
    if e.get('node')=='backlights':e.set('translationActive','0 0 -2.702')
    if e.get('node')=='licensePlateBack':e.set('translationActive','0.925 0.909 -4.113')
maps=v.find('i3dMappings')
for m in list(maps):
    if m.get('id','').startswith('flatbed') or m.get('id','').startswith('OPTION_'):maps.remove(m)
    else:
        assert m.get('node') in allpaths,(m.attrib,'base mapping shifted')
aliases={m.get('id'):m for m in maps}
for n in bodyroot.iter():
    name=n.get('name')
    if name:
        assert len(names.get(name,[]))==1,(name,names.get(name))
        if name in aliases:aliases[name].set('node',names[name][0])
        else:aliases[name]=ET.SubElement(maps,'i3dMapping',id=name,node=names[name][0])
for variant in ['std','high']:
    for mode in ['Back','Left','Right']:
        prefix=names['dumpEffects'+mode+'_'+variant][0]
        for label,suffix in [('Grain','|0|0'),('Smoke','|1'),('Emitter','|2|0')]:
            ET.SubElement(maps,'i3dMapping',id='dumpFx'+label+mode+'_'+variant,node=prefix+suffix)
# A native fill-unit selector drives dependent fill-volume/discharge configurations.
# It is separate from the existing roof configuration sets, so cab options survive.
fuel=copy.deepcopy(v.find('fillUnit/fillUnitConfigurations/fillUnitConfiguration/fillUnits'))
fuc=v.find('fillUnit/fillUnitConfigurations');fuc.clear();fuc.set('title','$l10n_configuration_dumpSize')
manifest=json.loads((OUT/'body_manifest.json').read_text())
for index,(variant,label,capacity,price) in enumerate([('std','Small',25000,0),('high','Large',50000,15000)],1):
    c=ET.SubElement(fuc,'fillUnitConfiguration',name='$l10n_configuration_dump'+label,price=str(price),saveId=label.lower())
    if index==1:c.set('isDefault','true')
    for dep in ['fillVolume','dischargeable']:ET.SubElement(c,'dependentConfiguration',name=dep,index=str(index))
    for name in ['std','high']:ET.SubElement(c,'objectChange',node='dump_'+name,visibilityActive=str(name==variant).lower(),visibilityInactive=str(name!=variant).lower())
    for name,kind in manifest['collisions']:
        ET.SubElement(c,'objectChange',node=name,compoundChildActive=str(kind==variant).lower(),compoundChildInactive=str(kind!=variant).lower())
    units=copy.deepcopy(fuel);c.append(units)
    bulk=ET.SubElement(units,'fillUnit',shopDisplayUnit='CUBICMETER',fillTypeCategories='BULK',capacity=str(capacity),allowAILoading='true')
    ET.SubElement(bulk,'exactFillRootNode',node='dumpExactFill_'+variant)
    ET.SubElement(bulk,'autoAimTargetNode',node='dumpAim_'+variant,startZ='2.4',endZ='-2.4',invert='false',startPercentage='25')
fv=ET.SubElement(v,'fillVolume');configs=ET.SubElement(fv,'fillVolumeConfigurations')
for variant in ['std','high']:
    c=ET.SubElement(configs,'fillVolumeConfiguration');vols=ET.SubElement(c,'volumes')
    ET.SubElement(vols,'volume',node='dumpFill_'+variant,maxDelta='.1',maxAllowedHeapAngle='12.5',fillUnitIndex='4')
infos=ET.SubElement(fv,'unloadInfos')
for variant in ['std','high']:
    info=ET.SubElement(infos,'unloadInfo');ET.SubElement(info,'node',node='dumpUnloadInfo_'+variant,width='2.42',length='5.78')
dis=ET.SubElement(v,'dischargeable');configs=ET.SubElement(dis,'dischargeableConfigurations')
for index,variant in enumerate(['std','high'],1):
    c=ET.SubElement(configs,'dischargeableConfiguration')
    for mode in ['Back','Left','Right']:
        dn=ET.SubElement(c,'dischargeNode',node='dumpDischarge'+mode+'_'+variant,emptySpeed='2100',fillUnitIndex='4',unloadInfoIndex=str(index),allowAIDischarge='true')
        ET.SubElement(dn,'info',width='2.4' if mode=='Back' else '5.7',length='.5')
trailer=ET.SubElement(ET.SubElement(ET.SubElement(v,'trailer'),'trailerConfigurations'),'trailerConfiguration')
trailer=ET.SubElement(trailer,'trailer')
for index,mode in enumerate(['Back','Left','Right'],1):
    side=ET.SubElement(trailer,'tipSide',name='$l10n_info_tipSide'+mode,dischargeNodeIndex=str(index))
    ET.SubElement(side,'animation',name='dumpTip'+mode,speedScale='1',closeSpeedScale='1',startTipTime='.1',resetTipSideChange='true')
    ET.SubElement(side,'manualTipToggle',enabled='true',inputAction='IMPLEMENT_EXTRA2')
def fmt(a):return ' '.join(f'{x:.9f}' for x in a)
def state(mode,t):
    a=math.radians((50 if mode=='Back' else 45)*t);P=(0,1.4,-4.4)
    if mode=='Back':
        bodypos=P;rot=(-math.degrees(a),0,0);target=(0,1.4+4*math.sin(a),-4.4+4*math.cos(a))
    else:
        px=1.2 if mode=='Left' else -1.2;phi=-a if mode=='Left' else a
        bodypos=(px-px*math.cos(phi),1.4-px*math.sin(phi),-4.4);rot=(0,0,math.degrees(phi));target=(bodypos[0],bodypos[1],-.4)
    states={}
    for variant in ['std','high']:
        states['dump_'+variant]=(bodypos,rot)
        if mode=='Back':states['gate_'+variant]=(None,(math.degrees(a),0,0))
        else:states['wall'+('L' if mode=='Left' else 'R')+'_'+variant]=(None,(0,0,math.degrees(a) if mode=='Left' else -math.degrees(a)))
    # DUMP-160: ram, stages and both U-joint crosses from the shared kinematics (top pivot at body 0,-0.10,4)
    for node,(pos,Rn) in K.ram(mode,t).items():states[node]=(pos,K.euler(Rn))
    return states
for mode in ['Back','Left','Right']:
    animation=ET.SubElement(anims,'animation',name='dumpTip'+mode);duration=14 if mode=='Back' else 12;N=30
    keys=[state(mode,i/N) for i in range(N+1)]
    # Euler angles unwrapped along the whole animation, so segment i ends exactly where segment i+1 starts (DUMP-060)
    rots={node:[keys[0][node][1]] for node in keys[0]}
    for k in range(1,N+1):
        for node in rots:rots[node].append(K.unwrap(rots[node][-1],keys[k][node][1]))
    for i in range(N):
        for node,(pos,rot) in keys[i].items():
            p=ET.SubElement(animation,'part',node=node,startTime=f'{duration*i/N:.6f}',endTime=f'{duration*(i+1)/N:.6f}',startRot=fmt(rots[node][i]),endRot=fmt(rots[node][i+1]))
            if pos is not None:p.set('startTrans',fmt(pos));p.set('endTrans',fmt(keys[i+1][node][0]))
# One bucket-color choice, copied exactly from the current main paint palette.
palette=copy.deepcopy(v.find('baseColorConfigurations'));palette.tag='designColor3Configurations';palette.set('title','$l10n_configuration_dumpBucketColor')
for e in list(palette):
    if e.tag=='material':palette.remove(e)
    else:
        e.tag='designColor3Configuration'
        e.attrib.pop('isDefault',None)
# DUMP-190 (user 2026-12-12: "it's supposed to look like the Fliegl"): Galvanized = base-game zincGalvanized with no
# tint, last in the list so saved trucks keep their color index, and the default.
ET.SubElement(palette,'designColor3Configuration',materialTemplateName='zincGalvanized',name='$l10n_configuration_colorGalvanized',isDefault='true')
ET.SubElement(palette,'material',materialSlotName='dumpBucket_color_mat');v.append(palette)
effects['attach_xml'](v)
# Dump truck: Sleeper roof only, no Globetrotter XL (user, 2026-12-12). The Sleeper keeps saveId 2 so saved trucks
# keep their roof (VehicleConfigurationItem: saves store saveId, default = index). The Globetrotter parts are visible
# in the i3d, so the Sleeper now hides them itself; the roof presets (configurationSets) are dropped.
roofs=v.find('designConfigurations');globetrotter,sleeper=list(roofs)
assert globetrotter.get('name')=='1' and sleeper.get('isDefault')=='true'
for o in globetrotter.findall('objectChange'):
    hide=ET.SubElement(sleeper,'objectChange',node=o.get('node'))
    for key,val in o.attrib.items():
        if key.endswith('Inactive'):hide.set(key[:-len('Inactive')]+'Active',val)
roofs.remove(globetrotter);sleeper.set('saveId','2')
v.remove(v.find('configurationSets'))
# maxMass 35100 was set by hand in the 1.6.0.0 XML after the build; kept here so rebuilds don't drop it (Claude, 2026-12-12).
v.find('base/components').set('maxMass','35100')
ET.indent(v);ET.ElementTree(v).write(R/'dumpTruck.xml',encoding='utf-8',xml_declaration=True)
(OUT/'expanded_scene.xml').write_text(ET.tostring(expanded,encoding='unicode'))
(OUT/'vehicle_manifest.json').write_text(json.dumps({'mappings':len(maps),'animations':{a.get('name'):len(a) for a in anims if a.get('name','').startswith('dump')},'fill_unit_bulk_index':4,'prices':[175000,181000]},indent=2))
print('DUMP_VEHICLE_READY',len(maps),'mappings; Small/Large; original cab palette/options retained')
