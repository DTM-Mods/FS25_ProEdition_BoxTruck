"""Store, palette, size coordination and configuration-derived guard regressions."""
import copy,hashlib,json,math,sys
from collections import defaultdict
from pathlib import Path
import lupa.lua51 as lupa
from harness import check,dds,path,read,run_tests,xml
R=Path(path());V=xml('dumpTruck.xml');F=xml('flatbedTruck.xml');M=xml('modDesc.xml')
def canon(n):return (n.tag,tuple(sorted(n.attrib.items())),(n.text or '').strip(),tuple(canon(c) for c in n))
def test_store_and_sizes():
    check([e.get('xmlFilename') for e in M.findall('storeItems/storeItem')]==['boxTruck.xml','flatbedTruck.xml','dumpTruck.xml'],'DUMP-010 third store entry')
    check(V.findtext('storeData/category')=='PROEDITIONTRUCKS' and V.findtext('storeData/name')=='Dump Truck Pro Edition','DUMP-010 same category, distinct name')
    c=V.findall('fillUnit/fillUnitConfigurations/fillUnitConfiguration')
    check(len(c)==2 and [e.get('saveId') for e in c]==['small','large'],'DUMP-020 stable Small/Large choices')
    check(V.find('fillUnit/fillUnitConfigurations').get('title')=='$l10n_configuration_dumpSize','DUMP-020 Body size selector title')
    fuel=F.find('fillUnit/fillUnitConfigurations/fillUnitConfiguration/fillUnits')
    for i,e in enumerate(c,1):
        units=e.find('fillUnits')
        check([canon(n) for n in list(units)[:3]]==[canon(n) for n in fuel],'DUMP-050 fuel, DEF and air indices retained '+str(i))
        check(len(units)==4 and units[3].get('fillTypeCategories')=='BULK' and int(units[3].get('capacity'))==[25000,50000][i-1],'DUMP-050 cargo capacity/index '+str(i))
        check({n.get('name'):n.get('index') for n in e.findall('dependentConfiguration')}=={'fillVolume':str(i),'dischargeable':str(i)},'DUMP-020 coordinated cargo configs '+str(i))
        states={n.get('node'):n.get('visibilityActive') for n in e.findall('objectChange') if n.get('node') in ['dump_std','dump_high']}
        check(states=={'dump_std':'true' if i==1 else 'false','dump_high':'false' if i==1 else 'true'},'DUMP-020 exactly one size visible '+str(i))
    check(dds('store_dumpTruck.dds')[:4]==(512,512,0,b'DXT5'),'DUMP-010 store image format')
def test_options_and_palette():
    for tag in ['motorized','configurationSets','designConfigurations','design2Configurations','design3Configurations','design4Configurations','design5Configurations','design6Configurations','design7Configurations','baseColorConfigurations','designColorConfigurations','designColor2Configurations','rimColorConfigurations']:
        check(canon(V.find(tag))==canon(F.find(tag)),'DUMP-040 original truck option '+tag)
    source=F.find('baseColorConfigurations');bucket=V.find('designColor3Configurations')
    old=[{k:v for k,v in e.attrib.items() if k!='isDefault'} for e in source if e.tag!='material']
    new=[{k:v for k,v in e.attrib.items() if k!='isDefault'} for e in bucket if e.tag!='material']
    check(old==new and bucket.get('useDefaultColors')==source.get('useDefaultColors'),'DUMP-090 exact existing paint palette')
    check(bucket.get('defaultColorMaterialTemplateName')==source.get('defaultColorMaterialTemplateName'),'DUMP-090 same finish palette')
    check([e.get('materialSlotName') for e in bucket.findall('material')]==['dumpBucket_color_mat'],'DUMP-090 one whole-bucket paint slot')
    check(bucket.get('title')=='$l10n_configuration_dumpBucketColor','DUMP-090 one Bucket color control')
