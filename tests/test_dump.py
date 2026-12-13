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
    check(len(c)==2 and [e.get('saveId') for e in c]==['small','large'],'DUMP-210 stable Small/Large choices')
    check(V.find('fillUnit/fillUnitConfigurations').get('title')=='$l10n_configuration_dumpSize','DUMP-210 Capacity selector title')
    t=M.find(".//text[@name='configuration_dumpSize']");check(t is not None and t.findtext('en')=='Capacity' and t.findtext('de')=='Kapazität','DUMP-210 the selector reads Capacity / Kapazität')
    fuel=F.find('fillUnit/fillUnitConfigurations/fillUnitConfiguration/fillUnits')
    for i,e in enumerate(c,1):
        units=e.find('fillUnits')
        check([canon(n) for n in list(units)[:3]]==[canon(n) for n in fuel],'DUMP-050 fuel, DEF and air indices retained '+str(i))
        check(len(units)==4 and units[3].get('fillTypeCategories')=='BULK' and int(units[3].get('capacity'))==[25000,50000][i-1],'DUMP-050 cargo capacity/index '+str(i))
        check({n.get('name'):n.get('index') for n in e.findall('dependentConfiguration')}=={'fillVolume':str(i),'dischargeable':str(i)},'DUMP-210 coordinated cargo configs '+str(i))
        states={n.get('node'):n.get('visibilityActive') for n in e.findall('objectChange') if n.get('node') in ['dump_std','dump_high']}
        check(states=={'dump_std':'true' if i==1 else 'false','dump_high':'false' if i==1 else 'true'},'DUMP-210 exactly one size visible '+str(i))
        check(e.get('price')==['0','15000'][i-1],'DUMP-130 Small included, Large adds 15,000 '+str(i))
    check(dds('store_dumpTruck.dds')[:4]==(512,512,0,b'DXT5'),'DUMP-010 store image format')
