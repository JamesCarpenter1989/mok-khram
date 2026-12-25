import bpy,sys,math,numpy as np
sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from himlib import *
import eyes
TEX='/home/claude/hm/char/tex/'
def newmat(n): m=bpy.data.materials.new(n); return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def img(N,f,cs='sRGB'):
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f,check_existing=True); t.image.colorspace_settings.name=cs; return t
def math_(N,L,op,a,b=None):
    m=N.new('ShaderNodeMath'); m.operation=op
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(int,float)): m.inputs[i].default_value=x
        else: L.new(x,m.inputs[i])
    return m.outputs[0]
def mixc(N,L,mode,f,a,b):
    m=N.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=mode
    for s,x in ((0,f),(6,a),(7,b)):
        if isinstance(x,(int,float)): m.inputs[s].default_value=x
        elif isinstance(x,tuple): m.inputs[s].default_value=x+(1,) if len(x)==3 else x
        else: L.new(x,m.inputs[s])
    return m.outputs[2]
def noise(N,L,co,sc,det=3,rough=.55):
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough; L.new(co,n.inputs['Vector']); return n.outputs[0]
def ramp(N,L,x,a,b,c=0.,d=1.):
    m=N.new('ShaderNodeMapRange'); L.new(x,m.inputs[0]); 
    for i,v in zip((1,2,3,4),(a,b,c,d)): m.inputs[i].default_value=v
    return m.outputs[0]
def skin_mat():
    m,N,L,b=newmat('Him_skin'); at=N.new('ShaderNodeAttribute'); at.attribute_name='rest'; co=at.outputs['Vector']
    t=img(N,TEX+'skin_tan.jpg'); tint=N.new('ShaderNodeVertexColor'); tint.layer_name='tint'; aux=N.new('ShaderNodeVertexColor'); aux.layer_name='aux'; sep=N.new('ShaderNodeSeparateColor'); L.new(aux.outputs[0],sep.inputs[0]); oil,dust,scalp=sep.outputs
    c=mixc(N,L,'MULTIPLY',1.,t.outputs[0],tint.outputs[0])
    n1=noise(N,L,co,75,4); n2=noise(N,L,co,430,3); n3=noise(N,L,co,1700,2)
    c=mixc(N,L,'MULTIPLY',ramp(N,L,n1,.35,.7,0,.30),c,(.80,.70,.62))       # blotchy melanin/blood
    c=mixc(N,L,'MULTIPLY',ramp(N,L,n2,.42,.72,0,.45),c,(.78,.70,.66))
    c=mixc(N,L,'MULTIPLY',ramp(N,L,n3,.45,.75,0,.35),c,(.80,.74,.70))
    # sparse freckles
    v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=95; L.new(co,v.inputs['Vector']); sc=N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'],sc.inputs[0])
    fr=math_(N,L,'MULTIPLY',ramp(N,L,v.outputs['Distance'],.05,.12,1,0),math_(N,L,'GREATER_THAN',sc.outputs[0],.84)); c=mixc(N,L,'MULTIPLY',math_(N,L,'MULTIPLY',fr,.45),c,(.45,.30,.24))
    c=mixc(N,L,'MIX',math_(N,L,'MULTIPLY',scalp,.93),c,(.045,.030,.022))
    dn=ramp(N,L,noise(N,L,co,55,5,.65),.3,.62); c=mixc(N,L,'MIX',math_(N,L,'MULTIPLY',dust,math_(N,L,'MULTIPLY',dn,.75)),c,(.22,.15,.092))
    L.new(c,b.inputs['Base Color'])
    sm=N.new('ShaderNodeVertexColor'); sm.layer_name='sssm'; L.new(sm.outputs[0],b.inputs['Subsurface Weight']); b.inputs['Subsurface Radius'].default_value=(.0036,.0013,.0006); b.inputs['Subsurface Scale'].default_value=1.; b.subsurface_method='RANDOM_WALK_SKIN'; b.inputs['Subsurface IOR'].default_value=1.4; b.inputs['Subsurface Anisotropy'].default_value=.8
    rgh=math_(N,L,'ADD',ramp(N,L,oil,0,1,.56,.39),math_(N,L,'ADD',ramp(N,L,n2,.3,.7,-.09,.09),ramp(N,L,n1,.3,.7,-.06,.06))); rgh=math_(N,L,'ADD',rgh,math_(N,L,'MULTIPLY',dust,.3)); L.new(rgh,b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.42; b.inputs['IOR'].default_value=1.42
    vp=N.new('ShaderNodeTexVoronoi'); vp.inputs['Scale'].default_value=850; vp.feature='SMOOTH_F1'; L.new(co,vp.inputs['Vector'])
    vf=N.new('ShaderNodeTexVoronoi'); vf.inputs['Scale'].default_value=1700; vf.feature='DISTANCE_TO_EDGE'; L.new(co,vf.inputs['Vector'])
    h=math_(N,L,'ADD',math_(N,L,'MULTIPLY',vp.outputs['Distance'],.85),math_(N,L,'ADD',math_(N,L,'MULTIPLY',n2,.9),math_(N,L,'ADD',math_(N,L,'MULTIPLY',n3,.4),math_(N,L,'MULTIPLY',ramp(N,L,vf.outputs['Distance'],0,.12),.18))))
    ml=N.new('ShaderNodeMapping'); ml.inputs['Scale'].default_value=(1,.12,.12); L.new(co,ml.inputs[0]); lp=noise(N,L,ml.outputs[0],1100,2,.5); h=math_(N,L,'ADD',h,math_(N,L,'MULTIPLY',lp,math_(N,L,'MULTIPLY',aux.outputs['Alpha'],1.1)))   # vertical creases on the lips
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.00062; L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def vn(V,F):
    n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(4)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def blob(P,c,r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))
