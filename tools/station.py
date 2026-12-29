# Builds src/models/station.glb: the studio, the rack room and the mast on the home page.
# blender -b --python-exit-code 1 -P tools/station.py
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
random.seed(8)
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "models", "station.glb")
bpy.ops.wm.read_factory_settings(use_empty=True)
MATS = {}
def mat(name, rgb=(.5,.5,.5), rough=.5, metal=0., emit=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 1
    MATS[name] = m; return m
BLACK = mat("black", (.012,.013,.017), .42, .25); RUBBER = mat("rubber", (.01,.01,.012), .85); DARK = mat("dark", (.035,.04,.055), .38, .7)
SILVER = mat("silver", (.62,.65,.69), .28, 1.); NAVY = mat("navy", (.012,.027,.09), .4, .35); PANEL = mat("panel", (.42,.45,.5), .42, .55)
DESK = mat("desk", (.018,.02,.028), .33, .0); FELT_A = mat("felt_navy", (.01,.022,.075), .95); FELT_B = mat("felt_grey", (.06,.07,.1), .95); FELT_C = mat("felt_dark", (.02,.025,.04), .95)
WALL = mat("wall", (.012,.015,.026), .95); GRILLE = mat("grille", (.5,.52,.56), .35, 1.); GLASS = mat("glass", (.01,.012,.02), .08, .2)
RED = mat("led_red", (.3,.01,.01), .4, 0, (1,.05,.04)); GREEN = mat("led_green", (.01,.3,.08), .4, 0, (.1,1,.35)); AMBER = mat("led_amber", (.3,.15,.01), .4, 0, (1,.55,.08)); BLUE = mat("led_blue", (.02,.08,.3), .4, 0, (.25,.5,1)); WHITE = mat("led_white", (.4,.4,.4), .4, 0, (.85,.92,1))
STEEL = mat("steel", (.4,.43,.48), .45, .85); TRED = mat("tower_red", (.45,.03,.025), .55, .2); TWHITE = mat("tower_white", (.7,.72,.75), .55, .2); PALE = mat("pale", (.72,.74,.78), .5)

groups = {}
def add(bm, m, grp, M=None, smooth=True, name=None):
    me = bpy.data.meshes.new(name or grp); 
    if M is not None: bm.transform(M)
    bm.to_mesh(me); bm.free(); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(32))
    o = bpy.data.objects.new(name or grp, me); bpy.context.collection.objects.link(o)
    if not name: groups.setdefault((grp, m.name), []).append(o)
    return o
def T(x=0,y=0,z=0, rx=0,ry=0,rz=0):
    return Matrix.Translation((x,y,z)) @ Matrix.Rotation(rz,4,'Z') @ Matrix.Rotation(ry,4,'Y') @ Matrix.Rotation(rx,4,'X')
def box(sx,sy,sz, m, grp, M=None, bev=.004, seg=2, name=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((sx,sy,sz,1)))
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(sx,sy,sz)*.45), segments=seg, profile=.5, affect='EDGES')
    return add(bm, m, grp, M, name=name)
def cyl(r,h, m, grp, M=None, n=24, r2=None, bev=0., name=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bev:
        es = [e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=es, offset=bev, segments=2, profile=.5, affect='EDGES')
    return add(bm, m, grp, M, name=name)
def torus(R,r, m, grp, M=None, n=48, k=10):
    bm = bmesh.new(); vs=[[bm.verts.new(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b))) for b in [2*math.pi*j/k for j in range(k)]] for a in [2*math.pi*i/n for i in range(n)]]
    for i in range(n):
        for j in range(k): bm.faces.new((vs[i][j],vs[(i+1)%n][j],vs[(i+1)%n][(j+1)%k],vs[i][(j+1)%k]))
    return add(bm, m, grp, M)
def rod(a,b,r,m,grp,n=8):
    a,b=Vector(a),Vector(b); d=b-a
    return cyl(r,d.length,m,grp,Matrix.Translation((a+b)/2) @ d.to_track_quat('Z','Y').to_matrix().to_4x4(),n)
