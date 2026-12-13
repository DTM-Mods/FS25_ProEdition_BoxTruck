"""Ram and U-joint poses for the Dump Truck (DUMP-160). One source for the animation builder (build_vehicle.py),
the rest pose in the body model (export_runtime_body.py) and the Blender previews. Pure Python, no mathutils.
Game/i3d coordinates in the dumpBody frame: x left, y up, z forward. GIANTS Euler order: X first, then Y, then Z
(R = Rz * Ry * Rx)."""
import math

P0=(0.0,1.15,0.6)         # bottom pivot: chassis left-right pin
HINGE=(0.0,1.4,-4.4)      # rear tipping hinge = dump_<v> origin
TOP=(0.0,-0.10,4.0)       # top pivot in body-local coordinates (bucket left-right pin)
FORK=0.08                 # pivot to ram end (barrel start / stage-5 end)
STAGE=0.85                # length of the barrel and of every stage
SIDE_HINGE_X=1.2

def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):l=math.sqrt(dot(a,a));return tuple(x/l for x in a)
def mv(R,v):return tuple(sum(R[i][j]*v[j] for j in range(3)) for i in range(3))
def rx(a):c,s=math.cos(a),math.sin(a);return ((1,0,0),(0,c,-s),(0,s,c))
def rz(a):c,s=math.cos(a),math.sin(a);return ((c,-s,0),(s,c,0),(0,0,1))
def cols(X,Y,Z):return tuple((X[i],Y[i],Z[i]) for i in range(3))
def euler(R):
    """degrees (x,y,z) for R = Rz Ry Rx"""
    b=math.asin(max(-1.0,min(1.0,-R[2][0])))
    return (math.degrees(math.atan2(R[2][1],R[2][2])),math.degrees(b),math.degrees(math.atan2(R[1][0],R[0][0])))

def body(mode,t):
    """mode Back/Left/Right, t 0..1 -> (position, rotation matrix, euler degrees) of dump_<v>"""
    if mode=='Back':
        a=math.radians(50*t);return HINGE,rx(-a),(-math.degrees(a),0.0,0.0)
    a=math.radians(45*t);px=SIDE_HINGE_X if mode=='Left' else -SIDE_HINGE_X;phi=-a if mode=='Left' else a
    return (px-px*math.cos(phi),HINGE[1]-px*math.sin(phi),HINGE[2]),rz(phi),(0.0,0.0,math.degrees(phi))

def ram(mode,t):
    """node -> (translation, rotation matrix) for the ram, its stages and both crosses"""
    pos,R,_=body(mode,t)
    top=add(pos,mv(R,TOP));d=sub(top,P0);L=math.sqrt(dot(d,d));u=norm(d)
    X=(1.0,0.0,0.0);B=norm(cross(X,u))              # bottom: chassis pin X, ram pin B
    BX=mv(R,X);C=norm(cross(BX,u))                   # top: bucket pin (body X), stage-5 pin C
    run=L-2*FORK-STAGE
    out={'ramBarrel':(add(P0,mul(u,FORK)),cols(B,cross(u,B),u))}
    for i in range(1,5):out['ramStage%d'%i]=(add(P0,mul(u,FORK+i*run/5)),cols(B,cross(u,B),u))
    out['ramStage5']=(add(P0,mul(u,FORK+run)),cols(C,cross(u,C),u))
    out['ramCrossBottom']=(P0,cols(X,B,cross(X,B)))
    out['ramCrossTop']=(top,cols(BX,C,cross(BX,C)))
    return out

def unwrap(prev,cur):
    """keep Euler angles continuous between keyframes"""
    return tuple(c+360*round((p-c)/360) for p,c in zip(prev,cur))
