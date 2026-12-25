"""build + render one ICT identity candidate"""
import sys,json; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
from scipy.spatial import cKDTree
import math
from idfit import *
from parts import newmat,img,noise,ramp,math_,mixc,mesh_obj,strands_obj,hair_mat
import eyes
SRC=open('/home/claude/hm/work_leng/build/scripts/head.py').read(); ICT='/home/claude/hm/char/ict/'
def tob(P): P=np.asarray(P); return np.stack([P[...,0],-P[...,2],P[...,1]],-1)/100+OFF
OFF=np.zeros(3)
def eyesphere(P,sd):
    u=np.unique(o['F'][o['M']==(4 if sd>0 else 6)]); Q=P[u[u>=0]]; A=np.c_[2*Q,np.ones(len(Q))]; x=np.linalg.lstsq(A,(Q**2).sum(1),rcond=None)[0]; return x[:3]
def smooth01(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def sculpt(P,p):
    """soft Southeast-Asian lid: epicanthic fold + fuller upper lid, symmetric (cm)"""
    P=P.copy(); l=P[LM].copy(); D=np.zeros_like(P); sk=np.arange(NF)
    for sg,ic,oc,ut in ((-1,39,36,(37,38)),(1,42,45,(43,44))):
        a=l[ic]; b=l[oc]; top=(l[ut[0]]+l[ut[1]])/2; X=P[sk]; ew=np.linalg.norm(b-a)
        t=((X-a)@(b-a))/ew**2
        # fold: skin just above/medial of the inner corner drapes down and forward over it
        c=a+np.array([-sg*.05,.20,.0]); w=np.exp(-(((X-c)/[.42,.30,.8])**2).sum(1)); D[sk]+=w[:,None]*np.array([sg*.10,-.13,.07])*p.get('epi',1)
        # upper lid platform fuller, crease lower and softer
        c=top+np.array([0,.42,-.05]); w=np.exp(-(((X-c)/[1.25,.33,1.2])**2).sum(1)); D[sk]+=w[:,None]*np.array([0,-.115,.13])*p.get('lid',1)
        # tiny lateral lift
        w=np.exp(-(((X-b)/[.6,.45,.9])**2).sum(1)); D[sk]+=w[:,None]*np.array([0,.03,0])
    # lower, softer bridge, rounder and slightly broader tip (bilaterally symmetric)
    n=p.get('nose',0.); X=P[:NF]; br=l[27]*.45+l[28]*.55; w=np.exp(-(((X-br)/[.62,1.05,1.0])**2).sum(1)); D[:NF]+=n*w[:,None]*np.array([0,0,-.24]); D[:NF,0]+=n*w*np.sign(X[:,0])*.05*np.clip(np.abs(X[:,0])/.4,0,1)
    w=np.exp(-(((X-l[30])/[.75,.60,.7])**2).sum(1)); D[:NF]+=n*w[:,None]*np.array([0,.02,-.15]); D[:NF,0]+=n*w*np.clip(X[:,0]/.5,-1,1)*.07
    for i,sg in ((31,-1),(35,1)):
        c=l[i]+np.array([sg*.35,.25,-.3]); w=np.exp(-(((X-c)/[.55,.55,.8])**2).sum(1)); D[:NF,0]+=n*sg*w*.11
    if p.get('cheek'):
        for sg in (-1,1): c=np.array([sg*4.6,l[33][1]-.6,7.6]); w=np.exp(-(((X-c)/[1.7,1.9,2.6])**2).sum(1)); D[:NF]+=p['cheek']*w[:,None]*np.array([sg*.55,0,.6])
    P+=D
    if p.get('asym'):
        r=np.random.default_rng(p.get('aseed',4)); A=np.tensordot(r.normal(size=100),Ia,1); m=np.linalg.norm(A[:6706],axis=1).max(); P=P+A*(p['asym']/m)
    # slimmer neck, blended below the jaw
    w=smooth01((-6.2-P[:NF,1])/3.2)*smooth01((P[:NF,1]+17.5)/4.); w*=(1-smooth01((P[:NF,2]-5.5)/3.)); P[:NF,0]*=1-p.get('neck',.13)*w
    return P
class NS: pass
def grow_all(P,seed=11,hp={}):
    """returns strands for this head in Blender space"""
    global OFF
    eL,eR=eyesphere(P,1),eyesphere(P,-1); OFF=np.zeros(3); m=(eL+eR)/2; OFF=np.array([0,-.123+m[2]/100,1.5869-m[1]/100])
    f=np.r_[o['F'][o['M']==0],o['F'][o['M']==1]]; V=tob(P[:NF]); bpy.context.scene.collection
    ob=mesh_obj('tmp',V,f if (f>=0).all() else [q[q>=0] for q in f]); bpy.context.scene.collection.objects.link(ob); md=ob.modifiers.new('s','SUBSURF'); md.levels=1; e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n=len(e.vertices); SV=np.zeros(n*3,np.float32); e.vertices.foreach_get('co',SV); SV=SV.reshape(-1,3).astype(float); e.calc_loop_triangles(); T=np.zeros(len(e.loop_triangles)*3,np.int32); e.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3).astype(int); bpy.data.objects.remove(ob)
    T=T[SV[T][:,:,2].min(1)>1.40]; bvh=BVHTree.FromPolygons(SV.tolist(),T.tolist())
    g=dict(np=np,math=math,rng=np.random.default_rng(seed),SV=SV,T=T,bvh=bvh,Vector=Vector,cKDTree=cKDTree,print=lambda *a:None)
    E=tob(np.array([eL,eR])); g['eyeL']=E[0]; g['EYC']={1:E[0],-1:E[1]}; g['EYR']=hp.get('eyer',.01505); g['sc']=None
    EZ_=E[0][2]; A=SRC[SRC.index('def nz(a)'):SRC.index('# ---- brows')].replace("eyeL=h.J['eye.L'][0]; ",""); 
    for a,b in hp.get('sub',[]): assert a in A,a; A=A.replace(a,b)
    exec(A,g)
    if hp.get('extra'):
        # second pass on top of the chosen haircut: fill the crown, and feather the side hairline
        A2=A
        for a,b in (("P,Nn=sample(60000,headmask)","P,Nn=sample(15000,lambda P:(np.linalg.norm(P[:,:2]-np.array([-.012,.045]),axis=1)<.052)&(P[:,2]>EZ+.06))"),
          ("Pb,Nb=sample(46000,lambda P:headmask(P)&(P[:,2]<EZ+.085)&(np.abs(np.degrees(sph(P)[2]))>42))","Pb,Nb=sample(17000,lambda P:(np.abs(P[:,2]-hairline(sph(P)[2])-.004)<.018)&(np.abs(np.degrees(sph(P)[2]))>36)&(np.abs(P[:,0])<.0765))"),
          ("jit=.004*vnoise(P,160,5)[:,0]+.003*rng.normal(size=len(P))","jit=.006*vnoise(P,210,8)[:,0]+.008*rng.normal(size=len(P))"),("L=np.maximum(L,.003)","L=np.where(P[:,2]<EZ+.055,.0022+.0050*rng.random(len(P)),L*.8)"),("[.012,.018,.030]","[.012,.030,.034]"),("clumps(P,420,1)","clumps(P,130,7)"),("clumps(P,4200,2)","clumps(P,1500,8)"),("(.0255*topm","(.0170*topm")):
            assert a in A2,a; A2=A2.replace(a,b)
        g2=dict(g); g2['rng']=np.random.default_rng(77); exec(A2,g2); thin=np.where(g2['P'][:,2]<EZ_+.055,.75,1.); g['hair']=np.concatenate([g['hair'],g2['hair']]); g['hr']=np.r_[g['hr'],g2['hr']*thin]
    B=SRC[SRC.index('# ---- lids'):SRC.index('# ---- barely-there')]; i=B.index('import eyes'); j=B.index("print('eye r'"); B=B[:i]+B[j:]; B=B.replace("print('eye r',EYR,EYC); ","").replace("print('lid',sg,","_=(").replace("*1000*","*1000*"); exec(B,g)
    # brows from the landmark line
    r=g['rng']; l=tob(P[LM]); out=[]
    for ids,sg in ((range(22,27),1),(range(21,16,-1),-1)):
        q=l[list(ids)]; s=np.linspace(0,1,5); up=np.array([0,0,1.]); q=q.copy(); q[:,2]+=np.array([-.0026,-.0014,-.0006,.0008,.0050]); q[4]=q[3]+(q[4]-q[3])*.72
        cs=[np.poly1d(np.polyfit(s,q[:,k],3)) for k in range(3)]; n=hp.get('nbrow',900); k=0
        while k<n:
            f_=r.random(); half=np.interp(f_,[0,.10,.5,.8,1.],[.0036,.0050,.0048,.0036,.0010])*hp.get('browt',1.); v=r.normal()*.55
            if abs(v)>1.45 or r.random()>np.interp(f_,[0,.08,.2,.8,1],[.22,.6,1,.95,.5])*(1.15-.35*abs(v)): continue
            f2=-.03+1.03*f_; b=np.array([c(f2) for c in cs])+up*(v*half+hp.get('browdz',-.0058)); loc,nn,_,_=bvh.find_nearest(Vector(b)); loc=np.array(loc);nn=np.array(nn)
            an=math.radians(np.interp(f_,[0,.12,.35,.7,1],[74,48,24,6,-12])-v*16*(1-.5*f_))+r.normal()*.21; dd=np.array([sg*math.cos(an),0,math.sin(an)]); dd-=nn*(dd@nn); dd/=np.linalg.norm(dd); L_=(.0088-.0030*f_)*(.45+.75*r.random()); st=[loc-nn*.0003]; dc=dd+nn*.30; dc/=np.linalg.norm(dc)
            for _i in range(6): st.append(st[-1]+dc*L_/6); dc=dc-nn*.075+np.array([0,0,-.025]); dc/=np.linalg.norm(dc)
            out.append(st); k+=1
    g['brow']=np.array(out); return g