def tube(pts,r,m,grp,n=10,steps=48):
    # Catmull-Rom through pts
    P=[Vector(p) for p in pts]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; S=[]
    segs=len(P)-3
    for i in range(steps+1):
        u=i/steps*segs; k=min(int(u),segs-1); t=u-k; p0,p1,p2,p3=P[k:k+4]
        S.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    bm=bmesh.new(); rings=[]; up=Vector((0,0,1))
    for i,p in enumerate(S):
        d=(S[min(i+1,steps)]-S[max(i-1,0)]).normalized(); s=d.cross(up); s=s.normalized() if s.length>1e-3 else Vector((1,0,0)); v=s.cross(d)
        rings.append([bm.verts.new(p+r*(math.cos(a)*s+math.sin(a)*v)) for a in [2*math.pi*j/n for j in range(n)]])
    for i in range(steps):
        for j in range(n): bm.faces.new((rings[i][j],rings[i][(j+1)%n],rings[i+1][(j+1)%n],rings[i+1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return add(bm,m,grp)
def screen(w,h,name,M):
    bm=bmesh.new(); v=[bm.verts.new(c) for c in((-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0))]; f=bm.faces.new(v)
    uv=bm.loops.layers.uv.new("UVMap")
    for l,c in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[uv].uv=c
    return add(bm,mat(name,(0,0,0),.2,0,(1,1,1)),name,M,False,name=name)
FRONT = math.pi/2   # rotate a +Z facing plane to face -Y (the camera side)
def hexp(R,d,m,grp,M,bev=.012):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=6,radius1=R,radius2=R,depth=d,matrix=Matrix.Rotation(math.pi/6,4,'Z'))
    bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.verts[0].co.z>0 and e.verts[1].co.z>0],offset=bev,segments=3,profile=.5,affect='EDGES')
    return add(bm,m,grp,M)

# ---------------------------------------------------------------- studio
g="studio"
box(4.6,1.25,.06,DESK,g,T(.95,.08,-.03),.012,3)
box(4.6,.02,.05,SILVER,g,T(.95,-.555,-.03),.004)
box(14.8,.05,4.4,WALL,'room',T(2.9,1.46,1.4),0)
box(20,14,.04,mat('floor',(.008,.011,.022),.42,.1),'room',T(3.5,-2.4,-.77),0)
R=.2; dx=R*1.5+.012; dy=R*math.sqrt(3)+.014
for c in range(-7,22):
    for r in range(-1,8):
        x=-1.6+c*dx*1.0; z=.02+r*dy+(dy/2 if c%2 else 0)
        if x>4.6 or z>2.5: continue
        q=random.random(); m=FELT_A if q<.42 else FELT_B if q<.62 else FELT_C
        d=.05+random.choice((0,.03,.07))
        hexp(R*.985,d,m,g,T(x,1.42-d/2,z,FRONT))
