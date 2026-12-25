import bpy,numpy as np,math
def fit_sphere(P):
    A=np.c_[2*P,np.ones(len(P))]; x=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0]; return x[:3],math.sqrt(x[3]+(x[:3]**2).sum())
IR=.0061; PUP=.0023
def eye_geo(r,kind,nt=72):
    lim=math.asin(IR*1.04/r)
    if kind=='ball': th=np.r_[np.linspace(0,1,40)*lim*1.0, lim+np.linspace(0,1,50)[1:]**1.3*(2.2-lim)]
    else: th=np.r_[np.linspace(0,1,24)*lim*1.12, lim*1.12+np.linspace(0,1,40)[1:]*(2.0-lim*1.12)]
    V=[];
    for t in th:
        rho=r*math.sin(t); z=r*math.cos(t)
        if kind=='ball' and t<=lim: 
            f=t/lim; rho=IR*1.04*f; z=r*math.cos(lim)-.0005*0-(1-f**2)*.0004-.0006*min(1,(1-f)*12)
            if rho<PUP: z-=.0004
        if kind=='cornea':
            z+=.00012; rho*=1+.00012/r
            f=min(1,t/(lim*1.12)); z+=.0016*(1-f*f)**1.6
        V.append((rho,z))
    P=[];U=[]
    for rho,z in V:
        for j in range(nt):
            a=2*math.pi*j/nt; P.append((rho*math.cos(a),-z,rho*math.sin(a)))
    F=[]
    for i in range(len(V)-1):
        for j in range(nt): k=(j+1)%nt; F.append((i*nt+j,(i+1)*nt+j,(i+1)*nt+k,i*nt+k))
    P=np.array(P); return P,np.array(F),V
def mats():
    m=bpy.data.materials.new('Him_eyeball'); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    at=N.new('ShaderNodeVertexColor'); at.layer_name='Col'; L.new(at.outputs[0],b.inputs[0]); b.inputs['Roughness'].default_value=.45; b.inputs['Specular IOR Level'].default_value=.25
    b.inputs['Subsurface Weight'].default_value=.25; b.inputs['Subsurface Radius'].default_value=(.0025,.0012,.0008); b.inputs['Subsurface Scale'].default_value=1
    c=bpy.data.materials.new('Him_cornea'); nt=c.node_tree; N=nt.nodes; L=nt.links; o=N['Material Output']; N.remove(N['Principled BSDF'])
    g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02; t=N.new('ShaderNodeBsdfTransparent'); fr=N.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.30; mx=N.new('ShaderNodeMixShader')
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=900; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.05; bp.inputs['Distance'].default_value=.0002; L.new(no.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],g.inputs['Normal'])
    L.new(fr.outputs[0],mx.inputs[0]); L.new(t.outputs[0],mx.inputs[1]); L.new(g.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
    return m,c
def colours(P,V,nt,seed):
    rng=np.random.default_rng(seed); n=len(V); C=np.ones((n*nt,4)); lim=IR*1.04
    fib=np.convolve(np.tile(rng.random(nt),3),[.25,.5,.25],'same')[nt:2*nt]; fib2=rng.random((n,nt))
    for i,(rho,z) in enumerate(V):
        for j in range(nt):
            a=2*math.pi*j/nt; front=(z>0)
            if front and rho<PUP: c=np.array([.002,.002,.002])
            elif front and rho<=lim*1.0005 and i<40:
                f=(rho-PUP)/(lim-PUP); c=np.array([.050,.0185,.0070])*(.45+.7*fib[j]*(1-abs(f-.35))+.2*fib2[i,j]); 
                c=c*(1.25-.5*f); c*=1-.85*max(0,(f-.80)/.20)**1.2; c*=min(1,.3+f*8)
            else:
                e=min(1,max(0,(rho-lim)/.0012)) if front else 1
                w=np.array([.45,.405,.365]); far=min(1,max(0,(rho-lim)/.0075)) if front else 1
                w=w*(1-far*np.array([.10,.24,.27])); w*=.97+.06*rng.random()
                c=np.array([.10,.075,.06])*(1-e)+w*e
            C[i*nt+j,:3]=c
    return C
def build(name,centre,r,R,M,mats_):
    out=[]
    for kind,mt in zip(('ball','cornea'),mats_):
        P,F,V=eye_geo(r,kind); me=bpy.data.meshes.new(name+'_'+kind); Q=(R@P.T).T+centre
        me.from_pydata(Q.tolist(),[],F.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mt)
        if kind=='ball':
            ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',colours(P,V,72,3).ravel().astype(np.float32))
        me.update(); o=bpy.data.objects.new(name+'_'+kind,me); out.append(o)
    out[1].visible_shadow=False
    return out
