"""v13 (Claude, 2026-12-12): small bucket taper ends at the 2nd top hinge counted LEFT TO RIGHT in the side view
(front first): z -0.62. v12 (-2.57) was the 3rd. Large body unchanged from v11."""
"""Large bucket: fixed upper sides, lower discharge doors hinged at the marked split."""
from pathlib import Path
previous=Path(__file__).resolve().parent.parent/'dump_v8_both_shields/build_v8.py'
text=previous.read_text().replace('cheekRear=cheekFront-(cheekTop-cheekBottom)','cheekRear=-0.62')
split=r'''
# High bucket ONLY. User's marked horizontal line: lower ~43% swings open.
SPLIT=2.65
HIGH_TOP=4.10
root=bpy.data.objects['dump_high']
def remove_children(parent):
    for child in list(parent.children):
        remove_children(child)
        bpy.data.objects.remove(child,do_unlink=True)
for s,nm in [(1,'L'),(-1,'R')]:
    wall=bpy.data.objects['wall'+nm+'_high']
    remove_children(wall)
    # Remove the former roof-height hinge hardware from the fixed body.
    for ob in list(bpy.data.objects):
        if ob.name.endswith('_high') and any(ob.name.startswith(p+nm) for p in ['hingeArm_','hingePin_','hingeCap_']):
            bpy.data.objects.remove(ob,do_unlink=True)
    bpy.context.view_layer.update()
    mw=wall.matrix_world.copy();mw.translation=g(s*1.31,SPLIT,(FRONT+REAR)/2);wall.matrix_world=mw
    upper=empty('fixedUpper'+nm+'_high',(s*1.275,SPLIT,(FRONT+REAR)/2),root)
    z0,z1=REAR+.09,FRONT-.06
    # Independent fixed upper structure, attached to front/rear posts.
    box('upperPlate'+nm+'_high',upper,*sorted([s*HALF_IN,s*(HALF_IN+.02)]),SPLIT+.012,HIGH_TOP,z0,z1)
    for y0,y1,label in [(HIGH_TOP-.09,HIGH_TOP,'Top'),(SPLIT+.012,SPLIT+.105,'Bottom')]:
        box('upperRail'+label+nm+'_high',upper,*sorted([s*HALF_IN,s*HALF_OUT]),y0,y1,z0,z1)
    for i in range(7):
        z=REAR+.29+i*(5.43/6)
        pressed('upperPressed_%s%d_high'%(nm,i),upper,s,SPLIT+.105,HIGH_TOP-.105,z,z)
    # Lower door ends below the hinge seam and carries only its own ribs/catches.
    box('lowerDoorPlate'+nm+'_high',wall,*sorted([s*HALF_IN,s*(HALF_IN+.02)]),FLOOR,SPLIT-.012,z0,z1)
    for y0,y1,label in [(SPLIT-.105,SPLIT-.012,'Top'),(FLOOR,FLOOR+.09,'Bottom')]:
        box('lowerDoorRail'+label+nm+'_high',wall,*sorted([s*HALF_IN,s*HALF_OUT]),y0,y1,z0,z1)
    for i in range(7):
        z=REAR+.29+i*(5.43/6)
        pressed('lowerPressed_%s%d_high'%(nm,i),wall,s,FLOOR+.105,SPLIT-.105,z,z)
    # Four visible hinges on the marked line; upper bracket fixed, barrels on door.
    for i,z in enumerate([REAR+.22,-2.57,-.62,FRONT-.20]):
        x=s*1.31
        box('midHingeBracket_%s%d_high'%(nm,i),upper,*sorted([s*1.245,s*1.345]),SPLIT-.005,SPLIT+.17,z-.062,z+.062,DARK)
        rod('midHingePin_%s%d_high'%(nm,i),upper,(x,SPLIT,z-.13),(x,SPLIT,z+.13),.018,GALV,24)
        rod('midHingeFixedKnuckle_%s%d_high'%(nm,i),upper,(x,SPLIT,z-.025),(x,SPLIT,z+.025),.034,DARK,24)
        for j in [-1,1]:
            rod('midHingeDoorKnuckle_%s%d_%s_high'%(nm,i,j),wall,(x,SPLIT,z+j*.060-.025),(x,SPLIT,z+j*.060+.025),.032,PAINT,24)
        rod('midHingeCap_%s%d_high'%(nm,i),upper,(x,SPLIT,z+.13),(x,SPLIT,z+.145),.027,GALV,6)
        box('midHingeDoorLeaf_%s%d_high'%(nm,i),wall,*sorted([s*1.26,s*1.325]),SPLIT-.16,SPLIT-.015,z-.05,z+.05)
    for i,z in enumerate([REAR+.30,-1.55,FRONT-.28]):
        box('latchTongue_%s%d_high'%(nm,i),wall,*sorted([s*1.255,s*1.30]),FLOOR+.02,FLOOR+.15,z-.028,z+.028)
'''
text=text.replace('v7=v7.replace(', 'small += '+repr(split)+'\nv7=v7.replace(',1)
exec(compile(text,str(previous),'exec'),globals())
