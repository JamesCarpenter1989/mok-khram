"""assemble leng2.glb"""
import sys,math,os; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
import bpy,cv2,numpy as np
from avbase import *
from avtex import Pat,PAL
from build import loop_shell,despike
from cloth import vnormals
from mathutils.bvhtree import BVHTree; from mathutils import Vector
from scipy.spatial import cKDTree
A='/home/claude/hm/work_leng/build/avatar/'; TX='/home/claude/hm/npm/ara3d-data-1.4.0/package/assets/textures/'
B=Base(); h=B.h; H=dict(np.load(A+'head.npz')); sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); jI=JN.index
B.J['EyeL']=H['EYL']; B.J['EyeR']=H['EYR']; B.J['Head']=np.array([0,-.030,1.530]); B.J['Neck']=np.array([0,.008,1.425])
def neckfix(X,W):
    """analytic neck/head weights, identical for the head mesh and the body so the seam never opens"""
    y,z,ax=X[:,1],X[:,2],np.abs(X[:,0]); zb=1.405+.33*(y+.05); lat=1-sm((ax-.070)/.045); n=sm((z-zb)/.060)*lat; zh=np.interp(y,[-.15,-.10,-.05,.03],[1.478,1.486,1.508,1.525]); hd=sm((z-zh+.018)/.040)
    n=np.where(z>zh+.02,1,n); N=np.zeros_like(W); N[:,jI('Neck')]=1-hd; N[:,jI('Head')]=hd; return W*(1-n[:,None])+N*n[:,None]
B.W=neckfix(B.V,B.W)
sc=None
def mat(name,col=None,nrm=None,rough=.8,rtex=None,alpha=None,factor=None,double=False,nstr=1.,spec=None):
    m=bpy.data.materials.new(name); N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=0; m.use_backface_culling=not double
    if spec is not None: b.inputs['Specular IOR Level'].default_value=spec
    def T(f,cs):
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f,check_existing=True); t.image.colorspace_settings.name=cs; return t
    if factor is not None: b.inputs[0].default_value=tuple(factor)+(1,)
    if col: t=T(col,'sRGB'); L.new(t.outputs[0],b.inputs[0])
    if alpha=='tex':
        if m.name=='hair':
            mm=N.new('ShaderNodeMath'); mm.operation='GREATER_THAN'; mm.inputs[1].default_value=.36; L.new(t.outputs[1],mm.inputs[0]); L.new(mm.outputs[0],b.inputs['Alpha'])
        else: L.new(t.outputs[1],b.inputs['Alpha'])
    if nrm: t=T(nrm,'Non-Color'); n=N.new('ShaderNodeNormalMap'); n.inputs[0].default_value=nstr; L.new(t.outputs[0],n.inputs[1]); L.new(n.outputs[0],b.inputs['Normal'])
    if rtex: t=T(rtex,'Non-Color'); s=N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0],s.inputs[0]); L.new(s.outputs[1],b.inputs['Roughness'])
    return m
def obj(name,V,F,uv,mats,W,mi=None,N=None,morphs=None):
    """uv: per-corner list/array; W: n x joints"""
    global arm
    V=np.asarray(V,float); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F]); assert len(me.polygons)==len(F)
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.polygons.foreach_set('use_smooth',[True]*len(F)); 
    if N is not None: me.normals_split_custom_set_from_vertices(np.asarray(N,float).tolist())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    W=np.asarray(W,float).copy(); k=np.argsort(-W,1)[:,:4]; q=np.zeros_like(W); np.put_along_axis(q,k,np.take_along_axis(W,k,1),1); q[q<.01]=0; q/=q.sum(1,keepdims=True)
    for j,n in enumerate(JN):
        i=np.where(q[:,j]>0)[0]
        if len(i)==0: continue
        g=o.vertex_groups.new(name=n)
        for a,w in zip(i.tolist(),q[i,j].tolist()): g.add([a],w,'REPLACE')
    if morphs:
        o.shape_key_add(name='Basis')
        for n,D in morphs: s=o.shape_key_add(name=n,from_mix=False); s.data.foreach_set('co',(V+D).astype(np.float32).ravel()); s.value=0
    md=o.modifiers.new('Armature','ARMATURE'); md.object=arm; o.parent=arm; return o
