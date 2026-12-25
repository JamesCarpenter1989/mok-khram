# builds every cooking prop and writes site/assets/cook.glb. metres, Z up here, exported Y up
import bpy,bmesh,math,random,numpy as np
from mathutils import Vector,Matrix,noise,Euler,Quaternion
from mathutils.bvhtree import BVHTree
T='/home/claude/hm/work_cook/build/t/';R=random.Random(4);pi=math.pi;tau=2*pi
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;M={}
def mat(n,tex=None,col=(1,1,1),rough=.8,metal=0,nrm=1,orm=True,two=False):
    import os
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Base Color'].default_value=(*col,1)
    m.use_backface_culling=not two
    if tex:
        def I(s,d):
            i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(T+tex+s+'.jpg',check_existing=True)
            if d:i.image.colorspace_settings.name='Non-Color'
            return i
        c=I('_c',0)
        L.new(c.outputs[0],b.inputs['Base Color'])
        if os.path.exists(T+tex+'_n.jpg') and nrm:q=N.new('ShaderNodeNormalMap');q.inputs[0].default_value=nrm;L.new(I('_n',1).outputs[0],q.inputs[1]);L.new(q.outputs[0],b.inputs['Normal'])
        if os.path.exists(T+tex+'_r.jpg') and orm:s=N.new('ShaderNodeSeparateColor');L.new(I('_r',1).outputs[0],s.inputs[0]);L.new(s.outputs[1],b.inputs['Roughness']);L.new(s.outputs[2],b.inputs['Metallic'])
    M[n]=m;return m
for n in('galv','cement','clay','alu','alu2','cone','box','bam','leaf','fresh','enamel','mortar','char','bark','rings','sack','cloth'):mat(n,n,two=n in('leaf','fresh','cloth','alu','alu2','cone'))
mat('fan','fan',two=True)
mat('wire',col=(.055,.05,.045),rough=.55,metal=.8);mat('red',col=(.45,.02,.02),rough=.38);mat('ash','ash');mat('rim',col=(.20,.115,.045),rough=.7);mat('broth',col=(.20,.15,.055),rough=.08);mat('pork',col=(.36,.20,.13),rough=.45);mat('fat',col=(.55,.44,.31),rough=.35);mat('green',col=(.07,.16,.02),rough=.4,two=True);mat('stem',col=(.38,.50,.20),rough=.35);mat('dip',col=(.20,.035,.012),rough=.35);mat('chili',col=(.50,.02,.01),rough=.25);mat('string',col=(.30,.21,.09),rough=.9)
class G: # mesh gatherer with uvs and materials
    def __init__(s,n):s.n=n;s.v=[];s.f=[];s.u=[];s.m=[];s.ms=[]
    def mi(s,m):
        if m not in s.ms:s.ms.append(m)
        return s.ms.index(m)
    def face(s,vs,us,m):s.f.append(vs);s.u+=us;s.m.append(s.mi(m))
    # profile: list of (r,z,mat,v); wob(angle,z)->radius offset
    def lathe(s,prof,seg=72,wob=None,mtx=None,cu=1):
        b=len(s.v);mtx=mtx or Matrix()
        for r,z,*_ in prof:
            for i in range(seg+1):
                a=i/seg*tau-pi/2+pi  # u=.5 sits at -y (the front)
                q=r+(wob(a,z) if wob and r>.004 else 0);s.v.append(mtx@Vector((q*math.cos(a),q*math.sin(a),z)))
        for k in range(len(prof)-1):
            m,v0,v1=prof[k][2],prof[k][3],prof[k+1][4] if len(prof[k+1])>4 else prof[k+1][3]
            for i in range(seg):
                a,c=b+k*(seg+1)+i,b+(k+1)*(seg+1)+i;s.face((a,a+1,c+1,c),[(i/seg*cu,v0),((i+1)/seg*cu,v0),((i+1)/seg*cu,v1),(i/seg*cu,v1)],m)
    def tube(s,pts,r,m,seg=8,closed=False,uvl=1,cap=True):
        b=len(s.v);n=len(pts);pts=[Vector(p) for p in pts];rf=r if callable(r) else(lambda t:r);t0=None
        for i,p in enumerate(pts):
            t=((pts[(i+1)%n]-pts[i-1]) if closed or 0<i<n-1 else(pts[1]-pts[0] if i==0 else pts[-1]-pts[-2])).normalized()
            if t0 is None:x=t.orthogonal().normalized()
            else:x=(t0.rotation_difference(t)@x);x=(x-t*x.dot(t)).normalized()
            t0=t;y=t.cross(x);q=rf(i/max(1,n-1));s.v+=[p+(x*math.cos(j/seg*tau)+y*math.sin(j/seg*tau))*q for j in range(seg)]
        for i in range(n if closed else n-1):
            for j in range(seg):
                a,c=b+i*seg,b+(i+1)%n*seg;k=(j+1)%seg;v0,v1=i/n*uvl,(i+1)/n*uvl;s.face((a+j,a+k,c+k,c+j),[(j/seg,v0),((j+1)/seg,v0),((j+1)/seg,v1),(j/seg,v1)],m)
        if cap and not closed:
            s.face(tuple(b+j for j in range(seg))[::-1],[(.5,.02)]*seg,m);s.face(tuple(b+(n-1)*seg+j for j in range(seg)),[(.5,.98)]*seg,m)
    def grid(s,fn,nu,nv,m,uv=None):
        b=len(s.v)
        for j in range(nv+1):
            for i in range(nu+1):s.v.append(Vector(fn(i/nu,j/nv)))
        for j in range(nv):
            for i in range(nu):
                a=b+j*(nu+1)+i;q=[(i/nu,j/nv),((i+1)/nu,j/nv),((i+1)/nu,(j+1)/nv),(i/nu,(j+1)/nv)];s.face((a,a+1,a+nu+2,a+nu+1),[uv(*x) if uv else x for x in q],m)
    def box(s,c,d,m,rot=None,bev=0):
        b=len(s.v);rot=rot or Matrix()
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):s.v.append(rot@Vector((c[0]+x*d[0]/2,c[1]+y*d[1]/2,c[2]+z*d[2]/2)))
        for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):s.face(tuple(b+i for i in f),[(0,0),(1,0),(1,1),(0,1)],m)
    def done(s,ang=40,weld=.00005,bev=0):
        me=bpy.data.meshes.new(s.n);me.from_pydata(s.v,[],s.f);me.uv_layers.new(name='UVMap').data.foreach_set('uv',[c for u in s.u for c in u])
        for m in s.ms:me.materials.append(M[m])
        me.polygons.foreach_set('material_index',s.m);me.validate();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=weld)
        if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES')
        bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[1]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(ang));o=bpy.data.objects.new(s.n,me);S.collection.objects.link(o);return o
