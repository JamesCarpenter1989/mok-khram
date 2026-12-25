from parts import *
def tube(path,rad,n=20,cap=True,up=(1,0,0)):
    """rad: list of (rx,ry); returns V,F,UV per loop"""
    P=np.asarray(path,float); V=[];F=[];U=[]; m=len(P); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    for i in range(m):
        t=P[min(i+1,m-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t); u=np.asarray(up,float); u=u-t*(u@t); u/=np.linalg.norm(u); v=np.cross(t,u)
        for j in range(n): a=2*math.pi*j/n; V.append(P[i]+u*math.cos(a)*rad[i][0]+v*math.sin(a)*rad[i][1])
    for i in range(m-1):
        for j in range(n):
            k=(j+1)%n; F.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j)); U+=[(j/n*.12,L[i]),((j+1)/n*.12,L[i]),((j+1)/n*.12,L[i+1]),(j/n*.12,L[i+1])]
    if cap:
        for i,s in ((0,-1),(m-1,1)):
            V.append(P[i]); c=len(V)-1
            for j in range(n):
                k=(j+1)%n; F.append((c,i*n+k,i*n+j) if s<0 else (c,i*n+j,i*n+k)); U+=[(.06,L[i]),(.05,L[i]),(.07,L[i])]
    return np.array(V),F,np.array(U)
def wood(name,off=(0,.03),dark=1.,scale=(1.,1.)):
    m,N,L,b=newmat(name); uv=N.new('ShaderNodeUVMap'); mp=N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(off[0],off[1],0); mp.inputs['Scale'].default_value=(3.7*scale[0],.5*scale[1],1); L.new(uv.outputs[0],mp.inputs[0])
    t=img(N,TEX+'wood_c.jpg'); L.new(mp.outputs[0],t.inputs[0]); n=img(N,TEX+'wood_n.jpg','Non-Color'); L.new(mp.outputs[0],n.inputs[0])
    at=N.new('ShaderNodeVertexColor'); at.layer_name='wear'; c=mixc(N,L,'MULTIPLY',1.,t.outputs[0],(1.35*dark,1.12*dark,.86*dark)); c=mixc(N,L,'MIX',at.outputs[0],c,(.125*dark,.068*dark,.036*dark)); L.new(c,b.inputs[0])
    L.new(ramp(N,L,at.outputs[0],0,1,.62,.34),b.inputs['Roughness']); nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=.8; L.new(n.outputs[0],nm.inputs[1]); L.new(nm.outputs[0],b.inputs['Normal']); return m