def skeleton():
    global arm
    a=bpy.data.armatures.new('Leng_rig'); arm=bpy.data.objects.new('Leng',a); bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
    for n in JN:
        e=a.edit_bones.new(n); p=Vector(B.J[n]); e.head=p; e.tail=p+Vector((0,0,.03)); e.roll=0; e.use_connect=False
        if PAR[n]: e.parent=a.edit_bones[PAR[n]]
    bpy.ops.object.mode_set(mode='OBJECT')
one=lambda n,j:np.eye(len(JN))[np.full(n,jI(j))]
def cutz(y): return 1.374+.32*(y+.05)
def head(ictkeep):
    import ict; o=ict.load(); V=H['V']; M=o['M']; Fm=o['F'];FT=o['FT']; names=H['mn']
    def part(sel):
        q=Fm[sel];t=FT[sel];mi=M[sel]; fs=[];uv=[]
        u=np.unique(q[q>=0]); mp=np.full(len(V),-1); mp[u]=np.arange(len(u))
        for a,b,m in zip(q,t,mi): k=a>=0; fs.append(mp[a[k]]); uv.append(o['VT'][b[k]]-[m,0])
        return u,fs,np.concatenate(uv),mi
    # the scan's neck flows into the body: its last 5 cm settle onto the body surface, and the join sits under the T-shirt collar
    V=V.copy(); bv=BVHTree.FromPolygons(B.V.tolist(),h.faces[h.keep[h.faces].all(1)&(B.V[h.faces][:,:,2].max(1)<1.50)].tolist()); cz=cutz(V[:,1])
    for i in np.where((np.arange(len(V))<14062)&(V[:,2]<cz+.055))[0]:
        q=bv.find_nearest(Vector(V[i]),.12)
        if q[0] is None: continue
        w=1-float(sm((V[i,2]-cz[i]-.004)/.050)); V[i]=V[i]*(1-w)+(np.array(q[0])+np.array(q[1])*.0005)*w
    zz=V[:,2]; low=zz<cutz(V[:,1])-.012; q=np.where(Fm<0,Fm[:,:1],Fm); s=(M<2)&~low[q].all(1); u,f,uv,mi=part(s); W=neckfix(V[u],np.repeat(one(1,'Spine2'),len(u),0)); 
    N=vN(V,[a[a>=0] for a in Fm[M<2]])
    obj('head',V[u],f,uv,[mat('skin_face',A+'head_face_c.jpg',A+'head_face_n.jpg',rtex=A+'head_face_r.jpg'),mat('skin_backhead',A+'head_back_c.jpg',A+'head_back_n.jpg',rtex=A+'head_back_r.jpg')],W,mi,None,[(n,H['md'][i][u]) for i,n in enumerate(names)])
    u,f,uv,mi=part(((M==2)|(M==3))&~np.any([((Fm[:,0]>=a)&(Fm[:,0]<=b)) for a,b in ((17039,17415),(18870,19246),(19247,19601),(21096,21450))],axis=0)); D=[(n,H['md'][i][u]) for i,n in enumerate(names) if n=='jawOpen']; obj('teeth',V[u],f,None,[mat('gums',factor=(.42,.13,.11),rough=.35),mat('teeth',factor=(.74,.68,.57),rough=.28)],one(len(u),'Head'),(mi==3).astype(int),None,D); print('teeth morphs',[n for n,_ in D])
    # soft contact shadow of the lids on the eyeball
    u,f,uv,mi=part(M==10); im=np.zeros((128,32,4),np.uint8); im[...,:3]=(14,18,30)[::1]; v=1-(np.arange(128)+.5)/128; al=.62*np.exp(-((1-v)/.13)**2)+.30*np.exp(-(v/.07)**2); im[...,3]=(al*255)[:,None]; cv2.imwrite(A+'eyeshadow.png',im); obj('eyeShadow',V[u]+[0,-.0001,0],f,uv,[mat('eyeShadow',A+'eyeshadow.png',rough=1.,alpha='tex')],one(len(u),'Head'),None,None,[(n,H['md'][i][u]) for i,n in enumerate(names) if np.abs(H['md'][i][u]).max()>1e-4])
    # eyes
    import eyes; vs=[];fs=[];us=[];ws=[]; n0=0
    for c,j in ((H['EYL'],'EyeL'),(H['EYR'],'EyeR')):
        P,F_,_=eyes.eye_geo(float(H['er']),'cornea',40); k=P[:,1]<.006; r=float(H['er']); Pu=np.stack([P[:,0]/(r*1.02)/2+.5,P[:,2]/(r*1.02)/2+.5],1); F_=F_[k[F_].all(1)]; F_=np.array([f for f in F_ ]); F2=[list(dict.fromkeys(f.tolist())) for f in F_]; vs.append(P+c); us+= [Pu[f] for f in F2]; fs+=[[a+n0 for a in f] for f in F2]; ws.append(one(len(P),j)); n0+=len(P)
    V_=np.concatenate(vs); used=np.unique(np.concatenate(fs)); mp=np.full(n0,-1); mp[used]=np.arange(len(used)); obj('eyes',V_[used],[mp[f] for f in fs],np.concatenate(us),[mat('eye',A+'eye_c.jpg',rough=.06)],np.concatenate(ws)[used])
    for nm,k,c in (('brows','brow',(.012,.009,.008)),('lashes','lash',(.008,.006,.006))): obj(nm,H[k+'V'],H[k+'F'],None,[mat(nm,factor=c,rough=.55,double=True)],one(len(H[k+'V']),'Head'),None,H[k+'N'],[(n,H[k+'M'][i]) for i,n in enumerate(names) if np.abs(H[k+'M'][i]).max()>1e-4])
    f=H['hF']; obj('hair',H['hV'],f,H['hU'][f].reshape(-1,2),[mat('hair',A+'hair.png',A+'hair_n.jpg',rough=.55,alpha='tex',double=True,spec=.35,nstr=.8)],one(len(H['hV']),'Head'),None,H['hN'])