# ON AIR lamp
lx,lz=.6,.94
box(.62,.09,.25,BLACK,g,T(lx,1.22,lz),.014,3)
screen(.57,.2,"screen_onair",T(lx,1.172,lz,FRONT))
rod((lx-.2,1.25,lz+.12),(lx-.2,1.25,lz+.3),.008,SILVER,g); rod((lx+.2,1.25,lz+.12),(lx+.2,1.25,lz+.3),.008,SILVER,g)
# microphone, tilted a little towards the speaker
g="mic"
MM=T(0,0,.43, math.radians(-14),0,math.radians(18))
def mm(x=0,y=0,z=0,rx=0,ry=0,rz=0): return MM @ T(x,y,z,rx,ry,rz)
cyl(.031,.105,BLACK,g,mm(0,0,-.055),48,bev=.004)
cyl(.0318,.006,SILVER,g,mm(0,0,.001),48,bev=.0015); cyl(.0318,.004,SILVER,g,mm(0,0,-.1),48,bev=.001)
cyl(.0325,.0022,SILVER,g,mm(0,0,-.03),48)
# grille: a capsule with UVs so the mesh pattern can be drawn on it
bm=bmesh.new(); uv=bm.loops.layers.uv.new("UVMap"); prof=[(.0305,.004),(.0312,.012)]+[(.0312,.012+.05*i/6) for i in range(1,7)]+[(.0312*math.cos(a),.062+.026*math.sin(a)) for a in [math.pi/2*i/10 for i in range(1,11)]]
N=48; rings=[[bm.verts.new((max(r,.0004)*math.cos(2*math.pi*i/N),max(r,.0004)*math.sin(2*math.pi*i/N),z)) for i in range(N)] for r,z in prof]
for j in range(len(prof)-1):
    for i in range(N):
        f=bm.faces.new((rings[j][i],rings[j][(i+1)%N],rings[j+1][(i+1)%N],rings[j+1][i]))
        for l,(a,b) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): l[uv].uv=(a/N*30,b*2.2)
add(bm,GRILLE,g,MM)
rod_=[(-.0313,.0),(.0313,.0)]
box(.004,.0655,.085,SILVER,g,mm(0,0,.045),.0015)
cyl(.0095,.003,SILVER,g,mm(0,-.0315,-.022,FRONT),24); 
# shock mount: two rings and elastic cords
for z in (-.018,-.082): torus(.058,.0032,BLACK,g,mm(0,0,z),64,10); torus(.0375,.0024,SILVER,g,mm(0,0,z*.8-.01),48,8)
for k in range(8):
    a=2*math.pi*k/8; b=a+.4
    p=MM@Vector((.058*math.cos(a),.058*math.sin(a),-.018 if k%2 else -.082)); q=MM@Vector((.0375*math.cos(b),.0375*math.sin(b),-.024 if k%2 else -.076))
    rod(p,q,.0014,RUBBER,g,6)
for a in (.6,2.2,3.8,5.3): rod(MM@Vector((.058*math.cos(a),.058*math.sin(a),-.018)),MM@Vector((.058*math.cos(a),.058*math.sin(a),-.082)),.0026,BLACK,g,8)
# pop filter
PF=mm(.012,-.105,.03,math.radians(90))
torus(.066,.0038,BLACK,g,PF,72,10)
bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,segments=64,radius=.064); add(bm,mat("popscreen",(.02,.02,.025),.9),g,PF)
tube([MM@Vector((.078,-.105,.03)),MM@Vector((.12,-.07,-.02)),MM@Vector((.11,.0,-.09)),MM@Vector((.058,.0,-.082))],.0034,BLACK,g)
# boom arm: three square profiles with round joints, like the studio's own
A=Vector((-.98,.44,0)); B=Vector((-.86,.42,.72)); Cc=Vector((-.12,.19,.80)); D=MM@Vector((0,.066,-.05))
cyl(.045,.02,BLACK,g,T(A.x,A.y,.01),40,bev=.004); cyl(.021,.16,SILVER,g,T(A.x,A.y,.09),32,bev=.002)
def bar(a,b,w,m):
    d=b-a; o=box(w,w*1.35,d.length,m,g,Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4(),.006,3)