def test_options_and_palette():
    roofs=V.find('designConfigurations')
    check(len(roofs)==1 and roofs[0].get('saveId')=='2' and roofs[0].get('isDefault')=='true' and V.find('configurationSets') is None,
          'DUMP-110 Sleeper roof only (no Globetrotter XL, no roof presets); saveId 2 keeps saved trucks')
    hidden={o.get('node') for o in roofs[0].findall('objectChange') if o.get('visibilityActive')=='false' or o.get('compoundChildActive')=='false'}
    check(hidden=={o.get('node') for o in F.find('designConfigurations')[0].findall('objectChange')},'DUMP-110 the Sleeper hides every Globetrotter XL part')
    for tag in ['motorized','design2Configurations','design3Configurations','design4Configurations','design5Configurations','design6Configurations','design7Configurations','baseColorConfigurations','designColorConfigurations','designColor2Configurations','rimColorConfigurations']:
        check(canon(V.find(tag))==canon(F.find(tag)),'DUMP-110 original truck option '+tag)
    source=F.find('baseColorConfigurations');bucket=V.find('designColor3Configurations')
    old=[{k:v for k,v in e.attrib.items() if k!='isDefault'} for e in source if e.tag!='material']
    new=[{k:v for k,v in e.attrib.items() if k!='isDefault'} for e in bucket if e.tag!='material']
    check(old==new[:-1] and bucket.get('useDefaultColors')==source.get('useDefaultColors'),'DUMP-190 exact existing paint palette first, in the same order (saved colors keep their index)')
    galv=[e for e in bucket if e.tag!='material'][-1]
    check(galv.attrib=={'materialTemplateName':'zincGalvanized','name':'$l10n_configuration_colorGalvanized','isDefault':'true'},'DUMP-190 Galvanized (zincGalvanized, no tint) is the last choice and the default')
    check([e.get('isDefault') for e in bucket if e.tag!='material'].count('true')==1,'DUMP-190 exactly one default bucket color')
    check(M.find(".//l10n/text[@name='configuration_colorGalvanized']") is not None,'DUMP-190 Galvanized name is translated')
    check(bucket.get('defaultColorMaterialTemplateName')==source.get('defaultColorMaterialTemplateName'),'DUMP-190 same finish palette')
    check([e.get('materialSlotName') for e in bucket.findall('material')]==['dumpBucket_color_mat'],'DUMP-190 one whole-bucket paint slot')
    check(bucket.get('title')=='$l10n_configuration_dumpBucketColor','DUMP-190 one Bucket color control')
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
        check(not any('fixedUpper' in n for n in groups),'DUMP-270 upper sides are never door-animation parts '+mode)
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
        check(lua.eval('V.configurations.fillVolume')==size and lua.eval('V.configurations.dischargeable')==size,'DUMP-210 saved cargo config coordination '+str(size))
    for roof,aero,rack,want in [(1,1,1,False),(1,2,1,False),(1,3,1,True),(1,1,2,True)]:
        lua.execute('V={configurations={design=%d,design2=%d,design4=%d},i3dMappings={dumpGuardNormal_std={nodeId=11},dumpGuardRaised_std=12,dumpGuardNormal_high=21,dumpGuardRaised_high={nodeId=22},dumpColFront_std=31,dumpColFront_high=32}}; DumpTruckBody.onPostLoad(V)'%(roof,aero,rack))
        check(lua.eval('VIS[12]')==want and lua.eval('VIS[22]')==want and lua.eval('VIS[11]')==not_bool(want),'DUMP-110 guard clearance selection '+str((roof,aero,rack)))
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
def test_fillable_root():
    # 2026-12-12: in game nothing could fill the truck; log "Missing collision group bit 30 (FILLABLE)".
    body=xml('assets/dumpTruck/body.i3d')
    for v in ['std','high']:
        n=next((e for e in body.iter() if e.get('name')=='dumpExactFill_'+v),None)
        check(n is not None and n.tag=='Shape' and int(n.get('collisionFilterGroup','0'),16)&(1<<30)!=0
              and n.get('collisionFilterMask')=='0x20000000' and n.get('kinematic')=='true' and n.get('compound')=='true',
              'DUMP-120 exact fill root %s is a kinematic collision with the FILLABLE bit (30), like base-game trailers'%v)
def test_small_taper():
    # 2026-12-12: user wanted the Small taper to end at the 2nd top hinge (left to right), not the rear.
    m=json.loads((R/'source/dump_runtime/body_manifest.json').read_text())
    check(m.get('smallTaperFrom')=='v13','DUMP-140 Small body keeps the reviewed v13 taper')
    check(abs(m.get('smallTaperRearZ',0)+0.62)<0.02,'DUMP-140 Small taper ends at z -0.62 (2nd hinge), measured %s'%m.get('smallTaperRearZ'))
def test_discharge_rate():
    nodes=list(V.iter('dischargeNode'))
    check(len(nodes)==6 and all(n.get('emptySpeed')=='2100' for n in nodes),'DUMP-150 all six discharge nodes empty at 2,100 L/s (1,400 + 50%)')
def rmat(rot):
    a,b,c=(math.radians(float(x)) for x in rot.split())
    ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c)
    # GIANTS order: X first, then Y, then Z (R = Rz Ry Rx)
    return [[cc*cb,cc*sb*sa-sc*ca,cc*sb*ca+sc*sa],[sc*cb,sc*sb*sa+cc*ca,sc*sb*ca-cc*sa],[-sb,cb*sa,cb*ca]]