def vN(V,F):
    N=np.zeros_like(V)
    for q in F:
        a=np.cross(V[q[1]]-V[q[0]],V[q[2]]-V[q[0]]); N[q]+=a
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def bodytex():
    a=cv2.imread(TX+'skin_young_asian_male_bare.jpg').astype(np.float32)/255; L=a**2.2; bl=cv2.GaussianBlur(L,(0,0),60); det=L/np.maximum(bl,.02); base=(H['mean_face']*.5+H['mean_back']*.5)[::-1]; big=bl/np.array([.32,.42,.62]); big=np.clip(big,.6,1.25)**.35
    C=base*np.clip(det,.45,1.6)**.8*big
    hm_=np.zeros(a.shape[:2],np.uint8)      # make the hands average exactly the face tone
    for f,t in zip(h.faces,h.fuv):
        if (h.regions[f]==6).all(): cv2.fillPoly(hm_,[np.round(h.m.uv[t]*[2048,-2048]+[0,2048]).astype(np.int32)],255)
    C=C*(base/C[hm_>0].mean(0))

    # nails: lighter, pinker, cleaner
    m=h.m; N_=vnormals(h.P,h.faces); nail=np.zeros(len(h.P),bool)
    for sd in 'LR':
        J=h.J; q=J['finger2-1.'+sd][0]-J['wrist.'+sd][0]; b_=J['finger5-1.'+sd][0]-J['wrist.'+sd][0]; pn=np.cross(q,b_); pn=pn/np.linalg.norm(pn)*(1 if sd=='R' else -1)
        for k in range(1,6):
            H_,E=J['finger%d-3.%s'%(k,sd)]; d=E-H_; L_=np.linalg.norm(d); d/=L_; v=h.P-H_; q=v@d; dors=-pn
            if k==1: t2=J['finger4-1.'+sd][0]-J['finger1-1.'+sd][0]; dors=-(t2/np.linalg.norm(t2)+pn*.55)
            dors=dors-d*(dors@d); dors/=np.linalg.norm(dors); r=np.linalg.norm(v-np.outer(q,d),axis=1); nail|=(q>.45*L_)&(q<1.25*L_)&(r<.012)&(N_@dors>.72)
    M_=np.zeros((2048,2048),np.uint8)
    for f,t in zip(h.faces,h.fuv):
        if nail[f].all(): cv2.fillPoly(M_,[np.round(m.uv[t]*[2048,-2048]+[0,2048]).astype(np.int32)],255)
    w=cv2.GaussianBlur(M_.astype(np.float32)/255,(0,0),1.2)[...,None]*.6; C=C*(1-w)+np.array([.25,.30,.55])*w
    cv2.imwrite(A+'body_c.jpg',cv2.resize((np.clip(C,0,1)**(1/2.2)*255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA),[1,88]); g=cv2.GaussianBlur(L.mean(2),(0,0),1.)-cv2.GaussianBlur(L.mean(2),(0,0),6); r=np.random.default_rng(1); g=g*2+cv2.GaussianBlur(np.abs(r.normal(size=g.shape)).astype(np.float32),(0,0),1.1)*.05; gx=cv2.Sobel(g,cv2.CV_32F,1,0)*.35; gy=cv2.Sobel(g,cv2.CV_32F,0,1)*.35; n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); cv2.imwrite(A+'body_n.jpg',cv2.resize(((n[...,::-1]*.5+.5)*255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA),[1,86])
def body(tee):
    bodytex(); V=B.V.copy(); reg=h.regions; Vh=H['V'][:14062]; import ict; o=ict.load(); s=o['M']<2; tr=[[a[0],a[1],a[2]] for a in o['F'][s]]+[[a[0],a[2],a[3]] for a in o['F'][s] if a[3]>=0]; bv=BVHTree.FromPolygons(Vh.tolist(),tr)
    zc=cutz(V[:,1]); 
    keep=h.keep&(V[:,2]<cutz(V[:,1])+.008); under=np.zeros(len(V),bool); tb=BVHTree.FromPolygons(tee[0].tolist(),tee[1].tolist()); F=tee[1]; ed=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); q_,ct=np.unique(ed,axis=0,return_counts=True); rim=cKDTree(tee[0][np.unique(q_[ct==1])])
    for i in np.where(h.keep&np.isin(reg,(1,2,3,4)))[0]:
        q=tb.find_nearest(Vector(V[i]),.10)
        if q[0] is not None and rim.query(V[i])[0]>.045 and rim.query(np.array(q[0]))[0]>.02: under[i]=True
    under|=(reg==3)|(reg==7)|(reg==8)|(reg==9)|((reg==2)&(V[:,2]<1.15))
    F=h.faces; k=keep[F].all(1)&~under[F].all(1); F=F[k];U=h.fuv[k]; u=np.unique(F); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); obj('body',V[u],mp[F],h.m.uv[U.ravel()],[mat('skin_body',A+'body_c.jpg',A+'body_n.jpg',rough=.55)],B.W[u]); print('body faces',len(F))