bar(A+Vector((0,0,.14)),B,.027,SILVER); bar(B,Cc,.024,SILVER); rod(Cc,D+Vector((0,.01,.05)),.0075,SILVER,g,16)
for p in (A+Vector((0,0,.15)),B,Cc): cyl(.027,.05,BLACK,g,Matrix.Translation(p)@Matrix.Rotation(math.pi/2,4,'X'),36,bev=.004); cyl(.012,.054,SILVER,g,Matrix.Translation(p)@Matrix.Rotation(math.pi/2,4,'X'),24)
rod(D+Vector((0,.01,.06)),D,.011,BLACK,g,20)
tube([MM@Vector((0,0,-.108)),MM@Vector((0,.05,-.17)),Vector((-.06,.12,.55)),Vector((-.13,.2,.775)),Vector((-.5,.31,.735)),Vector((-.86,.41,.68)),Vector((-.95,.47,.3)),Vector((-.96,.5,.0))],.0042,RUBBER,g,8,90)
# headphones lying on the desk
g="studio"
HM=T(.42,-.3,.045,math.radians(82),0,math.radians(35))
bm=bmesh.new(); 
pts=[HM@Vector((.085*math.cos(a),.1*math.sin(a)+.03,0)) for a in [math.pi*i/8 for i in range(9)]]
tube(pts,.0085,BLACK,g,12,40)
for s in (-1,1):
    M=HM@T(s*.083,.0,0,0,math.pi/2,0); cyl(.042,.03,BLACK,g,M,40,bev=.006); torus(.031,.013,RUBBER,g,HM@T(s*.062,0,0,0,math.pi/2,0),40,12); cyl(.022,.034,SILVER,g,M,32,bev=.002)
# monitor with the playout screen
MO=T(2.35,.52,0,0,0,math.radians(-12))
box(.24,.17,.012,BLACK,g,MO@T(0,0,.006),.004); box(.05,.03,.2,SILVER,g,MO@T(0,.03,.1),.006); box(.66,.03,.4,BLACK,g,MO@T(0,0,.36),.01,3); screen(.63,.355,"screen_playout",MO@T(0,-.0165,.363,FRONT))
MO=T(-.62,.72,0,0,0,math.radians(20))
box(.22,.16,.012,BLACK,g,MO@T(0,0,.006),.004); box(.05,.03,.2,SILVER,g,MO@T(0,.03,.1),.006); box(.6,.03,.37,BLACK,g,MO@T(0,0,.33),.01,3); screen(.57,.325,"screen_wave",MO@T(0,-.0165,.332,FRONT))

# ---------------------------------------------------------------- console
g="console"
tilt=math.radians(9); K=T(1.32,-.12,.062,tilt)
def k(x=0,y=0,z=0,rx=0,ry=0,rz=0): return K@T(x,y,z,rx,ry,rz)
W=1.16; H=.56
box(W+.05,H+.05,.055,BLACK,g,k(0,0,-.03),.016,4); box(W,H,.012,PANEL,g,k(0,0,.0),.004,2)
n=12; pw=.078; x0=-W/2+.052
def knob(x,y,r,h,m,cap):
    cyl(r,h,m,g,k(x,y,.006+h/2),28,r2=r*.86,bev=.0012); box(.0018,r*.8,.0012,cap,g,k(x,y+r*.45,.006+h+.0004),0)
leds=[GREEN,AMBER,RED,BLUE,WHITE]
for i in range(n):
    x=x0+i*pw
    box(.001,H-.03,.0008,BLACK,g,k(x+pw/2,0,.0064),0)
    box(.0075,.165,.0012,BLACK,g,k(x,-.16,.0064),0)
    for t in range(9): box(.012,.0009,.0006,BLACK,g,k(x+.018,-.235+t*.0188,.0063),0)
    for j,(yy) in enumerate((.02,.052,.084)):
        lit = (i*3+j*5)%4
        m = [leds[(i+j)%5],PALE,PALE,GREEN if j==0 else PALE][lit]
        box(.03,.02,.009,m,g,k(x,yy,.0095),.0022,2)
    box(.034,.024,.01,RED if i in(0,1,4) else mat("btn_off",(.12,.03,.03),.5),g,k(x,-.262,.0095),.0025,2)
    knob(x,.13,.0125,.015,BLACK,WHITE); knob(x,.172,.0125,.015,DARK,WHITE); knob(x,.214,.0105,.013,SILVER,BLACK)
    # fader cap, its own object so the page can slide it
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Diagonal((.022,.042,.017,1))); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.0035,segments=3,profile=.5,affect='EDGES')
    # finger dip across the cap
    o=add(bm,BLACK if i not in(0,1) else mat("cap_red",(.35,.02,.02),.45),"fader",name="fader_%d"%i); o.matrix_world=k(x,-.16,.0185)
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((0,0,.0088))@Matrix.Diagonal((.0225,.0022,.0012,1))); l=add(bm,WHITE,"fader",name="fadermark_%d"%i); l.parent=o
mx=x0+n*pw+.045
for j in range(5):
    for i2 in range(3): box(.03,.021,.009,leds[(j*2+i2)%5] if (i2+j)%3==0 else PALE,g,k(mx+(i2-1)*.037,-.25+j*.032,.0095),.0022,2)