def mv(R,v):return [sum(R[i][j]*v[j] for j in range(3)) for i in range(3)]
def vsub(a,b):return [x-y for x,y in zip(a,b)]
def vlen(a):return math.sqrt(sum(x*x for x in a))
def vec(t):return [float(x) for x in t.split()]
def test_ram_ujoints():
    P0=[0,1.15,.6];FORK=.08
    nodes=['dump_std','ramBarrel','ramStage1','ramStage4','ramStage5','ramCrossBottom','ramCrossTop']
    for anim in ['dumpTipBack','dumpTipLeft','dumpTipRight']:
        a=next(e for e in V.iter('animation') if e.get('name')==anim)
        parts=defaultdict(list)
        for p in a.findall('part'):parts[p.get('node')].append(p)
        check(all(n in parts for n in nodes),'DUMP-160 %s moves both crosses with the ram'%anim)
        if not all(n in parts for n in nodes):continue
        keys=len(parts['dump_std'])
        worst=[0,0]
        for k in range(keys+1):
            st={}
            for n in nodes:
                p=parts[n][min(k,keys-1)];end=k==keys
                st[n]=(vec(p.get('endTrans' if end else 'startTrans')),rmat(p.get('endRot' if end else 'startRot')))
            bp,bR=st['dump_std'];top=[x+y for x,y in zip(bp,mv(bR,[0,-.10,4]))]
            d=vsub(top,P0);u=[x/vlen(d) for x in d]
            def off(x,y):worst[0]=max(worst[0],vlen(vsub(x,y)))
            def ang(x,y):worst[1]=max(worst[1],math.degrees(math.acos(max(-1,min(1,abs(sum(i*j for i,j in zip(x,y))))))))
            bpos,bRot=st['ramBarrel'];off(bpos,[P0[i]+FORK*u[i] for i in range(3)]);ang(mv(bRot,[0,0,1]),u)
            for s in ['ramStage1','ramStage4']:
                sp,sR=st[s];ang(mv(sR,[0,0,1]),u);t=sum((sp[i]-P0[i])*u[i] for i in range(3));off(sp,[P0[i]+t*u[i] for i in range(3)])
            sp,sR=st['ramStage5'];ang(mv(sR,[0,0,1]),u);off([sp[i]+mv(sR,[0,0,.85])[i]+FORK*u[i] for i in range(3)],top)
            cp,cR=st['ramCrossBottom'];off(cp,P0);ang(mv(cR,[1,0,0]),[1,0,0]);ang(mv(cR,[0,1,0]),mv(bRot,[1,0,0]))
            tp,tR=st['ramCrossTop'];off(tp,top);ang(mv(tR,[1,0,0]),mv(bR,[1,0,0]));ang(mv(tR,[0,1,0]),mv(sR,[1,0,0]))
        check(worst[0]<.001 and worst[1]<.5,'DUMP-160 %s: ram ends, crosses and pins line up in every keyframe (worst %.4f m, %.2f deg)'%(anim,worst[0],worst[1]))
    body=xml('assets/dumpTruck/body.i3d');names={e.get('name') for e in body.iter()}
    check({'ramCrossBottom','ramCrossTop','ramForkBottom','ramForkTop','ramPinBottom','ramClevisTop_std','ramClevisTop_high'}<=names,'DUMP-160 joint parts are in the body model')
    back=next(e for e in V.iter('animation') if e.get('name')=='dumpTipBack')
    for n in ['ramBarrel','ramStage5','ramCrossBottom','ramCrossTop']:
        node=next(e for e in body.iter() if e.get('name')==n);first=next(p for p in back.findall('part') if p.get('node')==n)
        check(vlen(vsub(vec(node.get('translation','0 0 0')),vec(first.get('startTrans'))))<.001 and
              max(abs(x-y) for r1,r2 in zip(rmat(node.get('rotation','0 0 0')),rmat(first.get('startRot'))) for x,y in zip(r1,r2))<.01,
              'DUMP-160 %s rest pose in the model matches the animations'%n)