class Garm:
    """simulated panel mesh with 2D->3D lookup"""
    def __init__(s,nm,thick,clear=None):
        s.nm=nm; s.p=Pat(nm); d=s.p.d; s.X=despike(d['X'],d['F'],d['U'],d['S']); s.F=d['F']; s.U=d['U']; s.K=d['K']; s.thick=thick; s.target={'tshirt':10000,'jeans':24000,'jacket_hmong':17000,'jacket_camo':17000}[nm]
        N=np.zeros_like(s.X); fn=np.cross(s.X[s.F[:,1]]-s.X[s.F[:,0]],s.X[s.F[:,2]]-s.X[s.F[:,0]]); [np.add.at(N,s.F[:,i],fn) for i in range(3)]; s.N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
        s.c=[(np.where(s.K==k)[0],cKDTree(s.U[s.F[s.K==k]].mean(1))) for k in (0,1)]
    def at(s,P,k,off):
        """pattern points -> 3D points + normals (barycentric, extrapolates a little past the edge)"""
        P=np.asarray(P,float); ids,kd=s.c[k]; _,i=kd.query(P,k=12); best=np.full(len(P),-9.); Q=np.zeros((len(P),3));Nn=np.zeros((len(P),3))
        for j in range(12):
            f=s.F[ids[i[:,j]]]; a,b,c=(s.U[f[:,q]] for q in range(3)); de=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]); l1=((b[:,1]-c[:,1])*(P[:,0]-c[:,0])+(c[:,0]-b[:,0])*(P[:,1]-c[:,1]))/de; l2=((c[:,1]-a[:,1])*(P[:,0]-c[:,0])+(a[:,0]-c[:,0])*(P[:,1]-c[:,1]))/de; l=np.stack([l1,l2,1-l1-l2],1); m=l.min(1); b_=m>best; best[b_]=m[b_]; Q[b_]=np.einsum('nk,nkj->nj',l,s.X[f])[b_]; Nn[b_]=np.einsum('nk,nkj->nj',l,s.N[f])[b_]
        Nn/=np.linalg.norm(Nn,axis=1,keepdims=True); return Q+Nn*off,Nn
    def unpose(s):
        """the tops are draped with the arms hanging; undo that pose with the same weights the game uses, so hanging arms give back exactly the simulated drape"""
        from avbase import hang
        s.weights(); p=hang(h); Mh=p.M(); src={'LeftShoulder':'clavicle.L','LeftArm':'upperarm01.L','LeftForeArm':'lowerarm01.L','RightShoulder':'clavicle.R','RightArm':'upperarm01.R','RightForeArm':'lowerarm01.R'}
        A_=np.repeat(np.eye(4)[None],len(JN),0)
        for k,v in src.items(): A_[jI(k)]=Mh[v]@np.linalg.inv(B.M[v])
        k=np.argsort(-s.WS,1)[:,:4]; q=np.zeros_like(s.WS); np.put_along_axis(q,k,np.take_along_axis(s.WS,k,1),1); q/=q.sum(1,keepdims=True)
        T=np.einsum('nj,jab->nab',q,A_); d=np.linalg.det(T[:,:3,:3]); print(s.nm,'unpose det min',d.min().round(2)); s.X=np.linalg.solve(T[:,:3,:3],(s.X-T[:,:3,3])[...,None])[...,0]; s.N=s.norm()
    def weights(s):
        """skin weights taken in the arms-out cutting pose, where sleeve, arm and side seam are far apart, then smoothed along the cloth"""
        from avcloth import flatpose
        V0=s.p.d['V0']; P0,_=h.skin(flatpose(h,s.nm).M()); kd=cKDTree(P0[B.fi]); d,i=kd.query(V0,k=60); w=np.exp(-((d-d[:,:1])/.030)**2); w/=w.sum(1,keepdims=True); W=(B.W[B.fi[i]]*w[...,None]).sum(1)
        def mv(a,b): W[:,jI(b)]+=W[:,jI(a)]; W[:,jI(a)]=0
        for n in JN:
            if 'Hand' in n: mv(n,('Left' if n[0]=='L' else 'Right')+'ForeArm')
        if s.nm=='jeans':
            for S_ in ('Left','Right'): mv(S_+'Foot',S_+'Leg'); mv(S_+'Toe',S_+'Leg')
            mv('Spine','Hips')
        from scipy.sparse import coo_matrix
        e=np.unique(np.sort(np.r_[s.F[:,[0,1]],s.F[:,[1,2]],s.F[:,[2,0]]],1),axis=0); n=len(V0); a,b=np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]]; L_=coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n)).tocsr(); dg=np.asarray(L_.sum(1)).ravel()[:,None]
        for _ in range(14): W=W*.45+(L_@W)/dg*.55
        if s.nm!='jeans':      # spread the lift of a raised arm over the whole side panel instead of a narrow band at the armpit
            Up=s.p.Up; q=np.abs(s.U[:,0])-Up[0]; zz=s.U[:,1]-(Up[1]+.03); m=np.exp(-((q/.17)**2+(zz/.17)**2))[:,None]*(.9 if s.nm!='tshirt' else .5)
            for _ in range(220): W=W*(1-.55*m)+(L_@W)/dg*.55*m
        s.WS=W/W.sum(1,keepdims=True)
    def wat(s,X):
        """weights at any point, read from the nearest spot on the simulated cloth"""
        bv=BVHTree.FromPolygons(s.X.tolist(),s.F.tolist()); W=np.zeros((len(X),len(JN)))
        for i,x in enumerate(X):
            q=bv.find_nearest(Vector(x)); f=s.F[q[2]]; a,b,c=s.X[f]; p=np.array(q[0]); v0,v1,v2=b-a,c-a,p-a; d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1; de=d00*d11-d01*d01+1e-20; v=(d11*d20-d01*d21)/de; w=(d00*d21-d01*d20)/de; l=np.clip([1-v-w,v,w],0,1); W[i]=(l/l.sum())@s.WS[f]
        return neckfix(X,W)
    def tuck(s,covers,floor,gap=.0045):
        """pull this layer inside the ones worn over it, never deeper than what is underneath"""
        for bv in covers:
            for i in range(len(s.X)):
                q=bv.find_nearest(Vector(s.X[i]),.035)
                if q[0] is None: continue
                d=(Vector(s.X[i])-q[0]).dot(q[1]); lat=((Vector(s.X[i])-q[0])-q[1]*d).length
                if d>-gap and lat<.012: s.X[i]-=np.array(q[1])*min(d+gap,.03)
        s.push(floor)
    def push(s,bvhs):
        """keep this layer outside the ones below: [(bvh,clearance)]"""
        for _ in range(3):
            for bv,c in bvhs:
                for i in range(len(s.X)):
                    q=bv.find_nearest(Vector(s.X[i]),.05)
                    if q[0] is None: continue
                    d=(Vector(s.X[i])-q[0]).dot(q[1])
                    if d<c and c-d<.03: s.X[i]+=np.array(q[1])*(c-d)
        s.N=s.norm()
    def norm(s): N=np.zeros_like(s.X); fn=np.cross(s.X[s.F[:,1]]-s.X[s.F[:,0]],s.X[s.F[:,2]]-s.X[s.F[:,0]]); [np.add.at(N,s.F[:,i],fn) for i in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
    def mesh(s,rim=.03):
        uv=np.stack([s.p.uv(s.U[f],k) for f,k in zip(s.F,s.K)]); Z,H_,(uvf,)=loop_shell(s.X,s.F,[uv],s.thick); n=len(Z)//2; ng=(len(H_))
        # drop the inner shell away from the open edges
        inner=(H_>=n).all(1); e=np.sort(np.concatenate([s.F[:,[0,1]],s.F[:,[1,2]],s.F[:,[2,0]]]),1); q,ct=np.unique(e,axis=0,return_counts=True); kd=cKDTree(s.X[np.unique(q[ct==1])]); far=kd.query(Z)[0]>rim; k=~(inner&far[H_].all(1)); H_=H_[k];uvf=uvf[k]; u=np.unique(H_); mp=np.full(len(Z),-1); mp[u]=np.arange(len(u)); return decim(Z[u],mp[H_],uvf.reshape(-1,3,2),s.target)
def decim(V,F,UV,target):
    me=bpy.data.meshes.new('d'); me.from_pydata(V.tolist(),[],F.tolist()); me.uv_layers.new(name='u').data.foreach_set('uv',UV.astype(np.float32).ravel()); o=bpy.data.objects.new('d',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1.,target/len(F)); m.use_collapse_triangulate=True; bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.zeros(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',v); f=np.array([p.vertices[:] for p in e.polygons]); u=np.zeros(len(e.loops)*2,np.float32); e.uv_layers[0].data.foreach_get('uv',u); bpy.data.objects.remove(o); return v.reshape(-1,3).astype(float),f,u.reshape(-1,2).astype(float)
def gw(X,legs=True): 
    W=neckfix(X,B.field(X)); return W
def grid(nu,nv): return np.array([(i*nu+j,i*nu+j+1,(i+1)*nu+j+1,(i+1)*nu+j) for i in range(nv-1) for j in range(nu-1)])
def strip(gm,Pp,k,uv,off,flip=False):
    """raised strip: Pp nv x nu x 2 pattern points; returns closed-edge geometry (top + skirts)"""
    nv,nu,_=Pp.shape; Q,N=gm.at(Pp.reshape(-1,2),k,off); G=grid(nu,nv); U=uv.reshape(-1,2)
    Q2,_=gm.at(Pp.reshape(-1,2),k,-.0002); V=np.r_[Q,Q2]; n=nu*nv; ring=[j for j in range(nu)]+[i*nu+nu-1 for i in range(1,nv)]+[(nv-1)*nu+j for j in range(nu-2,-1,-1)]+[i*nu for i in range(nv-2,0,-1)]
    sk=np.array([(ring[(a+1)%len(ring)],ring[a],ring[a]+n,ring[(a+1)%len(ring)]+n) for a in range(len(ring))]); a,b,c=Q[G[0][0]],Q[G[0][1]],Q[G[0][2]]
    cc=np.cross(Q[G[:,1]]-Q[G[:,0]],Q[G[:,2]]-Q[G[:,0]]); 
    if (cc*N[G[:,0]]).sum()<0: G=G[:,::-1]; sk=sk[:,::-1]
    F=np.r_[G,sk]; UU=np.r_[U,U]; return V,F,UU[F]
class Acc:
    def __init__(s): s.V=[];s.F=[];s.U=[];s.n=0
    def add(s,V,F,U): s.V.append(V); s.F+=[[int(a)+s.n for a in f] for f in F]; s.U+=[np.asarray(x) for x in U]; s.n+=len(V)
    def out(s): return np.concatenate(s.V),s.F,np.concatenate(s.U)
def collar(gm,hgt,off,lean,fold=None):
    """stand collar grown from the neckline: ordered neck edge verts right-front -> back -> left-front"""
    t=gm.p.T; L=[np.asarray(t['0_n'])]; nf=t['0_n']; nb=t['1_n']; fl=nf[nf[:,0]>0]; fl=fl[np.argsort(-fl[:,1])]; fr=fl*[-1,1]; bk=nb[np.argsort(nb[:,0])]
    P=np.r_[fr[::-1],bk[1:-1],fl]; K=np.r_[np.zeros(len(fr)),np.ones(len(bk)-2),np.zeros(len(fl))].astype(int); Q=np.zeros((len(P),3)); 
    for k in (0,1): i=K==k; Q[i],_=gm.at(P[i],k,0.)
    from scipy.ndimage import gaussian_filter1d
    Q=gaussian_filter1d(Q,1.5,axis=0,mode='nearest'); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; m=72; t_=np.linspace(0,s[-1],m); Q=np.stack([np.interp(t_,s,Q[:,j]) for j in range(3)],1); return Q,t_
def skinbv(): return BVHTree.FromPolygons(np.asarray(HV).tolist(),HT)