def test_mappings_and_animations():
    tags={'TransformGroup','ReferenceNode','Shape','Camera','Light'};scene=xml('source/dump_runtime/expanded_scene.xml')
    maps={e.get('id'):e.get('node') for e in V.find('i3dMappings')}
    def resolve(p):
        c,t=p.split('>');n=list(scene)[int(c)]
        for s in t.split('|'):
            if s:n=[e for e in n if e.tag in tags][int(s)]
        return n
    for alias,p in maps.items():check(resolve(p) is not None,'DUMP-070 mapping '+alias)
    for mode,angle in [('Back',-50),('Left',-45),('Right',45)]:
        a=next(a for a in V.findall('animations/animation') if a.get('name')=='dumpTip'+mode)
        groups=defaultdict(list)
        for e in a:groups[e.get('node')].append(e)
        check(not any('fixedUpper' in n for n in groups),'DUMP-030 upper sides are never door-animation parts '+mode)
        for name,parts in groups.items():
            for x,y in zip(parts,parts[1:]):
                check(x.get('endRot')==y.get('startRot') and x.get('endTrans')==y.get('startTrans'),'DUMP-060 continuous '+mode+'/'+name)
        root=groups['dump_high'][-1];values=[float(x) for x in root.get('endRot').split()]
        check(abs(values[0 if mode=='Back' else 2]-angle)<1e-7,'DUMP-060 tip endpoint '+mode)
    for spec in V.findall('dischargeable/dischargeableConfigurations/dischargeableConfiguration'):
        check(len(spec)==3 and all(e.get('fillUnitIndex')=='4' for e in spec),'DUMP-050 only bulk cargo discharges')
    before=json.loads(read('source/dump_runtime/original_vehicle_hashes.json'))
    # Text files are compared with line endings ignored: git checks them out LF on CI and CRLF on Windows.
    def content(name):
        b=(R/name).read_bytes()
        return b if name.endswith('.shapes') else b.replace(b'\r\n',b'\n')
    for name,digest in before.items():check(hashlib.sha256(content(name)).hexdigest()==digest,'DUMP-010 protected original '+name)
def test_guard_and_size_script():
    lua=lupa.LuaRuntime(unpack_returned_tuples=True)
    lua.execute('VIS={}; SCALE={}; function setVisibility(n,v) VIS[n]=v end; function setScale(n,x,y,z) SCALE[n]=y end')
    lua.execute(read('scripts/DumpTruckBody.lua'))
    for size in [1,2]:
        lua.execute('V={configurations={fillUnit='+str(size)+', fillVolume=9,dischargeable=9}}; DumpTruckBody.onPreLoad(V)')
        check(lua.eval('V.configurations.fillVolume')==size and lua.eval('V.configurations.dischargeable')==size,'DUMP-020 saved cargo config coordination '+str(size))
    for roof,aero,rack,want in [(2,1,1,False),(1,1,1,True),(2,3,1,True),(2,1,2,True)]:
        lua.execute('V={configurations={design=%d,design2=%d,design4=%d},i3dMappings={dumpGuardNormal_std={nodeId=11},dumpGuardRaised_std=12,dumpGuardNormal_high=21,dumpGuardRaised_high={nodeId=22},dumpColFront_std=31,dumpColFront_high=32}}; DumpTruckBody.onPostLoad(V)'%(roof,aero,rack))
        check(lua.eval('VIS[12]')==want and lua.eval('VIS[22]')==want and lua.eval('VIS[11]')==not_bool(want),'DUMP-040 guard clearance selection '+str((roof,aero,rack)))
def test_fliegl_effects():
    donor=xml('assets/dumpTruck/aswUnloading.i3d')
    check([(e.get('name'),e.get('shapeId')) for e in donor.find('Scene').iter('Shape')]==[('grainNorm','1'),('smokeNorm','2'),('particleEmitter','3')],'DUMP-100 Fliegl grain, dust and emitter meshes (re-saved with only these three)')
    check((R/'assets/dumpTruck/aswUnloading.i3d.shapes').is_file() and (R/'assets/dumpTruck/aswUnloading.i3d.shapes').stat().st_size<200000,'DUMP-100 effect meshes are local and shipped, not a copy of the whole 5 MB Fliegl model')
    for variant,c in zip(['std','high'],V.findall('dischargeable/dischargeableConfigurations/dischargeableConfiguration')):
        for mode,dn in zip(['Back','Left','Right'],list(c)):
            fx=dn.find('effects');tip=fx.find('effectNode')
            check(tip.get('effectClass')=='TipEffect','DUMP-100 native TipEffect '+variant+mode)
            leaf=[n for n in fx.iter('effectNode') if n.get('materialType')]
            check([e.get('materialType') for e in leaf]==['unloadingParticle','unloading','unloadingSmoke'],'DUMP-100 three Fliegl effect types '+variant+mode)
            check(leaf[0].get('effectClass')=='ParticleEffect' and leaf[1].get('fadeTime')=='0.5' and leaf[1].get('extraDistance')=='0.3' and leaf[2].get('fadeTime')=='0.5','DUMP-100 original donor effect parameters '+variant+mode)
            check(leaf[1].get('extraDistanceNode')==dn.get('node'),'DUMP-100 stream targets the matching outlet '+variant+mode)
def not_bool(v):return not v
if __name__=='__main__':sys.exit(run_tests(globals(),'test_dump'))