def skin_attrs(h):
    P=h.P; z=h.J['eye.L'][0][2]; n=len(P); tint=np.ones((n,3)); oil=np.zeros(n); dust=np.zeros(n); sc=np.zeros(n)
    def tn(w,c): 
        nonlocal tint; tint=tint*(1-w[:,None]*(1-np.array(c)))
    for s in (1,-1):
        tn(blob(P,(s*.043,-.125,z-.034),(.020,.05,.016)),(1.0,.87,.82))      # sun-flushed cheeks
        tn(blob(P,(s*.030,-.14,z-.013),(.015,.04,.006))*.8,(.80,.76,.80))      # under-eye
        tn(blob(P,(s*.031,-.14,z+.008),(.017,.04,.006))*.7,(.80,.74,.74))      # upper lid
        tn(blob(P,(s*.082,-.02,z-.005),(.018,.05,.04))*.8,(1.0,.80,.75))       # ears
        oil+=blob(P,(s*.040,-.13,z-.020),(.014,.05,.010))*.45
    tn(blob(P,(0,-.165,z-.038),(.017,.03,.014)),(.98,.86,.81))
    tn(blob(P,(0,-.155,z-.061),(.026,.03,.0065))*.60,(.80,.80,.84))          # moustache shadow
    tn(blob(P,(0,-.145,z-.095),(.022,.04,.014))*.30,(.86,.85,.88))
    tn(blob(P,(0,-.14,z+.045),(.06,.05,.02))*.5,(.90,.86,.84))
    oil+=blob(P,(0,-.14,z+.038),(.045,.05,.022))*.7+blob(P,(0,-.165,z-.030),(.011,.04,.020))*.95+blob(P,(0,-.15,z-.095),(.015,.04,.010))*.4+blob(P,(0,-.155,z-.072),(.024,.03,.010))*.6
    nos=np.zeros(n)
    for s in (1,-1): nos=np.maximum(nos,blob(P,(s*.0085,-.151,z-.0475),(.0042,.009,.0026)))
    tn(np.clip(nos*1.6,0,1),(.22,.14,.12)); thin=np.zeros(n)
    for s in (1,-1): thin=np.maximum(thin,blob(P,(s*.013,-.150,z-.045),(.012,.016,.010)))
    s_mask=1-np.clip(1.5*thin,0,.92)
    # finger nails: dorsal side of the last phalanx
    N_=vn(P,h.faces); nail=np.zeros(n)
    for sd in 'LR':
        J=h.J; a=J['finger2-1.'+sd][0]-J['wrist.'+sd][0]; b_=J['finger5-1.'+sd][0]-J['wrist.'+sd][0]; pn=np.cross(a,b_); pn=pn/np.linalg.norm(pn)*(1 if sd=='R' else -1)
        for k in range(1,6):
            H_,E=J['finger%d-3.%s'%(k,sd)]; d=E-H_; L_=np.linalg.norm(d); d=d/L_; v=P-H_; q=v@d; dors=-pn
            if k==1: t2=J['finger4-1.'+sd][0]-J['finger1-1.'+sd][0]; dors=-(t2/np.linalg.norm(t2)+pn*.55)
            dors=dors-d*(dors@d); dors/=np.linalg.norm(dors); r=np.linalg.norm(v-np.outer(q,d),axis=1); nail=np.maximum(nail,((q>.45*L_)&(q<1.25*L_)&(r<.012)&(N_@dors>.72)).astype(float))
    print('nail verts',int(nail.sum())); tn(nail,(1.12,.98,.95)); oil=np.maximum(oil,nail*1.0)
    # scalp under the hair
    import re
    az=np.abs(np.degrees(np.arctan2(P[:,0],-(P[:,1]+.035)))); AZ=[0,20,38,50,60,70,79,86,100,112,125,150,180]; HZ=np.array([.067,.064,.057,.040,.018,-.004,-.022,-.002,-.010,-.034,-.046,-.056,-.060])+z
    hm=np.clip((P[:,2]-np.interp(az,AZ,HZ)-.001)/.022,0,1)*(P[:,2]>z-.06); earn=np.abs(P[:,0])>.082; sc=hm*np.where(earn&(P[:,2]<z+.02),0,1)*.95
    reg=h.regions; ft=reg==9; dust=np.where(ft,.30+.75*np.clip(1-P[:,2]/.05,0,1),0); ll=reg==8; dust=np.where(ll,np.clip(1-P[:,2]/.30,0,1)*.45,dust); hd=reg==6; dust=np.where(hd,.14,dust); la=reg==5; dust=np.where(la,.06,dust)
    tn(np.isin(reg,(5,6)).astype(float)*.8,(.84,.77,.72)); tn(np.isin(reg,(0,1)).astype(float)*.12,(.9,.85,.8))
    return tint,oil.clip(0,1),dust.clip(0,1)*(1-nail),sc,s_mask