cyl(.036,.024,SILVER,g,k(mx,-.02,.018),56,bev=.004); cyl(.031,.026,BLACK,g,k(mx,-.02,.019),56,bev=.003)
for i2 in range(3): knob(mx+(i2-1)*.037,.06,.012,.015,BLACK,WHITE)
box(.12,.13,.006,BLACK,g,k(mx,.175,.008),.003); screen(.112,.12,"screen_clock",k(mx,.175,.0115))
# meter bridge
BR=K@T(0,H/2+.03,.02,math.radians(58))
box(W+.05,.2,.03,BLACK,g,BR@T(0,.09,-.016),.012,4); screen(W-.02,.15,"screen_meter",BR@T(0,.092,.0006))

# ---------------------------------------------------------------- rack room
g="rack"; RX=7.0; F=-.75
def rack(cx,units,idx):
    w,d,h=.62,.8,2.12
    for sx in(-1,1):
        for sy in(-1,1): box(.035,.05,h,BLACK,g,T(cx+sx*(w/2-.0175),sy*(d/2-.025),F+h/2),.004)
        box(.004,d-.1,h-.08,DARK,g,T(cx+sx*(w/2-.004),0,F+h/2),0)
    box(w,d,.045,BLACK,g,T(cx,0,F+h),.006); box(w,d,.07,BLACK,g,T(cx,0,F+.035),.006)
    for sx in(-1,1): box(.014,.006,h-.12,SILVER,g,T(cx+sx*.246,-d/2+.012,F+h/2),0)
    z=F+.09; U=.0445; fy=-d/2-.004
    for kind,u in units:
        hh=u*U-.003; zc=z+u*U/2
        body={"amp":PANEL,"proc":BLACK,"fan":DARK,"patch":DARK,"screen":BLACK,"blank":BLACK,"ps":PANEL}[kind]
        box(.482,.5,hh,body,g,T(cx,fy+.25,zc),.003,2)
        for sx in(-1,1):
            for sz in((-1,1) if u>1 else (0,)): cyl(.0042,.004,SILVER,g,T(cx+sx*.231,fy-.002,zc+sz*(hh/2-.011),FRONT),12)
        f=fy-.001
        if kind=="amp":
            for sx in(-1,1):
                xx=cx+sx*.2; rod((xx,f,zc-hh*.32),(xx,f-.034,zc-hh*.32),.005,SILVER,g,10); rod((xx,f,zc+hh*.32),(xx,f-.034,zc+hh*.32),.005,SILVER,g,10); rod((xx,f-.034,zc-hh*.36),(xx,f-.034,zc+hh*.36),.0065,SILVER,g,12)
            nr=max(2,int(hh/.012))
            for r in range(nr): box(.2,.003,.0055,BLACK,g,T(cx-.05,f-.0005,zc-hh/2+(r+.5)*hh/nr),0)
            for q in range(4): cyl(.0036,.005,GREEN if q<3 else AMBER,g,T(cx+.085+q*.014,f-.002,zc+hh*.2,FRONT),10)
            box(.06,.003,.018,BLUE,g,T(cx+.105,f-.001,zc-hh*.12),.001)
        elif kind=="fan":
            for q in(-1,0,1):
                c0=T(cx+q*.145,f-.002,zc,FRONT); rr=hh*.42
                torus(rr,.0035,SILVER,g,c0,40,8)
                for t in(.75,.5,.25): torus(rr*t,.0016,SILVER,g,c0,32,6)
                for b in range(7): 
                    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Rotation(b*2*math.pi/7,4,'Z')@T(rr*.52,0,-.012,.5)@Matrix.Diagonal((rr*.82,rr*.42,.002,1))); add(bm,BLACK,g,c0)
        elif kind=="proc":
            for q in range(6): cyl(.0032,.005,[GREEN,GREEN,AMBER,BLUE,GREEN,RED][q],g,T(cx-.18+q*.013,f-.002,zc,FRONT),10)
            cyl(.0135,.016,SILVER,g,T(cx+.185,f-.008,zc,FRONT),32,bev=.002)
            box(.13,.004,hh*.62,GLASS,g,T(cx+.03,f-.001,zc),.001)
            for q in range(14): box(.0055,.002,hh*(.12+.4*abs(math.sin(q*1.7+idx))),GREEN if q%5 else AMBER,g,T(cx-.03+q*.0092,f-.0035,zc-hh*.02),0)
        elif kind=="patch":
            for q in range(24):
                X=cx-.21+q*.0183; cyl(.0055,.004,SILVER,g,T(X,f-.001,zc,FRONT),12)
                if (q*7+idx*3)%5<2:
                    q2=(q+5+q%3)%24; X2=cx-.21+q2*.0183; dz=.05+.03*(q%4)
                    tube([(X,f-.004,zc),(X,f-.03,zc-.01),((X+X2)/2,f-.055,zc-dz),(X2,f-.03,zc-.01),(X2,f-.004,zc)],.0026,[NAVY,RUBBER,mat("cable_red",(.3,.02,.02),.6),PALE][q%4],g,6,20)
        elif kind=="screen": screen(.4,hh*.8,"screen_rack",T(cx,f-.0015,zc,FRONT))
        elif kind=="ps":
            for q in range(3): box(.13,.004,hh*.7,DARK,g,T(cx+(q-1)*.15,f-.001,zc),.003); cyl(.004,.004,GREEN,g,T(cx+(q-1)*.15+.05,f-.004,zc+hh*.22,FRONT),10)
        z+=u*U