def test_gate_and_shading():
    m=json.loads((R/'source/dump_runtime/body_manifest.json').read_text())
    check(abs(m.get('largeGateHalfWidth',0)-1.285)<.003,'DUMP-170 Large tailgate edge flush with the corner posts (%s)'%m.get('largeGateHalfWidth'))
    check(abs(m.get('largeSideRearZ',0)+4.47)<.003,'DUMP-170 Large side plates reach the corner posts (%s)'%m.get('largeSideRearZ'))
    ao=m.get('bucketAO',{})
    check(ao.get('mean',0)>=.6 and ao.get('blackShare',1)<=.02,'DUMP-180 bucket shading: no unbaked black (%s)'%ao)
def test_chrome_rods():
    body=xml('assets/dumpTruck/body.i3d');files={f.get('fileId'):f.get('filename') for f in body.find('Files')}
    mats={m.get('materialId'):m for m in body.find('Materials')}
    for i in range(1,6):
        s=next(e for e in body.iter('Shape') if e.get('name')=='ramStage%d'%i);m=mats.get(s.get('materialIds'))
        maps={c.get('name'):files.get(c.get('fileId')) for c in m.findall('Custommap')} if m is not None else {}
        check(maps=={'detailDiffuse':'$data/shared/detailLibrary/metallic/clear_diffuse.png','detailNormal':'$data/shared/detailLibrary/flat_normal.png','detailSpecular':'$data/shared/detailLibrary/metallic/clear_specular.png'}
              and files.get(m.find('Normalmap').get('fileId'))=='$data/shared/default_normal.png' and files.get(m.find('Glossmap').get('fileId'))=='$data/shared/default_vmask.png'
              and m.find("CustomParameter[@name='colorScale']").get('value')=='1 1 1','DUMP-200 ram stage %d is polished chrome (base-game chrome maps, default normal and vmask)'%i)
    s=next(e for e in body.iter('Shape') if e.get('name')=='ramBarrel')
    check(mats[s.get('materialIds')].get('name')=='steelDark','DUMP-200 the barrel stays dark painted')
def test_decals():
    body=xml('assets/dumpTruck/body.i3d');files={f.get('fileId'):f.get('filename') for f in body.find('Files')}
    mats={m.get('materialId'):m for m in body.find('Materials')}
    parents={}
    def walk(n,p):
        for c in n:
            if c.tag in('Shape','TransformGroup'):parents[c.get('name')]=p;walk(c,c.get('name'))
    walk(body.find('Scene'),None)
    shapes={e.get('name'):e for e in body.iter('Shape') if e.get('name','').startswith('dumpDecals_')}
    want={'dumpDecals_%s_%s'%(part,size):'%s_%s'%(part,size) for part in ('wallL','wallR','gate') for size in ('std','high')}
    check(set(shapes)==set(want),'DUMP-240 one decal shape per side wall and tailgate of both sizes (%s)'%sorted(shapes))
    for name,parent in want.items():
        s=shapes.get(name)
        if s is None:continue
        check(parents.get(name)==parent,'DUMP-240 %s sits under %s and moves with it'%(name,parent))
        check(s.get('decalLayer')=='1' and s.get('castsShadows')!='true','DUMP-240 %s is decal layer 1 without shadows'%name)
        m=mats.get(s.get('materialIds'))
        ok=m is not None and m.get('alphaBlending')=='true' and m.get('customShaderVariation')=='vmaskUV2' \
            and files.get(m.get('customShaderId'))=='$data/shaders/vehicleShader.xml' \
            and m.find("CustomParameter[@name='alphaBlendingClipThreshold']") is not None \
            and m.find("CustomParameter[@name='alphaBlendingClipThreshold']").get('value')=='1' \
            and files.get(m.find('Texture').get('fileId'))=='dumpDecals_diffuse.dds'
        check(ok,'DUMP-240 %s uses the alpha-blended vehicleShader decal material with dumpDecals_diffuse.dds'%name)
    w,h,mips,fourcc,_=dds('assets/dumpTruck/dumpDecals_diffuse.dds')
    check((w,h,fourcc)==(2048,2048,b'DXT5') and mips>1,'DUMP-240 decal sheet 2048x2048 BC3 with mipmaps (%s)'%((w,h,mips,fourcc),))
    m=json.loads((R/'source/dump_runtime/body_manifest.json').read_text()).get('decals',{})
    per=m.get('perPart',{})
    for size in ('std','high'):
        for side in ('L','R'):
            # 4 labels + 3 pinch + 3 grease + tape, plus the data plate on the left
            check(per.get('wall%s_%s'%(side,size),{}).get('labels')==(11 if side=='L' else 10),'DUMP-240 wall%s_%s labels (%s)'%(side,size,per.get('wall%s_%s'%(side,size))))
            check(per.get('wall%s_%s'%(side,size),{}).get('tapeM',0)>=5.7,'DUMP-240 wall%s_%s tape runs the whole bottom rail'%(side,size))
        check(per.get('gate_%s'%size,{}).get('labels')==2 and per.get('gate_%s'%size,{}).get('tapeM',0)>(4.2 if size=='std' else 6.6),'DUMP-240 gate_%s lettering, notice and tape (%s)'%(size,per.get('gate_%s'%size)))
    check(m.get('maxGap',1)<=0.006,'DUMP-240 every decal corner within 6 mm of its panel (%s)'%m.get('maxGap'))
