import bpy,bmesh,math,random,sys,numpy as np
from mathutils import Vector,Matrix,noise,Euler
from mathutils.bvhtree import BVHTree
R=random.Random(7);pi=math.pi;tau=2*pi
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;M={}
def mat(n,col,rough=.5,metal=0,two=False,em=0,coat=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;m.use_backface_culling=not two
    M[n]=m
mat('paint',(.012,.050,.155),.33);mat('panel',(.62,.61,.57),.42);mat('black',(.020,.020,.021),.62);mat('rubber',(.022,.021,.020),.88);mat('seat',(.018,.018,.019),.58)
mat('chrome',(.62,.61,.59),.22,1);mat('steel',(.36,.35,.33),.42,1);mat('alloy',(.44,.43,.41),.50,.85);mat('dark',(.045,.042,.038),.55,.6);mat('rust',(.20,.085,.035),.85,.2)
mat('lens',(.55,.58,.60),.10);mat('amber',(.75,.22,.01),.22);mat('tail',(.42,.008,.006),.22);mat('glass',(.03,.035,.04),.06);mat('plate',(.78,.77,.72),.5);mat('gold',(.42,.27,.07),.35,1);mat('rag',(.42,.12,.07),.95,two=True);mat('boxred',(.33,.030,.022),.42,.1,two=True);mat('oil',(.012,.009,.006),.06);mat('grip',(.02,.02,.02),.8);mat('yellow',(.72,.36,.02),.45)
exec(open('/home/claude/hm/work_bike/g.py').read())
_b=G.box
def bx_(s,c,d,m,rot=None,bev=0):
    k=len(s.v);_b(s,(0,0,0),d,m,rot);c=Vector(c)
    for i in range(k,len(s.v)):s.v[i]=s.v[i]+c
G.box=bx_
def sup(a,e):c,s=math.cos(a),math.sin(a);return math.copysign(abs(c)**e,c),math.copysign(abs(s)**e,s)
# a body made of sections along x-z. each: (x,z, half width y, half height up, half height down, exponent, y offset)
def loft(g,secs,m,seg=36,sub=6,cap=True,close=None):
    n=len(secs);P=np.array([list(q)+[0]*(7-len(q)) for q in secs],float)
    def cr(t):
        i=min(int(t),n-2);f=t-i;p0,p1,p2,p3=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,n-1)];return .5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3)
    N=(n-1)*sub;b=len(g.v);T=[cr(k/sub) for k in range(N+1)]
    for k in range(N+1):
        q=T[k];d=T[min(k+1,N)]-T[max(k-1,0)];t=Vector((d[0],0,d[1])).normalized();u=Vector((-t.z,0,t.x));u=u if u.z>=0 or abs(t.x)<.05 else -u
        for j in range(seg):
            c,s=sup(j/seg*tau,max(.2,q[5]));g.v.append(Vector((q[0],q[6],q[1]))+Vector((0,1,0))*c*max(q[2],.0005)+u*s*max(.0005,q[3] if s>0 else q[4]))
    for k in range(N):
        for j in range(seg):l=(j+1)%seg;a,c=b+k*seg,b+(k+1)*seg;g.face((a+j,a+l,c+l,c+j),[(j/seg,k/N),((j+1)/seg,k/N),((j+1)/seg,(k+1)/N),(j/seg,(k+1)/N)],m)
    if cap:g.face(tuple(b+j for j in range(seg))[::-1],[(.5,.5)]*seg,m);g.face(tuple(b+N*seg+j for j in range(seg)),[(.5,.5)]*seg,m)
def smooth(p,n=8,closed=False):
    p=[Vector(q) for q in p];o=[];k=len(p)
    for i in range(k if closed else k-1):
        a,b,c,d=(p[(i-1)%k] if closed or i else p[0]*2-p[1]),p[i],p[(i+1)%k],(p[(i+2)%k] if closed or i<k-2 else p[-1]*2-p[-2])
        for j in range(n):f=j/n;o.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    return o if closed else o+[p[-1]]
YX=Matrix.Rotation(-pi/2,4,'X') # lathe axis z -> y (left)
def disc(g,c,prof,seg=40,flip=1):g.lathe(prof,seg,mtx=Matrix.Translation(c)@(YX if flip>0 else Matrix.Rotation(pi/2,4,'X')))
def bolt(g,c,r=.007,h=.006,ax='y',s=1,m='steel'):
    X={'y':Matrix.Rotation(-pi/2*s,4,'X'),'z':Matrix(),'x':Matrix.Rotation(pi/2*s,4,'Y')}[ax]
    g.lathe([(r*1.45,0,m,0),(r*1.45,.0018,m,.1),(r,.0018,m,.1),(r,h,m,.8),(r*.8,h+.0012,m,.9),(0,h+.0012,m,1)],6 if r<.012 else 12,mtx=Matrix.Translation(c)@X)