def mesh_obj(name,V,F,uv=None,mat=None,sub=0):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(),[],[list(dict.fromkeys(map(int,f))) for f in F])
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
    o=bpy.data.objects.new(name,me)
    if mat: me.materials.append(mat)
    if sub: md=o.modifiers.new('sub','SUBSURF'); md.levels=1; md.render_levels=sub
    return o
def body_obj(h,V,mat,sub=2,cull=None):
    """cull: bool per base vertex -> faces with all verts culled are removed (hidden under clothes)"""
    F=h.faces; U=h.fuv
    if cull is not None: k=~cull[F].all(1); F=F[k]; U=U[k]
    used=np.unique(F); mp=np.full(len(V),-1); mp[used]=np.arange(len(used))
    o=mesh_obj('Him_body',V[used],mp[F],h.m.uv[U.ravel()],mat,sub); me=o.data
    t,oil,dust,sc,sss=skin_attrs(h)
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',h.P[used].ravel().astype(np.float32))
    for nm,c in (('tint',np.c_[t,np.ones(len(t))]),('sssm',np.c_[sss,sss,sss,sss*0+1]),('aux',np.stack([oil,dust,sc,np.clip(1.3*blob(h.P,(0,-.158,h.J['eye.L'][0][2]-.074),(.025,.030,.0105)),0,1)],1))):
        a=me.color_attributes.new(nm,'FLOAT_COLOR','POINT'); a.data.foreach_set('color',c[used].ravel().astype(np.float32))
    return o
def hair_mat(name='Him_hair',mel=.93,rough=.30,rad=.42,red=.35,rnd=.12):
    m=bpy.data.materials.new(name); N=m.node_tree.nodes; L=m.node_tree.links; N.remove(N['Principled BSDF']); p=N.new('ShaderNodeBsdfHairPrincipled'); p.parametrization='MELANIN'
    for k,v in (('Melanin',mel),('Melanin Redness',red),('Roughness',rough),('Radial Roughness',rad),('Random Color',rnd),('Random Roughness',.15),('Coat',.0)):
        if k in p.inputs: p.inputs[k].default_value=v
    L.new(p.outputs[0],N['Material Output'].inputs[0]); return m
def strands_obj(name,S,rad,mat,taper=.35):
    """S n x k x 3"""
    n,k,_=S.shape; cu=bpy.data.hair_curves.new(name); cu.add_curves([k]*n); cu.attributes['position'].data.foreach_set('vector',S.astype(np.float32).ravel())
    r=np.asarray(rad)*np.ones(n); prof=np.interp(np.linspace(0,1,k),[0,.1,.6,1],[1,1,.85,taper]); a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',(r[:,None]*prof[None]).astype(np.float32).ravel())
    cu.materials.append(mat); return bpy.data.objects.new(name,cu)
def xf(M,P): return P@M[:3,:3].T+M[:3,3]
def head_parts(h,M,gaze,link):
    """hair, brows, lashes, eyes placed with the head bone matrix M"""
    Z=np.load('/home/claude/hm/char/strands.npz'); hm=hair_mat(); bm=hair_mat('Him_brow',.90,.4,.5)
    link(strands_obj('Him_hair',xf(M,Z['hair']),Z['hr'],hm,.45)); link(strands_obj('Him_brows',xf(M,Z['brow']),.000052,bm,.25)); link(strands_obj('Him_lashes',xf(M,Z['lash']),.000045,bm,.15))
    if 'fuzz' in Z: link(strands_obj('Him_fuzz',xf(M,Z['fuzz']),.000016,bm,.3))
    mt=eyes.mats(); R0=M[:3,:3]
    for s,c in (('L',Z['EYL']),('R',Z['EYRc'])):
        cw=xf(M,c); R=align((0,-1,0),R0.T@(np.asarray(gaze)-cw))
        for o in eyes.build('Him_eye'+s,cw,float(Z['EYR']),R0@R,None,mt): link(o)
    # tear line along the lower lid
    wet=bpy.data.materials.new('Him_tear'); b=wet.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.8,.62,.55,1); b.inputs['Roughness'].default_value=.05; b.inputs['Alpha'].default_value=.25
    r=float(Z['EYR'])
    for c,ld in ((Z['EYL'],Z['lidd']),(Z['EYRc'],Z['lidd_r'])):
        x=ld[:,0]; z=np.poly1d(np.polyfit(x-x.mean(),ld[:,1],5))(x-x.mean())-.0001; y=c[1]-np.sqrt(np.maximum(1e-9,r*r-(x-c[0])**2-(z-c[2])**2))-.00015
        cu=strands_obj('Him_tear',xf(M,np.stack([x,y,z],1))[None],  .00016,wet,1.); link(cu)