def steel():
    m,N,L,b=newmat('Him_axe_steel'); g=N.new('ShaderNodeNewGeometry'); tc=N.new('ShaderNodeTexCoord'); co=tc.outputs['Object']; t=img(N,TEX+'rust_c.jpg'); t.projection='BOX'; t.projection_blend=.3; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(6,6,6); L.new(co,mp.inputs[0]); L.new(mp.outputs[0],t.inputs[0])
    ed=N.new('ShaderNodeVertexColor'); ed.layer_name='wear'; n=noise(N,L,co,60,5,.7); r=math_(N,L,'MULTIPLY',ramp(N,L,n,.42,.60),math_(N,L,'SUBTRACT',1.,ed.outputs[0])); 
    L.new(mixc(N,L,'MIX',r,(.33,.32,.31),mixc(N,L,'MULTIPLY',1.,t.outputs[0],(.55,.5,.5))),b.inputs[0]); L.new(math_(N,L,'SUBTRACT',1.,r),b.inputs['Metallic']); L.new(ramp(N,L,r,0,1,.32,.75),b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.0008; L.new(noise(N,L,co,220,5,.7),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def wear(o,w): a=o.data.color_attributes.new('wear','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.repeat(np.asarray(w,np.float32)[:,None],4,1).ravel())
def axe(a,p0,L):
    # blade points toward the target side (forward-down, perpendicular to the handle)
    fw=np.array([-.15,-1,-.1]); fw=fw-a*(fw@a); fw/=np.linalg.norm(fw); s=np.cross(a,fw)
    t=np.linspace(-.05,L,40); path=[p0+a*x+fw*(.012*math.sin((x/L)*2.6*math.pi/2)*1.0-.012*(x/L)) for x in t]; path=np.array(path); path-=(fw*0)
    rad=[(.0125,.0165+.004*math.exp(-((x+.04)/.03)**2)+.0025*max(0,(x-L*.7)/(L*.3))) for x in t]; V,F,U=tube(path,rad,up=s); o=mesh_obj('Him_axe_handle',V,F,U,wood('Him_axe_wood'),0); w=[]
    for x in t: w+=[min(1,.40+.55*math.exp(-((x-.04)/.10)**2)+.5*math.exp(-((x-.36)/.13)**2))]*20
    wear(o,w+[.5,.3]); c=path[-1]-a*.045
    # head: loft from poll to cutting edge
    secs=[(-.048,.034,.0165),(-.044,.036,.0185),(-.020,.036,.020),(.0,.036,.0215),(.022,.034,.018),(.05,.036,.012),(.08,.045,.0075),(.104,.054,.0038),(.116,.058,.0016),(.1185,.0585,.0002)]
    V=[];F=[];w=[]
    ring=[(-1,-.72),(-1,.72),(-.86,1),(-.4,1),(0,1),(.4,1),(.86,1),(1,.72),(1,-.72),(.86,-1),(.4,-1),(0,-1),(-.4,-1),(-.86,-1)]; n=len(ring)
    for y,hh,th in secs:
        bow=.012*max(0,(y-.05)/.07)
        for u,v in ring: V.append(c+a*(u*hh-.006*max(0,y)/.1)+fw*(y+.0-bow*u*u)+s*v*th); w.append(min(1,max(0,(y-.095)/.018)))
    for i in range(len(secs)-1):
        for j in range(n): k=(j+1)%n; F.append((i*n+j,(i+1)*n+j,(i+1)*n+k,i*n+k))
    F.append(tuple(range(n))); F.append(tuple(range(n*(len(secs)-1),n*len(secs)))[::-1])
    me=bpy.data.meshes.new('Him_axe_head'); me.from_pydata([list(v) for v in V],[],F); me.materials.append(steel()); hd=bpy.data.objects.new('Him_axe_head',me); wear(hd,w)
    bv=hd.modifiers.new('bev','BEVEL'); bv.width=.0018; bv.segments=2; bv.limit_method='ANGLE'; import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if hasattr(me,'set_sharp_from_angle'): me.set_sharp_from_angle(angle=.6)
    return [o,hd]
def rake(tip,end):
    b=end-tip; L=np.linalg.norm(b); b=b/L; t=np.linspace(0,L+.10,60); rng=np.random.default_rng(4); wob=np.cumsum(rng.normal(size=(60,3)),0)*.0006; wob-=np.linspace(0,1,60)[:,None]*wob[-1]
    path=tip+b*t[:,None]+wob; V,F,U=tube(path,[(.0145-.0015*x/L,)*2 for x in t]); m=wood('Him_rake_wood',(.2,.055),.95); h=mesh_obj('Him_rake_handle',V,F,U,m); 
    w=[]
    for x in t: d=L-x; w+=[min(1,.15+.7*math.exp(-((d-.13)/.12)**2)+.7*math.exp(-((d-.62)/.14)**2))]*20
    wear(h,w+[.2,.2]); out=[h]
    side=np.cross(b,(0,0,1)); side/=np.linalg.norm(side); up=np.array([0,0,1.]); f=np.cross(side,up); c=tip+up*.012
    def box(c,ax,hs,name,mt=m):
        X=np.array([[x,y,z] for x in (-1,1) for y in (-1,1) for z in (-1,1)])*hs; V=c+X@np.stack(ax); F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        uv=[]; 
        for q in F: 
            for i in q: uv.append((X[i][1]+X[i][2]+.03,X[i][0]))
        o=mesh_obj(name,V,F,uv,mt); wear(o,[.12]*8); o.data.polygons.foreach_set('use_smooth',[False]*6); bv=o.modifiers.new('b','BEVEL'); bv.width=.002; bv.segments=2; return o
    out.append(box(c,(side,f,up),np.array([.27,.016,.020]),'Him_rake_bar'))
    for i in range(11):
        x=-.245+.049*i; out.append(box(c+side*x-up*.030+f*.0,(up,side,f),np.array([.028+rng.normal()*.002,.0052,.0065]),'Him_rake_tooth%02d'%i))
    return out