def test_serials():
    body=xml('assets/dumpTruck/body.i3d')
    parents={}
    def walk(n,p):
        for c in n:
            if c.tag in('Shape','TransformGroup'):parents[c.get('name')]=p;walk(c,c.get('name'))
    walk(body.find('Scene'),None)
    shapes={e.get('name'):e for e in body.iter('Shape') if e.get('name','').startswith('dumpSerial')}
    for size in ('std','high'):
        names=['dumpSerial%d_%s'%(i,size) for i in range(1,11)]
        check(all(n in shapes for n in names),'DUMP-250 ten serial stickers on the %s plate'%size)
        check(all(parents.get(n)=='wallL_'+size for n in names if n in shapes),'DUMP-250 the %s serial stickers sit on the left wall with the plate'%size)
        vis=[shapes[n].get('visibility')!='false' for n in names if n in shapes]
        check(vis.count(True)==1,'DUMP-250 exactly one %s serial visible by default (%s)'%(size,vis))
        check(all(shapes[n].get('decalLayer')=='2' and shapes[n].get('castsShadows')=='false' for n in names if n in shapes),'DUMP-250 %s serials are decals over the plate'%size)
    m=json.loads((R/'source/dump_runtime/body_manifest.json').read_text())
    ser=m.get('serials',[])
    check(len(ser)==10 and len(set(ser))==10,'DUMP-250 ten different serial numbers (%s)'%ser)
    check(all(m['decals']['perPart'].get('wallL_%s'%s_,{}).get('serials')==10 for s_ in ('std','high')),'DUMP-250 ten serial stickers placed per size')
    lua=lupa.LuaRuntime(unpack_returned_tuples=True)
    lua.execute("""
VIS={}; function setVisibility(n,v) VIS[n]=v end; function setScale() end
MAP={}; for i=1,10 do MAP['dumpSerial'..i..'_std']=100+i; MAP['dumpSerial'..i..'_high']={nodeId=200+i} end
function shown() local s,h={}, {} for i=1,10 do if VIS[100+i] then table.insert(s,i) end if VIS[200+i] then table.insert(h,i) end end return table.concat(s,','), table.concat(h,',') end
function newTruck() return {configurations={}, i3dMappings=MAP} end
function save(value) local x={} return {key='vehicles.vehicle(1)', xmlFile={getValue=function(self,k) x.k=k return value end}, seen=x} end
STREAM={}
function streamWriteUIntN(s,v,b) table.insert(s,{v,b}) end
function streamReadUIntN(s,b) s.pos=(s.pos or 0)+1 return s[s.pos][1] end
""")
    lua.execute("g_currentModName='FS25_BoxTruck_ProEdition'")
    lua.execute(read('scripts/DumpTruckBody.lua'))
    spec='spec_FS25_BoxTruck_ProEdition.dumpTruckBody'
    # a new truck: random, both plates show the same one
    seen=set()
    lua.execute('math.randomseed(42)')
    for k in range(60):
        lua.execute('VIS={}; V=newTruck(); DumpTruckBody.onPostLoad(V, nil)')
        s_,h_=lua.eval('shown()')
        v=lua.eval('V["%s"].serial'%spec)
        seen.add(v)
        if not(s_==h_==str(v)):check(False,'DUMP-250 new truck shows one serial on both plates (%s/%s/%s)'%(s_,h_,v));break
    else:check(True,'DUMP-250 new truck shows one serial on both plates')
    check(seen<=set(range(1,11)) and len(seen)>=6,'DUMP-250 new trucks get random serials 1-10 (%s)'%sorted(seen))
    # a saved truck keeps its serial; the key is the spec's savegame key
    lua.execute('VIS={}; V=newTruck(); SG=save(7); DumpTruckBody.onPostLoad(V, SG)')
    check(lua.eval('shown()')==('7','7') and lua.eval('SG.seen.k')=='vehicles.vehicle(1).FS25_BoxTruck_ProEdition.dumpTruckBody#serial','DUMP-250 a saved truck keeps its serial (%s, %s)'%(lua.eval('shown()'),lua.eval('SG.seen.k')))
    # owned before this version (no value) or a bad value: random, then saved
    for bad in ('nil','0','11','3.5'):
        lua.execute('math.randomseed(5); VIS={}; V=newTruck(); DumpTruckBody.onPostLoad(V, save(%s))'%bad)
        v=lua.eval('V["%s"].serial'%spec)
        check(v in range(1,11) and lua.eval('shown()')==(str(v),str(v)),'DUMP-250 saved value %s: a random serial is picked (%s)'%(bad,v))
    lua.execute('OUT={}; XF={setValue=function(self,k,v) OUT[k]=v end}; DumpTruckBody.saveToXMLFile(V, XF, "K", {})')
    check(lua.eval('OUT["K#serial"]')==lua.eval('V["%s"].serial'%spec),'DUMP-250 the serial is saved with the truck')
    lua.execute('VIS={}; V=newTruck(); DumpTruckBody.onPostLoad(V, save(10)); S={}; DumpTruckBody.onWriteStream(V, S, nil)')
    check(lua.eval('S[1][1]')==9 and lua.eval('S[1][2]')==4,'DUMP-250 the server sends its serial in 4 bits')
    lua.execute('math.randomseed(1); VIS={}; C=newTruck(); DumpTruckBody.onPostLoad(C, nil); DumpTruckBody.onReadStream(C, S, nil)')
    check(lua.eval('C["%s"].serial'%spec)==10 and lua.eval('shown()')==('10','10'),'DUMP-250 a joining player shows the server serial (%s)'%(lua.eval('shown()'),))
