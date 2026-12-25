# rest of the village street + corner shop; exec'd inside scene2.py just before "# distant hills"
# textures come from street_tex.py (own artwork). Everything is built in local frames: +Y = toward the road, front line y=0, z=0 = pad level.
_H0,_W0,_RF0,_sheet=H,W,RF,sheet;_ST=R.getstate();R.seed(41)
BULBS=[];SX='../env/street_tex/'
def smst(k):k=max(0,min(1,k));return k*k*(3-2*k)
# ---------- terrain of the far side, building pads
PADS=[]
def road_s(x):return .024*x if x<0 else .0036*x
def spot(xr,side,off,dz=0,turn=0):
    "point beside the road at road-x xr; side -1 far, +1 his side; off = metres from the concrete edge. returns matrix with local +Y facing the road"
    a=math.atan(road_s(xr));nx,ny=-math.sin(a),math.cos(a);q=side*(2.35+off);p=Vector((xr+nx*q,road_c(xr)+ny*q,0));p.z=SH0(p.x,p.y)+dz
    return Matrix.Translation(p)@Matrix.Rotation(a+(0 if side<0 else math.pi)+turn,4,'Z')
def edge(x,y):
    "signed distance beyond the concrete edge (approx normal distance)"
    d=y-road_c(x);return (abs(d)*math.cos(math.atan(road_s(x)))-2.35)
def SH0(x,y):
    d=y-road_c(x)
    if d>=-2.35:return _H0(x,y)
    s=edge(x,y);return base(x)+.07*smst(s/1.2)+.05*max(0,s-3)+.16*max(0,s-13)+(.05*noise.noise((x*.8,y*.8,1))+.05*noise.fractal((x*.25,y*.25,5),1,2,3)*min(1,s/4))*min(1,s*1.2)-.05*pathw(x,y)
def pathx(y):return -1.55-.16*(-8-y)+.35*math.sin((-8-y)*.55)
def pathw(x,y):return smst(1.6-abs(x-pathx(y))/.62) if y<-7.9 else 0
def pad(Mx,x0,x1,y0,y1,mg=1.3,dz=0):PADS.append((Mx.inverted(),Mx.translation.z+dz,x0,x1,y0,y1,mg));return Mx
def SH(x,y):
    z=SH0(x,y)
    if -11<x<6.4 and y>road_c(x):return z
    f=min(1,max(0,edge(x,y))/.45)
    if f<=0:return z
    for I,pz,x0,x1,y0,y1,mg in PADS:
        if abs(x-I.inverted().translation.x)>12:continue
        q=I@Vector((x,y,0));dx=max(x0-q.x,0,q.x-x1);dy=max(y0-q.y,0,q.y-y1);k=smst(1-math.hypot(dx,dy)/mg)*f
        if k:z+=(pz-z)*k
    return z
# ---------- materials
def bump(m,scale,dist,detail=3):
    n=m.node_tree;b=n.nodes['Principled BSDF'];t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=detail;g=n.nodes.new('ShaderNodeNewGeometry');n.links.new(g.outputs['Position'],t.inputs[0]);u=n.nodes.new('ShaderNodeBump');u.inputs['Distance'].default_value=dist;n.links.new(t.outputs[0],u.inputs['Height']);n.links.new(u.outputs[0],b.inputs['Normal']);return m
def film(name,tint,fac=1.0,ior=1.45):
    "thin glass / liquid: tinted transparency with fresnel reflection"
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;N=n.nodes;L=n.links;N.remove(N['Principled BSDF']);t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*tint,1);g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.06;f=N.new('ShaderNodeFresnel');f.inputs[0].default_value=ior;x=N.new('ShaderNodeMixShader');L.new(f.outputs[0],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(g.outputs[0],x.inputs[2]);L.new(x.outputs[0],N['Material Output'].inputs[0]);return m
M.update(
 pk=bump(mat('pk',SX+'pack',nrm=0,rough=.33,bri=.95),38,.006),pkm=mat('pkm',SX+'pack',nrm=0,rough=.8,bri=.85),
 sign=mat('sign',SX+'sign',(1,.97,.92),.92,nrm=1,rough=.7),batik=mat('batik',SX+'batik',nrm=0,rough=.95,bri=1.1),emb=mat('emb',SX+'emb',nrm=0,rough=.95),
 banana=mat('bananal',SX+'banana',(1,.97,.8),1.0,trans=.4,nrm=0,rough=.45,var=.3),papaya=mat('papayal',SX+'papaya',(1,1,.85),1,trans=.35,nrm=0,rough=.5,var=.3),cabb=mat('cabb',SX+'cabb',(1,1,.9),1.05,trans=.2,nrm=0,rough=.5,var=.25),
 conc=mat('conc','plaster',(.97,.92,.86),.78,box=.55,dust=.5,mix2=(.27,.17,.10)),block=mat('block','plaster',(.95,.95,.94),.60,var=.16,dust=.30,mix2=(.24,.16,.10)),mortar=mat('mortar','plaster',(1,.97,.92),.85,box=.8),
 zinc=mat('zinc','rust',(.80,.86,.92),.62,sat=.16,rough=.5,var=.14),zincr=mat('zincr','rust',(.80,.74,.70),.68,sat=.55,rough=.6,var=.14),
 old=mat('old','planks',(.95,.86,.76),.98,var=.42,sat=.5,nrm=1.4),old2=mat('old2','planks2',(.97,.87,.76),1.02,var=.4,sat=.55,nrm=1.4),
 split=mat('split','planks2',(1,.86,.56),1.15,var=.32,sat=.8,nrm=.6),enam=mat('enam','plaster2',(1,1,.97),1.25,rough=.35,dust=.18,mix2=(.35,.24,.15)),steel=mat('steel','plaster2',(.9,.95,1),.95,rough=.3),
 glass=film('glass',(.93,.97,.95)),petrol=film('petrol',(.90,.22,.05)),petrol2=film('petrol2',(.93,.66,.10)),oil=film('oil',(.95,.70,.16)),fish=film('fish',(.62,.24,.06)),cola=film('cola',(.10,.03,.015)),greenl=film('greenl',(.12,.62,.14)),redl=film('redl',(.80,.05,.05)),orl=film('orl',(.95,.40,.05)),
 paint=mat('paint','plaster2',(.80,1,.90),1.15,dust=.25,mix2=(.40,.33,.24)),skyl=film('skyl',(.70,.80,.74)),pora=plastic('pora',(.72,.20,.02)),pbrown=plastic('pbrown',(.07,.02,.01)),
 pyel=plastic('pyel',(.70,.42,.03)),pwhite=plastic('pwhite',(.62,.61,.57)),ppink=plastic('ppink',(.65,.10,.25)),rubber=flat('rubber',(.018,.017,.016),.75),
 egg=flat('egg',(.62,.36,.22),.55),card=mat('card','linen',(.75,.62,.48),1.0,sat=.1,nrm=.5),chir=flat('chir',(.52,.02,.012),.28),chig=flat('chig',(.10,.24,.03),.3),banf=bump(flat('banf',(.62,.42,.05),.5),30,.004),bang=flat('bang',(.20,.32,.05),.5),papf=flat('papf',(.13,.24,.05),.45),bulb=flat('bulbg',(.80,.79,.74),.25),bstem=mat('bstem','bark',(.80,.90,.42),3.0,nrm=.8,var=.3),dustyb=flat('dustyb',(.06,.13,.26),.5))
M['roofg']=M['zinc']
PL=['wall','wall2','beam','pale','dark','old','old2','bark','end','bambd','split','bamboo','wire']   # timber batch
IX={k:i for i,k in enumerate(PL)}
SK=['pk','pkm','glass','petrol','petrol2','oil','fish','cola','greenl','redl','orl','pred','pblue','pgreen','pyel','pwhite','ppink','steel','enam','egg','card','chir','chig','banf','bang','cabb','conc','rubber','sign','batik','emb','bambd','wire','dark','bulb','papf','block','mortar','zinc','rust','paint','pora','pbrown','bstem','banana','papaya','mud','dustyb']
SI={k:i for i,k in enumerate(SK)}
def fin(b,Mx=None,lib=False,merge=True):
    o=b.done()
    if 'end' not in b.m:o.data.uv_layers.remove(o.data.uv_layers['ring'])
    if merge:bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5);bm.to_mesh(o.data);bm.free()
    if Mx is not None:o.matrix_world=Mx
    if lib:ENV.objects.unlink(o);LIB.objects.link(o)
    return o