rack(RX-.66,[("ps",3),("amp",3),("amp",3),("amp",3),("amp",3),("amp",3),("fan",3),("amp",3),("amp",3),("amp",3),("proc",2),("amp",3),("fan",3),("blank",4)],1)
rack(RX,[("ps",3),("fan",3),("amp",4),("amp",4),("amp",4),("amp",4),("proc",1),("screen",6),("proc",2),("proc",1),("patch",1),("amp",4),("proc",2),("fan",3)],2)
rack(RX+.66,[("ps",3),("amp",3),("amp",3),("fan",3),("amp",3),("amp",3),("proc",1),("proc",2),("patch",1),("patch",1),("proc",2),("proc",1),("amp",3),("amp",3),("fan",3),("blank",4)],3)
# cable tray above and light bar
box(3.4,.3,.02,STEEL,g,T(RX,0,F+2.4),0)
for i in range(7): tube([(RX-1.7,-.1+i*.035,F+2.43),(RX-.5,-.11+i*.036,F+2.435),(RX+.6,-.1+i*.034,F+2.43),(RX+1.7,-.1+i*.035,F+2.43)],.011,[NAVY,RUBBER,RUBBER,DARK][i%4],g,8,20)
box(2.2,.05,.03,WHITE,g,T(RX,-.9,F+2.62),.004)

# ---------------------------------------------------------------- mast: a triangular lattice, 24 m
g="tower"; TX,TY=20.,0.; Z0=F; HT=24.; NB=30
def leg(k2,z):
    t=(z-Z0)/HT; r=1.05*(1-t)**1.25+.2; a=2*math.pi*k2/3+math.pi/2
    return Vector((TX+r*math.cos(a),TY+r*math.sin(a),z))