N3=lambda x,y,z,k=1:noise.noise(Vector((x*k,y*k,z*k)))
def dent(k,a):return lambda t,z:a*(N3(math.cos(t),math.sin(t),z*8+k,1.6)+.5*N3(math.cos(t)*2,math.sin(t)*2,z*14+k,1.7))

# ================= the stove (tao ang lo): bucket, clay lining, cement lip, three lugs, grate
g=G('stove');hb=.232
P=[(.0,.004,'galv',0),(.112,.002,'galv',.0),(.1165,.0,'galv',.01),(.119,.006,'galv',.03)]
for i in range(1,24):
    z=.006+(hb-.006)*i/23;r=.119+.026*i/23;b_=.0028*(math.exp(-((z-.145)/.004)**2)+math.exp(-((z-.187)/.004)**2));P.append((r+b_,z,'galv',.03+.9*i/23))
P+=[(.1485,hb+.001,'galv',.95),(.1505,hb+.005,'galv',.97),(.1485,hb+.009,'galv',.99),(.1455,hb+.007,'cement',.0,1)]
P+=[(.1435,hb+.013,'cement',.12),(.137,hb+.0205,'cement',.30),(.128,hb+.0235,'cement',.48),(.117,hb+.0215,'cement',.66),(.1075,hb+.014,'cement',.85),(.1045,hb+.004,'clay',.0,1)]
P+=[(.100,.205,'clay',.2),(.092,.178,'clay',.4),(.083,.152,'clay',.6),(.081,.137,'clay',.7),(.086,.118,'clay',.8),(.090,.08,'clay',.9),(.090,.03,'clay',1),(.0,.024,'clay',1)]
g.lathe(P,120,lambda a,z:dent(3,.0032)(a,z)*(1 if z>.004 else 0));st=g.done(50)
# mouth: low arch cut right through the wall
c=G('cut');n=14;pr=[(-.048,.026),(.048,.026)]+[(.048*math.cos(a),.066+.032*math.sin(a)) for a in [pi*i/n for i in range(n+1)]]
for y in(-.20,-.060):c.v+=[Vector((x*(1.0 if y<-.1 else .86),y,z if y<-.1 else .030+(z-.026)*.92)) for x,z in pr]
k=len(pr);c.face(tuple(range(k)),[(.5,.5)]*k,'clay');c.face(tuple(range(2*k-1,k-1,-1)),[(.5,.5)]*k,'clay')
for i in range(k):j=(i+1)%k;c.face((i,i+k,j+k,j),[(i/k*.4,.1),(i/k*.4,.35),((i+1)/k*.4,.35),((i+1)/k*.4,.1)],'clay')
co=c.done(30);bm=bmesh.new();bm.from_mesh(co.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(co.data)
bm=bmesh.new();bm.from_mesh(st.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(st.data)
b=st.modifiers.new('b','BOOLEAN');b.object=co;b.operation='DIFFERENCE';b.solver='EXACT';b.material_mode='TRANSFER'
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(st.evaluated_get(dg));st.modifiers.clear();st.data=me;bpy.data.objects.remove(co);print('stove mats',[m.name for m in me.materials],len(me.polygons))
# things joined to it
g=G('s2')
for q in range(3): # three rounded pot supports standing on the inner lip
    a=pi/2+q*tau/3;ca,sa=math.cos(a),math.sin(a);rt=Vector((-sa,ca,0));ou=Vector((ca,sa,0))
    def f(u,v,ou=ou,rt=rt,q=q):
        th=u*tau;ph=(v-.0)*pi/2*.999;rr=math.cos(ph)**.45;hz=.246+.032*math.sin(ph)**.8;w=.021*rr;d=.019*rr;p=ou*(.118+math.cos(th)*d)+rt*math.sin(th)*w;return p+Vector((0,0,hz+.0015*N3(u*6,v*4,q,2)))
    g.grid(f,18,8,'cement',lambda u,v:(u*.35,.45+.4*v))
for s in(-1,1): # bail handles, one each side
    pt=[(s*(.150+.020*math.sin(t*pi)),-.040+.080*t,.205-.040*math.sin(t*pi)) for t in [i/12 for i in range(13)]];g.tube(pt,.0019,'wire',7)
    for y in(-.04,.04):g.box((s*.1475,y,.206),(.006,.014,.020),'galv')
lip=[(-.050,.024),(.050,.024)]+[(.050*math.cos(a),.066+.034*math.sin(a)) for a in [pi*i/16 for i in range(17)]]
g.tube([(x,-math.sqrt(max(0,(.119+.026*z/.232)**2-x*x))-.0008,z) for x,z in lip],.0016,'galv',6,closed=True)
g.done(50)
g=G('grate') # rang phueng: thick clay disc with holes
g.lathe([(.0,.136,'clay',.5),(.083,.136,'clay',.6),(.0835,.150,'clay',.7),(.0,.150,'clay',.9)],48);gr=g.done(30)
c=G('cut2')
for r_,n_ in((0,1),(.032,6),(.060,11)):
    for i in range(n_):c.lathe([(.0,.12,'clay',0),(.0068,.12,'clay',0),(.0068,.17,'clay',.2),(0,.17,'clay',.2)],10,mtx=Matrix.Translation((r_*math.cos(i/n_*tau),r_*math.sin(i/n_*tau),0)))
co=c.done(30);
for o in(co,gr):bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data)
b=gr.modifiers.new('b','BOOLEAN');b.object=co;b.operation='DIFFERENCE';b.solver='EXACT';bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(gr.evaluated_get(bpy.context.evaluated_depsgraph_get()));gr.modifiers.clear();gr.data=me;bpy.data.objects.remove(co)
g=G('ashheap')
g.grid(lambda u,v:((v*.088)*math.cos(u*tau)*(1 if v<1 else 1),-(v*.088)*math.sin(u*tau),.0262+.020*(1-v**2)*(1+.5*N3(u*3,v*3,1,2))),40,10,'ash')
g.grid(lambda u,v:((.5-u)*.086,-.050-.066*v-.004*N3(u*6,3,1),.034+.012*(1-v)*(.6+.6*N3(u*5,v*3,7))+.004*N3(u*14,v*9,3)-.006*max(0,v-.7)/.3),24,14,'ash')
g.done(80)
# charcoal: sticks and split lumps from small wood, not pressed bricks
def lump(g,L,r,mtx,seed,m='char'):
    b=len(g.v);sg=11;nl=5;sq=[1+.22*N3(j,seed,0,1.7) for j in range(sg)];fl=R.random()*tau;bend=R.uniform(-.12,.12)
    for i in range(nl+1):
        t=i/nl
        for j in range(sg):
            a=j/sg*tau;q=r*sq[j]*(1-.10*abs(2*t-1)**3)*(1+.10*N3(j*2,i*2,seed,.9))*(1-.38*max(0,math.cos(a-fl))**2);z=(t-.5)*L+(.004*N3(j*1.7,seed,i,1.3) if i in(0,nl) else 0);g.v.append(mtx@Vector((q*math.cos(a)+bend*L*(4*t*(1-t)-.5),q*math.sin(a),z)))
    u0,v0=R.random(),R.random()*.5
    for i in range(nl):
        for j in range(sg):k=(j+1)%sg;a,c=b+i*sg,b+(i+1)*sg;g.face((a+j,a+k,c+k,c+j),[(u0+j/sg*.35,v0+i/nl*.4),(u0+(j+1)/sg*.35,v0+i/nl*.4),(u0+(j+1)/sg*.35,v0+(i+1)/nl*.4),(u0+j/sg*.35,v0+(i+1)/nl*.4)],m)
    for i,s in((0,-1),(nl,1)):
        cx=len(g.v);g.v.append(mtx@Vector((bend*L*-.5,0,s*L/2+s*.001)))
        for j in range(sg):k=(j+1)%sg;a=b+i*sg;f=(cx,a+k,a+j) if s<0 else(cx,a+j,a+k);g.face(f,[(u0+.1,v0+.1),(u0+.12,v0+.1),(u0+.12,v0+.12)],m)
def heap(n,num,base,rad,layers,dz,lr=(.045,.085),rr=(.010,.0175)):
    g=G(n);k=0
    for l in range(layers):
        for i in range(num):
            L=R.uniform(*lr);r=R.uniform(*rr);a=(i+R.uniform(-.3,.3))/num*tau+l*.9;d=rad(l)*R.uniform(.25,1);yaw=R.random()*pi;tilt=pi/2+R.uniform(-.30,.30)
            x,y=d*math.cos(a),d*math.sin(a);e=L/2*.9;f=max(math.hypot(x+e*math.sin(yaw),y-e*math.cos(yaw)),math.hypot(x-e*math.sin(yaw),y+e*math.cos(yaw)));lim=rad(l)+.034
            if f>lim:x*=lim/f*.75;y*=lim/f*.75;L*=.85
            k+=1;lump(g,L,r,Matrix.Translation((x,y,base+dz*l+R.uniform(-.003,.004)))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(tilt,4,'X'),k*3.1)
    return g
heap('coals',7,.166,lambda l:.038+.012*l,5,.0175).done(35)
g=G('coalbits') # a few spent bits and one live crumb by the mouth
for i in range(7):lump(g,R.uniform(.010,.022),R.uniform(.004,.007),Matrix.Translation((R.uniform(-.05,.06),-.155-R.random()*.06,.004))@Euler((R.random()*6,R.random()*6,R.random()*6)).to_matrix().to_4x4(),i)
g.done(35)

# ================= rice steamer: narrow-necked aluminium pot, cone basket, lid, wet cloth round the joint. stands on z=0
g=G('pot')
P=[(.0,.0,'alu',0),(.066,.0,'alu',.03),(.082,.006,'alu',.07),(.096,.022,'alu',.14),(.1035,.044,'alu',.24),(.104,.064,'alu',.33),(.098,.086,'alu',.43),(.085,.106,'alu',.53),(.071,.121,'alu',.61),(.0645,.134,'alu',.67),(.0650,.146,'alu',.73),(.0735,.160,'alu',.80),(.087,.173,'alu',.88),(.0985,.181,'alu',.95),(.1020,.1835,'alu',.98),(.1020,.1862,'alu',1),(.0985,.1850,'alu2',.0,1),(.086,.1765,'alu2',.2),(.0725,.1635,'alu2',.4),(.0635,.148,'alu2',.6),(.0628,.134,'alu2',.8),(.070,.119,'alu2',1)]
g.lathe(P,96,dent(9,.0016));g.done(50)
g=G('basket') # huat: woven cone, blunt tip down in the neck
P=[(.0,.095,'cone',0),(.022,.096,'cone',.03),(.034,.102,'cone',.08)]+[(.034+(.136-.034)*(i/14)**.92,.102+.232*i/14,'cone',.08+.90*i/14) for i in range(1,15)];P+=[(.133,.334,'cone',.98)]+[(.032+(.133-.032)*(i/8)**.92,.104+.230*i/8,'cone',.08+.90*i/8) for i in range(7,-1,-1)]
g.lathe(P,96,dent(21,.0016))
ring=lambda r,z,n=64,ph=0,w=0:[(r*math.cos(i/n*tau),r*math.sin(i/n*tau),z+w*math.sin(i/n*tau*9+ph)) for i in range(n)]
g.tube(ring(.1375,.331),.0042,'rim',8,closed=True);g.tube(ring(.1325,.331),.0036,'rim',8,closed=True);g.tube(ring(.135,.3365),.0030,'rim',8,closed=True)
n=44
for i in range(n): # rattan lashing over the rim
    a=i/n*tau;pt=[]
    for t in range(7):
        b_=t/6*pi;da=.055*(t/6-.5);r=.135+.0072*math.cos(b_);pt.append((r*math.cos(a+da),r*math.sin(a+da),.329+.0095*math.sin(b_)))
    g.tube(pt,.0013,'string',5)
g.done(50)
g=G('ragring') # damp cloth packed round the joint so the steam goes through the rice
g.grid(lambda u,v:(lambda a,b:(lambda r:((r)*math.cos(a),(r)*math.sin(a),.187+.0095*math.sin(b)+.0030*math.sin(a*7+1)+.004*N3(math.cos(a)*3,math.sin(a)*3,b,1.6)))(.0905+(.0125+.004*N3(math.cos(a)*4,math.sin(a)*4,b,1.3)+.0018*math.sin(a*31+b*2))*math.cos(b)))(u*tau,v*tau),110,12,'cloth',lambda u,v:(u*4,v*.5))
g.grid(lambda u,v:((.103+.004*math.sin(v*3)+.0015*math.sin(u*9))*math.cos(-1.05+.24*u*(1-.25*v)),(.103+.004*math.sin(v*3)+.0015*math.sin(u*9))*math.sin(-1.05+.24*u*(1-.25*v)),.186-.052*v),10,8,'cloth')
g.done(80)
g=G('lid') # domed aluminium lid resting inside the cone. origin at its rim
g.lathe([(.1175,.000,'alu2',0),(.1185,.002,'alu2',.05),(.1165,.004,'alu2',.1),(.104,.0065,'alu2',.25),(.102,.0095,'alu2',.3),(.080,.0185,'alu2',.5),(.050,.0265,'alu2',.7),(.020,.0305,'alu2',.9),(.0,.031,'alu2',1)],80,dent(33,.0012))
g.lathe([(.0,.030,'char',0),(.007,.030,'char',0),(.0065,.036,'char',.1),(.0135,.041,'char',.2),(.0160,.048,'char',.3),(.0140,.054,'char',.4),(.0,.057,'char',.5)],24);g.done(50)

# ================= wire grill with handle, banana-leaf parcels
g=G('grill');g.tube(ring(.133,0,72),.0021,'wire',7,closed=True);g.tube(ring(.066,-.0018,48),.0013,'wire',6,closed=True)
for i in range(-8,9):
    x=i*.0152;L=math.sqrt(.133**2-x*x);g.tube([(x,-L,.0016),(x,-L*.5,.001),(x,0,.0004),(x,L*.5,.001),(x,L,.0016)],.0012,'wire',5)
for x in(-.045,.045):L=math.sqrt(.133**2-x*x);g.tube([(-L,x,-.0012),(L,x,-.0012)],.0014,'wire',5)
g.tube([(-.014,.131,0),(-.012,.18,.004),(-.012,.265,.010),(0,.278,.011),(.012,.265,.010),(.012,.18,.004),(.014,.131,0)],.0021,'wire',7);g.done(50)
def parcel(n,seed,L=.112,W=.058,H=.0205): # folded packet: flat pillow, folded ends, tied with a strip
    g=G(n);sp=lambda a,e:math.copysign(abs(a)**e,a)
    def f(u,v):
        t=2*u-1;a=v*tau;end=1-abs(t)**5.0;w=W/2*(.80+.20*end)*(1+.03*N3(t*3,seed,1,1));h=H/2*max(.12,(1-abs(t)**3.2))*(1+.30*N3(t*2.2,math.cos(a),seed,1.3))
        x=t*L/2;y=w*sp(math.cos(a),.62);z=h*sp(math.sin(a),.8)+.0010*math.sin(y*900+seed)*(1 if math.sin(a)>0 else .3)+.0016*N3(x*60,y*60,seed,1);return(x,y,z+(.004*max(0,abs(t)-.82)/.18 if t>0 else 0))
    g.grid(f,34,30,'leaf',lambda u,v:(.06+.55*v+seed*.17,.05+u*.55+seed*.21))
    # the leaf edge folded over the top, and the bamboo-strip tie
    g.grid(lambda u,v:((u-.5)*L*.93,-W*.10+v*W*.46,H/2*(1.02-abs(2*u-1)**3.2*.95)+.0012+.0030*(1-v)*(.6+.8*N3(u*4,seed,2,1.5))-.0055*v*v),24,6,'leaf',lambda u,v:(.62+.3*v,.08+u*.5+seed*.13))
    x0=.008*(seed%3-1);g.tube([(x0,W*.505*sp(math.cos(a),.62),(H*.60)*sp(math.sin(a),.8)) for a in [i/22*tau for i in range(22)]],.0013,'string',5,closed=True)
    g.tube([(x0,.004,H*.58),(x0+.010,.010,H*.80),(x0+.016,.018,H*.70)],.0011,'string',5);return g.done(60)
for i in range(4):parcel('parcel%d'%i,i+1,L=.112+.006*(i%2),W=.056+.004*((i+1)%2))

# ================= hand things. fan: handle axis +z, origin where the hand holds; blade above. tongs: jaws up +z
g=G('fan')
def fb(u,v): # shield shape, one corner cut to the handle, slightly bowed
    w=.110*(.62+.55*math.sin((v*.80+.14)*pi)**.8);x=(u-.5)*2*w;return(x,.010*math.cos(x*12)+.003*N3(u*3,v*3,2,1),.055+.235*v+.012*math.cos((u-.5)*pi)*(v*2-1))
g.grid(fb,24,24,'fan');E=[fb(0,i/20) for i in range(21)]+[fb(i/14,1) for i in range(1,15)]+[fb(1,1-i/20) for i in range(1,21)]+[fb(1-i/14,0) for i in range(1,14)];g.tube(E,.0030,'rim',6,closed=True)
g.tube([(0,.007,-.085),(0,.006,0),(0,.009,.10),(0,.013,.285)],lambda t:.0085*(1-.55*t),'bam',10);g.done(50)
g=G('tongL')
def tong(s): # one arm of split-bamboo tongs, from the bend down to the tip
    def f(u,v):
        z=-.10+.40*v;w=.0085*(1-.28*v);x=s*(.0030+.024*math.sin(min(1,v*1.25)*pi*.55)-.014*max(0,v-.72)/.28);a=u*tau;return(x+.0024*math.sin(a)*(1+.4*(1-v)),w*math.cos(a),z)
    return f
g.grid(tong(1),12,26,'bam',lambda u,v:(u,1-v));g.done(70);g=G('tongR');g.grid(tong(-1),12,26,'bam',lambda u,v:(u+.3,1-v));g.tube([(0,.0088*math.cos(a),-.092+.0*a) if 0 else(.0062*math.sin(a),.0098*math.cos(a),-.085) for a in [i/14*tau for i in range(14)]],.0013,'string',5,closed=True);g.done(70)

# ================= seat, side log, sack
g=G('stool')
for c_,d in(((0,0,.205),(.27,.235,.028)),):g.box(c_,d,'red')
for sx in(-1,1):
    for sy in(-1,1):
        b=len(g.v)
        for z in(0,.198):
            k=1-z/.198;cx,cy=sx*(.108+.026*k),sy*(.090+.026*k)
            for dx,dy in((-1,-1),(1,-1),(1,1),(-1,1)):g.v.append(Vector((cx+dx*.0165,cy+dy*.0165,z)))
        for i in range(4):j=(i+1)%4;g.face((b+i,b+j,b+4+j,b+4+i),[(0,0),(1,0),(1,1),(0,1)],'red')
        g.face((b+3,b+2,b+1,b),[(0,0)]*4,'red');g.face((b+4,b+5,b+6,b+7),[(0,0)]*4,'red')
for s in(-1,1):g.box((s*.114,0,.150),(.012,.17,.024),'red');g.box((0,s*.097,.150),(.21,.012,.024),'red')
g.done(35,weld=.00001,bev=.0035)
g=G('log');wl=lambda a,z:.010*N3(math.cos(a),math.sin(a),4,1.5)+.0045*N3(math.cos(a)*6,math.sin(a)*6,z*9,1)
g.lathe([(.138,.0,'bark',0),(.136,.03,'bark',.15),(.133,.09,'bark',.5),(.134,.15,'bark',.8),(.130,.172,'bark',1)],64,wl)
b=len(g.v);sg=64
for i in range(sg+1):a=i/sg*tau+pi/2;q=.130+wl(a,.172);g.v.append(Vector((q*math.cos(a),q*math.sin(a),.172)));q=.126+wl(a,.172);g.v.append(Vector((q*math.cos(a),q*math.sin(a),.1755)))
g.v.append(Vector((0,0,.1755)));ce=len(g.v)-1
for i in range(sg):
    U=lambda k,r:(.5+r*math.cos(k/sg*tau),.5+r*math.sin(k/sg*tau));p=b+i*2;g.face((p,p+2,p+3,p+1),[U(i,.5),U(i+1,.5),U(i+1,.47),U(i,.47)],'rings');g.face((p+1,p+3,ce),[U(i,.47),U(i+1,.47),(.5,.5)],'rings')
g.done(50)
g=G('bag') # half-used sack of charcoal, mouth rolled down
def bg(a,v):
    z=.33*v;r=.128*(1+.16*math.sin(min(1,v*1.1)*pi)-.05*v);sq=1/max(abs(math.cos(a)),abs(math.sin(a)))**.45;w=.013*N3(math.cos(a)*2,math.sin(a)*2,v*4,1.4)+.007*math.sin(a*5+v*7)*v+.004*N3(math.cos(a)*7,math.sin(a)*7,v*11,1);q=(r+w)*sq;return Vector((q*math.cos(a)*1.10,q*math.sin(a)*.80,z*(1+.05*math.sin(a*2+1))))
g.grid(lambda u,v:bg(u*tau,min(1,v)),72,30,'sack',lambda u,v:(u*1.6,v*.75))
def roll(u,v):
    p=bg(u*tau,1);n_=Vector((p.x,p.y,0)).normalized();b_=v*5.2-.4;q=.0125*(1-.05*v)*(1+.28*N3(math.cos(u*tau)*4,math.sin(u*tau)*4,v,1.5));return p+n_*(q-q*math.cos(b_)+.0)+Vector((0,0,q*math.sin(b_)+.012*N3(math.cos(u*tau)*2,math.sin(u*tau)*2,3,1.3)))
g.grid(roll,72,10,'sack',lambda u,v:(u*1.6,.75+v*.10));g.grid(lambda u,v:tuple(bg(-u*tau,.90)*(v*.97)+Vector((0,0,.262*(1-v*.97)))),40,4,'char',lambda u,v:(u,v*.5));g.done(70)
q=heap('bagcoal',9,.275,lambda l:.075-.022*l,3,.020,(.06,.11),(.012,.020));q.done(35)

# ================= food round him
g=G('gpot') # small soup pot: aluminium, two ears, smoke-black foot
g.lathe([(.0,.0,'alu',.05),(.076,.0,'alu',.16),(.086,.008,'alu',.24),(.0915,.03,'alu',.42),(.0935,.072,'alu',.70),(.0945,.088,'alu',.90),(.0990,.0905,'alu',.96),(.0990,.0925,'alu',1),(.0935,.091,'alu2',.1),(.0920,.07,'alu2',.5),(.0905,.05,'alu2',.9)],72,dent(50,.0013))
for s in(-1,1):g.tube([(s*(.096+.017*math.sin(t*pi)),-.026+.052*t,.076) for t in [i/8 for i in range(9)]],.0030,'alu2',8)
g.grid(lambda u,v:(v*.0915*math.cos(u*tau),-v*.0915*math.sin(u*tau),.0665+.0010*N3(u*9,v*5,1,1)),48,6,'broth')
for i in range(15): # stewed mustard leaves lying in the broth
    a=R.random()*tau;d=.066*math.sqrt(R.random());yw=R.random()*tau;s=R.uniform(.7,1.2);X=Vector((math.cos(yw),math.sin(yw),0));Y=Vector((-X.y,X.x,0));C=Vector((d*math.cos(a),d*math.sin(a),.0685+R.random()*.006));k=i*2.3
    g.grid(lambda u,v:tuple(C+X*((u-.5)*.062*s)+Y*((v-.5)*.040*s*(.35+math.sin(min(1,u*1.05)*pi)))+Vector((0,0,.007*N3(u*3,v*3,k,1.6)+.0035*math.sin(v*14+k)*u))),12,8,'green')
    g.tube([tuple(C+X*(t*.050*s-.045*s)+Vector((0,0,.0030+.004*N3(t*2,k,0,1)))) for t in(0,.33,.66,1)],lambda t:.0046*(1-.6*t),'stem',7)
for i in range(8): # pork belly with its white fat
    a=i*2.4+.5;d=.022+.042*R.random();rot=Matrix.Translation((d*math.cos(a),d*math.sin(a),.071+R.random()*.003))@Euler((R.uniform(-.4,.4),R.uniform(-.4,.4),R.random()*6)).to_matrix().to_4x4();
    for z0,z1,mm in((-.006,.004,'pork'),(.004,.0075,'fat')):g.grid(lambda u,v:tuple(rot@Vector(((.013+.004*N3(i,u*2,1))*math.copysign(abs(math.cos(u*tau))**.5,math.cos(u*tau))*min(1,2.6*v,2.6*(1-v)+.02),(.009+.003*N3(i,u*2,7))*math.copysign(abs(math.sin(u*tau))**.5,math.sin(u*tau))*min(1,2.6*v,2.6*(1-v)+.02),z0+(z1-z0)*min(1,max(0,(v-.3)/.4))))),16,8,mm)
g.done(50)
g=G('mortar')
g.lathe([(.0,.0,'mortar',0),(.050,.0,'mortar',.02),(.054,.006,'mortar',.06),(.050,.018,'mortar',.14),(.057,.045,'mortar',.35),(.070,.085,'mortar',.62),(.078,.108,'mortar',.78),(.079,.115,'mortar',.84),(.074,.119,'mortar',.9),(.068,.115,'mortar',.95),(.056,.080,'mortar',.7),(.040,.055,'mortar',.5),(.0,.050,'mortar',.4)],64,dent(60,.0010))
g.grid(lambda u,v:(v*.0515*math.cos(u*tau),-v*.0515*math.sin(u*tau),.069+.0030*N3(math.cos(u*tau)*v*5,math.sin(u*tau)*v*5,2,1.4)+.0025*v*v),40,10,'dip')
for i in range(36):
    a=R.random()*tau;d=.045*math.sqrt(R.random());ro=Matrix.Translation((d*math.cos(a),d*math.sin(a),.0725))@Euler((R.random()*6,R.random()*6,R.random()*6)).to_matrix().to_4x4();g.box((0,0,0),(R.uniform(.004,.010),.0035,.0016),R.choice(['chili','chili','dip','green','fat']),ro)
ax=Vector((.42,-.10,.90)).normalized();p0=Vector((-.012,.004,.072));g.tube([tuple(p0+ax*(.19*t)) for t in(0,.04,.12,.25,.6,.9,.97,1)],lambda t:.0165*(.72 if t<.02 else 1.0 if t<.2 else .72 if t<.8 else .78 if t<.98 else .55),'bam',14);g.done(50)
g=G('ricebox') # kong khao: lidded woven basket on a wooden cross foot, with a carrying cord
g.lathe([(.0,.018,'box',0),(.055,.018,'box',.05),(.066,.030,'box',.12),(.073,.060,'box',.4),(.072,.092,'box',.7),(.070,.100,'box',.8)],64,dent(70,.0012));g.lathe([(.0745,.084,'box',.1),(.0765,.086,'box',.12),(.0765,.112,'box',.35),(.070,.130,'box',.6),(.050,.142,'box',.8),(.0,.147,'box',1)],64,dent(71,.0012))
g.tube(ring(.0768,.0865,56),.0026,'rim',7,closed=True);g.tube(ring(.071,.0265,56),.0030,'rim',7,closed=True);g.box((0,0,.010),(.135,.016,.018),'bam');g.box((0,0,.0101),(.016,.135,.018),'bam')
for s in(-1,1):g.tube([(s*.077,0,.045),(s*.080,.002,.08),(s*.078,.004,.115),(s*.050,.006,.156+.004*s),(0,.004,.163)],.0022,'string',6)
g.done(50)
g=G('bowl');g.lathe([(.0,.004,'enamel',.05),(.030,.004,'enamel',.08),(.031,.0,'enamel',.1),(.035,.0,'enamel',.12),(.036,.007,'enamel',.15),(.058,.024,'enamel',.45),(.071,.048,'enamel',.85),(.0745,.0565,'enamel',.98),(.0730,.0572,'enamel',1),(.0695,.048,'enamel',.86),(.056,.026,'enamel',.4),(.030,.0095,'enamel',.1),(.0,.008,'enamel',0)],64);g.done(50)
g=G('tray');g.lathe([(.0,.003,'enamel',.05),(.105,.003,'enamel',.5),(.112,.006,'enamel',.6),(.133,.0185,'enamel',.90),(.1375,.0205,'enamel',.98),(.1370,.0222,'enamel',1),(.132,.0205,'enamel',.9),(.110,.0085,'enamel',.6),(.0,.0055,'enamel',.1)],72,dent(80,.0008));g.done(50)
g=G('leafsheet') # piece of fresh banana leaf under the waiting parcels
g.grid(lambda u,v:((u-.5)*.215,(v-.5)*.150,.0105+.014*max(0,abs(u-.5)*2-.80)/.2+.0025*math.sin(u*9)+.004*N3(u*3,v*3,5,1)),26,16,'fresh',lambda u,v:(v*.6,u*.8));g.done(80)

# ================= soft shading worked out once, kept on the corners (attribute _AOV)
sets=[(['stove','s2','grate','ashheap','coals','coalbits'],1),(['pot','basket','ragring'],0),(['lid'],0),(['grill'],0),(['parcel%d'%i for i in range(4)],0),(['fan'],0),(['tongL','tongR'],0),(['stool'],1),(['log'],1),(['bag','bagcoal'],1),(['gpot'],1),(['mortar'],1),(['ricebox'],1),(['bowl'],1),(['tray','leafsheet'],1)]
dirs=[];k=56
for i in range(k):z=(i+.5)/k;a=i*2.399963;r=math.sqrt(1-z);dirs.append(Vector((r*math.cos(a),r*math.sin(a),math.sqrt(z))))
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for names,gnd in sets:
    V_=[];F_=[]
    for n in names:
        me=bpy.data.objects[n].data;b=len(V_);V_+=[v.co.copy() for v in me.vertices];F_+=[tuple(b+i for i in p.vertices) for p in me.polygons]
    if gnd:b=len(V_);V_+=[Vector((x,y,-.0005)) for x,y in((-2,-2),(2,-2),(2,2),(-2,2))];F_.append((b,b+1,b+2,b+3))
    t=BVHTree.FromPolygons(V_,F_)
    for n in names:
        me=bpy.data.objects[n].data;at=me.attributes.new('_AOV','FLOAT','POINT');o=[]
        for v in me.vertices:
            nn=v.normal;q=Vector((0,0,1)).rotation_difference(nn);c=0
            for d in dirs:
                h=t.ray_cast(v.co+nn*.0016,q@d,.30);c+=1 if h[0] is None else min(1,(h[3]/.30)**.7)
            o.append(c/k)
        at.data.foreach_set('value',o)
for o in S.objects:print(o.name,len(o.data.vertices),len(o.data.polygons))
bpy.ops.export_scene.gltf(filepath='/home/claude/hm/work_cook/site/assets/cook.glb',export_format='GLB',export_yup=True,export_attributes=True,export_image_format='WEBP',export_image_quality=88,export_apply=False,export_animations=False)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/hm/work_cook/blend/cook.blend')