def skinm(nm):
    m,N,L,b=newmat('Leng_'+nm); c=img(N,ICT+nm+'_c.png'); h=img(N,ICT+nm+'_h.png','Non-Color'); r=img(N,ICT+nm+'_r.png','Non-Color'); a=N.new('ShaderNodeVertexColor'); a.layer_name='aux'; sp=N.new('ShaderNodeSeparateColor'); L.new(a.outputs[0],sp.inputs[0])
    col=mixc(N,L,'MIX',math_(N,L,'MULTIPLY',sp.outputs[0],.97),c.outputs[0],(.040,.026,.019)); col=mixc(N,L,'MULTIPLY',sp.outputs[1],col,(.10,.055,.045)); L.new(col,b.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value=.45; L.new(math_(N,L,'SUBTRACT',1.,sp.outputs[1]),b.inputs['Subsurface Weight']); b.inputs['Subsurface Radius'].default_value=(.0030,.0011,.0005); b.inputs['Subsurface Scale'].default_value=1; b.subsurface_method='RANDOM_WALK_SKIN'; b.inputs['Subsurface IOR'].default_value=1.4; b.inputs['Subsurface Anisotropy'].default_value=.8
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.0005*1.5; L.new(h.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def assemble(P,g,link,gaze,hp={}):
    f=[];uv=[];mi=[]
    keep=(o['M']<2); F=o['F'][keep]; FT=o['FT'][keep]; Mm=o['M'][keep]; V=tob(P[:NF]); uvs=[]
    for q,t,m in zip(F,FT,Mm): k=q>=0; f.append(q[k]); uvs.append(o['VT'][t[k]]-[m,0])
    ob=mesh_obj('Leng_head',V,f,np.concatenate(uvs),None,2); me=ob.data; me.materials.append(skinm('face')); me.materials.append(skinm('back')); me.polygons.foreach_set('material_index',Mm.astype(np.int32))
    aux=np.zeros((NF,4),np.float32); aux[:,3]=1; r,t,p=g['sph'](V); hl=g['hairline'](p); aux[:,0]=np.clip((V[:,2]-hl-.004)/.042,0,1)*((np.abs(V[:,0])<.078)|(V[:,2]>g['EZ']+.02))
    # nostril interior dark
    nb=tob(P[LM[33]]); 
    for sg in (1,-1): c=nb+np.array([sg*.0062,.004,.0048]); aux[:,1]=np.maximum(aux[:,1],np.clip(.9*np.exp(-(((V-c)/[.0034,.0060,.0022])**2).sum(1)),0,1))
    a=me.color_attributes.new('aux','FLOAT_COLOR','POINT'); a.data.foreach_set('color',aux.ravel()); link(ob)
    hm=hair_mat('Leng_hairmat',.985,.30,.42,.12,.05); bm=hair_mat('Leng_browmat',.97,.4,.5,.15); link(strands_obj('Leng_hair',g['hair'],g['hr'],hm,.45)); link(strands_obj('Leng_brows',g['brow'],hp.get('browr',.000036),bm,.25)); link(strands_obj('Leng_lashes',g['LASH'],.000058,bm,.2))
    mt=eyes.mats()
    from himlib import align
    for s,sg in (('L',1),('R',-1)):
        c=g['EYC'][sg]; R=align((0,-1,0),np.asarray(gaze)-c)
        for e in eyes.build('Leng_eye'+s,c,g['EYR'],R,None,mt): link(e)
    wet=bpy.data.materials.new('Leng_tear'); b=wet.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.8,.62,.55,1); b.inputs['Roughness'].default_value=.05; b.inputs['Alpha'].default_value=.22
    for sg in (1,-1):
        ld=g['LID'][sg][1]; c=g['EYC'][sg]; r=g['EYR']; x=ld[:,0]; z=np.poly1d(np.polyfit(x-x.mean(),ld[:,1],5))(x-x.mean()); y=c[1]-np.sqrt(np.maximum(1e-9,r*r-(x-c[0])**2-(z-c[2])**2))-.0001; link(strands_obj('Leng_tear',np.stack([x,y,z],1)[None],.00016,wet,1.))
    # the caruncle/inner corner and mouth interior from the scan model
    tm,N,L,b=newmat('Leng_flesh'); b.inputs[0].default_value=(.42,.17,.13,1); b.inputs['Roughness'].default_value=.3; b.inputs['Subsurface Weight'].default_value=.5; b.inputs['Subsurface Radius'].default_value=(.003,.001,.0006); b.inputs['Subsurface Scale'].default_value=1
    q=o['F'][o['M']==2]; u=np.unique(q[q>=0]); mp=np.full(len(P),-1); mp[u]=np.arange(len(u)); link(mesh_obj('Leng_gums',tob(P[u]),[mp[x[x>=0]] for x in q],None,tm))
    return ob
def studio(sc):
    """soft overcast window light + fill"""
    w=bpy.data.worlds.new('W'); sc.world=w; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.62,.68,.76,1); bg.inputs[1].default_value=.55
    for loc,sz,en,col in (((-1.5,-1.8,2.6),1.3,42,(1,.95,.88)),((1.7,-1.7,1.6),1.6,13,(.90,.95,1)),((.9,1.4,2.5),.9,22,(1,.97,.93))):
        l=bpy.data.lights.new('a','AREA'); l.size=sz; l.energy=en; l.color=col; ob=bpy.data.objects.new('a',l); ob.location=loc; ob.rotation_euler=(Vector(loc)-Vector((0,-.05,1.56))).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(ob)