for s in range(NB):
    z1=Z0+HT*s/NB; z2=Z0+HT*(s+1)/NB; m=TRED if (s//5)%2==0 else TWHITE; th=.034*(1-s/NB*.55)
    for q in range(3):
        rod(leg(q,z1),leg(q,z2),th,m,g,8); rod(leg(q,z2),leg((q+1)%3,z2),th*.55,m,g,6)
        rod(leg(q,z1),leg((q+1)%3,z2),th*.5,m,g,6); rod(leg((q+1)%3,z1),leg(q,z2),th*.5,m,g,6)
top=Z0+HT
rod((TX,TY,top),(TX,TY,top+3.2),.05,STEEL,g,12)
cyl(.09,.16,RED,g,T(TX,TY,top+3.28),20,bev=.02)
for z in (Z0+8,Z0+16): 
    for q in range(3): p=leg(q,z); cyl(.07,.12,RED,g,T(p.x,p.y,p.z+.06),16,bev=.015)
# FM bays: V dipoles up one side
for i in range(6):
    z=Z0+14.2+i*1.05; c=leg(0,z)+Vector((0,.5,0)); rod(leg(0,z),c,.025,STEEL,g,10)
    for s2 in(-1,1):
        rod(c,c+Vector((s2*.42,.24,.3)),.022,STEEL,g,10); rod(c,c+Vector((s2*.42,.24,-.3)),.022,STEEL,g,10)
    cyl(.05,.12,PALE,g,Matrix.Translation(c)@Matrix.Rotation(math.pi/2,4,'X'),16,bev=.01)
# UHF panels round the top section
for i in range(5):
    for q in range(3):
        z=Z0+21.0+i*.62; a=2*math.pi*q/3+math.pi/2+math.pi/3
        box(.34,.14,.56,PALE,g,Matrix.Translation((TX+.34*math.cos(a),TY+.34*math.sin(a),z))@Matrix.Rotation(a+math.pi/2,4,'Z'),.03,3)
for i in range(4): 
    for q in range(4):
        a=q*math.pi/2; box(.2,.09,.62,PALE,g,Matrix.Translation((TX+.15*math.cos(a),TY+.15*math.sin(a),top+.55+i*.68))@Matrix.Rotation(a+math.pi/2,4,'Z'),.02,3)
# microwave dishes
for (z,a,r) in ((Z0+11,-.9,.42),(Z0+12.4,-2.2,.34),(Z0+9.4,-1.6,.5)):
    d=Vector((math.cos(a),math.sin(a),0)); q=(z-Z0)/HT; rr=.62*(1.05*(1-q)**1.25+.2)+.12; c=Vector((TX,TY,z))+d*rr
    M=Matrix.Translation(c+d*.16)@d.to_track_quat('Z','Y').to_matrix().to_4x4()
    cyl(r*.55,.2,PALE,g,M@T(0,0,-.1),40,r2=r); cyl(r*1.02,.13,PALE,g,M@T(0,0,.06),48,bev=.012); cyl(r*.98,.012,FELT_B,g,M@T(0,0,.13),48); rod(c-d*.2,c+d*.08,.04,STEEL,g,10)
# ladder
for z in range(int(HT*3)): 
    zz=Z0+z/3; p=(leg(1,zz)+leg(2,zz))/2; rod(p+Vector((-.12,0,0)),p+Vector((.12,0,0)),.007,STEEL,g,5)

# join by group and material so the page draws few objects
for (grp,mn),os_ in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active=os_[0]
    if len(os_)>1: bpy.ops.object.join()
    os_[0].name="%s__%s"%(grp,mn)
tris=0
for o in bpy.data.objects:
    if o.type=="MESH": o.data.calc_loop_triangles(); tris+=len(o.data.loop_triangles)
print("OBJECTS",len(bpy.data.objects),"TRIS",tris)
os.makedirs(os.path.dirname(OUT),exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_yup=True,export_apply=True,export_animations=False)
print("BYTES",os.path.getsize(OUT))