# ---------- small-part helpers (write into batch b)
def PK(x,y,w,h,ins=2):return ((x+ins)/2048,1-(y+h-ins)/2048,(x+w-ins)/2048,1-(y+ins)/2048)
def BAG(i):return PK(i%8*256,i//8*340,256,340)
def LAB(i):return PK(i%4*512,680+i//4*128,512,128)
def SQ(i):return PK(i%8*256,1064+i//8*256,256,256)
def SACK(i):return PK(i*512,1576,512,472)
def surf(b,P,nx,ny,uv=(0,0,1,1),mi=0,val=.5,flip=False,sm=True):
    g=[[P(i/nx,j/ny) for j in range(ny+1)] for i in range(nx+1)];U=lambda i,j:(uv[0]+(uv[2]-uv[0])*i/nx,uv[1]+(uv[3]-uv[1])*j/ny)
    for i in range(nx):
        for j in range(ny):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if flip:q=q[::-1]
            b.face([g[a][c] for a,c in q],[U(a,c) for a,c in q],mi,val,sm=sm)
def RZ(a):return Matrix.Rotation(a,3,'Z')
def bx(b,c,s,mi,uv=None,rot=0,e=.006,top=None,val=None,mrot=None):
    "chamfered box, c = centre of base; uv = rect for front/back faces"
    v=R.random() if val is None else val;c=Vector(c);X=mrot or RZ(rot);x,y,z=s[0]/2,s[1]/2,s[2];e=min(e,x*.45,y*.45,z*.45)
    ol=lambda k:[(-x+e+k,-y+k),(x-e-k,-y+k),(x-k,-y+e+k),(x-k,y-e-k),(x-e-k,y-k),(-x+e+k,y-k),(-x+k,y-e-k),(-x+k,-y+e+k)]
    rg=[[c+X@Vector((p[0],p[1],h)) for p in ol(k)] for k,h in((e,0),(0,e),(0,z-e),(e,z))];u=uv or (R.random(),R.random(),0,0)
    if not uv:u=(u[0],u[1],u[0]+min(1,s[0]*.6),u[1]+min(1,z*.6))
    for a in range(3):
        for i in range(8):
            j=(i+1)%8;p,q=ol(0)[i],ol(0)[j];hz=((e,e),(e,z-e),(z-e,z-e))[a];fr=i in(0,4)
            if fr:ua,ub=((p[0]+x)/(2*x),(q[0]+x)/(2*x));ua,ub=(ua,ub) if i==0 else (1-ua,1-ub)
            else:ua,ub=(.02,.04) if uv else (p[1],q[1])
            va,vb=(0,.02) if a==0 else (.02,.98) if a==1 else (.98,1)
            F_=lambda uu,vv:(u[0]+(u[2]-u[0])*uu,u[1]+(u[3]-u[1])*vv)
            b.face([rg[a][i],rg[a][j],rg[a+1][j],rg[a+1][i]],[F_(ua,va),F_(ub,va),F_(ub,vb),F_(ua,vb)],mi,v)
    cap=[(u[0]+(u[2]-u[0])*(.05 if uv else (p[0]+x)/(2*x)),u[1]+(u[3]-u[1])*(.95 if uv else (p[1]+y)/(2*y))) for p in ol(e)]
    b.face(rg[3],cap,mi if top is None else top,v);b.face(rg[0][::-1],cap,mi,v)
def lath(b,prof,c,mis,seg=16,uv=None,labseg=None,X=None,val=None,rot=None):
    "lathe; prof [(r,z)], mis = material per segment or one; labseg = profile segment carrying the label uv"
    c=Vector(c);a0=R.random()*6.28 if rot is None else rot;v=R.random() if val is None else val;X=X or Matrix.Identity(3);rg=[[c+X@Vector((r*math.cos(a0+k*2*math.pi/seg),r*math.sin(a0+k*2*math.pi/seg),z)) for k in range(seg)] for r,z in prof];ur=R.random()
    for i in range(len(prof)-1):
        mi=mis[i] if isinstance(mis,(list,tuple)) else mis;lb=uv and labseg==i;L_=math.hypot(prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1])
        for k in range(seg):
            k2=(k+1)%seg;f0,f1=k/seg,(k+1)/seg
            if lb:q=[(uv[0]+(uv[2]-uv[0])*f0,uv[1]),(uv[0]+(uv[2]-uv[0])*f1,uv[1]),(uv[0]+(uv[2]-uv[0])*f1,uv[3]),(uv[0]+(uv[2]-uv[0])*f0,uv[3])]
            else:q=[(ur+f0*.5,prof[i][1]),(ur+f1*.5,prof[i][1]),(ur+f1*.5,prof[i][1]+L_),(ur+f0*.5,prof[i][1]+L_)]
            vs=[rg[i][k],rg[i][k2],rg[i+1][k2],rg[i+1][k]]
            if prof[i][0]<1e-6:vs,q=[vs[0],vs[2],vs[3]],[q[0],q[2],q[3]]
            elif prof[i+1][0]<1e-6:vs,q=vs[:3],q[:3]
            b.face(vs,q,mi,v,sm=True)
def rod(b,p0,p1,r,mi,seg=6,val=None):
    p0,p1=Vector(p0),Vector(p1);d=(p1-p0).normalized();a=d.orthogonal().normalized();c=d.cross(a);v=R.random() if val is None else val;P=lambda p,k:p+(a*math.cos(k*2*math.pi/seg)+c*math.sin(k*2*math.pi/seg))*r
    for k in range(seg):b.face([P(p0,k),P(p0,k+1),P(p1,k+1),P(p1,k)],[(0,k/seg),(0,(k+1)/seg),(1,(k+1)/seg),(1,k/seg)],mi,v,sm=True)
    b.face([P(p0,k) for k in range(seg)][::-1],[(0,0)]*seg,mi,v);b.face([P(p1,k) for k in range(seg)],[(0,0)]*seg,mi,v)
def pillow(b,c,w,h,t,uv,X=None,mi=0,nx=6,ny=7):
    "sealed snack bag, c = centre"
    c=Vector(c);X=X or Matrix.Identity(3);ph=R.random()*9;v=R.random()
    for sg in(-1,1):
        def P(a,k):
            pf=(max(0,1-abs(2*a-1)**2.6)*max(0,1-abs(2*k-1)**3.2))**.75;return c+X@Vector(((a-.5)*w*(1-.07*math.sin(math.pi*k)),sg*t/2*pf*(1+.16*math.sin(a*11+k*7+ph))+.004*math.sin(k*9+ph),(k-.5)*h))
        surf(b,P,nx,ny,uv if sg<0 else (uv[2],uv[1],uv[0],uv[3]),mi,v,flip=sg>0)
def bamb(b,p0,p1,r,mi,seg=8,val=None):
    "dry bamboo pole with nodes"
    p0,p1=Vector(p0),Vector(p1);d=p1-p0;L=d.length;d/=L;a=d.orthogonal().normalized();c=d.cross(a);v=R.random() if val is None else val;st=[0];z=R.uniform(.05,.25);bw=R.uniform(-1,1)*L*.008;u0,v0=R.random(),R.random()
    while z<L-.02:st+=[z-.012,z,z+.012];z+=R.uniform(.26,.36)
    st.append(L);rr=[]
    for i,q in enumerate(st):
        nd=(i%3==2) and 0<i<len(st)-1;rad=r*(1-.12*q/L)*(1.10 if nd else 1);o=p0+d*q+a*bw*math.sin(math.pi*q/L);rr.append([o+(a*math.cos(k*2*math.pi/seg)+c*math.sin(k*2*math.pi/seg))*rad for k in range(seg)])
    for i in range(len(st)-1):
        for k in range(seg):k2=(k+1)%seg;b.face([rr[i][k],rr[i][k2],rr[i+1][k2],rr[i+1][k]],[(u0+st[i]*.5,v0+k*.012),(u0+st[i]*.5,v0+k*.012+.012),(u0+st[i+1]*.5,v0+k*.012+.012),(u0+st[i+1]*.5,v0+k*.012)],mi,v,sm=True)
    b.face(rr[0][::-1],[(u0,v0)]*seg,mi,0);b.face(rr[-1],[(u0,v0)]*seg,mi,0)
def drape(b,x0,y,w,h,zt,mi,uv=(0,0,1,1),amp=.03,folds=3,X=None,o=(0,0,0)):
    ph=R.random()*9;X=X or Matrix.Identity(3);o=Vector(o);n=max(14,int(folds*8))
    for bk in(0,1):surf(b,lambda a,k:o+X@Vector((x0+w*a+.01*math.sin(k*4+ph),y+bk*.003+amp*(1.25-.8*k)*math.sin(a*6.28*folds+ph+.5*k),zt-h*(1-k)-.012*math.sin(a*6.28*folds*.5+ph)*(1-k))),n,14,uv if not bk else uv,mi,.5,flip=bool(bk))
# products
def tin(b,c,i,r=.037,h=.105):lath(b,[(0,.002),(r,.002),(r+.001,.006),(r,.010),(r,h-.010),(r+.001,h-.005),(r-.003,h),(r-.004,h-.004),(0,h-.004)],c,[SI['steel']]*3+[SI['pk']]+[SI['steel']]*4,14,LAB(i),3)
def bottle(b,c,liq,lab,r=.036,h=.27,cap='pred',fill=.8,glass=True):
    c=Vector(c);n=.013;pr=[(0,.002),(r*.9,.002),(r,.012),(r,h*.18),(r,h*.50),(r,h*.62),(n*1.4,h*.80),(n,h*.86),(n,h*.93)]
    lath(b,pr,c,[SI[liq]]*3+[SI['pkm'] if lab is not None else SI[liq]]+[SI[liq] if fill>.6 else SI['glass']]*2+[SI['glass']]*2,12,LAB(lab) if lab is not None else None,3)
    lath(b,[(n+.003,h*.90),(n+.003,h),(0,h)],c,SI[cap],10)
def jar(b,c,r=.075,h=.20,kind=0):
    lath(b,[(0,.003),(r*.93,.003),(r,.015),(r,h*.80),(r*.82,h*.9),(r*.82,h*.93)],c,SI['glass'],20);cp=R.choice(['pred','pblue','pgreen','pyel','ppink']);lath(b,[(r*.87,h*.90),(r*.87,h),(r*.80,h*1.015),(0,h*1.015)],c,SI[cp],20)
    cs=[('pred','pyel','pgreen'),('pwhite','ppink'),('banf','banf','bang'),('cola','conc'),('ppink','pblue','pyel','pwhite')][kind];lv=h*R.uniform(.45,.76);c=Vector(c)
    for _ in range(int(95*(lv/h)*(r/.075)**2)):
        a=R.random()*6.28;q=(R.random()**.42)*(r*.93-.013);z=.013+R.random()*lv;s=.0125*R.uniform(.8,1.15);m=RZ(R.random()*3)@Matrix.Rotation(R.random()*3,3,'X');lath(b,[(0,-s*.75),(s*.8,-s*.3),(s*.8,s*.3),(0,s*.75)],c+Vector((q*math.cos(a),q*math.sin(a),z+s*.7)),SI[cs[_%len(cs)] if cs[0]!='cola' else ('conc' if _%3 else 'mud')],6,X=m)
def crate(b,c,mi,s=(.40,.30,.24),rot=0,X=None):
    "open plastic bottle crate with slatted sides"
    c=Vector(c);X=RZ(rot);w,d,h=s;v=R.random();P=lambda x,y,z:c+X@Vector((x,y,z))
    for z,hh in((0,.05),(h*.42,.035),(h-.05,.05)):
        for sx,sy,cx_,cy_ in((w,.014,0,-d/2),(w,.014,0,d/2),(.014,d,-w/2,0),(.014,d,w/2,0)):bx(b,P(cx_,cy_,z),(sx,sy,hh),mi,rot=rot,e=.003,val=v)
    for i in range(6):
        for y in(-d/2,d/2):bx(b,P(-w/2+w*i/5,y,0),(.022,.020,h),mi,rot=rot,e=.003,val=v)
    for i in(1,2,3):
        for x in(-w/2,w/2):bx(b,P(x,-d/2+d*i/4,0),(.020,.022,h),mi,rot=rot,e=.003,val=v)
    for i in range(7):bx(b,P(-w/2+w*(i+.5)/7,0,.004),(w/7*.6,d,.01),mi,rot=rot,e=.002,val=v)
def sack(b,c,w=.46,d=.30,h=.70,i=0,rot=0,lie=False):
    c=Vector(c);X=RZ(rot);ph=R.random()*9;v=R.random();uv=SACK(i)
    if lie:X=X@Matrix.Rotation(-math.pi/2,3,'X')
    for sg in(-1,1):
        def P(a,k):
            pf=max(0,1-abs(2*a-1)**3.2)**.6*max(0,1-abs(2*k-1)**(5 if k<.5 else 3.6))**.6;return c+X@Vector(((a-.5)*w*(1-.12*(2*k-1)**4),sg*d/2*pf*(1+.10*math.sin(a*8+k*5+ph))+.012*math.sin(k*13+ph)*pf,k*h))
        surf(b,P,10,12,uv if sg<0 else (uv[2],uv[1],uv[0],uv[3]),SI['pkm'],v,flip=sg>0)
def basket(b,c,r=.24,h=.17,mi=None):
    mi=SI['bambd'] if mi is None else mi;c=Vector(c);n=40
    for ring in range(7):
        f=ring/6;rr=r*(.72+.28*f)
        for k in range(n):
            a0,a1=k*2*math.pi/n,(k+1)*2*math.pi/n;w=.006*(1 if (k+ring)%2 else -1);q=lambda a,z,s:c+Vector(((rr+s)*math.cos(a),(rr+s)*math.sin(a),z));u=R.random()
            b.face([q(a0,f*h,-w),q(a1,f*h,w),q(a1,f*h+h/6*.93,w),q(a0,f*h+h/6*.93,-w)],[(u,.1),(u+.02,.1),(u+.02,.12),(u,.12)],mi,.3+.6*((k*7+ring*3)%5)/5)
    lath(b,[(r*1.02,h*1.13),(r*1.05,h*1.17),(r*1.02,h*1.21),(r*.97,h*1.17),(r*1.02,h*1.13)],c,mi,28);lath(b,[(0,.01),(r*.72,.01)],c,mi,20)
def bananas(b,c,X=None,n=2,rip=True,s=1):
    "hand(s) of small bananas hanging from c"
    c=Vector(c);X=X or Matrix.Identity(3)
    for t in range(n):
        for k in range(9):
            a=(k-4)*.22+R.uniform(-.04,.04);v=R.random();L=.115*s*R.uniform(.9,1.08);r=.0165*s;out=Vector((math.sin(a),-math.cos(a)*.8,0));p=None
            for q in range(7):
                f=q/6;o=c+X@(Vector((0,0,-.06*t))+out*(.02+.06*math.sin(f*1.9))*s*(1.1)+Vector((math.sin(a)*.03*f,0,-L*(1-math.cos(f*1.75))*.75+.01)));rad=r*(.35 if q in(0,) else .95 if q<5 else .7 if q==5 else .25);dr=(X@out).normalized();sd=dr.cross(Vector((0,0,1))).normalized();tg=Vector((0,0,1))*math.sin(f*1.7)+dr*math.cos(f*1.7)
                rg=[o+(sd*math.cos(j*1.047)+tg.cross(sd)*math.sin(j*1.047))*rad for j in range(6)]
                if p:
                    for j in range(6):b.face([p[j],p[(j+1)%6],rg[(j+1)%6],rg[j]],[(0,0)]*4,SI['bark'] if False else SI['banf' if rip else 'bang'] if 0<q<6 else SI['bang'],v,sm=True)
                p=rg
        rod(b,c+Vector((0,0,.03)),c+Vector((0,0,-.06*t)),.014*s,SI['bang'])
def cabbage(b,c,r=.085,open_=0):
    c=Vector(c);lath(b,[(0,0),(r*.55,.01),(r*.92,r*.45),(r*.95,r*.9),(r*.7,r*1.4),(0,r*1.62)],c,SI['cabb'],10)
    for k in range(9+open_):
        a=k*2.4;t=(k%3)*.28+(.55 if k>=9 else 0);L=r*(2.0 if k<9 else 2.7);X=RZ(a);v=R.random()
        def P(u,w):
            u2=(u-.5)*2;z=L*w;bend=(.25+t)*w*w*L;return c+X@Vector((u2*r*1.05*(1-.25*w),-(r*.55+r*.55*math.sin(w*2.2)*(1-t*.6)+bend)+.35*r*u2*u2,.012+z*(.92-.45*t*w)+.01*math.sin(u*17+k)))
        surf(b,P,6,5,(0,0,1,1),SI['cabb'],v)
def chillies(b,c,r,n,h=.03):
    c=Vector(c)
    for _ in range(n):
        a=R.random()*6.28;q=r*R.random()**.5;o=c+Vector((q*math.cos(a),q*math.sin(a),R.random()*h*(1.3-q/r)));t=R.random()*6.28;d=Vector((math.cos(t),math.sin(t),R.uniform(-.25,.25)));L=R.uniform(.035,.06);g=SI['chig'] if R.random()<.12 else SI['chir'];m=o+d*L*.5+Vector((0,0,.004));s=d.cross(Vector((0,0,1))).normalized()*.0045;u=Vector((0,0,.0045));e=o+d*L
        for p,q_ in((s,u),(u,-s),(-s,-u),(-u,s)):b.face([o+p*.8,m+p,m+q_,o+q_*.8],[(0,0)]*4,g,.5,sm=True);b.face([m+p,e,m+q_],[(0,0)]*3,g,.5,sm=True)
def stringline(b,p0,p1,sag=0,r=.0025,n=1,mi=None):
    p0,p1=Vector(p0),Vector(p1);P=lambda f:p0.lerp(p1,f)-Vector((0,0,4*sag*f*(1-f)))
    for i in range(n):rod(b,P(i/n),P((i+1)/n),r,SI['wire'] if mi is None else mi,4)
def tyre(b,c,X=None,r=.27,w=.12):
    X=X or Matrix.Identity(3);p=[(r*.62,-w*.30),(r*.66,-w*.42),(r*.86,-w*.5),(r*.97,-w*.40),(r,-w*.2),(r*.985,-w*.17),(r*.985,-w*.12),(r,-w*.09),(r,w*.09),(r*.985,w*.12),(r*.985,w*.17),(r,w*.2),(r*.97,w*.40),(r*.86,w*.5),(r*.66,w*.42),(r*.62,w*.30)];lath(b,p,c,SI['rubber'],32,X=X)
def bulb(b,c,Mx,cord=.35,name=None):
    c=Vector(c);lath(b,[(0,-.055),(.018,-.052),(.029,-.034),(.030,-.018),(.020,.006),(.014,.020)],c,SI['bulb'],14);lath(b,[(.016,.018),(.018,.03),(.018,.062),(.006,.070),(0,.07)],c,SI['wire'],10);rod(b,c+Vector((0,0,.06)),c+Vector((0,0,.06+cord)),.003,SI['wire'],5);p=Mx@(c-Vector((0,0,.02)));BULBS.append((name or 'lamp',tuple(round(q,3) for q in p)))
def gboard(b,p0,p1,w,t,n,k,**a):board(b,p0,p1,w,t,n,IX[k],tex='planks2' if k in('wall2','beam','old2','bambd','split','end') else 'planks',**a)
def bwall(b,p0,p1,z0,ztop,nrm,k='old',hole=None,w0=.13,w1=.22,t=.02):
    "vertical board wall, hole=(s0,s1,z0,z1) along the wall"
    p0,p1,nrm=Vector(p0),Vector(p1),Vector(nrm);d=p1-p0;L=d.length;d/=L;s=0
    while s<L-.02:
        w=min(R.uniform(w0,w1),L-s)
        if L-s-w<.06:w=L-s
        c=p0+d*(s+w/2);zt=min(ztop(s),ztop(s+w)) if callable(ztop) else ztop;sg=[(z0+R.uniform(-.03,.01),zt)]
        if hole and s+w>hole[0]+.01 and s<hole[1]-.01:sg=[(z0,hole[2]),(hole[3],zt)]
        for a,q in sg:
            if q-a>.05:gboard(b,(c.x,c.y,a),(c.x,c.y,q),w-R.uniform(.002,.010),t,nrm+Vector((R.uniform(-.03,.03),R.uniform(-.03,.03),0)),k)
        s+=w
def sheet(o,ux,uy,L,Wd,mi,amp=.022,pitch=.135,val=None):
    "lighter version of scene2's sheet: one skin, turned-up thickness only at the lower lip"
    o,ux,uy=Vector(o),Vector(ux).normalized(),Vector(uy).normalized();n=ux.cross(uy).normalized();n=n if n.z>0 else -n;v=R.random() if val is None else val;q8=6;m=int(Wd/pitch*q8);k=3 if L<2.2 else 4;u0,v0=R.random(),R.random();sag=R.uniform(-.012,.012)
    pt=lambda i,j,h=0:o+ux*(Wd*i/m)+uy*(L*j/k)+n*(amp*math.cos(i/q8*2*math.pi)+sag*math.sin(j/k*3.14)+h)
    for i in range(m):
        for j in range(k):RF.face([pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)][::-1],[(u0+Wd*a/m/1.7,v0+L*b_/k/1.7) for a,b_ in((i,j),(i+1,j),(i+1,j+1),(i,j+1))][::-1],mi,v,sm=True)
        RF.face([pt(i,k),pt(i+1,k),pt(i+1,k,-.006),pt(i,k,-.006)],[(u0+a/m,v0) for a in(i,i+1,i+1,i)],mi,v)
RMATS=['fibre','rust','blue','zinc','zincr','skyl']
def roofplane(o,ux,uy,Wd,L,pick,lap=.09,sw=.86):
    "sheets covering a plane; o = upper corner, ux along the ridge, uy down slope"
    o,ux,uy=Vector(o),Vector(ux).normalized(),Vector(uy).normalized();n=ux.cross(uy);n=n if n.z>0 else -n;s=0;two=L>2.4
    while s<Wd-.15:
        for a,c in(((0,L*.54),(L*.48,L)) if two else ((0,L),)):sheet(o+ux*(s+R.uniform(-.01,.01))+uy*(a+R.uniform(-.015,.03))+n*(.014 if a==0 and two else 0)+n*(.004*R.random()),ux+uy*R.uniform(-.006,.006),uy,c-a,min(sw,Wd-s),pick())
        s+=sw-lap
def cyc(*a):
    a=list(a);return lambda:a.append(a.pop(0)) or a[-1]
def ridge(p0,p1,slope,mi,w=.2):
    p0,p1=Vector(p0),Vector(p1);d=(p1-p0).normalized();s=d.cross(Vector((0,0,1))).normalized()
    for sg in(-1,1):sheet(p0+Vector((0,0,.035)),s*sg+Vector((0,0,-slope)),d,(p1-p0).length,w,mi,.004,.2)
# ================= CORNER SHOP
SHOPM=pad(spot(-7.85,-1,.95,.02),-2.3,3.9,-3.5,.05,1.0,-.11)
def shop():
    global RF,W
    Mx=SHOPM;b=B('shop_wood',PL);k=B('shop_stock',SK);RF=B('shop_roof',RMATS);X0,X1,Y0,Y1=-2.1,2.1,-3.2,-1.25;tz=.0
    # slab: broken into two pours, chamfered and stained
    bx(k,(-1.08,-1.66,-.42),(2.17,3.36,.42),SI['conc'],e=.018);bx(k,(1.09,-1.66,-.42),(2.17,3.36,.417),SI['conc'],e=.018);bx(k,(0,.16,-.42),(1.5,.30,.30),SI['conc'],e=.02)
    # frame: rough posts
    for x in(X0+.05,X1-.05):
        log(b,(x,-.10,-.02),(x+.02,-.09,2.17),.052,.045,IX['bark'],IX['end'],12);log(b,(x,Y1,-.02),(x,Y1,2.62),.06,.052,IX['bark'],IX['end'],12);log(b,(x,Y0,-.02),(x,Y0,2.55),.06,.05,IX['bark'],IX['end'],12);log(b,(x,-2.2,-.02),(x,-2.2,3.12),.055,.045,IX['bark'],IX['end'],10)
    log(b,(-.0,-.10,2.10),(0.01,-.09,2.12),.02,.02,IX['bark'],IX['end'],8)
    gz=lambda y:3.18-(.55*(y+2.2) if y>-2.2 else .55*(-2.2-y))
    # walls
    bwall(b,(X1,Y0,0),(X1,Y1,0),.0,lambda s:gz(Y0+s)-.07,(1,0,0),'old',hole=(1.02,1.72,.0,1.88));bwall(b,(X0,Y1,0),(X0,Y0,0),.0,lambda s:gz(Y1-s)-.07,(-1,0,0),'old')
    bwall(b,(X1,Y0,0),(X0,Y0,0),.0,gz(Y0)-.05,(0,-1,0),'old2')
    [gboard(b,(X0+.1+i*.115,Y1,2.14),(X0+.1+i*.115,Y1,gz(Y1)-.03),.05,.014,(0,1,0),'split') for i in range(36)];bwall(b,(X0,Y1,0),(-1.42,Y1,0),0,2.2,(0,1,0),'old')
    for z in(.35,1.95):gboard(b,(X1+.022,Y0,z),(X1+.022,Y1 if z>1 else -2.2,z),.08,.03,(1,0,0),'old2')
    k.face([(X0+.02,Y0+.03,0),(X1-.02,Y0+.03,0),(X1-.02,Y0+.03,gz(Y0)-.06),(X0+.02,Y0+.03,gz(Y0)-.06)],[(0,0),(4,0),(4,2.4),(0,2.4)],SI['paint'],.5);k.face([(X0+.03,Y0,0),(X0+.03,Y0,gz(Y0)-.1),(X0+.03,Y1-.02,gz(Y1)-.1),(X0+.03,Y1-.02,0)][::-1],[(0,0),(0,2),(2,2),(2,0)],SI['paint'],.5)
    # side door, ajar outward
    dA=.95;hx,hy=X1+.03,-1.50;dv=Vector((math.sin(dA),-math.cos(dA),0));dn_=Vector((math.cos(dA),math.sin(dA),0))
    for i in range(4):c=Vector((hx,hy,0))+dv*(.09+i*.172);gboard(b,(c.x,c.y,.04),(c.x,c.y,1.86),.168,.022,dn_,'old',warp=.004)
    for z in(.35,1.5):p=Vector((hx,hy,z))+dn_*.024;q=p+dv*.68;gboard(b,p,q,.09,.025,dn_,'old2')
    # beams
    gboard(b,(X0-.15,-.09,2.13),(X1+.15,-.09,2.13),.10,.06,(0,1,0),'beam');gboard(b,(X0-.1,Y1+.04,2.12),(X1+.1,Y1+.04,2.12),.09,.05,(0,1,0),'beam')
    for x in(X0+.05,-.7,.7,X1-.05):gboard(b,(x,Y1+.0,2.52),(x,.24,2.155),.07,.045,(1,0,0),'old2')
    for y in(-1.05,-.45,.18):z=2.50+(y+1.25)*-.262;gboard(b,(X0-.18,y,z+.045),(X1+.18,y,z+.045),.05,.035,(0,0,1),'old2')
    for x in(X0+.05,0,X1-.05):gboard(b,(x,-2.2,3.12),(x,-.92,2.42),.08,.045,(1,0,0),'old2');gboard(b,(x,-2.2,3.12),(x,-3.55,2.38),.08,.045,(1,0,0),'old2')
    for y in(-2.15,-1.6,-1.02,-2.8,-3.4):gboard(b,(X0-.3,y,gz(y)-.01),(X1+.3,y,gz(y)-.01),.05,.04,(0,0,1),'old2')
    # roofs
    pick=lambda:R.choices((1,4,0),(6,3,1))[0]
    roofplane((X0-.36,-2.2,3.23),(1,0,0),(0,1,-.55),4.9,1.52,cyc(4,5,1,5,4,5,1));roofplane((X0-.36,-2.2,3.23),(1,0,0),(0,-1,-.55),4.9,1.62,cyc(1,5,4,5,1,5,4));ridge((X0-.4,-2.2,3.23),(X1+.45,-2.2,3.23),.5,1)
    roofplane((X0-.25,-1.17,2.60),(1,0,0),(0,1,-.262),4.7,1.56,cyc(1,5,1,4,5,1,4))
    # sign on battens above the awning lip
    for x in(-.95,.95):gboard(b,(x,.02,2.10),(x,.05,2.90),.05,.035,(0,-1,0),'old2')
    c=Vector((0,.085,2.33));t=Vector((0,.06,1)).normalized();sw,sh=2.36,.645
    for a0,a1 in((0,.248),(.252,.6),(.604,1)):   # three real planks
        pp=lambda u,v,d=0:c+Vector(((.5-u)*sw+R.uniform(-.0,.0),0,0))+t*(v*sh)+Vector((0,d,0));x_=R.uniform(-.004,.004);y_=R.uniform(-.004,.004);S_=Vector((x_,y_,0))
        q=[pp(0,a0),pp(1,a0),pp(1,a1),pp(0,a1)];q=[p+S_ for p in q];bk=[p-Vector((0,.022,0)) for p in q];k.face([q[1],q[0],q[3],q[2]],[(1,a0),(0,a0),(0,a1),(1,a1)][::1],SI['sign'],.5)
        for i in range(4):j=(i+1)%4;k.face([q[i],q[j],bk[j],bk[i]],[(.004,.5),(.004,.52),(.006,.52),(.006,.5)],SI['sign'],.5)
        k.face([bk[0],bk[1],bk[2],bk[3]],[(.1,.0),(.2,0),(.2,.005),(.1,.005)],SI['sign'],.5)
    # counter
    CX0,CX1,CF=-1.36,1.98,-1.27;ch=.92;s=CX0
    while s<CX1-.03:w=min(R.uniform(.15,.24),CX1-s);gboard(b,(s+w/2,CF,.02),(s+w/2,CF,ch-.03),w-.006,.022,(0,1,0),'old');s+=w
    for y,w in((-1.33,.21),(-1.55,.21),(-1.765,.20)):gboard(b,(CX0-.05,y,ch),(CX1+.02,y,ch),w,.038,(0,0,1),'old2',warp=.003)
    gboard(b,(CX0,CF+.02,.12),(CX1,CF+.02,.12),.09,.02,(0,1,0),'old2')
    # propped shutter
    for i in range(18):x=CX0+.095+i*.186;x<CX1 and gboard(b,(x,-1.24,2.09),(x,-.50,2.06),.182,.018,(0,0,-1),'old')
    for y in(-1.08,-.60):gboard(b,(CX0,y,2.062),(CX1,y,2.055),.07,.025,(0,0,-1),'old2')
    for x in(CX0+.05,CX1-.06):bamb(b,(x,-1.25,ch+.03),(x,-.56,2.045),.015,IX['bambd'],6)
    bamb(b,(X0-.05,-.80,1.985),(X1+.02,-.80,1.985),.018,IX['bambd'],8)
    # snack strips
    def strip(x,y,zt,n,ids,sc=1,lean=0):
        z=zt;stringline(k,(x,y,zt),(x,y,zt-n*.152*sc),mi=SI['pwhite'],r=.0018)
        i=R.choice(ids)
        for q in range(n):
            if R.random()<.35:i=R.choice(ids)
            X=RZ(math.pi+R.uniform(-.35,.35))@Matrix.Rotation(R.uniform(-.06,.1),3,'X')@Matrix.Rotation(R.uniform(-.07,.07),3,'Y');pillow(k,(x+R.uniform(-.006,.006),y+R.uniform(-.01,.012),z-.085*sc),.125*sc,.163*sc,.036*sc,BAG(i),X);z-=.150*sc
    x=-1.28
    for n in(4,5,4,4):strip(x,-.80,1.96,n,range(16));x+=.158
    x=.62
    for n in(3,4,4,5,4,4,3,4,4):strip(x,-.80,1.96,n,range(16),1 if x<1.7 else .9);x+=.160
    x=-.5
    for n in(2,2,0,0,0,0,2):n and strip(x,-.82,1.965,n,range(16),.92);x+=.155   # middle left open: customer's head room
    # shelves on the back wall, facing +y
    lv=[.30,.66,1.0,1.34,1.68,2.02]
    for z in lv:gboard(b,(X0+.08,-3.02,z),(X1-.08,-3.02,z),.29,.024,(0,0,1),'pale',warp=.004)
    for x in(X0+.1,-.72,.68,X1-.1):gboard(b,(x,-2.90,0),(x,-2.90,2.3),.05,.04,(0,1,0),'old2')
    for li,z in enumerate(lv):
        z+=.013;x=X0+.17
        while x<X1-.2:
            kind=R.choice((['sack2','pow','oilb'],['pow','box','oilb'],['tin','noo','fish'],['tin','noo','tin','fish'],['tin','bag','noo'],['bag','box'])[li]);wd=R.uniform(.35,.65);xe=min(x+wd,X1-.14);i=R.randrange(16)
            while x<xe:
                if kind=='tin':
                    i=i%8 if i<8 else i-8;r=.037
                    for d in(0,.08):
                        for t in range(R.choice((1,2,2))):tin(k,(x+r,-2.93-d,z+t*.106),i)
                    x+=.081
                elif kind=='noo':
                    j=R.choice((0,1,2,3)) if R.random()<.1 else i%4
                    for t in range(R.choice((4,5,6))):pillow(k,(x+.06,-2.98+R.uniform(-.01,.01),z+.022+t*.037),.12,.13,.036,SQ(j),RZ(math.pi+R.uniform(-.08,.08))@Matrix.Rotation(math.pi/2-.15,3,'X') if False else RZ(math.pi)@Matrix.Rotation(-math.pi/2+.25,3,'X'),nx=5,ny=5)
                    x+=.13
                elif kind in('fish','oilb'):
                    lb=(8,9,11)[i%3] if kind=='fish' else 10;lq={8:'fish',9:'cola',11:'redl',10:'oil'}[lb]
                    for d in(0,.09):bottle(k,(x+.04,-2.93-d,z),lq,lb,.036 if kind=='fish' else .041,.26,'pred' if lb!=10 else 'pyel')
                    x+=.083 if kind=='fish' else .095
                elif kind=='pow':bx(k,(x+.075,-2.96,z),(.135,.07,.20),SI['pk'],SQ((4,5,10,11,3)[i%5]),rot=math.pi+R.uniform(-.06,.06),e=.012);x+=.148
                elif kind=='box':
                    for t in range(R.choice((2,3))):bx(k,(x+.055,-2.94,z+t*.075),(.10,.09,.073),SI['pkm'],SQ((6,7,8,9,12,13,14,15)[i%8]),rot=math.pi+R.uniform(-.05,.05),e=.003)
                    x+=.112
                elif kind=='bag':pillow(k,(x+.065,-2.95,z+.085),.13,.17,.05,BAG(i%16),RZ(math.pi+R.uniform(-.2,.2))@Matrix.Rotation(.12,3,'X'));x+=.135
                else:sack(k,(x+.14,-2.98,z),.25,.15,.30,i%2,math.pi);x+=.28
            x+=R.uniform(.02,.06)
    # left inner side: hanging bowls, calendar; sacks on the floor
    bx(k,(-.02,-3.10,1.02),(.01,.01,.01),SI['pwhite'])
    for i,(x,y) in enumerate(((-1.7,-2.3),(-1.68,-1.95),(-1.2,-2.55))):sack(k,(x,y,0),.48,.30,.72,i%3,math.pi+.2*i)
    # counter-top goods
    ct=ch+.021
    for i,x in enumerate((-1.24,-1.05,-.86)):jar(k,(x,-1.62,ct),.078,.215,i)
    for i,x in enumerate((-1.18,-1.0)):jar(k,(x,-1.42,ct),.066,.17,3+i)
    for i,x in enumerate((.66,.84,1.02)):jar(k,(x,-1.63,ct),.074,.205,(4,1,0)[i])
    def eggs(c,layers,rot):
        c=Vector(c);X=RZ(rot)
        for l in range(layers):
            z=c.z+l*.047
            surf(k,lambda a,q:Vector((c.x,c.y,z+.004))+X@Vector(((a-.5)*.30,(q-.5)*.30,.013*(math.sin(a*6*6.283)*math.sin(q*6*6.283))+.012)),24,24,(0,0,.6,.6),SI['card'],.5);bx(k,(c.x,c.y,z),(.30,.30,.012),SI['card'],rot=rot,e=.004)
        for i in range(6):
            for j in range(6):
                if R.random()<.12:continue
                p=X@Vector(((i-2.5)*.048,(j-2.5)*.048,0));lath(k,[(0,0),(.011,.003),(.0195,.014),(.0205,.024),(.0165,.040),(.008,.051),(0,.054)],(c.x+p.x,c.y+p.y,c.z+(layers-1)*.047+.012),SI['egg'],9)
    eggs((1.42,-1.50,ct),3,.06);eggs((1.76,-1.52,ct),2,-.05)
    for i in range(5):pillow(k,(1.13+.02*i,-1.36,ct+.02+.012*i),.12,.13,.03,SQ(i%3),RZ(math.pi+.2*i)@Matrix.Rotation(-1.4,3,'X'))
    for i in range(3):bx(k,(.42+.085*i,-1.72,ct),(.08,.12,.11),SI['pkm'],SQ(13+i%2),rot=math.pi,e=.003)
    # little scale: tray on a body
    bx(k,(-.52,-1.62,ct),(.20,.18,.13),SI['pgreen'],e=.02);lath(k,[(0,.135),(.02,.135),(.02,.165),(.10,.172),(.125,.19),(.128,.19),(.10,.166)],(-.52,-1.62,ct),SI['steel'],24);lath(k,[(0,0),(.062,0),(.066,.006),(.06,.01),(0,.011)],(-.52,-1.527,ct+.065),SI['pwhite'],20,X=Matrix.Rotation(-math.pi/2,3,'X'))
    # drinks fridge: old, glass front
    fx,fy=-1.76,-.93;fw,fd,fh=.60,.54,1.68;e_=SI['enam']
    for a in((fx-fw/2+.02,fy,.08,.04,fd),(fx+fw/2-.02,fy,.08,.04,fd)):bx(k,a[:3],(a[3],a[4],fh),e_,e=.012)
    bx(k,(fx,fy-fd/2+.02,.08),(fw,.04,fh),e_);bx(k,(fx,fy,.08),(fw,fd,.24),e_,e=.012);bx(k,(fx,fy,fh-.12),(fw+.004,fd+.02,.20),SI['dustyb'],e=.014);bx(k,(fx,fy+fd/2+.012,fh-.075),(fw-.08,.006,.11),SI['pwhite'],e=.002)
    for j in range(8):bx(k,(fx,fy+fd/2+.001,.105+j*.022),(fw-.12,.008,.009),SI['rubber'],e=.002)
    for x in(-.24,.24):bx(k,(fx+x,fy,0),(.05,fd-.08,.085),SI['rubber'])
    zf=fy+fd/2
    for a,s in(((fx-fw/2+.03,zf+.012,.33),(.05,.03,1.22)),((fx+fw/2-.03,zf+.012,.33),(.05,.03,1.22)),((fx,zf+.012,.33),(fw-.02,.03,.05)),((fx,zf+.012,1.50),(fw-.02,.03,.05))):bx(k,a,s,SI['steel'],e=.006)
    bx(k,(fx-fw/2+.05,zf+.04,.85),(.018,.03,.26),SI['rubber'],e=.006);k.face([(fx-fw/2+.05,zf+.01,.37),(fx+fw/2-.05,zf+.01,.37),(fx+fw/2-.05,zf+.01,1.51),(fx-fw/2+.05,zf+.01,1.51)][::-1],[(0,0)]*4,SI['glass'])
    for l,z in enumerate((.34,.63,.92,1.21)):
        for q in range(15):rod(k,(fx-.26+q*.037,fy-.2,z+.007),(fx-.26+q*.037,fy+.23,z+.007),.0025,SI['steel'],4)
        for y in(-.2,0,.23):rod(k,(fx-.27,fy+y,z+.003),(fx+.27,fy+y,z+.003),.004,SI['steel'],5)
        lq=[('pred','pgreen'),('pora','pbrown'),('pbrown','pred'),('pgreen','pora')][l]
        for i in range(7):
            for d in(0,.075):
                if R.random()<.10:continue
                bottle(k,(fx-.21+i*.070,fy+.17-d,z+.012),lq[0] if i<4 else lq[1],(3,4,9,10,5,11)[(l+i//4)%6],.029,.215,'pwhite' if i<4 else 'pyel')
    for i in range(3):pillow(k,(fx-.17+i*.16,fy-.02,fh+.10+.025),.15,.17,.05,BAG(3+i),RZ(math.pi+.3*i)@Matrix.Rotation(-1.3,3,'X'))
    # vegetable stand on the right of the porch
    for x in(.92,1.95):
        for y in(-1.12,-.62):bamb(b,(x,y,0),(x,y,.44 if y>-.8 else .56),.022,IX['bambd'],7)
    for i in range(16):bamb(b,(.86,-1.16+i*.037,.575-i*.0075),(2.02,-1.155+i*.037,.575-i*.0075),.017,IX['split'],6)
    zt=lambda y:.60-(y+1.16)*.2
    basket(k,(1.10,-.87,zt(-.87)-.02),.20,.13);basket(k,(1.47,-.86,zt(-.86)-.02),.165,.09);basket(k,(1.82,-.87,zt(-.87)-.02),.175,.12)
    for i in range(6):a=i*1.047;cabbage(k,(1.10+(.10*math.cos(a) if i<5 else 0),-.87+(.10*math.sin(a) if i<5 else 0),zt(-.87)+(.03 if i<5 else .12)),.068)
    chillies(k,(1.47,-.86,zt(-.86)+.05),.145,230,.045)
    for i in range(16):a=R.random()*6.28;q=.13*R.random()**.5;lath(k,[(0,0),(.018,.003),(.027,.018),(.026,.032),(.014,.044),(0,.046)],(1.82+q*math.cos(a),-.87+q*math.sin(a),zt(-.87)+.05+R.random()*.05),SI['chir'] if i%4 else SI['orl' if False else 'pyel'],10)
    # bananas and garlic hanging from the awning beam
    for x,y,n in((-1.22,-.12,3),(-1.0,-.12,2),(1.95,-.2,3)):stringline(k,(x,y,2.1),(x,y,1.86));bananas(k,(x,y,1.84),RZ(math.pi+R.uniform(-.5,.5)),n,s=1.05)
    # plastic bowls + brooms on the left posts / wall
    for i,m in enumerate(('pblue','ppink','pgreen','pyel','pred')):lath(k,[(0,0),(.09,.004),(.155,.075),(.165,.077),(.163,.083),(.15,.08),(.085,.010),(0,.008)],(-1.76,-.93,1.77+.10+i*.022),SI[m],24) if i<0 else lath(k,[(.0,0),(.08,.003),(.145,.07),(.155,.072),(.152,.078),(.14,.075),(.076,.009),(0,.007)],(1.98-.0,-1.45+.0,1.0+i*.0),SI[m],1) if False else None
    for i,m in enumerate(('pblue','ppink','pgreen','pyel')):
        X=Matrix.Rotation(-math.pi/2+.10,3,'X');lath(k,[(0,0),(.08,.003),(.135,.06),(.146,.062),(.143,.068),(.13,.065),(.076,.009),(0,.007)],(-1.98+.0*i,-1.20+.03*i,1.93),SI[m],24,X=X) if False else None
    # brooms leaning at the front right post
    for i,(x,y) in enumerate(((2.06,-.32),(2.10,-.42),(2.05,-.52))):
        bamb(b,(x-.02,y,.42),(x+.05,y-.02,1.50+.05*i),.011,IX['bambd'],6);v=R.random()
        for q in range(70):a=R.uniform(-1,1);p0=Vector((x-.02,y,.47));p1=Vector((x-.03+R.uniform(-.02,.02),y+a*.13,.02+R.random()*.04));rod(k,p0+Vector((0,a*.018,0)),p1,.0022,SI['bambd'],3,val=R.random())
    # bulbs
    bulb(k,(.42,-.45,1.93),Mx,.24,'shop awning');bulb(k,(.2,-2.2,2.15),Mx,.75,'shop inside')
    # ---- yard to the left (downhill): petrol rack, crates
    rx=-2.78
    for x in(rx-.42,rx+.42):
        for y in(-.35,-.62):bamb(b,(x,y,-.14),(x,y,1.02 if y<-.5 else .72),.02,IX['bambd'],7)
    for z,y in((.18,-.35),(.18,-.62),(.60,-.35),(.60,-.62),(.98,-.62)):bamb(b,(rx-.47,y,z),(rx+.47,y,z),.016,IX['bambd'],7)
    for y in(-.40,-.485,-.57):
        for z in(.20,.62):gboard(b,(rx-.44,y,z+.01),(rx+.44,y,z+.01),.078,.014,(0,0,1),'old2',warp=.002)
    for z in(.63,.21):
        for i in range(7):
            for y in(-.41,-.55):
                if R.random()<.12:continue
                bottle(k,(rx-.36+i*.12,y,z+.008),'petrol' if (i<4)^(z<.5) else 'petrol2',None,.043,.30,'pwhite',fill=.9)
    bx(k,(rx,-.655,1.02),(.50,.016,.20),SI['sign'],(.60,.10,.775,.34),rot=math.pi,e=.002)
    for i,(x,y,m) in enumerate(((-2.62,-1.35,'pred'),(-2.62,-1.35,'pblue'),(-2.62,-1.35,'pred'),(-2.60,-1.35,'pblue'),(-3.07,-1.42,'pblue'),(-3.07,-1.42,'pred'))):
        t=i if i<4 else i-4;z=-.13+t*.245;crate(k,(x+R.uniform(-.01,.01),y,z),SI[m],rot=R.uniform(-.05,.05)+(math.pi/2 if False else 0))
        if (i==3 or i==5):
            for a in range(6):
                for c_ in range(4):bottle(k,(x-.155+a*.062,y-.105+c_*.07,z+.016),'cola' if i==3 else 'glass',None,.028,.235,'pyel',fill=.7)
    # ---- right (uphill): bench, stools, textile rack
    zb=-.10
    for i in range(3):gboard(b,(2.45,-.66+i*.145,.33),(3.85,-.66+i*.145,.33),.138,.035,(0,0,1),'old2',warp=.004)
    for x in(2.62,3.68):
        for y in(-.62,-.41):gboard(b,(x,y,zb-.08),(x,y,.31),.07,.05,(1,0,0),'old2')
        gboard(b,(x,-.72,.28),(x,-.31,.28),.07,.035,(0,0,1),'old2')
    for x in(2.42,3.95):bamb(b,(x,-1.05,-.35),(x+.02,-1.06,2.02),.027,IX['bambd'],9)
    bamb(b,(2.2,-1.03,1.93),(4.1,-1.03,1.95),.02,IX['bambd'],9)
    drape(k,2.52,-1.02,.62,.80,1.95,SI['batik'],(0,0,1,1),.022,3);drape(k,3.24,-1.02,.26,.52,1.955,SI['emb'],(0,.05,.45,.95),.008,1);drape(k,3.55,-1.02,.30,.64,1.955,SI['emb'],(.4,0,.85,1),.009,1)
    fin(b,Mx);fin(RF,Mx);fin(k,Mx)
    for x,y,m in((2.75,-.02+-.10,'pred'),(3.35,-.12,'pblue')):
        p=Mx@Vector((x,y,0));_=stool(p.x,p.y,m)
H=SH
shop()
# ================= HOUSES
def leafbatch(name,m):return B(name,[m,'bark','end'])
def holes_wall(b,p0,p1,z0,ztop,nrm,k,holes,fn=bwall,**kw):
    p0,p1=Vector(p0),Vector(p1);L=(p1-p0).length;d=(p1-p0)/L;cuts=[0]+[(holes[i][1]+holes[i+1][0])/2 for i in range(len(holes)-1)]+[L]
    for i in range(max(1,len(holes))):
        a,c=cuts[i],cuts[i+1];h=None
        if holes:q=holes[i];h=(q[0]-a,q[1]-a,q[2],q[3])
        fn(b,p0+d*a,p0+d*c,z0,(lambda s,a=a:ztop(s+a)) if callable(ztop) else ztop,nrm,k,hole=h,**kw)
def blockwall(b,p0,p1,z0,ztop,nrm,k,hole=None):
    "individually laid hollow blocks with recessed mortar; b = stock batch"
    p0,p1,nrm=Vector(p0),Vector(p1),Vector(nrm);d=p1-p0;L=d.length;d/=L;a=math.atan2(d.y,d.x);z=z0;row=0
    while z<ztop-.03:
        h=min(.19,ztop-z);s=-.2 if row%2 else 0
        while s<L-.01:
            s0,s1=max(0,s),min(L,s+.39);s+=.40;bits=[(s0,s1)]
            if hole and z+h*.5>hole[2] and z+h*.5<hole[3]:bits=[(s0,min(s1,hole[0])),(max(s0,hole[1]),s1)]
            for u,v in bits:
                if v-u>.03:c=p0+d*((u+v)/2)+nrm*R.uniform(-.003,.003);bx(b,(c.x,c.y,z),(v-u-.012,.07,h-.012),SI['block'],rot=a+R.uniform(-.004,.004),e=.005)
        z+=.2;row+=1
    m=p0+nrm*-.004;for_=[(0,L,z0,ztop)] if not hole else [(0,hole[0],z0,ztop),(hole[1],L,z0,ztop),(hole[0],hole[1],z0,hole[2]),(hole[0],hole[1],hole[3],ztop)]
    for u,v,q0,q1 in for_:
        if v-u>.01 and q1-q0>.01:
            c=p0+d*((u+v)/2);bx(b,(c.x,c.y,q0),(v-u,.052,q1-q0),SI['mortar'],rot=a,e=.001)
def opening(b,k,p0,d,nrm,q,kind,wk):
    "frame + leaf for a hole; p0 wall start, d direction, q=(s0,s1,z0,z1)"
    s0,s1,z0,z1=q;P=lambda s,z,o=.02:Vector((p0.x+d.x*s+nrm.x*o,p0.y+d.y*s+nrm.y*o,z))
    for a,c in((P(s0,z0),P(s0,z1)),(P(s1,z0),P(s1,z1)),(P(s0-.04,z1),P(s1+.04,z1)))+(((P(s0-.04,z0),P(s1+.04,z0)),) if kind!='door' else ()):gboard(b,a,c,.075,.05,nrm,'old2',warp=.003)
    v=[P(s0,z0,-.5),P(s1,z0,-.5),P(s1,z1,-.5),P(s0,z1,-.5)];b.face(v,[(0,0)]*4,IX['dark'])
    def leaf(sh,w,sg,ang):
        dv=d*math.cos(ang)*sg+nrm*math.sin(ang);n=(nrm*math.cos(ang)-d*sg*math.sin(ang));n_=max(2,round(w/.17))
        for i in range(n_):c=P(sh,0,.035)+dv*((i+.5)*w/n_);gboard(b,(c.x,c.y,z0+.02),(c.x,c.y,z1-.02),w/n_-.004,.02,n,wk,warp=.003)
        for f in(.16,.82):z=z0+(z1-z0)*f;a=P(sh,z,.035)+n*.02;gboard(b,a+dv*.02,a+dv*(w-.02),.075,.02,n,'old2')
    w=s1-s0
    if kind=='door':leaf(s0,w,1,.05)
    elif kind=='dooropen':leaf(s0,w,1,1.75)
    elif kind=='shut':leaf(s0,w/2,1,.02);leaf(s1,w/2,-1,.02)
    else:leaf(s0,w/2,1,R.uniform(1.9,2.7));leaf(s1,w/2,-1,R.uniform(1.2,2.7))
def stairs(b,x,y0,z1,run,w=.8,zg=0):
    "straight steps going out toward +y from (x,y0,z1)"
    n=max(3,round((z1-zg)/.21));a=Vector((0,y0,z1));e=Vector((0,y0+run,zg))
    for sx in(-w/2,w/2):gboard(b,(x+sx,y0,z1-.06),(x+sx,y0+run,zg-.05),.17,.045,(1,0,0),'old2')
    for i in range(1,n):p=a.lerp(e,i/n);gboard(b,(x-w/2+.01,p.y,p.z),(x+w/2-.01,p.y,p.z),.23,.035,(0,0,1),'old2')
    for sx in(-w/2,w/2):
        for f in(.02,.98):p=a.lerp(e,f);log(b,(x+sx,p.y,p.z-.15),(x+sx,p.y,p.z+.85),.027,.024,IX['bark'],IX['end'],8)
        p,q=a.lerp(e,-.02),a.lerp(e,1.03);bamb(b,(x+sx,p.y,p.z+.80),(x+sx,q.y,q.z+.80),.022,IX['bambd'],7)
def house(name,Mx,w,d,fz,wh=2.35,rise=.42,dr='x',wk='old',pick=None,ver=1.1,fwin=((.7,1.5,'open'),),door=(2.2,3.0,'door'),block=False,stx=0,rail=True,swin=True,lamp=True,under='wood'):
    "stilt / block-and-timber house. front +Y; body behind a covered veranda"
    global RF
    b=B(name,PL);k=B(name+'_s',SK);RF=B(name+'_r',RMATS);X0,X1,Y1,Y0=-w/2,w/2,-ver,-ver-d;yc=(Y0+Y1)/2;pick=pick or cyc(1,4,0);top=fz+wh;ov=.55
    h=(lambda x,y:top+rise*(d/2)-rise*abs(y-yc)) if dr=='x' else (lambda x,y:top+rise*w/2-rise*abs(x))
    # supports
    for x in([X0+.08,0,X1-.08] if w>4 else [X0+.08,X1-.08]):
        for y in(-.08,Y1-.05,yc,Y0+.08):
            if block:
                if y==-.08:log(b,(x,y,-.3),(x,y,h(x,y)-.08),.06,.052,IX['bark'],IX['end'],12);lath(k,[(0,-.2),(.14,-.2),(.13,.10),(.07,.12),(0,.12)],(x,y,0),SI['conc'],14)
            else:lath(k,[(0,-.2),(.16,-.2),(.14,.07),(.07,.09),(0,.09)],(x,y,0),SI['conc'],14);log(b,(x,y,-.2),(x,y,(h(x,y)-.08 if y==-.08 or y==Y1-.05 else fz-.1)),.085,.07,IX['bark'],IX['end'],14)
    side=lambda x:(lambda s:h(x,Y0+s)-.05)
    fh=[(q[0],q[1],fz+(.02 if q[2].startswith('door') else .85),fz+(1.85 if q[2].startswith('door') else 1.75)) for q in sorted([*fwin]+([door] if door else []))];fk=[q[2] for q in sorted([*fwin]+([door] if door else []))]
    if block:
        g1=fz-.12;bh=[(q[0],q[1],(.03 if i==1 else .95),1.95) for i,q in enumerate(((.55,1.55),(w-1.75,w-.8)))]
        for q in(0,1):
            pass
        holes_wall(k,(X0,Y1,0),(X1,Y1,0),0,g1,(0,1,0),'',bh,fn=blockwall)
        for q,kd in zip(bh,('shut','door')):opening(b,k,Vector((X0,Y1,0)),Vector((1,0,0)),Vector((0,1,0)),q,kd,wk)
        for a,c,n in(((X1,Y0,0),(X1,Y1,0),(1,0,0)),((X0,Y1,0),(X0,Y0,0),(-1,0,0))):
            q=(1.2,2.1,1.0,1.9);holes_wall(k,a,c,0,g1,n,'',[q],fn=blockwall);dd=(Vector(c)-Vector(a)).normalized();opening(b,k,Vector(a),dd,Vector(n),q,'open' if n[0]>0 else 'shut',wk)
        blockwall(k,(X1,Y0,0),(X0,Y0,0),0,g1,(0,-1,0),'')
        for x in(X0,X1):
            for y in(Y0,Y1):bx(k,(x,y,-.3),(.17,.17,g1+.3),SI['conc'],e=.012)
        for a in((0,Y1,w+.2,.16),(0,Y0,w+.2,.16)):bx(k,(a[0],a[1],g1),(a[2],a[3],.13),SI['conc'],e=.01)
        for x in(X0,X1):bx(k,(x,yc,g1),(.16,d+.2,.128),SI['conc'],e=.01)
        bx(k,(0,yc+ver/2,-.35),(w+.5,d+ver+.4,.37),SI['conc'],e=.02)
    # floor
    vy=0 if not block else Y1
    if fz>.3:
        n=int((d+ver)/.6)
        for i in range(n+1):y=Y0+.05+i*(vy-Y0-.1)/n;gboard(b,(X0-.08,y,fz-.115),(X1+.08,y,fz-.115),.11,.055,(0,1,0),'beam')
        s=Y0+.09
        while s<vy:gboard(b,(X0-.04,s,fz-.03),(X1+.04,s,fz-.03),.178,.028,(0,0,1),'old2',warp=.004);s+=.184
        gboard(b,(X0-.12,vy+.02,fz-.10),(X1+.12,vy+.02,fz-.10),.14,.05,(0,1,0),'old2')
        for sx,x in((-1,X0-.05),(1,X1+.05)):gboard(b,(x,Y0-.05,fz-.10),(x,vy+.05,fz-.10),.14,.05,(sx,0,0),'old2')
    # walls
    holes_wall(b,(X0,Y1,0),(X1,Y1,0),fz,lambda s:h(X0+s,Y1)-.05,(0,1,0),wk,fh)
    for q,kd in zip(fh,fk):opening(b,k,Vector((X0,Y1,0)),Vector((1,0,0)),Vector((0,1,0)),q,kd,wk)
    for a,c,n,x in(((X1,Y0,0),(X1,Y1,0),(1,0,0),X1),((X0,Y1,0),(X0,Y0,0),(-1,0,0),X0)):
        q=(d*.4,d*.4+.8,fz+.85,fz+1.7);f=(lambda s,x=x:h(x,Y0+s)-.05) if n[0]>0 else (lambda s,x=x:h(x,Y1-s)-.05);holes_wall(b,a,c,fz-.04,f,n,wk,[q] if swin else [])
        if swin:opening(b,k,Vector(a),(Vector(c)-Vector(a)).normalized(),Vector(n),q,'open' if n[0]>0 else 'shut',wk)
        for z in(fz+.4,fz+wh-.35):gboard(b,(a[0]+n[0]*.022,a[1],z),(c[0]+n[0]*.022,c[1],z),.09,.03,n,'old2') if not swin or z>fz+1.8 or z<fz+.8 else None
    bwall(b,(X1,Y0,0),(X0,Y0,0),fz-.04,lambda s:h(X1-s,Y0)-.05,(0,-1,0),wk)
    # veranda rail
    if rail and fz>.5 and not block:
        for z in(.42,.80):
            for x0,x1 in(((X0,stx-.45),(stx+.45,X1)) if stx is not None else ((X0,X1),)):
                if x1-x0>.2:bamb(b,(x0,-.03,fz+z),(x1,-.03,fz+z),.024,IX['bambd'],7)
            for x in(X0,X1):bamb(b,(x,-.05,fz+z),(x,Y1,fz+z),.022,IX['bambd'],7)
        x=X0+.1
        while x<X1:
            if stx is None or abs(x-stx)>.5:gboard(b,(x,-.03,fz),(x,-.03,fz+.84),.045,.012,(0,1,0),'split')
            x+=R.uniform(.12,.17)
    if stx is not None and fz>.3 and not block:stairs(b,stx,0,fz,min(1.15,fz*.75),.82)
    # roof timbers + sheets
    if dr=='x':
        e1,e0=.40,Y0-.55
        n=int(w/1.1)+1
        for i in range(n+1):
            x=X0+i*w/n
            for y in(e1-.05,e0+.05):gboard(b,(x,yc,h(x,yc)-.03),(x,y,h(x,y)-.03),.09,.045,(1,0,0),'old2')
        for y in [yc+q for q in np.linspace(.05,e1-yc-.05,6)]+[yc-q for q in np.linspace(.05,yc-e0-.05,5)]:gboard(b,(X0-ov+.05,y,h(0,y)+.035),(X1+ov-.05,y,h(0,y)+.035),.05,.04,(0,0,1),'old2')
        for dy,e in((1,e1-yc),(-1,yc-e0)):roofplane((X0-ov,yc,h(0,yc)+.085),(1,0,0),(0,dy,-rise),w+2*ov,e*math.hypot(1,rise)+.08,pick)
        ridge((X0-ov-.04,yc,h(0,yc)+.09),(X1+ov+.04,yc,h(0,yc)+.09),rise,1)
        for x,sx in((X0-ov+.02,-1),(X1+ov-.02,1)):
            for y in(e1,e0):gboard(b,(x,yc,h(0,yc)+.0),(x,y,h(0,y)+.0),.13,.022,(sx,0,0),'old2')
    else:
        e=w/2+ov;f1,f0=.45,Y0-.5;hx=lambda x:top+rise*w/2-rise*abs(x);n=int((f1-f0)/1.1)+1
        for i in range(n+1):
            y=f0+.06+i*(f1-f0-.12)/n
            for sg in(-1,1):gboard(b,(0,y,hx(0)-.03),(sg*e,y,hx(e)-.03),.09,.045,(0,1,0),'old2')
        for sg in(-1,1):
            for q in np.linspace(.05,e-.05,6):gboard(b,(sg*q,f0,hx(q)+.035),(sg*q,f1,hx(q)+.035),.05,.04,(0,0,1),'old2')
            roofplane((0,f0-.05,hx(0)+.085),(0,1,0),(sg,0,-rise),f1-f0+.1,e*math.hypot(1,rise)+.08,pick);gboard(b,(0,f1,hx(0)),(sg*e,f1,hx(e)),.13,.022,(0,1,0),'old2')
        ridge((0,f0-.1,hx(0)+.09),(0,f1+.1,hx(0)+.09),rise,1)
    if lamp:bulb(k,(door[0]+X0-.35 if door else 0,Y1+.45,fz+1.95),Mx,h(0,Y1+.45)-fz-2.0,name)
    fin(b,Mx);fin(k,Mx);fin(RF,Mx)
def bhut(name,Mx,w,d,wh=1.95,rise=.45,pick=None,door=.5):
    "bamboo-walled kitchen hut on the ground, ridge parallel to the road, smoke-stained thin split walls"
    global RF
    b=B(name,PL);k=B(name+'_s',SK);RF=B(name+'_r',RMATS);X0,X1,Y0,Y1=-w/2,w/2,-d,0;yc=-d/2;h=lambda y:wh+rise*(d/2-abs(y-yc));pick=pick or cyc(1,1,4)
    for x in(X0,0,X1):
        for y in(Y0,Y1):
            if not(x==0 and y==Y1):log(b,(x,y,-.3),(x,y,h(y)),.055,.05,IX['bark'],IX['end'],10)
    def sw(p0,p1,zt,n,hole=None):
        bwall(b,p0,p1,.06,zt,n,'split',hole=hole,w0=.045,w1=.075,t=.010)
        q0,q1,n=Vector(p0),Vector(p1),Vector(n)
        for z in(.35,.95,1.55):
            for sg in(1,):
                L=(q1-q0).length;dd=(q1-q0)/L;sg_=[(0,L)] if not hole or not(hole[2]<z<hole[3]) else [(0,hole[0]),(hole[1],L)]
                for u,v in sg_:
                    if v-u>.1:bamb(b,q0+dd*u+n*.02+Vector((0,0,z)),q0+dd*v+n*.02+Vector((0,0,z)),.014,IX['bambd'],6)
    sw((X0,Y1,0),(X1,Y1,0),h(Y1)-.03,(0,1,0),(door,door+.8,0,1.8));sw((X1,Y0,0),(X1,Y1,0),lambda s:h(Y0+s)-.03,(1,0,0));sw((X0,Y1,0),(X0,Y0,0),lambda s:h(Y1-s)-.03,(-1,0,0));sw((X1,Y0,0),(X0,Y0,0),h(Y0)-.03,(0,-1,0))
    b.face([(X0+door,-.7,0),(X0+door+.8,-.7,0),(X0+door+.8,-.7,1.9),(X0+door,-.7,1.9)][::-1],[(0,0)]*4,IX['dark'])
    e1,e0=.75,Y0-.45
    for x in(X0-.1,0,X1+.1):
        for y in(e1,e0):bamb(b,(x,yc,h(yc)+.03),(x,y,h(y)+.03),.03,IX['bambd'],8)
    for y in(yc+.05,yc+.6,yc+1.2,e1-.05,yc-.05,yc-.7,e0+.05):bamb(b,(X0-.45,y,h(y)+.075),(X1+.45,y,h(y)+.075),.022,IX['bambd'],7)
    for dy,e in((1,e1-yc),(-1,yc-e0)):roofplane((X0-.5,yc,h(yc)+.125),(1,0,0),(0,dy,-rise),w+1,e*math.hypot(1,rise)+.08,pick)
    ridge((X0-.55,yc,h(yc)+.13),(X1+.55,yc,h(yc)+.13),rise,1);fin(b,Mx);fin(k,Mx);fin(RF,Mx)
# ================= YARD THINGS
def woodpile_lib():
    b=B('wpile',['bark','end']);z=.06
    for lay in range(9):
        x=-1.0+(.05 if lay%2 else 0)
        while x<1.0:
            r=R.uniform(.04,.072)
            if R.random()<.45:splitlog(b,(x,R.uniform(-.03,.03),.06+lay*.105),.7,r*1.6,R.random()*6.28,(0,1,0))
            else:log(b,(x,-.35+R.uniform(-.04,.04),.06+lay*.105),(x+.01,.35+R.uniform(-.04,.04),.06+lay*.105),r,r*.95,0,1,10)
            x+=r*2.05
    for x in(-1.1,1.1):log(b,(x,0,-.3),(x,0,1.15),.045,.04,0,1,10)
    return fin(b,lib=True)
def put(o,x,y,rot=0,s=1,dz=0):
    q=bpy.data.objects.new(o.name,o.data);q.location=(x,y,H(x,y)+dz);q.rotation_euler=(0,0,rot);q.scale=(s,)*3;ENV.objects.link(q);return q
def banana_lib(i,h=2.3,n=9,bunch=False):
    b=B('banana%d'%i,SK);lath(b,[(.15,-.2),(.13,.1),(.105,h*.5),(.075,h*.85),(.05,h)],(0,0,0),SI['bstem'],14)
    for q in range(5):rod(b,(.10*math.cos(q*1.9),.10*math.sin(q*1.9),h*(.45+.1*q)),(.24*math.cos(q*1.9+.3),.24*math.sin(q*1.9+.3),h*(.18+.06*q)),.012,SI['bark'],4) if 'bark' in SI else None
    for q in range(n):
        a=q*2.4+R.uniform(-.3,.3);el=1.25-.13*q+R.uniform(-.1,.1);L=R.uniform(1.5,2.1)*(h/2.3)**.5;W_=R.uniform(.42,.56);dr=Vector((math.cos(a),math.sin(a),0));sd=Vector((-dr.y,dr.x,0));v=R.random() if q<n-2 else .9;crv=R.uniform(1.2,1.9);pts=[];o=Vector((0,0,h-.12*q*.4));p=o.copy();st=L*1.25/14
        for j in range(15):f=j/14;e_=el-crv*max(0,f-.12)**1.35;pts.append((p.copy(),e_));p=p+(dr*math.cos(e_)+Vector((0,0,1))*math.sin(e_))*st
        for j in range(3):rod(b,pts[j][0],pts[j+1][0],.022-.003*j,SI['bstem'],6)
        def P(u,w):
            f=(3+w*11)/14*14;i0=min(13,int(f));t=f-i0;c=pts[i0][0].lerp(pts[i0+1][0],t);e_=pts[i0][1];up=Vector((0,0,1))*math.cos(e_)-dr*math.sin(e_);x=(u-.5)*2;return c+sd*(x*W_/2)+up*(abs(x)**1.2*W_*.22*(1-1.7*w)+.02*math.sin(w*23+q))
        surf(b,P,6,14,(0,0,1,1),SI['banana'],v)
    if bunch:
        rod(b,(0,0,h),(.28,0,h-.25),.03,SI['bstem'],7);rod(b,(.28,0,h-.25),(.34,0,h-1.05),.024,SI['bstem'],7)
        for t in range(6):
            for s_ in(0,math.pi):bananas(b,(.29+.008*t,0,h-.36-.09*t),RZ(s_+t*.5),1,False,1.15-.05*t)
        lath(b,[(0,-.20),(.05,-.12),(.06,-.04),(.02,.05)],(.345,0,h-1.05),SI['ppink'] if False else SI['redl'] if False else SI['chir'],10)
    return fin(b,lib=True)
def papaya_lib(i,h=3.0):
    b=B('papaya%d'%i,SK);bx_=.12;lath(b,[(.10,-.2),(.085,.2),(.075,h*.5),(.06,h*.9),(.04,h)],(0,0,0),SI['bstem'],12)
    for q in range(17):
        a=q*2.4;el=.95-.075*q+R.uniform(-.1,.1);L=R.uniform(.55,.8);d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)));o=Vector((0,0,h-.02*q));e=o+d*L;rod(b,o,e,.010,SI['bang'],5);s=R.uniform(.30,.40);dr=Vector((math.cos(a),math.sin(a),-.25)).normalized();sd=Vector((-math.sin(a),math.cos(a),0));v=R.random()
        surf(b,lambda u,w:e+sd*((u-.5)*2*s)+dr*((w-.5)*2*s+s*.12)-Vector((0,0,1))*(.9*s*((u-.5)**2+(w-.5)**2)*2-.05*s*math.cos(u*18)),6,6,(0,1,1,0),SI['papaya'],v)
    for q in range(13):
        a=q*2.1;z=h-.22-.045*q;c=Vector((math.cos(a)*.13,math.sin(a)*.13,z));r=R.uniform(.045,.07);lath(b,[(0,-r*1.9),(r*.55,-r*1.5),(r,-r*.3),(r*.8,r*.8),(r*.25,r*1.4),(0,r*1.5)],c,SI['papf'] if q>1 else SI['banf'],12)
    return fin(b,lib=True)
def addcards(b,name,kind,sp,n,sz,off,**kw):
    q=cards(name,kind,mang if kind=='mango' else jac,sp,n,sz,**kw)
    for fi in range(len(q.f)):
        f=q.f[fi];b.face([Vector(q.v[t])+off for t in f],[q.uv[t] for t in f],0,q.val[fi],sm=True)
def tree_lib(i,h,sp_,n,kind,tr,sz):
    b=B('stree%d'%i,[kind,'bark','end']);fork=Vector((R.uniform(-.2,.2),0,h*.38));log(b,(0,0,-.4),fork,tr,tr*.75,1,2,12,ends=False);tips=[]
    for j in range(7):
        a=j*.9+R.random()*.7;t=fork+Vector((math.cos(a)*sp_*.6,math.sin(a)*sp_*.6,h*R.uniform(.2,.5)));log(b,fork,t,tr*.5,tr*.2,1,2,8,ends=False);tips.append(t)
        for l in range(3):q=t+Vector((R.uniform(-1,1)*sp_*.45,R.uniform(-1,1)*sp_*.45,R.uniform(-.12,.3)*h));log(b,t.lerp(fork,.3*l/2),q,tr*.2,tr*.07,1,2,6,ends=False);tips.append(q)
    for t in tips:addcards(b,'c',kind,(sp_*.42,sp_*.42,sp_*.32),n//len(tips),sz,t)
    return fin(b,lib=True,merge=False)
def bush_lib(i,kind,sp,n,sz):b=B('sbush%d'%i,[kind,'bark']);addcards(b,'c',kind,sp,n,sz,Vector((0,0,sp[2]*.7)));return fin(b,lib=True,merge=False)
def fence(pts,h=.85,gap=None):
    "split-bamboo fence following the ground through world points"
    b=B('fence',PL)
    for (xa,ya),(xb,yb) in zip(pts[:-1],pts[1:]):
        L=math.hypot(xb-xa,yb-ya);d=Vector((xb-xa,yb-ya,0))/L;n=Vector((-d.y,d.x,0));m=max(1,round(L/1.5));Q=lambda s,z,o=0:Vector((xa+d.x*s+n.x*o,ya+d.y*s+n.y*o,H(xa+d.x*s,ya+d.y*s)+z))
        for i in range(m+1):s=i*L/m;hh=h+R.uniform(.05,.2);log(b,Q(s,-.25),Q(s,hh)+n*R.uniform(-.03,.03),.034,.03,IX['bark'],IX['end'],9)
        for i in range(m):
            for z in(.22,h-.18):bamb(b,Q(i*L/m-.06,z+R.uniform(-.02,.02),.035),Q((i+1)*L/m+.06,z+R.uniform(-.02,.02),.035),.017,IX['bambd'],6)
        s=.05
        while s<L:gboard(b,Q(s,R.uniform(.0,.05),.058),Q(s+R.uniform(-.035,.035),h+R.uniform(-.10,.08),.058+R.uniform(-.01,.01)),R.uniform(.032,.05),.009,n,'split',warp=.01) if R.random()>.03 else None;s+=R.uniform(.075,.105)
    return fin(b)
def vegbed(Mx,w,l,rows,kind):
    "raised earth ridges with planting; local frame"
    b=B('bed',SK);P_=[]
    for r_ in range(rows):
        y=-l*(r_+.5)/rows;sd=R.random()*50
        def P(u,v):
            x=(u-.5)*w;q=(v-.5)*2;o=Mx@Vector((x,y+q*l/rows*.48,0));e=min(1,(1-abs(2*u-1))*w*2.5);return Vector((x,y+q*l/rows*.48,H(o.x,o.y)-Mx.translation.z-.03+.17*(1-q*q)**.8*e+.03*noise.noise((x*6+sd,q*2,sd))+.015*noise.noise((x*19,q*5,sd))))
        surf(b,P,int(w*9),8,(0,0,1,1),SI['mud']);s=-w/2+.3
        while s<w/2-.2:p=Mx@P(s/w+.5,.5+R.uniform(-.05,.05));P_.append((tuple(p),R.random()*6.28));s+={'cab':.40,'oni':.13,'let':.26}[kind]*R.uniform(.9,1.15)
    fin(b,Mx);lib_={'cab':cabL,'let':letL,'oni':tf[2]}[kind];gi('veg',lib_,[p for p,_ in P_],[(R.uniform(-.1,.1),R.uniform(-.1,.1),a) for _,a in P_],[R.uniform(.75,1.2)*(1 if kind!='oni' else 1.6) for _ in P_])
def dish(b,c,yaw,r=.75):
    X=RZ(yaw)@Matrix.Rotation(math.radians(-38),3,'X');lath(b,[(0,0),(r*.35,r*.035),(r*.7,r*.15),(r,r*.31),(r*1.01,r*.315),(r*.7,r*.165),(.05,.0)],c,SI['zinc'],32,X=X);c=Vector(c);f=c+X@Vector((0,0,r*.95))
    for a in(0,2.09,4.19):rod(b,c+X@Vector((r*.98*math.cos(a),r*.98*math.sin(a),r*.3)),f,.007,SI['steel'],5)
    lath(b,[(0,-.05),(.035,-.05),(.04,.05),(0,.06)],f,SI['steel'],12,X=X);rod(b,c,c+Vector((0,0,-.95)),.028,SI['steel'],10)
def ong(b,c,s=1):lath(b,[(0,-.06),(.28*s,-.06),(.30*s,0),(.46*s,.32*s),(.49*s,.55*s),(.42*s,.85*s),(.33*s,.95*s),(.35*s,1.0*s),(.38*s,1.02*s),(.36*s,1.05*s),(.31*s,1.0*s),(.31*s,.9*s),(0,.88*s)],c,SI['conc'],30)
def drum(b,c,m='dustyb'):lath(b,[(0,0),(.27,0),(.285,.02),(.285,.26),(.297,.28),(.285,.30),(.285,.58),(.297,.60),(.285,.62),(.285,.84),(.26,.88),(.20,.89),(.20,.87),(0,.87)],c,SI[m],28)
def tank(b,c):
    c=Vector(c);r=.52
    for a in range(4):q=a*1.571+.785;rod(b,c+Vector((r*.8*math.cos(q),r*.8*math.sin(q),-.2)),c+Vector((r*.75*math.cos(q),r*.75*math.sin(q),.9)),.03,SI['steel'],8)
    pr=[(0,.9),(r,.9)]
    for i in range(9):z=.93+i*.15;pr+=[(r,z),(r+.012,z+.03),(r,z+.06)]
    lath(b,pr+[(r,2.32),(r*.6,2.48),(.18,2.53),(.18,2.57),(0,2.59)],c,SI['steel'],36)
def pole(x,y,h,rot=0):
    b=B('spole',PL);z=H(x,y);log(b,(x,y,z-.4),(x+R.uniform(-.06,.06),y,z+h+.15),.115,.085,IX['old2'],IX['end'],14,rough=.03);X=RZ(rot)
    a=X@Vector((.62,0,0));gboard(b,Vector((x,y-.1,z+h-.08))-a,Vector((x,y-.1,z+h-.08))+a,.10,.08,(X@Vector((0,-1,0))),'beam');b2=B('sins',SK)
    for q in(-.8,0.0,.8):lath(b2,[(0,0),(.022,0),(.034,.03),(.02,.045),(.034,.07),(.018,.10),(0,.105)],Vector((x,y-.1,z+h-.03))+a*q,SI['pwhite'],12)
    fin(b);fin(b2);return [Vector((x,y-.1,z+h+.06))+a*q for q in(-.8,0,.8)]
def wire(p0,p1,sag,r=.008):
    cu=bpy.data.curves.new('w','CURVE');cu.dimensions='3D';cu.bevel_depth=r;s=cu.splines.new('POLY');s.points.add(24)
    for i in range(25):f=i/24;p=Vector(p0).lerp(Vector(p1),f);s.points[i].co=(p.x,p.y,p.z-4*sag*f*(1-f),1)
    cu.materials.append(M['wire']);ENV.objects.link(bpy.data.objects.new('w',cu))
def washing(Mx,L,items,h=1.75):
    b=B('wash',['cloth1','cloth2','cloth3','cloth4','cloth5','bambd','batik','emb'])
    for x in(0,L):log(b,(x,0,-.3),(x+.02,0,h+.1),.03,.025,5,5,8)
    log(b,(-.15,0,h+.02),(L+.15,0,h+.03),.017,.015,5,5,8);x=.2
    for w,hh,m in items:drape(b,x,0,w,hh,h+.025,m,(0,0,w*3,hh*3) if m<5 else (0,0,1,1),.028,max(1.5,w*4));x+=w+R.uniform(.06,.16)
    fin(b,Mx)
WP=woodpile_lib();BN=[banana_lib(0,2.4,10,True),banana_lib(1,1.7,8),banana_lib(2,2.9,11)];PA=[papaya_lib(0,3.0),papaya_lib(1,2.2)]
def cab_lib(name,r,op):b=B(name,SK);cabbage(b,(0,0,-.02),r,op);return fin(b,lib=True)
cabL=cab_lib('cabL',.10,6);letL=cab_lib('letL',.06,8)
TR=[tree_lib(0,6.5,2.6,2100,'mango',.13,.38),tree_lib(1,8.5,3.2,2300,'mango',.17,.42),tree_lib(2,7,2.8,1700,'jac',.12,.55)];BU=[bush_lib(0,'mango',(.8,.8,.55),170,.27),bush_lib(1,'jac',(.9,.9,.6),130,.5),bush_lib(2,'mango',(.5,.5,.4),90,.2)]
def world(Mx,x,y):p=Mx@Vector((x,y,0));return p.x,p.y
# ---- pads first so H() is final before anything is planted
F1=pad(spot(8.2,-1,2.5,.10),-2.6,2.6,-5.6,1.2);F0=pad(spot(17.5,-1,2.2,.05),-2,2,-3.2,.8)
F2=pad(spot(-17.2,-1,1.9,.12),-3.1,3.1,-6.1,.6);F3=pad(spot(-24.3,-1,2.2,.05),-2.2,2.2,-3.4,.9);F4=pad(spot(-31.5,-1,2.7,.1),-3,3,-6,1.3);F5=pad(spot(-40,-1,2.4,.1),-2.8,2.8,-5,1.0)
N1=pad(spot(14.6,1,2.4,.10),-2.6,2.6,-4.6,1.0);N2=pad(spot(-27.5,1,2.3,.05),-2.4,2.4,-5.0,1.3);N3=pad(spot(-36,1,2.2,.05),-2.4,2.4,-4.4,1.0)
house('f1',F1,4.6,3.6,1.45,dr='x',wk='wall2',pick=cyc(0,0,1,0),stx=-1.2,door=(.75,1.5,'door'),fwin=((2.6,3.5,'open'),))
bhut('f0',F0,3.4,2.6,pick=cyc(4,1,1))
house('f2',F2,5.4,4.2,2.55,wh=2.2,dr='y',wk='old',block=True,ver=1.3,pick=cyc(4,3,1,4,3),door=None,fwin=((.8,1.7,'open'),(3.5,4.4,'open')),lamp=False)
bhut('f3',F3,3.6,2.8,pick=cyc(1,4,1,0))
house('f4',F4,5.0,4.0,1.7,dr='y',wk='wall',pick=cyc(1,1,0,1),stx=1.2,door=(3.3,4.1,'dooropen'),fwin=((1.0,1.9,'open'),))
house('f5',F5,4.6,3.4,.6,dr='x',wk='old',pick=cyc(3,4,3),stx=0,door=(1.9,2.7,'door'),fwin=((.5,1.3,'shut'),(3.3,4.1,'open')))
house('n1',N1,4.6,3.2,2.45,wh=2.15,dr='x',wk='old2',block=True,ver=1.2,pick=cyc(3,4,1,3),door=None,fwin=((.7,1.6,'open'),(3.0,3.9,'shut')),lamp=False)
house('n2',N2,4.2,3.2,1.5,dr='y',wk='old2',pick=cyc(4,1,4),stx=-.9,door=(.7,1.5,'door'),fwin=((2.4,3.3,'open'),))
bhut('n3',N3,3.6,2.8,pick=cyc(4,1))
# ================= YARDS, PLANTING, POLES
def rp(xr,off,side=-1):
    a=math.atan(road_s(xr));q=side*(2.35+off);return xr-math.sin(a)*q,road_c(xr)+math.cos(a)*q
def rfence(xs,off,side=-1,h=.85):return fence([rp(*(x if isinstance(x,tuple) else (x,off)),side) for x in xs],h)
# wider ground so the village sits on a hillside, and ridges down the valley
def far_ground():
    f=lambda x,y:SH(x,y)+.018*noise.fractal((x*3,y*3,0),1,2,5)-.02
    def G(x,y):
        z=f(x,y)
        if x<-46:z-=.010*(-46-x)**1.75
        return z
    grid('ground_s',np.linspace(-90,60,300),np.concatenate([np.linspace(-85,-30,40),np.linspace(-29,-13.9,60)]),lambda x,y:G(x,y)+(.0 if y<-14 else -.02),M['mud'])
    grid('ground_w',np.linspace(-90,-45.9,60),np.linspace(-14,70,110),lambda x,y:G(x,y)-(.02 if x>-46 else 0)-(.12 if abs(y-road_c(x))<2.2/math.cos(math.atan(road_s(x))) else 0),M['mud'])
    grid('ground_e',np.linspace(33.9,70,70),np.linspace(-14,70,170),lambda x,y:G(x,y)-.02-(.12 if abs(y-road_c(x))<2.2 else 0),M['mud'])
    for nm,X,h,sd,col in(('hw1',-150,36,2.2,(.050,.072,.030)),('hw2',-240,66,5.5,(.045,.062,.035)),('hw3',-360,105,9.1,(.05,.065,.045))):
        grid(nm,np.linspace(X-50,X,12),np.linspace(-190,190,240),lambda x,y,X=X,h=h,sd=sd:-26+h*(.55+.6*noise.fractal((y*.012+sd,x*.004,sd),1,2,6))*math.sin(min(1,(X-x)/50+.02)*1.57),flat(nm,col,1))
far_ground()
def road_more(xs):
    v=[];f=[];K=14
    for i,x in enumerate(xs):
        for k in range(K+1):
            t=k/K*2-1;e=2.32+.10*noise.fractal((x*1.7,t*9 if abs(t)==1 else 0,5),1,2,4);v.append((x,road_c(x)+t*e,base(x)+.012-(.010*(-46-x)**1.75 if x<-46 else 0)-(.03 if abs(t)>.99 else 0)+.004*noise.noise((x*2,t*3,0))-(.010 if abs(t)<.01 else 0)))
    for i in range(len(xs)-1):
        for k in range(K):q=i*(K+1)+k;f.append((q,q+1,q+K+2,q+K+1)[::-1])
    me=bpy.data.meshes.new('road2');me.from_pydata(v,[],f);me.materials.append(M['road']);me.polygons.foreach_set('use_smooth',[1]*len(f));me.flip_normals();ENV.objects.link(bpy.data.objects.new('road2',me))
road_more(np.linspace(29.98,62,130));road_more(np.linspace(-66,-39.98,150))
# poles and wires: the old line's loose ends get real poles, a second span runs on downhill
for x,y,z in((-26,7,7.32),(30,1,9.0)):pole(x,y,z-H(x,y),0)
A_=[Vector((-26,7,7.38))+Vector((q,0,0)) for q in(-.5,.5,0)];xy=rp(-41,1.5,1);C_=pole(*xy,6.8,.9)
for p,q in zip(A_,C_):wire(p,q,.5)
xy=rp(-16.6,1.25,1);D_=pole(xy[0],xy[1],6.2,-.35)
wire((6.6,3.5,6.4),SHOPM@Vector((1.6,-2.2,3.32)),.35,.006);wire(D_[1],F2@Vector((.4,.3,4.75)),.25,.006);wire((-26,7,6.6),F3@Vector((.8,-1.4,2.75)),.3,.006);wire(C_[0],F5@Vector((-1,-2.8,3.9)),.2,.006);wire((-26,7,6.7),N2@Vector((0,.3,4.4)),.1,.006);wire((6.7,3.5,6.4),F1@Vector((-1.6,.3,3.8)),.5,.006)
# fences: always 1.2 m or more off the concrete
rfence(((1.7,4.8),(1.6,2.9),1.6,3.1,4.7,(4.8,2.8)),1.25);rfence((-4.6,-3.55,(-3.45,2.8),(-3.4,4.4)),1.3);rfence((11.4,13.2,14.9),1.25)
rfence(((-12.2,3.6),(-12.2,1.3),-13.6,(-13.9,2.6)),1.3);rfence((-20.6,-21.6,-22.4),1.25);rfence((-26.4,-27.4,-28.4),1.25)
rfence((-34.6,-35.8,-37),1.3);rfence((-11.6,-12.9,-14.2,-15.6),1.3,1);rfence((-18.2,-19.6,-21,-22.4),1.3,1);rfence((-30.4,-31.8,-33.2),1.3,1);rfence((8.0,9.4,10.8),1.3,1);rfence((18.0,19.6,21.2,22.8),1.3,1);rfence((20.4,22,23.6),1.3)
# vegetable plots
def plot(xr,off,side,w,l,rows,kind,turn=0):vegbed(spot(xr,side,off,0,turn),w,l,rows,kind)
plot(3.2,1.75,-1,2.7,3.3,5,'cab');plot(-4.15,1.9,-1,1.1,2.6,4,'let');plot(13.2,1.8,-1,2.4,2.6,4,'oni');plot(-13.0,1.9,-1,1.4,2.8,4,'oni')
plot(-27.6,1.8,-1,2.6,3.0,4,'cab');plot(-20.4,1.8,1,3.0,2.2,3,'cab');plot(20.4,1.8,1,3.2,2.6,4,'let');plot(-35.6,1.9,-1,2.0,3,4,'let')
# bananas, papaya
def pt(o,xr,off,side=-1,s=1,rot=None):x,y=rp(xr,off,side);return put(o,x,y,R.random()*6.28 if rot is None else rot,s)
for i,xr,off,side,s in((0,-4.2,5.0,-1,1),(2,-5.4,6.2,-1,1),(1,-3.2,5.6,-1,1),(2,-12.4,5.2,-1,1),(0,-13.4,4.6,-1,.95),(1,-12.1,3.6,-1,1),(0,-21.0,4.0,-1,1.05),(2,-21.8,5.6,-1,1),(1,-20.4,3.0,-1,1),(2,-28.2,6.4,-1,1.1),(0,-27.3,5.6,-1,1),(0,-23.2,3.2,1,1),(1,-23.8,3.2,1,.9),(2,-22.6,3.6,1,1),(2,-35.2,5.8,-1,1),(0,-31.2,3.0,1,1),(1,-30.8,2.2,1,1),(2,11.6,4.6,-1,1.05),(0,12.6,5.4,-1,1),(1,11.8,3.0,-1,.9),(0,20.8,5.0,1,1),(2,4.4,6.0,-1,1),(1,3.6,5.6,-1,1)):pt(BN[i],xr,off,side,s)
for i,xr,off,side in((0,-13.8,3.0,-1),(1,1.0,5.9,-1),(0,-26.3,2.6,-1),(0,-18.0,2.2,1),(1,-33.6,2.6,1),(0,4.6,3.6,-1),(1,21.6,3.8,-1)):pt(PA[i],xr,off,side,1)
# woodpiles, water, tyres, dish
def lp(o,Mx,x,y,r=0,s=1):
    p=Mx@Vector((x,y,0));return put(o,p.x,p.y,Mx.to_euler().z+r,s)
lp(WP,F1,1.0,-2.3);lp(WP,F1,-1.2,-2.4,.03);lp(WP,F2,3.75,-3.0,math.pi/2,.95);lp(WP,F3,-2.6,-1.4,math.pi/2,.9);lp(WP,F4,-.6,-2.4,0,1);lp(WP,N2,.5,-2.2,0,1);lp(WP,F0,2.35,-1.3,math.pi/2,.85);lp(WP,N1,-3.1,-2.4,math.pi/2,.9)
def yard(name,Mx,fn):
    k=B(name,SK);G=lambda x,y,dz=0:(x,y,H(*world(Mx,x,y))-Mx.translation.z+dz);fn(k,G);fin(k,Mx)
def yF2(k,G):
    tank(k,G(3.75,-1.2));tyre(k,G(-3.5,-.6,.06));tyre(k,G(-3.48,-.62,.18));tyre(k,G(-3.52,-.58,.30));tyre(k,G(-3.2,-1.3,.25),Matrix.Rotation(1.25,3,'Y'))
    dish(k,(3.35,-2.2,3.9),2.5,.46);rod(k,(3.35,-2.2,-.2),(3.35,-2.2,3.2),.03,SI['steel'],8);drum(k,G(1.2,-.95));lath(k,[(0,0),(.12,0),(.16,.24),(.17,.25),(.165,.26),(.15,.24),(.11,.02),(0,.02)],G(.7,-.75),SI['pred'],22)
    for i in range(5):bx(k,(-2.2+i*.42,-.55+.02*i,G(-2,-.5)[2]),(.39,.19,.19),SI['block'],e=.006)
    for i in range(3):bx(k,(-2.0+i*.42,-.55,G(-2,-.5)[2]+.195),(.39,.19,.19),SI['block'],e=.006,rot=.05*i)
yard('yF2',F2,yF2)
def yF3(k,G):ong(k,G(2.45,-.5),.95);ong(k,G(2.6,-1.6),.8);basket(k,G(1.5,.35,.02),.24,.2);tyre(k,G(-2.2,.3,.06));drum(k,G(2.4,.4),'pblue')
yard('yF3',F3,yF3)
def yF1(k,G):ong(k,G(-2.9,-1.0),.9);drum(k,G(2.7,-.4),'pblue');basket(k,G(.3,-.5,.02),.25,.2);[sack(k,G(1.9+.4*i,-3.0,0),.46,.28,.7,i%3,.2*i) for i in range(2)]
yard('yF1',F1,yF1)
def yF4(k,G):ong(k,G(-2.9,.2),1);drum(k,G(-2.2,-.9),'pblue');dish(k,(2.75,-.4,3.6),2.4,.6);rod(k,(2.75,-.4,0),(2.75,-.4,3.0),.03,SI['steel'],8);tyre(k,G(2.6,.5,.06))
yard('yF4',F4,yF4)
def yN(k,G):drum(k,G(-1.9,-.7),'pblue');ong(k,G(2.75,-1.2),.9);tyre(k,G(2.6,.2,.06));tyre(k,G(2.62,.22,.18))
yard('yN1',N1,yN);yard('yN2',N2,yN);yard('yN3',N3,lambda k,G:(ong(k,G(-2.4,-.4),.9),drum(k,G(2.4,-.5))))
washing(spot(-24.6,-1,1.45),2.9,((.5,.62,3),(.75,.9,1),(.48,.6,2),(.62,.72,6)));washing(spot(-29.2,1,1.5),2.8,((.48,.6,0),(.8,.95,4),(.5,.6,3)));washing(spot(10.2,-1,2.0),2.6,((.7,.9,1),(.48,.6,4),(.5,.62,0)))
# trees: behind the houses, then a wooded hillside (instanced)
def scatter(name,lib_,P_,smin,smax,dz=-.05):
    A=[([],[],[]) for _ in lib_]
    for x,y in P_:w=R.randrange(len(lib_));A[w][0].append((x,y,H(x,y)+dz));A[w][1].append((0,0,R.random()*6.28));A[w][2].append(R.uniform(smin,smax))
    for o,q in zip(lib_,A):
        if q[0]:gi(name,o,*q)
near=[rp(x,o) for x,o in((-.8,12),(5.0,10.2),(10.6,9.0),(14.0,8.2),(-7.2,8.4),(-10.6,8.8),(-14.6,9.6),(-20.2,9),(-23.5,8.0),(-27.5,9.4),(-34.6,9.6),(-37,8),(21,8),(25,6),(-44,7),(-46,3),(29,4),(33,3),(38,3),(43,3),(48,3),(31,8),(36,9),(42,8))]+[rp(x,o,1) for x,o in((-44,4),(-40,7.5),(-32.4,6),(22.5,7),(27,4),(31,6),(34,3),(39,3.5),(44,3),(49,3),(36,8),(42,8),(47,9))]
scatter('trees',TR,near,.75,1.05)
P_=[]
while len(P_)<300:
    x,y=R.uniform(-85,58),R.uniform(-80,-17)
    if edge(x,y)>14.5 and all((x-a)**2+(y-b_)**2>5.5 for a,b_ in P_[-40:]):P_.append((x,y))
while len(P_)<390:
    x,y=R.uniform(-88,-50),R.uniform(-14,68)
    if abs(edge(x,y))>9:P_.append((x,y))
for x,y in[]:pass
_h=H;H=lambda x,y:_h(x,y)-(.010*(-46-x)**1.75 if x<-46 else 0);scatter('trees',TR,P_,.8,1.45,-.25);H=_h
# undergrowth along house backs, fences and the shop's rear
P_=[]
while len(P_)<210:
    xr=R.uniform(-45,26);off=R.uniform(6.0,13) if R.random()<.75 else R.uniform(3.2,6);x,y=rp(xr,off)
    if abs(x-pathx(y))<1.5:continue
    if any(x0-.6<(q:=I@Vector((x,y,0))).x<x1+.6 and y0-.6<q.y<y1+1.2 for I,pz,x0,x1,y0,y1,mg in PADS) or (-.5<xr<5 and off<5.6) or (-6<xr<-2 and off<4.6):continue
    P_.append((x,y))
scatter('bushes',BU,P_,.55,1.3)
P_=[]
for a,c,side in((-46,-24,1),(12,27,1)):
    for _ in range(34):
        x,y=rp(R.uniform(a,c),R.uniform(5.4,10),side)
        if not any(x0-.6<(q:=I@Vector((x,y,0))).x<x1+.6 and y0-.6<q.y<y1+1.2 for I,pz,x0,x1,y0,y1,mg in PADS):P_.append((x,y))
scatter('bushes',BU,P_,.55,1.2)
# grass tufts and dry leaf litter where the first pass did not reach
def inpad(x,y):return any(x0<(q:=I@Vector((x,y,0))).x<x1 and y0<q.y<y1 for I,pz,x0,x1,y0,y1,mg in PADS)
A=[([],[],[]) for _ in tf];Q=[([],[],[]) for _ in lt]
for i in range(17000):
    xr=R.uniform(-46,28);side=-1 if R.random()<.7 else 1;off=R.expovariate(.42);x,y=rp(xr,off,side)
    if -16<x<12 and (side>0 or y>-9.5):continue
    if edge(x,y)<.05 or inpad(x,y) or (side<0 and abs(x-pathx(y))<.7):continue
    if noise.noise((x*.9,y*.9,4))*.6+R.random()>.75:continue
    w=R.choices((0,1,2),(4,4,3.4))[0];A[w][0].append((x,y,H(x,y)));A[w][1].append((0,0,R.random()*6.28));A[w][2].append(R.uniform(.6,1.6))
for i in range(15000):
    xr=R.uniform(-45,28);side=-1 if R.random()<.6 else 1;off=R.gauss(.25,.35) if R.random()<.55 else R.uniform(0,7);x,y=rp(xr,off,side)
    if (-13<x<9 and y>-8.6) or edge(x,y)>9:continue
    d=edge(x,y);z=base(x)+.02 if d<.02 else H(x,y)+.022;w=R.choices((0,1,2),(3,3,4))[0];Q[w][0].append((x,y,z));Q[w][1].append((R.uniform(-.25,.25),R.uniform(-.25,.25),R.random()*6.28));Q[w][2].append(R.uniform(.6,1.3))
for i,q in enumerate(A):gi('stuft',tf[i],*q)
for i,q in enumerate(Q):gi('slitter',lt[i],*q)
# ================= FINISH: shift the ground and everything already scattered on it
def reground():
    g_=bpy.data.objects['ground'].data;n=len(g_.vertices);c=np.empty(n*3,'f');g_.vertices.foreach_get('co',c);c=c.reshape(-1,3)
    for i in range(n):
        x,y=float(c[i,0]),float(c[i,1]);d=y-road_c(x)
        if abs(d)>2.0:c[i,2]+=SH(x,y)-_H0(x,y)
    g_.vertices.foreach_set('co',c.ravel());g_.update()
    for o in ENV.objects:
        if o.name.split('.')[0] in('tufts','litter','pebbles'):
            me=o.data;sc=me.attributes['sc'].data
            for i,v in enumerate(me.vertices):
                x,y=v.co.x,v.co.y;d=y-road_c(x)
                if abs(d)>2.35:v.co.z+=SH(x,y)-_H0(x,y)
                for I,pz,x0,x1,y0,y1,mg in PADS:
                    q=I@Vector((x,y,0))
                    if x0<q.x<x1 and y0<q.y<y1:sc[i].value=0
                if y<-7.9 and abs(x-pathx(y))<.6 and o.name[:4]=='tuft':sc[i].value=0
# the small mango at (-12.8,-1.3) had its trunk in the carriageway: step it back behind the verge
_dz=H(-12.4,.75)-_H0(-12.8,-1.3)
for o in ENV.objects:
    k_=o.name.split('.')[0]
    if k_=='trunk' and len(o.data.vertices) and math.hypot(o.data.vertices[0].co.x+12.8,o.data.vertices[0].co.y+1.3)<.5:o.location=(.4,2.05,_dz)
    elif k_=='crown' and math.hypot(o.location.x+12.8,o.location.y+1.3)<1.75 and o.location.z>-1:o.location+=Vector((.4,2.05,_dz))
for o in list(ENV.objects):   # understorey from the first pass that stands on the road or its verge further along
    if o.name.split('.')[0] in('bush',) and (o.location.x<-12 or o.location.x>8) and (edge(o.location.x,o.location.y)<2.0 or inpad(o.location.x,o.location.y)):bpy.data.objects.remove(o)
reground()
H,W,RF,sheet=_H0,_W0,_RF0,_sheet
print('BULBS',BULBS);p_=SHOPM@Vector((0,-1.25,.92));q_=SHOPM@Vector((.05,-.75,0));print('SHOP counter front',[round(v,3) for v in p_],'customer',[round(v,3) for v in q_],'yaw',round(math.degrees(SHOPM.to_euler().z),2))
