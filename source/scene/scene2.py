import bpy,bmesh,math,random,numpy as np
from mathutils import Vector,Matrix,noise,Euler
R=random.Random(7);T='/home/claude/hm/tex2/'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;ENV=bpy.data.collections.new('Env');S.collection.children.link(ENV)
def img(n,data=False):
    i=bpy.data.images.load(T+n+'.png',check_existing=True)
    if data:i.colorspace_settings.name='Non-Color'
    return i
def mat(name,tex,tint=(1,1,1),bri=1,rough=None,nrm=1,sat=1,alpha=False,trans=0,var=0,box=None,rtex=True,dust=0,mix2=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;N=n.nodes;L=n.links;b=N['Principled BSDF']
    def add(t,**k):
        x=N.new(t)
        for a,v in k.items():setattr(x,a,v)
        return x
    vec=None
    if box:
        g=add('ShaderNodeNewGeometry');mp=add('ShaderNodeMapping');mp.inputs['Scale'].default_value=(box,)*3;L.new(g.outputs['Position'],mp.inputs[0]);vec=mp.outputs[0]
    def T_(nm,d=False):
        t=add('ShaderNodeTexImage');t.image=img(nm,d)
        if box:t.projection='BOX';t.projection_blend=.3;L.new(vec,t.inputs[0])
        return t
    c=T_(tex+'_c');h=add('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=bri;L.new(c.outputs[0],h.inputs['Color'])
    mu=add('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mu.inputs[0].default_value=1;L.new(h.outputs[0],mu.inputs[6]);mu.inputs[7].default_value=(*tint,1);out=mu.outputs[2]
    if var:
        oi=add('ShaderNodeAttribute',attribute_name='v');mr=add('ShaderNodeMapRange');mr.inputs[3].default_value=1-var;mr.inputs[4].default_value=1+var;L.new(oi.outputs['Fac'],mr.inputs[0])
        m2=add('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');m2.inputs[0].default_value=1;L.new(out,m2.inputs[6]);L.new(mr.outputs[0],m2.inputs[7]);out=m2.outputs[2]
    if dust:
        g=add('ShaderNodeNewGeometry');sp=add('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],sp.inputs[0]);nz=add('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.2;nz.inputs['Detail'].default_value=9;L.new(g.outputs['Position'],nz.inputs[0])
        r=add('ShaderNodeMapRange');r.inputs[1].default_value=.42;r.inputs[2].default_value=.68;r.inputs[4].default_value=dust;L.new(nz.outputs[0],r.inputs[0])
        m3=add('ShaderNodeMix',data_type='RGBA');L.new(r.outputs[0],m3.inputs[0]);L.new(out,m3.inputs[6]);m3.inputs[7].default_value=(mix2 or (.42,.25,.14))+(1,);out=m3.outputs[2]
    L.new(out,b.inputs['Base Color'])
    if nrm:
        t=T_(tex+'_n',True);nm=add('ShaderNodeNormalMap');nm.inputs[0].default_value=nrm;L.new(t.outputs[0],nm.inputs[1]);L.new(nm.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough or .85;b.inputs['Specular IOR Level'].default_value=.3
    if alpha:L.new(c.outputs[1],b.inputs['Alpha'])
    if trans:
        tr=add('ShaderNodeBsdfTranslucent');L.new(out,tr.inputs[0]);ms=add('ShaderNodeMixShader');ms.inputs[0].default_value=trans;tp=add('ShaderNodeBsdfTransparent');m4=add('ShaderNodeMixShader')
        b.inputs['Alpha'].default_value=1
        for l in list(b.inputs['Alpha'].links):L.remove(l)
        L.new(b.outputs[0],ms.inputs[1]);L.new(tr.outputs[0],ms.inputs[2]);L.new(c.outputs[1],m4.inputs[0]);L.new(tp.outputs[0],m4.inputs[1]);L.new(ms.outputs[0],m4.inputs[2]);L.new(m4.outputs[0],N['Material Output'].inputs[0])
    return m
def flat(name,c,r=.7,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal;return m
M=dict(
 wall=mat('wall','planks',(1,.72,.58),.62,var=.38,sat=.95,nrm=1.3),
 wall2=mat('wall2','planks2',(1,.80,.66),.72,var=.35,nrm=1.3),
 pale=mat('pale','planks',(1,.80,.55),1.45,var=.2),
 beam=mat('beam','planks2',(1,.78,.60),.8,var=.3,nrm=1.2),
 bark=mat('bark','bark',(1,.85,.72),1.25,var=.45,nrm=1.4),
 post=mat('post','plaster',(1,.93,.85),.95,box=.5),
 rust=mat('rust','rust',(.62,.42,.34),.75,rough=.65,var=.15),
 fibre=mat('fibre','plaster',(1,.88,.74),.75,var=.18,dust=.55,mix2=(.16,.085,.05)),
 road=mat('road','asphalt',(1,.70,.50),.92,box=.42,dust=.62,mix2=(.40,.225,.125),nrm=.9),
 mud=mat('mud','mud',(1,.70,.50),1.15,box=.45,dust=.6,mix2=(.44,.235,.125),nrm=1.1),
 mango=mat('mango','leaf_mango',(.95,1,.7),.95,trans=.38,rough=.45,nrm=0,var=.35),
 jac=mat('jac','leaf_jac',(1,1,.7),1.0,trans=.4,rough=.5,nrm=0,var=.35),
 fern=mat('fern','leaf_fern',(1,.95,.6),1.1,trans=.35,nrm=0,var=.3),
 frond=mat('frond','leaf_frond',(1,1,.7),1,trans=.4,rough=.4,nrm=0,var=.2),
 grass=mat('grassc','leaf_grass',(1.0,.86,.5),1.25,trans=.3,nrm=0,var=.4),
 weed=mat('weed','leaf_weed',(1,.95,.7),1,trans=.35,nrm=0,var=.3),
 blue=mat('bluesheet','rust',(.18,.42,.85),1.1,rough=.55),
 bamboo=flat('bamboo',(.33,.30,.10),.45),bambd=mat('bambd','planks2',(1,.83,.52),1.5,var=.3),
 wire=flat('wire',(.02,.02,.02)),dark=flat('dark',(.012,.009,.007)))
# end grain: photo wood colour modulated by growth rings
def endgrain():
    m=mat('end','planks2',(1,.74,.50),1.75,var=.35,nrm=.08);n=m.node_tree;N=n.nodes;L=n.links;b=N['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket
    uv=N.new('ShaderNodeUVMap');uv.uv_map='ring';w=N.new('ShaderNodeTexWave');w.wave_type='RINGS';w.rings_direction='Z';w.inputs['Scale'].default_value=2.6;w.inputs['Distortion'].default_value=2.2;w.inputs['Detail'].default_value=4;L.new(uv.outputs[0],w.inputs[0])
    r=N.new('ShaderNodeMapRange');r.inputs[3].default_value=.62;r.inputs[4].default_value=1.12;L.new(w.outputs[1],r.inputs[0]);x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(src,x.inputs[6]);L.new(r.outputs[0],x.inputs[7]);L.new(x.outputs[2],b.inputs['Base Color']);return m
M['end']=endgrain()
class B:  # mesh batch: faces with uv, material index, per-part random value
    def __init__(s,name,mats):s.n=name;s.m=mats;s.v=[];s.f=[];s.uv=[];s.mi=[];s.val=[];s.ring=[];s.sm=[]
    def face(s,vs,uvs,mi=0,val=.5,ring=None,sm=False):
        i=len(s.v);s.v+=[tuple(p) for p in vs];s.f.append(tuple(range(i,i+len(vs))));s.uv+=uvs;s.mi.append(mi);s.val.append(val);s.ring+=ring or [(0,0)]*len(vs);s.sm.append(sm)
    def done(s,smooth=False,bevel=0):
        me=bpy.data.meshes.new(s.n);me.from_pydata(s.v,[],s.f);u=me.uv_layers.new(name='uv');u.data.foreach_set('uv',np.array(s.uv,'f').ravel());u=me.uv_layers.new(name='ring');u.data.foreach_set('uv',np.array(s.ring,'f').ravel())
        me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
        a=me.attributes.new('v','FLOAT','FACE');a.data.foreach_set('value',np.array(s.val,'f'))
        for m in s.m:me.materials.append(M[m])
        me.polygons.foreach_set('material_index',s.mi)
        me.polygons.foreach_set('use_smooth',[smooth or q for q in s.sm]);o=bpy.data.objects.new(s.n,me);ENV.objects.link(o)
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5) if smooth else None;bm.to_mesh(me);bm.free()
        return o
ROWS={'planks': [148, 469, 789, 1103, 1419, 1732, 2044, 2358, 2674, 2990, 3309, 3619, 3935], 'planks2': [84, 667, 1285, 1869, 2444, 3031, 3598]}
def board(b,p0,p1,w,t,nrm,mi=0,warp=.006,tex='planks',scale=2.6,val=None):
    "a sawn board from p0 to p1; w wide, t thick; nrm = outward normal. UV strip lies inside one photographed board"
    p0,p1,nrm=Vector(p0),Vector(p1),Vector(nrm).normalized();d=(p1-p0);L=d.length;d/=L;s=d.cross(nrm).normalized()
    v=R.random() if val is None else val;rows=ROWS[tex];k=R.randrange(len(rows)-1);y0,y1=rows[k]/4096+.004,rows[k+1]/4096-.004;y0,y1=1-y1,1-y0;u0=R.random();n=max(1,int(L/.5));tw=R.uniform(-1,1)*warp;bow=R.uniform(-1,1)*warp*1.6
    e=.004;prof=[(-w/2,-t/2),(-w/2,t/2-e),(-w/2+e,t/2),(w/2-e,t/2),(w/2,t/2-e),(w/2,-t/2)];pv=[0,.03,.06,.94,.97,1]
    rings=[]
    for i in range(n+1):
        f=i/n;c=p0+d*(L*f)+nrm*(bow*math.sin(math.pi*f));tt=tw*(f-.5)*6;ww=1+.012*math.sin(f*9+k)
        rings.append([c+s*(a*ww)+nrm*(h+a*tt) for a,h in prof])
    for i in range(n):
        ua,ub=u0+i/n*L/scale,u0+(i+1)/n*L/scale
        for j in range(6):
            j2=(j+1)%6;va,vb=y0+(y1-y0)*pv[j],y0+(y1-y0)*(pv[j2] if j<5 else 0)
            b.face([rings[i][j],rings[i][j2],rings[i+1][j2],rings[i+1][j]],[(ua,va),(ua,vb),(ub,vb),(ub,va)],mi,v)
    for q in(0,n):b.face(rings[q] if q else rings[q][::-1],[(u0+a*.1,y0+(h+.02)*.3) for a,h in prof],mi,v)
def log(b,p0,p1,r0,r1,side=0,end=1,seg=14,split=False,val=None,rough=.08,ends=True):
    p0,p1=Vector(p0),Vector(p1);d=(p1-p0).normalized();a=d.orthogonal().normalized();c=d.cross(a);L=(p1-p0).length;v=R.random() if val is None else val;sd=R.random()*99;n=max(2,int(L/.18));u0=R.random();v0=R.random();ph=R.random()*6.28
    A=[ph+2*math.pi*i/seg for i in range(seg)];rr=[]
    for i in range(n+1):
        f=i/n;r=r0+(r1-r0)*f;m=p0+(p1-p0)*f+(a*math.sin(f*3+sd)+c*math.cos(f*2.3+sd))*r*.12
        rr.append([m+(a*math.cos(t)+c*math.sin(t))*r*(1+rough*(noise.noise((math.cos(t)*1.6+sd,math.sin(t)*1.6,f*L*3))*2)) for t in A])
    k=max(.12,r0*2*math.pi/.9)
    for i in range(n):
        for j in range(seg):
            q=(j+1)%seg;b.face([rr[i][j],rr[i][q],rr[i+1][q],rr[i+1][j]],[(u0+i/n*L/.9,v0+j/seg*k),(u0+i/n*L/.9,v0+(j+1)/seg*k),(u0+(i+1)/n*L/.9,v0+(j+1)/seg*k),(u0+(i+1)/n*L/.9,v0+j/seg*k)],side,v,sm=True)
    if ends:
        for q,rg in((0,rr[0][::-1]),(1,rr[-1])):
            c0=sum(rg,Vector())/seg;ox,oy=R.uniform(-.25,.25),R.uniform(-.25,.25);uu,vv=R.random(),R.random();sg=1.0
            b.face(rg,[(uu+(p-c0).dot(a)*1.3,vv+(p-c0).dot(c)*1.3) for p in rg],end,v,[((p-c0).dot(a)/r0*1.0+ox+3,(p-c0).dot(c)/r0+oy+3) for p in rg])
def splitlog(b,o,L,r,ang,axis,ends=(1,),val=None):
    "quarter-split firewood: wedge with two sawn faces and a bark back"
    axis=Vector(axis).normalized();a=axis.orthogonal().normalized();c=axis.cross(a);v=R.random() if val is None else val;w=R.uniform(1.2,2.2);o=Vector(o);seg=6
    pr=[(0,0)]+[(r*math.cos(ang+w*i/seg),r*math.sin(ang+w*i/seg)) for i in range(seg+1)];P=[[o+axis*z+a*x+c*y for x,y in pr] for z in(-L/2,L/2)];n=len(pr);u,q=R.random(),R.random()
    for j in range(n):
        k=(j+1)%n;bk=0<j<n-1;b.face([P[0][j],P[0][k],P[1][k],P[1][j]],[(u,q+j*.03),(u,q+j*.03+.05),(u+L/1.2,q+j*.03+.05),(u+L/1.2,q+j*.03)],0 if bk else 1,v)
    for P_ in(P[0][::-1],P[1]):b.face(P_,[(u+p.dot(a)*1.3,q+p.dot(c)*1.3) for p in P_],1,v,[(x/r+3,y/r+3) for x,y in (pr[::-1] if P_[0]!=P[1][0] else pr)])
# ---------- ground
def road_c(x):return -5.6+.012*x*x*(1 if x<0 else .15)-(.0 if x>0 else 0)
def base(x):return .105*x if x>0 else .055*x
def H(x,y):
    rc=road_c(x);d=y-rc;z=base(x)
    if abs(d)<2.35:return z
    if d>=2.35:
        k=min(1,(d-2.35)/2.2);k=k*k*(3-2*k);yard=max(-.75,min(.0,.05*(x+2)));
        if x>4.6:yard+= (x-4.6)*.18*min(1,(x-4.6)/2)
        zz=z+(yard-z)*k
        fm=max(0,1-max(0,abs(x+3.35)-1.35)/.7)*max(0,1-max(0,abs(y+1.95)-.8)/.45);zz+=(-.20-zz)*fm*fm*(3-2*fm)
        if y>7:zz-= (y-7)*.22
        return zz+.035*noise.fractal((x*.7,y*.7,3),1,2,4)*min(1,(d-2.35)*2)
    k=min(1,(-2.35-d)/1.5);return z+k*k*(.15+.4*max(0,-2.35-d-1.2))+.05*noise.noise((x,y,1))
def grid(name,xs,ys,f,m):
    v=[(x,y,f(x,y)) for y in ys for x in xs];W=len(xs);fa=[(j*W+i,j*W+i+1,(j+1)*W+i+1,(j+1)*W+i) for j in range(len(ys)-1) for i in range(W-1)]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],fa);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(fa));o=bpy.data.objects.new(name,me);ENV.objects.link(o);return o
g=grid('ground',np.concatenate([np.linspace(-46,-12,60),np.linspace(-11.8,9,330),np.linspace(9.2,34,60)]),np.concatenate([np.linspace(-14,-9,20),np.linspace(-8.9,6,230),np.linspace(6.3,60,60)]),lambda x,y:H(x,y)+(-.10 if abs(y-road_c(x))<2.2 else 0)+.018*noise.fractal((x*3,y*3,0),1,2,5),M['mud'])
xs=np.linspace(-40,30,560);v=[];f=[]
K=14
for i,x in enumerate(xs):
    for k in range(K+1):
        t=k/K*2-1;e=2.32+.10*noise.fractal((x*1.7,t*9 if abs(t)==1 else 0,5),1,2,4);v.append((x,road_c(x)+t*e,base(x)+.012-(.03 if abs(t)>.99 else 0)+.004*noise.noise((x*2,t*3,0))-(.008 if i%28==0 else 0)-(.010 if abs(t)<.01 else 0)))
for i in range(len(xs)-1):
    for k in range(K):q=i*(K+1)+k;f.append((q,q+K+1,q+K+2,q+1))
me=bpy.data.meshes.new('road');me.from_pydata(v,[],f);me.materials.append(M['road']);me.polygons.foreach_set('use_smooth',[1]*len(f));me.flip_normals();ENV.objects.link(bpy.data.objects.new('road',me))
# ---------- main house: x 0..4.3, y 0..5.2, floor 1.75
FX,FY,FZ,WH=4.3,5.2,1.75,2.25;cx=FX/2;RP=1.02
def rz(x):return FZ+WH+RP*(1-abs(x-cx)/(cx))
W=B('house',['wall','wall2','beam','pale','dark'])
def vwall(p0,p1,z0,ztop,nrm,mi=0,skip=None,w0=.15,w1=.24):
    p0,p1=Vector(p0),Vector(p1);d=(p1-p0);L=d.length;d/=L;s=0
    while s<L-.02:
        w=min(R.uniform(w0,w1),L-s);c=p0+d*(s+w/2);zt=min(ztop(s),ztop(s+w)) if callable(ztop) else ztop
        segs=[(z0+R.uniform(-.025,.01),zt)]
        if skip and s+w>skip[0] and s<skip[1]:segs=[(z0,skip[2]),(skip[3],zt)]
        for a,b_ in segs:
            if b_-a>.05:board(W,(c.x,c.y,a),(c.x,c.y,b_),w-R.uniform(.002,.009),.022,Vector(nrm)+Vector((R.uniform(-.02,.02),R.uniform(-.02,.02),0)),mi,tex='planks' if mi!=1 else 'planks2')
        s+=w
win=(.95,1.75,FZ+.95,FZ+1.8)
vwall((0,0,0),(FX,0,0),FZ-.08,FZ+1.83,(0,-1,0),skip=win)
vwall((.0,-.03,0),(FX,-.03,0),FZ+1.80,lambda s:rz(s)-.07,(0,-1,0))
vwall((0,FY,0),(0,0,0),FZ-.08,FZ+WH-.05,(-1,0,0));vwall((FX,0,0),(FX,FY,0),FZ-.08,FZ+WH-.05,(1,0,0),1);vwall((0,FY,0),(FX,FY,0),FZ-.08,lambda s:rz(s)-.07,(0,1,0))
# window: frame, one open side, one pale shutter
x0,x1,z0,z1=win
for a,b_ in(((x0,z0),(x1,z0)),((x0,z1),(x1,z1)),((x0,z0),(x0,z1)),((x1,z0),(x1,z1))):board(W,(a[0],-.035,a[1]),(b_[0],-.035,b_[1]),.06,.045,(0,-1,0),3,.002)
for i in range(3):board(W,(x0+.46+i*.115,-.02,z0+.03),(x0+.46+i*.115,-.02,z1-.03),.112,.02,(0,-1,0),3,.002)
W.face([(x0,.25,z0),(x1,.25,z0),(x1,.25,z1),(x0,.25,z1)],[(0,0)]*4,4)
# sill beams, floor joists, floor
board(W,(-.12,-.05,FZ-.10),(FX+.12,-.05,FZ-.10),.13,.10,(0,-1,0),2);board(W,(-.03,-.1,FZ-.1),(-.03,FY,FZ-.1),.13,.1,(-1,0,0),2);board(W,(FX+.03,-.1,FZ-.1),(FX+.03,FY,FZ-.1),.13,.1,(1,0,0),2)
for i in range(9):board(W,(.05,i*.62+.1,FZ-.13),(FX-.05,i*.62+.1,FZ-.13),.1,.05,(0,-1,0),2)
for i in range(18):board(W,(i*.24+.12,0,FZ-.05),(i*.24+.12,FY,FZ-.05),.235,.025,(0,0,-1),2)
# rafters + purlins + bargeboards
OV=.85;EV=.75
def rl(x):return rz(x)-(0)
for y in[-OV+.05,-.05,1.2,2.5,3.8,FY+.3]:
    for sg in(-1,1):board(W,(cx,y,rz(cx)-.03),(cx+sg*(cx+EV),y,FZ+WH-RP*EV/cx-.03),.11,.045,(0,-1,0),2)
for k in range(7):
    for sg in(-1,1):
        q=k/6;xx=cx+sg*(q*(cx+EV-.05)+.03);zz=FZ+WH+RP*(1-abs(xx-cx)/cx)+.045;board(W,(xx,-OV,zz),(xx,FY+.35,zz),.055,.045,(sg*RP/cx,0,1),2)
for sg in(-1,1):board(W,(cx+sg*(cx+.05),-.1,FZ+WH-.35),(cx+sg*(cx+.45),-OV+.1,FZ+WH-.02),.07,.05,(0,-1,0),2)
# lower wing x -4.1..0, y 1.55..5
WX=-4.1;WZ=.72;wy=1.55
def lr(x):return 3.62+.255*x   # lean-to roof underside height at x
vwall((WX,wy,0),(-.02,wy,0),WZ,lambda s:lr(WX+s)-.1,(0,-1,0),1,w0=.17,w1=.27);vwall((WX,5,0),(WX,wy,0),WZ,lr(WX)-.1,(-1,0,0),1)
vwall((WX,4.9,0),(-.02,4.9,0),WZ,lambda s:lr(WX+s)-.1,(0,1,0),1)
W.face([(WX,wy+.14,WZ-.1),(-.02,wy+.14,WZ-.1),(-.02,wy+.14,lr(0)-.12),(WX,wy+.14,lr(WX)-.12)],[(0,0)]*4,4)
board(W,(WX-.1,wy-.05,WZ-.03),(.1,wy-.05,WZ-.03),.13,.09,(0,-1,0),2)
for i in range(4):board(W,(WX-.05,wy-.17-.19*i,WZ),(-.05,wy-.17-.19*i,WZ),.18,.035,(0,0,1),2)
for y in(-.75,.5,1.5,2.9,4.6):board(W,(-5.3,y,lr(-5.3)-.03),(-.02,y,lr(0)-.03),.10,.05,(0,-1,0),2)
for k in range(8):x=-5.25+k*.74;board(W,(x,-.85,lr(x)+.045),(x,5.2,lr(x)+.045),.055,.045,(-.25,0,1),2)
# stairs climbing right along the wing wall
sa,sb=Vector((-2.0,.78,.46)),Vector((-.15,.78,FZ))
for y in(.45,1.08):board(W,(sa.x-.35,y,sa.z-.30),(sb.x,y,sb.z-.02),.17,.05,(0,-1,0),2)
for i in range(6):
    p=sa.lerp(sb,(i+.35)/6);board(W,(p.x,.42,p.z),(p.x,1.12,p.z),.24,.035,(0,0,1),2)
for i,q in enumerate((.02,.5,.97)):p=sa.lerp(sb,q);board(W,(p.x,.42,p.z-.1),(p.x,.42,p.z+.82),.06,.045,(0,-1,0),2)
p,q=sa.lerp(sb,.0),sa.lerp(sb,1);board(W,(p.x-.1,.40,p.z+.74),(q.x,.40,q.z+.8),.08,.04,(0,-1,0),2)
# bench platform he sits on: top z=.42, front edge y=-.12
for i in range(5):board(W,(-3.25,-.02+i*.2,.372),(-1.75,-.02+i*.2,.372),.19,.04,(0,0,1),2,.003)
for x in(-3.1,-1.9):
    for y in(.02,.72):board(W,(x,y,-.35),(x,y,.352),.10,.09,(0,-1,0),2)
    board(W,(x,-.05,.30),(x,.85,.30),.09,.05,(0,0,1),2)
W.done()
# posts
P=B('posts',['post','bark','end'])
for x in(.12,FX-.12):
    for y in(.12,2.6,FY-.15):
        s=.085;zb=H(x,y)-.3
        for a,b_ in(((-s,-s),(s,-s)),((s,-s),(s,s)),((s,s),(-s,s)),((-s,s),(-s,-s))):P.face([(x+a[0],y+a[1],zb),(x+b_[0],y+b_[1],zb),(x+b_[0],y+b_[1],FZ-.16),(x+a[0],y+a[1],FZ-.16)],[(0,0)]*4)
log(P,(-4.85,-.62,H(-4.85,-.62)-.2),(-4.8,-.6,lr(-4.8)-.05),.115,.095,1,2,18)
for x in(WX+.1,-2.7,-1.4,-.2):
    for y in(wy+.05,3.2,4.8):log(P,(x,y,H(x,y)-.2),(x,y,WZ-.05),.075,.07,1,2,12)
P.done()
# ---------- roofs (corrugated sheets with overlaps)
RF=B('roof',['fibre','rust','blue'])
def sheet(o,ux,uy,L,Wd,mi,amp=.022,pitch=.135,val=None):
    "corrugations run along uy (length L); width Wd along ux"
    o,ux,uy=Vector(o),Vector(ux).normalized(),Vector(uy).normalized();n=ux.cross(uy).normalized();n=n if n.z>0 else -n;v=R.random() if val is None else val;m=int(Wd/pitch*8);k=5;u0,v0=R.random(),R.random();sag=R.uniform(-.012,.012)
    pt=lambda i,j,h=0:o+ux*(Wd*i/m)+uy*(L*j/k)+n*(amp*math.cos(i/8*2*math.pi)+sag*math.sin(j/k*3.14)+h)
    for i in range(m):
        for j in range(k):
            for h,fl in((0,0),(-.006,1)):
                q=[pt(i,j,h),pt(i+1,j,h),pt(i+1,j+1,h),pt(i,j+1,h)];uv=[(u0+Wd*a/m/1.7,v0+L*b_/k/1.7) for a,b_ in((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
                RF.face(q[::-1] if fl else q,uv[::-1] if fl else uv,mi,v,sm=True)
sl=math.hypot(cx+EV,RP*(cx+EV)/cx)
for sg in(-1,1):
    dn=Vector((sg*(cx+EV),0,-RP*(cx+EV)/cx)).normalized();y=-OV-.05
    while y<FY+.4:
        for a,b_ in((0,sl*.55),(sl*.5,sl*1.02)):sheet(Vector((cx,y,rz(cx)+.10+(.012 if a==0 else 0)))+dn*a,(0,1,.004*R.uniform(-1,1)),dn,b_-a,1.02,0)
        y+=.93
sheet((cx-.17,-OV-.07,rz(cx)+.115),(1,0,.45),(0,1,0),FY+1.4,.2,1,.004,.2);sheet((cx,-OV-.07,rz(cx)+.2),(1,0,-.45),(0,1,0),FY+1.4,.2,1,.004,.2)
dn=Vector((-1,0,-.255)).normalized();y=-.95
while y<5.1:
    for a,b_ in((0,2.9),(2.75,5.6)):sheet(Vector((0.02,y,lr(0)+.09+(.012 if a==0 else 0)))+dn*a,(0,1,0),dn,b_-a,1.0,1 if R.random()<.25 else 0)
    y+=.9
# ---------- granary left
G=B('gran',['wall','beam','bark','end','rust'])
gx,gy,gw,gd=-10.6,1.0,2.6,3.0;gz=H(gx,gy)
_W=W;W=G
def gr(x):return gz+2.75-.42*abs(x-gx-gw/2)
vwall((gx,gy,0),(gx+gw,gy,0),gz+.62,lambda s:gr(gx+s)-.05,(0,-1,0));vwall((gx+gw,gy,0),(gx+gw,gy+gd,0),gz+.62,gr(gx+gw)-.05,(1,0,0))
for x in(gx+.05,gx+gw-.05):
    for y in(gy-.55,gy+.1,gy+gd-.1):log(G,(x,y,gz-.4),(x,y,gr(x)-.05 if y<gy else gz+.6),.08,.07,2,3,12)
for i in range(3):board(G,(gx-.1,gy-.5+i*.2,gz+.6),(gx+gw+.1,gy-.5+i*.2,gz+.6),.19,.04,(0,0,1),1)
for z in(1.3,1.95):board(G,(gx,gy-.03,gz+z),(gx+gw,gy-.03,gz+z),.09,.04,(0,-1,0),1)
W=_W;G.done()
for sg in(-1,1):
    dn=Vector((sg,0,-.42)).normalized();y=gy-.95
    while y<gy+gd+.2:sheet((gx+gw/2,y,gz+2.85),(0,1,0),dn,2.0,1.0,1);y+=.92
# low sheds: blue sheet hut beside the wing, tin house uphill, long roof downhill
for i in range(3):sheet((-6.9+i*.85,3.0,H(-6.5,3)-.1),(1,0,0),(0,0,1),1.35,.9,2 if i else 1)
for i in range(3):sheet((-7.2+i*.95,2.7,H(-6.5,3)+1.28),(1,0,0),(0,1,.1),2.3,1.0,1)
for i in range(5):sheet((8.2+i*.85,6.0,H(9,6)+.3),(1,0,0),(0,0,1),1.7,.9,0,val=.95)
for i in range(6):sheet((7.6+i*.93,5.4,H(9,6)+2.05),(1,0,0),(0,1,.18),3.2,1.0,1)
for i in range(9):sheet((-22+i*.93,4.0,H(-18,4)+1.6),(1,0,0),(0,1,.3),3.6,1.0,0 if i%3 else 1)
for i in range(9):sheet((-22+i*.93,4.4,H(-18,4)-.2),(1,0,0),(0,0,1),1.9,1.0,0)
RF.done(smooth=False)
# ---------- firewood under the house
F=B('wood',['bark','end']);rowz=H(2,.2)
pts=[]
for lay in range(13):
    x=.36+(.075 if lay%2 else 0)
    while x<3.72:
        r=R.uniform(.045,.082);top=1.18-.25*max(0,(x-2.6))+.12*math.sin(x*2.1);z=rowz+.07+lay*.113+R.uniform(-.014,.014)
        if z<rowz+top:pts.append((x,z,r))
        x+=r*2*R.uniform(.98,1.12)
for x,z,r in pts:
    y0=.02+R.uniform(-.09,.10)
    if R.random()<.3:splitlog(F,(x,y0+.45,z),.95,r*1.55,R.random()*6.28,(R.uniform(-.03,.03),1,R.uniform(-.02,.02)))
    else:log(F,(x,y0,z),(x+R.uniform(-.03,.03),y0+.95,z),r,r*.93,0,1,12)
log(F,(3.0,-.16,rowz-.2),(3.02,-.14,1.5),.05,.045,0,1);log(F,(-.1,-.42,H(0,-.4)+.07),(4.1,-.55,H(4,-.5)+.09),.085,.07,0,1,14)
for i in range(14):log(F,(-1.55+(i%5)*.17,1.0,H(-1,1)+.07+(i//5)*.13),(-1.55+(i%5)*.17,1.5,H(-1,1)+.07+(i//5)*.13),.07,.066,0,1,10)
# ---------- chopping place (block at 1.6,-1.75) with splits round it
CB=(1.35,-1.95);zc=H(*CB);log(F,(*CB,zc-.12),(CB[0]+.01,CB[1],zc+.17),.21,.20,0,1,26,val=.6,rough=.05)
pass
for i in range(34):
    a=R.random()*6.28;d=R.uniform(.38,1.25);x,y=CB[0]+d*math.cos(a)*1.2+.25,CB[1]+d*math.sin(a)*.7+.25
    if abs(x-CB[0])<.55 and y>CB[1]+.25:continue
    splitlog(F,(x,y,H(x,y)+.045),R.uniform(.33,.42),R.uniform(.05,.085),R.random()*6.28,(math.cos(a*3),math.sin(a*3),R.uniform(-.08,.08)))
F.done()
# wood chips
C=B('chips',['end','pale'])
for i in range(900):
    a=R.random()*6.28;d=abs(R.gauss(0,.75));x,y=CB[0]+d*math.cos(a),CB[1]+d*math.sin(a)*.8;z=H(x,y)+.012;s=R.uniform(.008,.03);t=R.random()*3.14;q=Vector((math.cos(t),math.sin(t),R.uniform(-.3,.3)))*s*1.8;w=Vector((-math.sin(t),math.cos(t),R.uniform(-.4,.4)))*s*.5;o=Vector((x,y,z));uu,vv=R.random(),R.random()
    C.face([o-q-w,o+q-w,o+q+w,o-q+w],[(uu,vv),(uu+.03,vv),(uu+.03,vv+.01),(uu,vv+.01)],R.randrange(2),R.random())
C.done()
# ---------- coffee drying mat (centre -3.3,-2.15)
MC=(-3.35,-1.95);MW,MD=2.5,1.45
Q=B('mat',['bambd']);zz=max(H(MC[0]+a*MW/2,MC[1]+b_*MD/2) for a in(-1,0,1) for b_ in(-1,0,1))+.006
n=int(MW/.042);k=int(MD/.042)
for i in range(n):
    x=MC[0]-MW/2+(i+.5)*.042;v=R.random();u=R.random()
    for j in range(k):
        y=MC[1]-MD/2+j*.042;h=zz+(.005 if (i+j//2)%2 else 0);Q.face([(x-.02,y,h),(x+.02,y,h),(x+.02,y+.042,h),(x-.02,y+.042,h)],[(u+j*.02,v),(u+j*.02,v+.012),(u+j*.02+.02,v+.012),(u+j*.02+.02,v)],0,v)
for j in range(k//2):
    y=MC[1]-MD/2+(j+.5)*.084;v=R.random();u=R.random()
    for i in range(n):
        x=MC[0]-MW/2+i*.042;h=zz+(.0065 if (i+j)%2 else -.002);Q.face([(x,y-.019,h),(x+.042,y-.019,h),(x+.042,y+.019,h),(x,y+.019,h)],[(u+i*.02,v),(u+i*.02+.02,v),(u+i*.02+.02,v+.012),(u+i*.02,v+.012)],0,v)
Q.done()
for a,b_ in(((-1,-1),(1,-1)),((-1,1),(1,1)),((-1,-1),(-1,1)),((1,-1),(1,1))):pass
def inst(name,obs,pl):  # pl: list of (loc,rot,scale,which)
    for i,(l,r,s,w) in enumerate(pl):
        o=bpy.data.objects.new(name,obs[w]);o.location=l;o.rotation_euler=r;o.scale=(s,)*3 if not hasattr(s,'__len__') else s;ENV.objects.link(o)
def gi(name,meshobj,P_,Rr,Sc):  # geometry-nodes point instancing (light on memory)
    me=bpy.data.meshes.new(name);me.from_pydata(P_,[],[]);a=me.attributes.new('rot','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.array(Rr,'f').ravel());a=me.attributes.new('sc','FLOAT','POINT');a.data.foreach_set('value',np.array(Sc,'f'))
    o=bpy.data.objects.new(name,me);ENV.objects.link(o);g=bpy.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes;L=g.links
    I=N.new('NodeGroupInput');O=N.new('NodeGroupOutput');ii=N.new('GeometryNodeInstanceOnPoints');oi=N.new('GeometryNodeObjectInfo');oi.inputs[0].default_value=meshobj;ra=N.new('GeometryNodeInputNamedAttribute');ra.data_type='FLOAT_VECTOR';ra.inputs[0].default_value='rot';sa_=N.new('GeometryNodeInputNamedAttribute');sa_.data_type='FLOAT';sa_.inputs[0].default_value='sc'
    er=N.new('FunctionNodeEulerToRotation');L.new(ra.outputs[0],er.inputs[0]);L.new(I.outputs[0],ii.inputs['Points']);L.new(oi.outputs['Geometry'],ii.inputs['Instance']);L.new(er.outputs[0],ii.inputs['Rotation']);L.new(sa_.outputs[0],ii.inputs['Scale']);L.new(ii.outputs[0],O.inputs[0]);o.modifiers.new('i','NODES').node_group=g;return o
LIB=bpy.data.collections.new('Lib');S.collection.children.link(LIB);LIB.hide_render=True;LIB.hide_viewport=False
def bean(name,col,rgh):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.0072);me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for p in me.vertices:p.co.z*=.82;p.co.x*=1.18
    me.polygons.foreach_set('use_smooth',[1]*len(me.polygons));m=flat(name,col,rgh);m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.0;me.materials.append(m);o=bpy.data.objects.new(name,me);LIB.objects.link(o);return o
cols=[((.20,.012,.008),.35),((.11,.010,.008),.45),((.045,.012,.008),.6),((.30,.05,.012),.4)]
bs=[bean('ch%d'%i,*c) for i,c in enumerate(cols)];A=[([],[],[]) for _ in bs]
for i in range(26000):
    x,y=R.uniform(-1,1),R.uniform(-1,1);q=(abs(x)**4+abs(y)**4)
    d=.62+.5*noise.noise((x*3.1,y*2.4,2))+.35*math.sin((x*.9+y*.25)*34)
    if q>.80+.12*noise.noise((x*5,y*5,0)) or R.random()>d+.25:continue
    w=R.choices(range(4),(5,4,3,1))[0];ht=max(0,d)*.016*R.random();A[w][0].append((MC[0]+x*MW/2,MC[1]+y*MD/2,zz+.011+ht));A[w][1].append((R.random()*6,R.random()*6,R.random()*6));A[w][2].append(R.uniform(.8,1.15))
for i,a in enumerate(A):gi('cherries%d'%i,bs[i],*a)
# ---------- foliage
def cards(name,m,cells,spread,n,size,droop=.4,flatn=.3,stems=None):
    b=B(name,[m,'bark'])
    for i in range(n):
        th=R.random()*6.28;u=R.uniform(-1,1);r=R.random()**.4;s=math.sqrt(1-u*u);c=Vector((s*math.cos(th)*spread[0],s*math.sin(th)*spread[1],u*spread[2]))*r
        d=(Vector((c.x,c.y,c.z*.4)).normalized()+Vector((R.uniform(-.5,.5),R.uniform(-.5,.5),R.uniform(-.2,.3)-droop))).normalized();up=Vector((R.uniform(-1,1)*flatn,R.uniform(-1,1)*flatn,1));sd=d.cross(up).normalized();q=R.choice(cells);sz=size*R.uniform(.7,1.25);asp=(q[3]-q[1])/(q[2]-q[0]);hw=sz*asp/2;nrm=sd.cross(d)
        mid=c+d*sz*.5+nrm*sz*.07;e=c+d*sz-nrm*sz*.10;v=R.random();um=(q[0]+q[2])/2
        b.face([c-sd*hw,c+sd*hw,mid+sd*hw,mid-sd*hw],[(q[0],q[1]),(q[0],q[3]),(um,q[3]),(um,q[1])],0,v,sm=True);b.face([mid-sd*hw,mid+sd*hw,e+sd*hw,e-sd*hw],[(um,q[1]),(um,q[3]),(q[2],q[3]),(q[2],q[1])],0,v,sm=True)
    return b
mang=[(.0,.52,.41,.95),(.5,.55,.93,.94),(.0,.06,.41,.48),(.49,.02,.92,.47)];jac=[(0,.8,.86,1),(.05,.55,.88,.79),(0,.02,.9,.27)]
# bamboo clump: culms + sprays of narrow leaves (cut from the leaf atlas)
bl=[(.02,.51,.41,.62)]
def leafspray(name,n=95):
    b=B(name,['mango'])
    for i in range(n):
        t=R.random();c=Vector((t*.9,R.uniform(-.12,.12),-.25*t*t+R.uniform(-.1,.1)));a=R.uniform(-1.1,1.1);d=Vector((math.cos(a),math.sin(a),R.uniform(-.9,.1))).normalized();L=R.uniform(.15,.27);s=d.cross(Vector((R.uniform(-.5,.5),R.uniform(-.5,.5),1))).normalized()*L*.085;v=R.random();U,Vv=.30,.80
        m=c+d*L*.45;b.face([c,m-s,c+d*L,m+s],[(U,Vv),(U+.012,Vv-.01),(U+.03,Vv),(U+.012,Vv+.01)],0,v)
    o=b.done();ENV.objects.unlink(o);LIB.objects.link(o);return o
sp=[leafspray('spray%d'%i) for i in range(3)]
def bamboo(x,y,n=26,h=9,spread=1.0):
    b=B('culm',['bamboo']);A=[([],[],[]) for _ in sp];z0=H(x,y)-.2
    for i in range(n):
        a=R.random()*6.28;r=R.random()**.5*spread*.6;p=Vector((x+r*math.cos(a),y+r*math.sin(a),z0));ln=Vector((math.cos(a),math.sin(a),0))*R.uniform(.12,.42);hh=h*R.uniform(.65,1.1);rad=R.uniform(.028,.045);m=16;pr=None
        for k in range(m+1):
            f=k/m;c=p+Vector((0,0,hh*(f-.16*f**4)))+ln*hh*f**2.4*.75;rr=rad*(1-.8*f);rg=[c+Vector((math.cos(t),math.sin(t),0))*rr for t in(0,1.05,2.09,3.14,4.19,5.24)]
            if pr:
                for j in range(6):b.face([pr[j],pr[(j+1)%6],rg[(j+1)%6],rg[j]],[(0,0)]*4,0,R.random(),sm=True)
            pr=rg
            if f>.28:
                for _ in range(11):
                    w=R.randrange(3);A[w][0].append(tuple(c+Vector((R.uniform(-.1,.1),R.uniform(-.1,.1),R.uniform(-.3,.3)))));A[w][1].append((R.uniform(-.3,.3),R.uniform(-.1,.6),R.random()*6.28));A[w][2].append(R.uniform(.7,1.35)*(1.15-.4*f))
    b.done()
    for i,q in enumerate(A):gi('bl',sp[i],*q)
for x,y,n,h in[(-1.5,9.5,28,8.5),(1.8,10.5,30,9.5),(-6.5,11,24,8),(6.5,11.5,26,9),(-15,12,26,9),(-24,16,26,10),(12,14,26,10),(-33,15,24,11),(-10.5,17,24,9)]:bamboo(x,y,n,h)
def tree(x,y,h,sp_,n,kind='mango',tr=.09,sz=.34):
    z=H(x,y);b=B('trunk',['bark','end'])
    fork=Vector((x+R.uniform(-.2,.2),y,z+h*.38));log(b,(x,y,z-.2),fork,tr,tr*.75,0,1,12,ends=False);tips=[]
    for i in range(6):
        a=i*1.05+R.random();t=fork+Vector((math.cos(a)*sp_*.6,math.sin(a)*sp_*.6,h*R.uniform(.25,.5)));log(b,fork,t,tr*.5,tr*.2,0,1,8,ends=False);tips.append(t)
        for j in range(3):q=t+Vector((R.uniform(-1,1)*sp_*.45,R.uniform(-1,1)*sp_*.45,R.uniform(-.1,.3)*h));log(b,t.lerp(fork,.3*j/2),q,tr*.2,tr*.07,0,1,6,ends=False);tips.append(q)
    b.done()
    for t in tips:
        o=cards('crown',kind,mang if kind=='mango' else jac,(sp_*.42,sp_*.42,sp_*.32),n//len(tips),sz).done();o.location=t
tree(5.9,.5,3.4,1.1,420,'mango',.045,.26);tree(5.3,1.9,3.0,1.0,340,'mango',.04,.26);tree(8.2,2.6,5.5,2.0,1500,'mango',.1)
tree(-12.8,-1.3,3.2,1.2,520,'mango',.05,.28);tree(-7.4,6.5,5.2,1.9,1300,'mango',.09);tree(4.2,8.2,6.3,2.4,1900,'mango',.12);tree(-19,9,7,2.8,1900,'mango',.14,.42);tree(14.5,7,7.5,3,2000,'mango',.15,.42);tree(-28,8,8,3.4,2200,'mango',.16,.5);tree(10.5,3.4,4.6,1.8,1500,'mango',.08,.24);tree(18,4,6.5,2.8,2200,'mango',.14,.36);tree(1.5,13,8.5,3.2,2600,'mango',.16,.4);tree(-4,13,7.5,3,2400,'mango',.15,.38);tree(-14,8.5,6,2.4,1400,'jac',.1,.5)
# understorey, dry grass tufts, banana, ground litter
for i in range(120):
    x=R.uniform(-24,17);y=R.uniform(6.2,10) if -5<x<5.2 else R.uniform(2.6 if x>9 or x<-13 else 5.2,11)
    if -12<x<-7 and y<5:continue
    o=cards('bush','mango' if i%3 else 'jac',mang if i%3 else jac,(.8,.8,.6),130,.28 if i%3 else .5).done();o.location=(x,y,H(x,y)+.45)
gcell=[(.50,.17,.70,.66)]
def tuft(name,m,n,h,col=0):
    b=B(name,[m])
    for i in range(n):
        a=R.random()*6.28;c=Vector((R.gauss(0,.035),R.gauss(0,.035),0));l=h*R.uniform(.5,1.2);d=Vector((math.cos(a)*R.uniform(.2,.9),math.sin(a)*R.uniform(.2,.9),1)).normalized();s=Vector((-math.sin(a),math.cos(a),0))*.0028;m_=c+d*l*.5;e=c+d*l+Vector((d.x,d.y,-.5))*l*.25;v=R.random()
        b.face([c-s,c+s,m_+s*.8,m_-s*.8],[(.1,.2+v*.5),(.1,.21+v*.5),(.2,.21+v*.5),(.2,.2+v*.5)],0,v);b.face([m_-s*.8,m_+s*.8,e],[(.2,.2+v*.5),(.2,.21+v*.5),(.3,.2+v*.5)],0,v)
    o=b.done();ENV.objects.unlink(o);LIB.objects.link(o);return o
M['straw']=mat('straw','planks',(1,.82,.45),1.9,var=.4,nrm=0);M['greeng']=mat('greeng','grass',(1,1.0,.55),2.2,var=.4,nrm=0)
tf=[tuft('t0','straw',26,.17),tuft('t1','straw',18,.11),tuft('t2','greeng',26,.15)];A=[([],[],[]) for _ in tf]
def ok(x,y):return abs(y-road_c(x))>2.42
for i in range(5200):
    x=R.uniform(-16,12);y=R.uniform(-9.5,7.5)
    if not ok(x,y):continue
    edge=abs(abs(y-road_c(x))-2.65);yardwalk=(-6<x<4.3 and y>-2.6 and y<6)
    p=.9*math.exp(-edge*2.2)+(.03 if yardwalk else .55)
    if noise.noise((x*.9,y*.9,4))*.5+R.random()>p+.05 and True:continue
    if R.random()>p:continue
    w=R.choices((0,1,2),(4,5,2.2))[0];A[w][0].append((x,y,H(x,y)));A[w][1].append((0,0,R.random()*6.28));A[w][2].append(R.uniform(.5,1.3))
for i,q in enumerate(A):gi('tufts',tf[i],*q)
def litter(name,mt,uvc,sz):
    b=B(name,[mt]);k=.35;b.face([(-sz,-sz*k,.0),(0,-sz*k,.012),(0,sz*k,.012),(-sz,sz*k,0)],[(uvc[0],uvc[1]),((uvc[0]+uvc[2])/2,uvc[1]),((uvc[0]+uvc[2])/2,uvc[3]),(uvc[0],uvc[3])]);b.face([(0,-sz*k,.012),(sz,-sz*k,0.004),(sz,sz*k,.004),(0,sz*k,.012)],[((uvc[0]+uvc[2])/2,uvc[1]),(uvc[2],uvc[1]),(uvc[2],uvc[3]),((uvc[0]+uvc[2])/2,uvc[3])]);o=b.done();ENV.objects.unlink(o);LIB.objects.link(o);return o
M['dleaf']=mat('dleaf','leaf_periwinkle',(1,.62,.35),.8,trans=.1,nrm=0,var=.3)
lt=[litter('l0','dleaf',(.31,.86,.60,.98),.026),litter('l1','dleaf',(.62,.13,.92,.24),.022),litter('l2','straw',(.1,.3,.2,.32),.05)];lt[2].scale=(1,.12,1);A=[([],[],[]) for _ in lt]
for i in range(9000):
    x=R.uniform(-13,9);y=R.uniform(-8.6,5);d=abs(y-road_c(x));p=1.1*math.exp(-abs(d-2.55)*2.4)+(.012 if d<2.2 else .16)
    if R.random()>p or (abs(x-MC[0])<MW/2 and abs(y-MC[1])<MD/2):continue
    z=(base(x)+.02) if d<2.35 else H(x,y)+.022;w=R.choices((0,1,2),(2,2,5))[0];A[w][0].append((x,y,z));A[w][1].append((R.uniform(-.25,.25),R.uniform(-.25,.25),R.random()*6.28));A[w][2].append(R.uniform(.5,1.2))
for i,q in enumerate(A):gi('litter',lt[i],*q)
# pebbles
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.012);me=bpy.data.meshes.new('peb')
for q in bm.verts:q.co*=1+.5*noise.noise(q.co*90);q.co.z*=.6
bm.to_mesh(me);bm.free();me.materials.append(M['mud']);pe=bpy.data.objects.new('peb',me);LIB.objects.link(pe);A=([],[],[])
for i in range(7000):
    x=R.uniform(-10,8);y=R.uniform(-8.6,3)
    if ok(x,y) or R.random()<.12:A[0].append((x,y,H(x,y)+(.018 if not ok(x,y) else .006)));A[1].append((0,0,R.random()*6));A[2].append(R.lognormvariate(-.5,.55))
gi('pebbles',pe,*A)
# pole + wires, washing line
P2=B('pole',['beam','wire']);px,py=6.6,3.6;board(P2,(px,py,0),(px,py,7.4),.2,.18,(0,-1,0),0);board(P2,(px-.6,py-.1,7),(px+.6,py-.1,7),.1,.08,(0,-1,0),0)
P2.done()
for k,(dx,z) in enumerate(((-.5,7.08),(.5,7.08),(0,6.5))):
    for x2,y2 in((-26,7),(30,1)):
        cu=bpy.data.curves.new('w','CURVE');cu.dimensions='3D';cu.bevel_depth=.009;s=cu.splines.new('POLY');s.points.add(24)
        for i in range(25):f=i/24;s.points[i].co=(px+dx+(x2-px)*f,py+(y2-py)*f,z+(.3 if x2<0 else 2)*f-1.1*4*f*(1-f)*.55,1)
        cu.materials.append(M['wire']);ENV.objects.link(bpy.data.objects.new('w',cu))
exec(open('/home/claude/hm/env/extras.py').read())
exec(open('/home/claude/hm/env/street.py').read())
# distant hills
def hill(name,y,h,seed,col):
    m=flat(name,col,1);grid(name,np.linspace(-170,150,220),np.linspace(y,y+50,12),lambda X,Y:-26+h*(.55+.6*noise.fractal((X*.012+seed,Y*.004,seed),1,2,6))*math.sin(min(1,(Y-y)/50+.02)*1.57),m)
hill('h1',75,42,1.3,(.055,.075,.030));hill('h2',150,72,4.1,(.045,.062,.035));hill('h3',250,105,8.7,(.05,.065,.045))
# ---------- light
w=bpy.data.worlds.new('W');S.world=w;w.use_nodes=True;n=w.node_tree;st=n.nodes.new('ShaderNodeTexSky');bg=n.nodes['Background']
print([e.identifier for e in st.bl_rna.properties['sky_type'].enum_items])
st.sky_type='MULTIPLE_SCATTERING';st.sun_elevation=math.radians(1.6);st.sun_rotation=math.radians(232);st.sun_disc=False;st.air_density=1.2;st.aerosol_density=2.6;st.altitude=1100
n.links.new(st.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.26
sun=bpy.data.lights.new('Sun','SUN');sun.energy=7.6;sun.angle=math.radians(1.6);sun.color=(1,.80,.58);so=bpy.data.objects.new('Sun',sun);S.collection.objects.link(so)
az=math.radians(232);so.rotation_euler=(-Vector((math.sin(az)*math.cos(math.radians(1.6)),math.cos(az)*math.cos(math.radians(27)),math.sin(math.radians(27))))).to_track_quat('-Z','Y').to_euler()

hz=bpy.data.node_groups.new('Haze','ShaderNodeTree');hz.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader');hz.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
N=hz.nodes;L=hz.links;gi_=N.new('NodeGroupInput');go=N.new('NodeGroupOutput');cd=N.new('ShaderNodeCameraData');e1=N.new('ShaderNodeMath');e1.operation='MULTIPLY';e1.inputs[1].default_value=-1/430;e2=N.new('ShaderNodeMath');e2.operation='EXPONENT';e3=N.new('ShaderNodeMath');e3.operation='SUBTRACT';e3.inputs[0].default_value=1;lp=N.new('ShaderNodeLightPath');e4=N.new('ShaderNodeMath');e4.operation='MULTIPLY';em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(1,.90,.80,1);em.inputs[1].default_value=1.05;ms=N.new('ShaderNodeMixShader')
L.new(cd.outputs['View Distance'],e1.inputs[0]);L.new(e1.outputs[0],e2.inputs[0]);L.new(e2.outputs[0],e3.inputs[1]);L.new(e3.outputs[0],e4.inputs[0]);L.new(lp.outputs['Is Camera Ray'],e4.inputs[1]);L.new(e4.outputs[0],ms.inputs[0]);L.new(gi_.outputs[0],ms.inputs[1]);L.new(em.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],go.inputs[0])
for m in bpy.data.materials:
    n=m.node_tree;o=[q for q in n.nodes if q.type=='OUTPUT_MATERIAL'][0];src=o.inputs[0].links[0].from_socket
    alpha=None
    if src.node.type=='MIX_SHADER' and src.node.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT':
        l=src.node.inputs[2].links[0];x=l.from_socket;g_=n.nodes.new('ShaderNodeGroup');g_.node_tree=hz;n.links.new(x,g_.inputs[0]);n.links.new(g_.outputs[0],src.node.inputs[2])
    else:g_=n.nodes.new('ShaderNodeGroup');g_.node_tree=hz;n.links.new(src,g_.inputs[0]);n.links.new(g_.outputs[0],o.inputs[0])
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.samples=64;c.adaptive_threshold=.03;c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=2;c.transparent_max_bounces=16;c.transmission_bounces=3;c.sample_clamp_indirect=6;c.caustics_reflective=c.caustics_refractive=False
S.view_layers[0].use_pass_mist=True;w.mist_settings.start=14;w.mist_settings.depth=260;w.mist_settings.falloff='LINEAR';S.render.use_persistent_data=False;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/hm/env/env2.blend',compress=False);print('saved',len(bpy.data.objects));print('BLOCK',CB,zc+.17,'MATZ',zz);import json;json.dump({'h':[[round(H(-9+i*.25,-3.4+j*.25),4) for i in range(61)] for j in range(17)]},open('/home/claude/hm/live/ground_old.json','w'));print('GROUND sit',H(-2.5,-.35),'chop',H(1.35,-1.2),'rake',H(-3.4,-.95))