def test_load_weight():
    lua=lupa.LuaRuntime(unpack_returned_tuples=True)
    lua.execute("""
g_currentModName='FS25_BoxTruck_ProEdition'
COM={[1]={0,0.8,1.55},[2]={0,0,0}}; SET={}
function getCenterOfMass(n) local c=COM[n] return c[1],c[2],c[3] end
function setCenterOfMass(n,x,y,z) COM[n]={x,y,z}; table.insert(SET,n) end
function setVisibility() end function setScale() end
FILL={[501]={0,1.565,-1.54},[502]={0,1.565,-1.54}}; TILT=0
function localToLocal(from,to,x,y,z)
    local c=math.cos(TILT) local s=math.sin(TILT) local p=FILL[from]
    return p[1]+x, p[2]+y*c-z*s, p[3]+y*s+z*c
end
MPL=0.0015
g_fillTypeManager={getFillTypeByIndex=function(self,i) return {massPerLiter=MPL} end}
FillType={UNKNOWN=0}
function newTruck(size,level,cap,server)
    local v={isServer=server, configurations={fillUnit=size}, i3dMappings={dumpFill_std=501,dumpFill_high=502},
        components={{node=1,defaultMass=4.264,mass=4.264},{node=2,defaultMass=1,mass=1}}}
    function v:getFillUnitFillLevel(i) return i==4 and level or 0.3 end
    function v:getFillUnitCapacity(i) return i==4 and cap or 1 end
    function v:getFillUnitFillType(i) return i==4 and (level>0 and 7 or 0) or 3 end
    function v:getAdditionalComponentMass(c) if c.node==1 then return level*MPL+0.6 end return 0 end
    return v
end
function super(v) for _,c in ipairs(v.components) do c.mass=c.defaultMass+v:getAdditionalComponentMass(c) end end
""")
    lua.execute(read('scripts/DumpTruckBody.lua'))
    def run(size,level,cap,server=True,tilt=0.0):
        lua.execute('COM={[1]={0,0.8,1.55},[2]={0,0,0}}; SET={}; TILT=%r; V=newTruck(%d,%r,%r,%s); DumpTruckBody.updateMass(V, super)'%(tilt,size,level,cap,'true' if server else 'false'))
        return [lua.eval('COM[1][%d]'%i) for i in (1,2,3)], lua.eval('#SET')
    import math as M
    com,n=run(1,0,25000)
    check(n<=1 and com==[0,0.8,1.55],'DUMP-260 empty: the XML center of mass (%s)'%com)
    for size,cap,H in ((1,25000,1.22),(2,50000,2.51)):
        for frac in (0.5,1.0):
            level=cap*frac;mc=level*0.0015;f=mc/(4.264+mc+0.6)
            want=[0,(1-f)*0.8+f*(1.565+frac*H/2),(1-f)*1.55+f*(-1.54)]
            com,n=run(size,level,cap)
            check(all(abs(a-b)<1e-6 for a,b in zip(com,want)),'DUMP-260 size %d %.0f%% full: load weight at the bucket (%s vs %s)'%(size,frac*100,[round(x,3) for x in com],[round(x,3) for x in want]))
    com,_=run(2,50000,50000)
    check(com[2]<-0.6,'DUMP-260 a full Large load puts the center of mass behind the first rear axle (z %.2f)'%com[2])
    com0,_=run(1,25000,25000);com1,_=run(1,25000,25000,tilt=M.radians(40))
    check(com1!=com0,'DUMP-260 the load center follows a tipped body')
    com,n=run(1,25000,25000,server=False)
    check(n==0 and com==[0,0.8,1.55],'DUMP-260 clients leave the center of mass alone')
    lua.execute('COM={[1]={0,0.8,1.55},[2]={0,0,0}}; V=newTruck(1,25000,25000,true); DumpTruckBody.updateMass(V, super); V.getFillUnitFillLevel=function(self,i) return 0 end; V.getAdditionalComponentMass=function(self,c) return 0 end; DumpTruckBody.updateMass(V, super)')
    check([lua.eval('COM[1][%d]'%i) for i in (1,2,3)]==[0,0.8,1.55],'DUMP-260 emptied again: back to the XML center of mass')
    check(lua.eval('COM[2][3]')==0,'DUMP-260 only the main component is changed')
def test_max_mass_and_tip_sides():
    check(V.find('base/components').get('maxMass')=='35100','DUMP-280 overall weight cap is 35,100 kg (empty + fuel/DEF + full Large silage)')
    sides=V.findall('trailer/trailerConfigurations/trailerConfiguration/trailer/tipSide')
    check(len(sides)==3 and all(s.find('manualTipToggle') is None for s in sides),'DUMP-290 no dump tipSide defines manualTipToggle')
if __name__=='__main__':sys.exit(run_tests(globals(),'test_dump'))