def ring(r,n=64,c=(0,0,0)):return[(c[0]+r*math.cos(i/n*tau),c[1],c[2]+r*math.sin(i/n*tau)) for i in range(n)]
RA=Vector((-.600,0,.288));FA=Vector((.630,0,.288));AX=Vector((-.446,0,.895)).normalized()
stay=lambda s,off=0,y=0:FA+AX*s+Vector((AX.z,0,-AX.x))*off+Vector((0,y,0))
fr=[]
# ---------------- wheels
def wheel(n,C,front):
    g=G(n);W=.0315 if front else .036;ro=.288;sg=120;pr=[]
    for i in range(23): # tyre section with a worn block tread
        a=-1.95+3.9*i/22;pr.append((ro-W+W*math.cos(a)*1.02,W*1.02*math.sin(a),a))
    b=len(g.v);nb=66
    for k in range(sg*3+1):
        t=k/(sg*3)*tau
        for r,y,a in pr:
            u=(k/(sg*3)*nb)%1;ti=0
            if abs(a)<1.02:
                q=a*W/.0095;grv=abs((q+.5)%1-.5);sh=(u+(.5 if int(math.floor(q+.5))%2 else 0)+abs(a)*.22)%1;ti=.0030*(1 if grv<.40 and .16<sh<.90 else 0)
            rr=r-.0030*(abs(a)<1.02)+ti;g.v.append(C+Vector((rr*math.cos(t),y,rr*math.sin(t))))
    m=len(pr)
    for k in range(sg*3):
        for j in range(m-1):a=b+k*m+j;g.face((a,a+1,a+m+1,a+m),[(0,0)]*4,'rubber')
    rm=[(ro-.043,-.0175),(ro-.0385,-.0185),(ro-.039,-.0150),(ro-.047,-.0125),(ro-.052,-.0060),(ro-.053,.0),(ro-.052,.0060),(ro-.047,.0125),(ro-.039,.0150),(ro-.0385,.0185),(ro-.043,.0175),(ro-.053,.0135),(ro-.0575,.007),(ro-.0585,0),(ro-.0575,-.007),(ro-.053,-.0135),(ro-.043,-.0175)]
    disc(g,C,[(r,y,'chrome',i/16) for i,(r,y) in enumerate(rm)],120)
    H=.055 if front else .063 # drum hub
    disc(g,C,[(.012,-.060,'alloy',0),(.030,-.058,'alloy',0),(.034,-.044,'alloy',0),(H*.80,-.040,'alloy',.1),(H,-.036,'alloy',.2),(H,-.030,'alloy',.2),(H*.86,-.028,'alloy',.3),(H*.86,.022,'alloy',.6),(H,.024,'alloy',.7),(H,.031,'alloy',.7),(H*.75,.036,'alloy',.8),(.028,.046,'alloy',.9),(.024,.058,'alloy',1),(.012,.060,'alloy',1)],48)
    for i in range(36):
        s=1 if i%2 else -1;a0=i/36*tau;d=(1 if (i//2)%2 else -1)*.62;p=C+Vector((H*.93*math.cos(a0+d),s*.027,H*.93*math.sin(a0+d)));q=C+Vector(((ro-.055)*math.cos(a0),s*.004,(ro-.055)*math.sin(a0)));g.tube([p,q],.0013,'steel',5)
        g.tube([q-(q-p).normalized()*.014,q],.0026,'steel',6)
    g.tube([C+Vector((0,-.10,0)),C+Vector((0,.10,0))],.0065,'steel',10);[bolt(g,C+Vector((0,s*.095,0)),.011,.009,'y',s) for s in(-1,1)]
    v=C+Vector(((ro-.06)*math.cos(2.2),0,(ro-.06)*math.sin(2.2)));g.tube([v,v+(C-v).normalized()*.03],.0032,'black',8)
    return g.done(42)
wheel('wheelF',FA,1);wheel('wheelR',RA,0)
# ---------------- front end
g=G('front')
for s in(-1,1):
    y=s*.074;g.tube([stay(-.025,.0,y),stay(.0,.0,y),stay(.10,0,y),stay(.20,0,y),stay(.235,0,y)],lambda t:.0185+(.003 if t<.2 else 0),'alloy',22);g.tube([stay(.228,0,y),stay(.245,0,y)],.0215,'rubber',22)
    g.tube([stay(.24,0,y),stay(.43,0,y)],.0130,'chrome',18);bolt(g,FA+Vector((0,s*.078,0)),.010,.008,'y',s)
loft(g,[(*stay(.405)[::2],.088,.010,.010,.5),(*stay(.418)[::2],.094,.024,.024,.5),(*stay(.436)[::2],.088,.022,.022,.5),(*stay(.445)[::2],.05,.010,.010,.6)],'dark',32,4)
g.tube([stay(.42),stay(.60)],.0205,'dark',20)
def fend(a0,a1,r0,w,drop,m,C,n=34,k=14,ww=None):
    def f(u,v):
        a=a0+(a1-a0)*v;x=2*u-1;wv=w*(1-.35*abs(2*v-1)**4);r=r0-(drop*(abs(x)**2.6));return C+Vector((r*math.cos(a),x*wv,r*math.sin(a)))
    g.grid(f,k,n,m);g.grid(lambda u,v:f(1-u,v)*1+Vector((0,0,0))-(f(1-u,v)-C).normalized()*.0025,k,n,'black')
    E=[f(0,i/n) for i in range(n+1)]+[f(i/k,1) for i in range(1,k+1)]+[f(1,1-i/n) for i in range(1,n+1)]+[f(1-i/k,0) for i in range(1,k)];g.tube(E,.0022,m,6,closed=True)
fend(.25,2.72,.330,.057,.040,'paint',FA) # mudguard
for s in(-1,1):g.tube([stay(.21,0,s*.068),stay(.21,.0,s*.052)],.007,'steel',8)
# brake arm and cable, speedo drive
g.tube([FA+Vector((-.035,-.066,.0)),FA+Vector((-.075,-.068,.052))],.0045,'steel',8);cab=smooth([FA+Vector((-.075,-.072,.052)),stay(.20,-.055,-.080),stay(.42,-.03,-.095),stay(.62,.02,-.075),stay(.70,.03,-.12)],10);g.tube(cab,.0034,'black',8)
g.tube(smooth([FA+Vector((.01,.066,.02)),stay(.16,.035,.082),stay(.40,.045,.070),stay(.66,.05,.03)],10),.0032,'black',8)
# nose cone under the lamp, with the two winkers
hd=stay(.52,.045)
loft(g,[(hd.x-.040,hd.z-.150,.030,.012,.012,.7),(hd.x-.005,hd.z-.115,.078,.032,.030,.75),(hd.x+.006,hd.z-.050,.104,.050,.045,.75),(hd.x-.012,hd.z+.020,.108,.052,.050,.75),(hd.x-.045,hd.z+.070,.090,.040,.045,.75),(hd.x-.065,hd.z+.095,.050,.014,.020,.8)],'paint',44,8)
for s in(-1,1):
    c=Vector((hd.x+.030,s*.098,hd.z-.010));q=Matrix.Translation(c)@Matrix.Rotation(s*.55,4,'Z')@Matrix.Rotation(pi/2,4,'Y')@Matrix.Scale(1.35,4,(1,0,0));g.lathe([(.034,-.012,'black',0),(.036,.002,'black',.2),(.031,.006,'amber',.3),(.027,.016,'amber',.5),(.016,.023,'amber',.8),(0,.025,'amber',1)],28,mtx=q)
# handlebar, cover, lamp, clock
hb=stay(.735,-.010);bar=[(hb.x-.125,-.355,hb.z+.012),(hb.x-.095,-.24,hb.z+.018),(hb.x-.02,-.12,hb.z+.006),(hb.x,0,hb.z-.004),(hb.x-.02,.12,hb.z+.006),(hb.x-.095,.24,hb.z+.018),(hb.x-.125,.355,hb.z+.012)]
B=smooth(bar,10);g.tube(B,.0110,'chrome',16);g.tube([stay(.55),hb+Vector((0,0,-.01))],.019,'dark',18)
for s in(-1,1):
    e=[p for p in B if p.y*s>.225];e=e if s>0 else e[::-1];g.tube(e,lambda t:.0165+.0012*(math.sin(t*75)>.2)+(.004 if t>.96 or t<.04 else 0),'grip',18)
    q=[p for p in B if .165<p.y*s<.228];g.tube(q,.0195,'black',18) # switch block
    p0=Vector((hb.x-.055,s*.200,hb.z+.006));g.tube(smooth([p0,p0+Vector((.045,s*.02,-.004)),p0+Vector((.030,s*.09,-.006)),p0+Vector((-.012,s*.150,-.002))],8),lambda t:.0058-.0012*t,'alloy',10) if s<0 else None
    st=Vector((hb.x-.062,s*.205,hb.z+.028));mr=st+Vector((-.005,s*.085,.165));g.tube(smooth([st,st+Vector((.004,s*.012,.06)),mr+Vector((.012,-s*.03,-.045)),mr+Vector((.012,-s*.002,-.004))],8),.0042,'black',10) # mirror
    X=Matrix.Translation(mr)@Matrix.Rotation(-s*.18,4,'Z')@Matrix.Rotation(-pi/2-.08,4,'Y')@Matrix.Scale(1.42,4,(0,1,0));g.lathe([(0,-.022,'black',0),(.024,-.018,'black',.2),(.040,-.006,'black',.6),(.0425,.002,'black',.8),(.0405,.0035,'black',.9),(.0385,.001,'glass',.0),(0,.001,'chrome',.5)],36,mtx=X)
loft(g,[(hb.x-.090,hb.z+.018,.115,.014,.020,.65),(hb.x-.060,hb.z+.010,.150,.036,.040,.7),(hb.x-.010,hb.z-.004,.150,.050,.052,.75),(hb.x+.040,hb.z-.016,.112,.052,.052,.8),(hb.x+.072,hb.z-.026,.084,.046,.046,.85),(hb.x+.084,hb.z-.030,.072,.040,.040,.9)],'paint',48,8)
q=Matrix.Translation((hb.x+.079,0,hb.z-.029))@Matrix.Rotation(pi/2+.10,4,'Y')@Matrix.Scale(1.62,4,(0,1,0));g.lathe([(.043,-.004,'chrome',0),(.0445,.006,'chrome',.3),(.041,.008,'chrome',.5),(.040,.006,'lens',.5),(.034,.014,'lens',.6),(.020,.021,'lens',.8),(0,.023,'lens',1)],40,mtx=q)
q=Matrix.Translation((hb.x-.058,0,hb.z+.040))@Matrix.Rotation(-.62,4,'Y')@Matrix.Scale(1.7,4,(0,1,0));g.lathe([(.040,-.012,'black',0),(.042,.004,'black',.3),(.037,.006,'black',.5),(.036,.003,'glass',.6),(0,.004,'glass',1)],40,mtx=q)
g.done(38)
# wire basket, bolted under the lamp
g=G('basket');bx,bz=hd.x+.105,hd.z-.155
def bk(u,z):
    c,s=sup(u*tau,.42);k=.84+.16*z;return Vector((bx+.105+.115*k*c,.160*k*s,bz+.215*z))
for z,r in((0,.0030),(.2,.0015),(.4,.0015),(.6,.0015),(.8,.0015),(1,.0038)):g.tube([bk(i/80,z) for i in range(80)],r,'steel',6,closed=True)
for i in range(40):g.tube([bk(i/40,z/5) for z in range(6)],.0014,'steel',5)
for i in range(-6,7):y=i*.0215;g.tube([(bx+.012,y,bz),(bx+.198,y,bz)],.0014,'steel',5)
for s in(-1,1):g.tube([(bx+.0,s*.05,bz+.05),(hd.x-.01,s*.05,hd.z-.10)],.0045,'dark',8);g.tube([(bx+.10,s*.095,bz),stay(.02,.012,s*.092)],.0040,'steel',8)
g.done(40)
# ---------------- frame and body
g=G('frame')
hs=stay(.50,-.012);g.tube([stay(.425),stay(.575)],.0275,'black',22);mt=smooth([hs+Vector((-.01,0,-.01)),(.225,0,.560),(.085,0,.455),(-.050,0,.420),(-.170,0,.425)],10);g.tube(mt,lambda t:.0300+.004*t,'black',22)
loft(g,[(.36,.695,.012,.04,.05,.6),(.28,.625,.014,.032,.036,.6),(.20,.56,.006,.02,.02,.6)],'black',20,5)
for s in(-1,1):
    g.tube(smooth([(-.150,s*.045,.425),(-.27,s*.085,.500),(-.42,s*.100,.655),(-.56,s*.105,.690),(-.74,s*.085,.705)],10),.0125,'black',14)
    g.tube([(-.20,s*.060,.445),(-.165,s*.075,.345),(-.170,s*.075,.255)],.013,'black',12)
    loft(g,[(-.135,.400,.004,.06,.05,.5,s*.074),(-.165,.330,.004,.055,.05,.5,s*.076),(-.180,.255,.004,.045,.045,.5,s*.076)],'black',20,5)
    g.tube([(-.165,s*.070,.325),(-.40,s*.076,.305),RA+Vector((.03,s*.078,.004)),RA+Vector((-.045,s*.078,.0))],lambda t:.0165-.003*t,'black',14) # swingarm
    top=Vector((-.445,s*.128,.665));bot=Vector((-.560,s*.112,.318));d=(top-bot);g.tube([bot,bot+d*.52],.0165,'dark',16);g.tube([bot+d*.2,top],.0070,'chrome',12);g.tube([bot+d*.92,top],.0235,'black',18)
    hx=[];L=d.length;u=d.normalized();e1=u.orthogonal().normalized();e2=u.cross(e1)
    for i in range(12*9+1):t=i/(12*9);a=t*tau*9;hx.append(bot+d*(.24+.70*t)+e1*.0245*math.cos(a)+e2*.0245*math.sin(a))
    g.tube(hx,.0036,'panel',7);[bolt(g,p+Vector((0,s*.012,0)),.009,.008,'y',s) for p in(top,bot)]
    # pegs, on one bar under the engine
    g.tube([(.030,s*.10,.170),(.030,s*.175,.178),(.026,s*.262,.188)],lambda t:.0085,'dark',12);g.tube([(.028,s*.182,.180),(.026,s*.268,.190)],lambda t:.0165+.0018*(math.sin(t*60)>0),'rubber',14)
    g.tube([(-.415,s*.095,.330),(-.42,s*.165,.345)],.007,'steel',10);g.tube([(-.42,s*.150,.342),(-.425,s*.225,.350)],.0145,'rubber',14)
g.tube([(.030,-.11,.170),(.030,.11,.170)],.0095,'dark',12)
# centre stand, down
for s in(-1,1):g.tube(smooth([(-.150,s*.070,.225),(-.170,s*.095,.12),(-.205,s*.140,.012)],8),.0100,'dark',12);g.tube([(-.240,s*.142,.006),(-.165,s*.142,.006)],.0095,'dark',10)
g.tube([(-.182,-.105,.09),(-.182,.105,.09)],.008,'dark',10);g.tube(smooth([(-.175,.10,.10),(-.23,.15,.115),(-.30,.165,.16)],6),.0065,'dark',10)
# seat: one piece with a dip for the rider and a piped edge
def seat(u,v):
    x=-.055-.665*v;w=.068+.062*min(1,v/.28)**.7-.022*max(0,(v-.72)/.28)**1.6;h=.752-.020*math.sin(min(1,v/.55)*pi)*1.0+.034*max(0,min(1,(v-.52)/.12))**1.5*(1-.35*max(0,(v-.85)/.15))-.05*max(0,1-v/.10)**2;c,s=sup(u*tau,.62);tp=.045*(1-.25*max(0,1-v/.12));return Vector((x,w*c*(1-.12*max(0,s)),h-.045+(tp if s>0 else .040)*s))
b=len(g.v);g.grid(seat,44,54,'seat');[g.face(tuple(b+(j*54)*45+i for i in(range(44) if j else range(43,-1,-1))),[(.5,.5)]*44,'seat') for j in(0,1)]
for s in(0,.5):g.tube([seat(s,.02+i/40*.96)+Vector((0,(1 if s==0 else -1)*.0015,-.004)) for i in range(41)],.0028,'panel',6)
g.tube([seat(i/24*.5,.60) for i in range(25)],.0024,'black',6)
# battery and airbox fill the gap between the panels
g.box((-.215,0,.590),(.150,.125,.150),'black');g.box((-.142,0,.600),(.004,.085,.100),'dark');g.box((-.40,0,.655),(.30,.150,.075),'black')
# side panels and tail in one sweep
for s in(-1,1):
    loft(g,[(-.105,.555,.006,.030,.040,.6,s*.055),(-.170,.575,.020,.085,.085,.62,s*.072),(-.280,.600,.030,.090,.105,.62,s*.090),(-.420,.632,.034,.066,.085,.62,s*.098),(-.580,.664,.032,.048,.056,.65,s*.094),(-.720,.688,.026,.036,.040,.7,s*.076),(-.810,.704,.012,.020,.022,.8,s*.050)],'paint',36,8)
    loft(g,[(-.185,.565,.004,.022,.022,.6,s*.0905),(-.290,.590,.006,.030,.034,.6,s*.1175),(-.420,.622,.006,.020,.022,.6,s*.1300),(-.560,.655,.004,.008,.008,.7,s*.1250)],'panel',24,8)
    bolt(g,(-.245,s*.119,.640),.006,.004,'y',s,'dark')
loft(g,[(-.735,.690,.060,.030,.030,.7),(-.800,.700,.066,.032,.034,.7),(-.835,.704,.058,.026,.030,.8)],'paint',36,6);loft(g,[(-.828,.704,.054,.023,.027,.7),(-.855,.704,.050,.020,.024,.8),(-.866,.703,.036,.012,.015,.9)],'tail',32,5)
g.tube(smooth([(-.50,.128,.690),(-.66,.128,.745),(-.80,.100,.775),(-.865,0,.782),(-.80,-.100,.775),(-.66,-.128,.745),(-.50,-.128,.690)],10),.0082,'chrome',14)
C=RA;fend(1.10,2.95,.352,.060,.036,'black',RA,30,12)
for s in(-1,1):
    c=Vector((-.845,s*.118,.622));g.tube([(-.80,s*.05,.625),c],.006,'black',10);q=Matrix.Translation(c)@Matrix.Rotation(-pi/2,4,'Y')@Matrix.Scale(1.25,4,(0,1,0));g.lathe([(0,-.020,'black',0),(.022,-.014,'black',.2),(.027,.002,'black',.3),(.024,.005,'amber',.4),(.017,.014,'amber',.7),(0,.017,'amber',1)],24,mtx=q)
rt=Matrix.Rotation(.30,3,'Y');g.box((-.925,0,.520),(.0016,.200,.158),'plate',rt);g.tube([(-.86,0,.60),(-.905,0,.575)],.012,'black',8)
g.done(38)
# ---------------- engine
g=G('engine')
loft(g,[(-.150,.262,.055,.050,.050,.6),(-.125,.264,.078,.076,.070,.55),(-.060,.268,.082,.088,.082,.55),(.020,.270,.080,.090,.088,.55),(.075,.276,.074,.078,.078,.55),(.098,.282,.055,.052,.052,.6)],'alloy',44,6)
cv=lambda y0,c,r,s,m='alloy',d=.030,lx=1.0:g.lathe([(r*1.03,0,m,0),(r*1.04,d*.35,m,.2),(r*.99,d*.72,m,.5),(r*.86,d*.98,m,.7),(r*.55,d*1.05,m,.85),(0,d*1.05,m,1)],56,mtx=Matrix.Translation((c[0],y0*s,c[1]))@Matrix.Rotation(-pi/2*s,4,'X')@Matrix.Scale(lx,4,(1,0,0)))
cv(.074,(.030,.272),.078,-1,d=.042);cv(.074,(-.058,.262),.074,-1,d=.030);cv(.074,(.026,.272),.080,1,d=.048);cv(.074,(-.075,.262),.062,1,d=.026) # clutch and magneto covers
for s,c,r,n in((-1,(.030,.272),.074,7),(1,(.026,.272),.076,6),(-1,(-.058,.262),.070,5)):
    for i in range(n):a=i/n*tau+.3;bolt(g,(c[0]+r*math.cos(a)*1.04,s*.092,c[1]+r*math.sin(a)*1.04),.0050,.010,'y',s)
disc(g,(.030,-.112,.272),[(.0,.0,'dark',0),(.016,0,'dark',0),(.016,.006,'dark',1),(0,.006,'dark',1)],20,-1);disc(g,(.026,.118,.272),[(0,0,'alloy',0),(.020,0,'alloy',0),(.018,.006,'alloy',1),(0,.006,'alloy',1)],24)
# the cylinder lies almost flat, fins round it
cd=Vector((.984,0,.178)).normalized();cu=Vector((-cd.z,0,cd.x));c0=Vector((.085,0,.290));fm=Matrix((( cd.x,0,cu.x),(0,1,0),(cd.z,0,cu.z)))
for i in range(9):
    d=.012+i*.0098;g.box(c0+cd*d,(.0026,.124 if i<7 else .118,.118 if i<7 else .110),'alloy',fm,)
g.box(c0+cd*.05,(.10,.086,.084),'alloy',fm);h0=c0+cd*.135
g.box(h0,(.068,.104,.112),'alloy',fm);[g.box(c0+cd*(.108+i*.0105),(.0028,.128,.126),'alloy',fm) for i in range(5)]
for s in(-1,1): # tappet caps, head side cover
    P=h0+cu*(s*.056)+cd*.006;Q=Matrix.Translation(P)@(Matrix.Rotation(.18,4,'Y') if s>0 else Matrix.Rotation(pi+.18,4,'Y'));Q=Matrix.Translation(P)@cu.rotation_difference(Vector((0,0,1))).inverted().to_matrix().to_4x4()@(Matrix() if s>0 else Matrix.Rotation(pi,4,'X'));g.lathe([(.026,0,'dark',0),(.026,.012,'dark',.3),(.021,.015,'dark',.5),(.012,.015,'dark',.6),(.012,.022,'dark',.8),(0,.022,'dark',1)],6,mtx=Q)
disc(g,h0+Vector((0,.052,0)),[(.040,0,'alloy',0),(.040,.010,'alloy',.4),(.034,.014,'alloy',.6),(0,.014,'alloy',1)],32);[bolt(g,h0+Vector((.030*math.cos(a),.064,.030*math.sin(a))),.0045,.006) for a in(.8,2.9,5)]
# plug and its lead
pl=h0+Vector((0,-.052,0))+cd*.012;pd=Vector((.25,-.93,-.1)).normalized();g.tube([pl,pl+pd*.012,pl+pd*.030],.008,'chrome',12);g.tube([pl+pd*.022,pl+pd*.060],.0105,'black',14);g.tube(smooth([pl+pd*.055,pl+pd*.075+Vector((0,0,.03)),(.20,-.055,.46),(.15,-.03,.50)],8),.0038,'black',8)
# intake, carburettor, air box
mn=h0+cu*.052-cd*.010;g.tube(smooth([mn,mn+cu*.040+Vector((-.004,0,0)),mn+cu*.066+Vector((-.040,.004,.004))],8),.0135,'alloy',16);cb=mn+cu*.068+Vector((-.066,.004,.006))
g.tube([cb+Vector((.030,0,0)),cb+Vector((-.035,0,-.004))],.0195,'alloy',20);g.lathe([(.020,-.052,'alloy',0),(.022,-.022,'alloy',.4),(.017,-.018,'alloy',.5),(.0175,.030,'alloy',.8),(.0195,.032,'dark',.8),(.0195,.044,'dark',.9),(0,.048,'dark',1)],24,mtx=Matrix.Translation(cb));g.tube(smooth([cb+Vector((-.034,0,-.004)),cb+Vector((-.085,.030,.030)),(-.02,.048,.500),(-.115,.036,.560)],8),.0215,'black',18)
g.tube(smooth([cb+Vector((0,0,.045)),cb+Vector((.03,-.01,.09)),(.215,-.040,.590),(.30,-.040,.665),(.375,-.03,.735)],8),.0030,'black',8)
g.box((.030,0,.385),(.040,.050,.065),'black');bolt(g,(.030,.026,.375),.007,.010);bolt(g,(.030,-.026,.375),.007,.010,'y',-1)
# pipe down and back to the silencer, right side
ex=h0-cu*.052-cd*.004;pp=smooth([ex,ex+Vector((.015,-.012,-.045)),(.215,-.060,.165),(.10,-.105,.128),(-.08,-.128,.130),(-.26,-.140,.175)],12);g.tube(pp,.0125,'chrome',18)
loft(g,[(-.235,.170,.013,.013,.013,1,-.139),(-.290,.186,.030,.030,.030,1,-.146),(-.360,.202,.0375,.0375,.0375,1,-.150),(-.640,.258,.0400,.0400,.0400,1,-.158),(-.760,.282,.0385,.0385,.0385,1,-.158),(-.790,.288,.026,.026,.026,1,-.158),(-.794,.289,.010,.010,.010,1,-.158)],'chrome',30,6)
g.grid(lambda u,v:Vector((-.38-.26*v,-.158-.0445*math.sin(.35+u*2.3)*1.0-.002,.206+.052*v+.0445*math.cos(.35+u*2.3))),12,14,'black');g.tube([(-.795,-.158,.287),(-.835,-.158,.295)],.0095,'dark',14);g.box((-.52,-.112,.262),(.05,.012,.05),'black')
# kick start (right), gear pedal (left)
g.tube(smooth([(-.085,-.098,.232),(-.090,-.128,.236),(-.150,-.150,.300),(-.200,-.155,.365)],8),lambda t:.0085-.001*t,'chrome',12);g.tube([(-.200,-.150,.365),(-.203,-.222,.368)],.0095,'rubber',12)
g.tube([(-.010,.098,.205),(-.010,.128,.205)],.007,'steel',10);g.tube(smooth([(.150,.150,.205),(.09,.138,.188),(-.010,.128,.205),(-.10,.138,.190),(-.150,.150,.212)],8),.0062,'steel',10);[g.tube([(x,.142,z),(x,.200,z)],.0088,'rubber',12) for x,z in((.150,.206),(-.150,.213))]
# chain case, left
loft(g,[(-.115,.262,.012,.044,.044,.5,.094),(-.150,.264,.014,.060,.058,.5,.094),(-.30,.276,.014,.058,.054,.5,.094),(-.48,.286,.014,.068,.062,.55,.094),(-.60,.288,.014,.080,.078,.7,.094),(-.665,.289,.013,.044,.044,.8,.094),(-.680,.289,.010,.012,.012,.9,.094)],'black',40,6);[bolt(g,(x,.107,z),.0052,.004) for x,z in((-.19,.300),(-.38,.250),(-.60,.340))]
g.done(36)
# ---------------- leg guard, taken off (stands on its lower edge, front face to +x)
g=G('guard')
def gd(u,v):
    s=2*u-1;z=.02+.56*v;w=(.215-.075*abs(v-.42)**1.3*1.6)*(1-.10*v);x=-.150*abs(s)**2.1*(1-.25*v)+.030*math.sin(v*pi)-.10*v*v;k=.24*max(0,(v-.55)/.45);cut=1 if abs(s)>k else 0;return Vector((x,s*w,z+(.0 if v<1 else 0)))
g.grid(gd,40,34,'paint');g.grid(lambda u,v:gd(1-u,v)-Vector((.0035,0,0)),40,34,'black');E=[gd(i/40,0) for i in range(41)]+[gd(1,i/34) for i in range(1,35)]+[gd(1-i/40,1) for i in range(1,41)]+[gd(0,1-i/34) for i in range(1,34)];g.tube(E,.0040,'paint',7,closed=True)
for s in(-1,1):loft(g,[(.030,.12,.010,.0,.0,.6,s*.105),(.034,.13,.026,.004,.004,.6,s*.105),(.036,.30,.030,.005,.004,.6,s*.100),(.022,.42,.012,.003,.003,.6,s*.090)],'panel',20,6)
g.done(45)
# ---------------- tools. spanner lies along +x from the open jaw
def spanner(n,L,r,m='steel'):
    g=G(n);b=0;t=.0052
    loft(g,[(r*.7,0,r*.52,t*.55,t*.55,.6),(r*1.5,0,r*.50,t*.55,t*.55,.6),(L*.5,0,r*.40,t*.48,t*.48,.6),(L-r*1.4,0,r*.46,t*.55,t*.55,.6),(L-r*.7,0,r*.5,t*.55,t*.55,.6)],m,16,5)
    # ring end
    pr=[(r*.62,-t),(r,-t*.95),(r*1.06,-t*.5),(r*1.06,t*.5),(r,t*.95),(r*.62,t),(r*.60,0),(r*.62,-t)];g.lathe([(a,z,m,i/7) for i,(a,z) in enumerate(pr)],24,mtx=Matrix.Translation((L,0,0)))
    # open jaw
    o=[];A0,A1=.62,tau-.62;pts=[(r*1.12*math.cos(a),r*1.12*math.sin(a)) for a in [A0+(A1-A0)*i/18 for i in range(19)]];iw=r*.50;inn=[(r*.86,-iw),(-r*.10,-iw),(-r*.32,0),(-r*.10,iw),(r*.86,iw)];pol=pts+inn;ca,sa=math.cos(pi+.26),math.sin(pi+.26);pol=[(x*ca-y*sa,x*sa+y*ca) for x,y in pol];k=len(pol);b=len(g.v);g.v+=[Vector((x,y,-t)) for x,y in pol]+[Vector((x,y,t)) for x,y in pol];g.face(tuple(range(b+k-1,b-1,-1)),[(0,0)]*k,m);g.face(tuple(range(b+k,b+2*k)),[(0,0)]*k,m)
    for i in range(k):j=(i+1)%k;g.face((b+i,b+j,b+k+j,b+k+i),[(0,0)]*4,m)
    return g.done(35)
spanner('spanner',.165,.0125);[spanner('sp%d'%i,.20-.022*i,.0155-.0017*i,'chrome' if i%2 else 'steel') for i in range(5)]
g=G('driver');g.lathe([(0,0,'yellow',0),(.012,.001,'yellow',.1),(.0155,.010,'yellow',.2),(.0135,.05,'yellow',.5),(.0155,.080,'yellow',.7),(.0100,.098,'yellow',.9),(.0055,.100,'dark',.95),(.0055,.106,'dark',.95),(.0033,.107,'chrome',.95),(.0033,.222,'chrome',1),(.0042,.226,'chrome',1),(.0010,.236,'chrome',1),(0,.236,'chrome',1)],20,lambda a,z:-.0011*(math.cos(a*8)>.3)*(0<z<.09));g.done(30)
g=G('ratchet');loft(g,[(-.018,0,.004,.006,.006,.8),(-.010,0,.015,.009,.009,.8),(.012,0,.016,.009,.009,.8),(.030,0,.008,.006,.006,.8),(.10,0,.0055,.0055,.0055,1),(.115,0,.0095,.0095,.0095,1),(.205,0,.0105,.0105,.0105,1),(.215,0,.004,.004,.004,1)],'chrome',20,5);g.lathe([(.0095,-.030,'steel',0),(.0110,-.030,'chrome',.1),(.0110,-.004,'chrome',.8),(.006,.004,'chrome',1)],20);g.done(30)
g=G('toolbox') # red tin box, lid folded back
def pn(a,b,c,d,m='boxred'):k=len(g.v);g.v+=[Vector(q) for q in(a,b,c,d)];g.face((k,k+1,k+2,k+3),[(0,0),(1,0),(1,1),(0,1)],m)
X,Y,Z=.190,.095,.130
g.box((0,0,.002),(2*X,2*Y,.003),'boxred');[g.box((0,s*Y,Z/2),(2*X,.0028,Z),'boxred') for s in(-1,1)];[g.box((s*X,0,Z/2),(.0028,2*Y,Z),'boxred') for s in(-1,1)];g.tube([(-X,-Y,Z),(X,-Y,Z),(X,Y,Z),(-X,Y,Z)],.0032,'boxred',7,closed=True)
q=Matrix.Rotation(-1.92,3,'X');o=Vector((0,Y,Z));lid=lambda x,y,z:o+q@Vector((x,y,z));[g.box(o+q@Vector(c),d,'boxred',q) for c,d in(((0,-Y,.022),(2*X,2*Y,.003)),((0,-2*Y,.010),(2*X,.003,.026)),((X,-Y,.010),(.003,2*Y,.026)),((-X,-Y,.010),(.003,2*Y,.026)))];g.tube([lid(-.05,-Y,.026),lid(-.05,-Y,.052),lid(.05,-Y,.052),lid(.05,-Y,.026)],.0042,'chrome',8);[g.box((x,-Y-.003,Z*.86),(.022,.005,.030),'chrome') for x in(-.11,.11)]
for i in range(11): # what is inside
    a=Vector((R.uniform(-.15,.02),R.uniform(-.07,.07),R.uniform(.03,.075)));e=a+Vector((R.uniform(.12,.17),R.uniform(-.04,.04),R.uniform(-.01,.045)));g.tube([a,e],R.uniform(.004,.008),R.choice(['steel','chrome','dark','chrome']),8);g.tube([a,a.lerp(e,.42)],R.uniform(.010,.013),R.choice(['yellow','black','tail','black']),12) if i%3==0 else None
g.done(35)
g=G('tin');g.lathe([(0,.001,'steel',0),(.044,0,'steel',.1),(.045,.004,'steel',.2),(.0435,.006,'steel',.2),(.0435,.078,'steel',.8),(.045,.080,'steel',.9),(.0435,.0815,'steel',.9),(.0425,.079,'steel',.9),(.0425,.030,'dark',1),(0,.030,'dark',1)],40)
for i in range(26):a,r=R.random()*tau,.036*math.sqrt(R.random());bolt(g,(r*math.cos(a),r*math.sin(a),.030+R.random()*.008),R.uniform(.0035,.006),R.uniform(.005,.013),R.choice('xyz'),1,R.choice(['steel','chrome','rust']))
g.done(30)
g=G('pan');g.lathe([(0,.003,'steel',0),(.135,.002,'steel',.2),(.150,.012,'steel',.3),(.166,.048,'steel',.8),(.172,.050,'steel',.9),(.171,.0525,'steel',.9),(.164,.050,'steel',.9),(.150,.016,'steel',1)],64,lambda a,z:.002*math.sin(a*3+1));g.lathe([(.153,.022,'oil',0),(0,.0222,'oil',1)],64);g.done(40)
g=G('ragc')
def rg(u,v):x,y=(u-.5)*.36,(v-.5)*.30;return(x+.02*N3(y*9,1,2),y+.02*N3(x*9,4,2),.006+.030*max(0,N3(x*7,y*8,3,1.0)+.15)+.010*N3(x*22,y*22,5)+.004)
g.grid(rg,46,40,'rag');g.done(80)
# bars turned a little to the right, away from where he sits
q=Matrix.Translation(FA)@Matrix.Rotation(-.46,4,AX)@Matrix.Translation(-FA)
for n in('wheelF','front'):bpy.data.objects[n].data.transform(q)
# ---------------- soft shadow in the corners: ray-traced per vertex, on the assembled bike and on each loose thing
grp=[['wheelF','wheelR','front','basket','frame','engine'],['guard'],['toolbox'],['tin'],['pan'],['ragc'],['spanner'],['driver'],['ratchet']]+[['sp%d'%i] for i in range(5)]
dirs=[Vector((math.sqrt(1-((i+.5)/64)**2)*math.cos(i*2.39996),math.sqrt(1-((i+.5)/64)**2)*math.sin(i*2.39996),(i+.5)/64)) for i in range(64)]
for G_ in grp:
    os_=[bpy.data.objects[n] for n in G_];V=[];F=[]
    for o in os_:b=len(V);V+=[v.co.copy() for v in o.data.vertices];F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
    if len(G_)>1:b=len(V);V+=[Vector((-2,-2,-.01)),Vector((2,-2,-.01)),Vector((2,2,-.01)),Vector((-2,2,-.01))];F.append((b,b+1,b+2,b+3))
    T=BVHTree.FromPolygons(V,F);mx=.38 if len(G_)>1 else .12
    for o in os_:
        me=o.data;me.calc_loop_triangles();at=me.attributes.new('_AOV','FLOAT','POINT');out=[1.0]*len(me.vertices)
        for i,v in enumerate(me.vertices):
            n=v.normal;q=Vector((0,0,1)).rotation_difference(n);h=0;p=v.co+n*.0012
            for d in dirs[::2]:
                r=T.ray_cast(p,q@d,mx)
                if r[0] is not None:h+=1-.55*r[3]/mx
            out[i]=max(.10,1-h/32)**.95
        at.data.foreach_set('value',out)
bpy.ops.object.select_all(action='DESELECT')
for n in('wheelF','wheelR','front','frame','engine'):bpy.data.objects[n].select_set(True)
bpy.context.view_layer.objects.active=bpy.data.objects['frame'];bpy.ops.object.join();bpy.context.object.name='bike'
bpy.data.objects.remove(bpy.data.objects['basket']);bpy.data.objects.remove(bpy.data.objects['sp4'])
tr=0
for o in S.objects:o.data.calc_loop_triangles();tr+=len(o.data.loop_triangles)
print('tris',tr,[ (o.name,len(o.data.loop_triangles)) for o in S.objects])
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/hm/work_bike/bike.blend')
bpy.ops.export_scene.gltf(filepath='/home/claude/hm/work_bike/out/bike_raw.glb',export_attributes=True,export_apply=True,export_yup=True,export_texcoords=False)