def snap(sc,cam,tgt,path,w,h,spp,lens=85):
    from render import shot
    c=sc.camera or bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); 
    if not sc.camera: sc.collection.objects.link(c); sc.camera=c
    import render; render.EXPO=0.; shot(sc,cam,tgt,path,w,h,spp,lens)
def views(sc,tag,w=360,h=450,spp=16,which='fqp',lens=175):
    from PIL import Image; z=1.5869-.018; cams=dict(f=(0,-1.72,z+.01),q=(1.17,-1.25,z+.01),p=(1.68,-.06,z+.01),c=(0.05,-1.72,z+.03)); T=dict(f=(0,-.10,z),q=(0,-.07,z),p=(0,-.05,z),c=(0,-.12,z-.002)); W=Image.new('RGB',(w*len(which),h))
    for i,k in enumerate(which): snap(sc,cams[k],T[k],'/tmp/w/fg_%s_%s.png'%(tag,k),w,h,spp,lens if k!='c' else 215); W.paste(Image.open('/tmp/w/fg_%s_%s.png'%(tag,k)).convert('RGB'),(i*w,0))
    W.save('/tmp/w/fg_%s.png'%tag); return W
def candidate(tag,tg,seed,p,hp={},**kw):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; w,P=fit(tg,seed); P=sculpt(P,p); g=grow_all(P,hp=hp); assemble(P,g,sc.collection.objects.link,(0,-1.75,1.58),hp); studio(sc); sc.render.film_transparent=False; np.savez('/tmp/w/cand_%s.npz'%tag,w=w,P=P); return views(sc,tag,**kw)
