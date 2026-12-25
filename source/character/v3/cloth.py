import sys,time; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from parts import *; import pose
from scipy.spatial import Delaunay,cKDTree
from scipy.ndimage import gaussian_filter,minimum_filter,distance_transform_edt,map_coordinates
from matplotlib.path import Path as MP
def resample(P,ds):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(1,int(round(d[-1]/ds))); t=np.linspace(0,d[-1],n+1); Q=np.stack([np.interp(t,d,P[:,i]) for i in (0,1)],1)
    e=Q[-1]-Q[0]; L=np.linalg.norm(e)
    if len(P)==2 and L>0: Q=Q+np.outer(np.sin(np.pi*t/d[-1])*.006*L,np.array([-e[1],e[0]])/L)   # tiny outward bow, keeps the triangulation clean
    return Q
def bez(a,b,c,n=16): t=np.linspace(0,1,n)[:,None]; a,b,c=map(np.array,(a,b,c)); return (1-t)**2*a+2*t*(1-t)*b+t*t*c
def garment(front,back,ds,seed=1):
    """front/back: list of (tag,polyline) in order around the outline (x,z); tags starting 's' are sewn (shared). returns verts2d, side(0 f,1 b,2 seam), tris, tag distances"""
    V=[];side=[];F=[]; seamidx={}; tagpts={}
    rng=np.random.default_rng(seed)
    for k,ol in ((0,front),(1,back)):
        idx=[];poly=[]
        for tag,pl in ol:
            q=resample(pl,ds)
            for i,pt in enumerate(q[:-1]):
                key=(round(pt[0],5),round(pt[1],5)); 
                if key in seamidx: j=seamidx[key]
                else:
                    j=len(V); V.append(pt); sew=tag[0]=='s'; side.append(2 if sew or i==0 else k)
                    if sew or i==0: seamidx[key]=j
                idx.append(j); poly.append(pt); tagpts.setdefault((k,tag),[]).append(pt)
            tagpts[(k,tag)].append(q[-1])
        poly=np.array(poly); mp=MP(poly); lo,hi=poly.min(0),poly.max(0)
        gx=np.arange(lo[0],hi[0],ds); gz=np.arange(lo[1],hi[1],ds*.866); G=np.array([(x+(ds/2 if i%2 else 0),z) for i,z in enumerate(gz) for x in gx])+rng.normal(size=(len(gz)*len(gx),2))*ds*.10
        dn,_=cKDTree(resample(np.r_[poly,poly[:1]],ds/3)).query(G); G=G[mp.contains_points(G)&(dn>ds*.62)]
        base=len(V); V+=list(G); side+=[k]*len(G); al=np.r_[poly,G]; ai=np.r_[idx,np.arange(base,base+len(G))].astype(int)
        T=Delaunay(al).simplices; c=al[T].mean(1); T=T[mp.contains_points(c)]
        # consistent winding: front faces -Y
        a=al[T]; e1=a[:,1]-a[:,0]; e2=a[:,2]-a[:,0]; cr=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; T=np.where((cr>0)[:,None]==(k==0),T,T[:,::-1]); F.append(ai[T])
    V=np.array(V); side=np.array(side)
    return V,side,np.concatenate(F),{k:np.array(v) for k,v in tagpts.items()}
def tee(ds,h):
    J=h.J; sh=J['upperarm01.L'][0]; el=J['lowerarm01.L'][0]; a=np.array([el[0]-sh[0],el[2]-sh[2]]); a/=np.linalg.norm(a); pn=np.array([a[1],-a[0]]); 
    if pn[1]>0: pn=-pn
    zt=sh[2]+.075; nk=.064
    N=np.array([nk,zt]); S=np.array([.215,zt-.052]); a2=a*.8+np.array([.6,-.3])*.2; a2/=np.linalg.norm(a2); pn=np.array([a2[1],-a2[0]]); pn=pn if pn[1]<0 else -pn
    H1=S+a2*.205; H2=H1+pn*.195; U=np.array([.252,zt-.280]); B=np.array([.258,zt-.725])
    m=lambda P:np.asarray(P)*np.array([-1,1])
    def ol(drop):
        nl=bez(N,(nk*.72,zt-drop),(0,zt-drop)); right=[('n',np.r_[nl[::-1]][::1])]
        half=[('s_sh',[N,S]),('s_top',[S,H1]),('h_sl',[H1,H2]),('s_un',bez(H2,U+np.array([.015,.02]),U+np.array([0,-.03]),12)),('s_side',[U+np.array([0,-.03]),B])]
        out=half+[('h_bot',[B,m(B)])]+[(t,m(np.asarray(p)[::-1])) for t,p in half[::-1]]
        out+=[('n',np.r_[m(nl),nl[::-1][1:]])]; return out
    return garment(ol(.056),ol(.012),ds)
def pants(ds,h):
    J=h.J; hp=J['upperleg01.L'][0]; kn=J['lowerleg01.L'][0]; an=J['foot.L'][0]; hp,kn,an=[np.array([q[0],q[2]]) for q in (hp,kn,an)]
    zw=hp[1]+.125; d1=(kn-hp)/np.linalg.norm(kn-hp); d2=(an-kn)/np.linalg.norm(an-kn); o1=np.array([-d1[1],d1[0]]); o2=np.array([-d2[1],d2[0]])
    end=an-d2*.088
    W=np.array([.196,zw]); HI=np.array([.246,hp[1]-.02]); K1=kn+o1*.128; K2=kn-o1*.120; E1=end+o2*.106; E2=end-o2*.100; C=np.array([0.0,hp[1]-.125])
    m=lambda P:np.asarray(P)*np.array([-1,1]); outer=np.r_[bez(W,HI+np.array([-.008,.05]),HI),bez(HI,K1+np.array([.012,.16]),K1),[E1]]; inn=np.r_[[E2],bez(K2,K2+(C-K2)*.5+np.array([.012,.0]),C+np.array([.0,0]))]
    half=[('s_out',outer),('h_leg',[E1,E2]),('s_in',inn)]
    ol=half+[(t,m(np.asarray(p)[::-1])) for t,p in half[::-1]]+[('w',[m(W),W])]
    return garment(ol,ol,ds)
def initial(V2,side,BV,BF,gap=.012,mid=0,lift=True):
    """wrap flat panels round the rest body"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    b=BVHTree.FromPolygons(BV.tolist(),[list(map(int,f)) for f in BF]); g=.006; lo=V2.min(0)-.06; hi=V2.max(0)+.06; nx,nz_=((hi-lo)/g).astype(int)+1
    yf=np.full((nx,nz_),np.nan); yb=yf.copy()
    for i in range(nx):
        for j in range(nz_):
            x,z=lo+np.array([i,j])*g; q=b.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),2); 
            if q[0]: yf[i,j]=q[0][1]; yb[i,j]=b.ray_cast(Vector((x,1,z)),Vector((0,-1,0)),2)[0][1]
    miss=np.isnan(yf); idx=distance_transform_edt(miss,return_distances=False,return_indices=True); md=((yf+yb)/2)[tuple(idx)]; md=gaussian_filter(md,4); yf=np.where(miss,md,yf); yb=np.where(miss,md,yb)
    yf=gaussian_filter(minimum_filter(yf,7),1.5)-gap; yb=gaussian_filter(-minimum_filter(-yb,7),1.5)+gap
    c=((V2-lo)/g).T; s=lambda A: map_coordinates(A,c,order=1,mode='nearest')
    y=np.where(side==0,s(yf),np.where(side==1,s(yb),s(md))); return np.stack([V2[:,0],y,V2[:,1]],1)
def prerelax(V0,V2,F,BV,BF,clear=.010,it=700,fixed=None):
    """pull the wrapped panels to their flat-pattern edge lengths against the body, so the solver starts (and rests) on a true garment"""
    BF=np.asarray(BF); c=BV[BF].mean(1); fine=np.r_[BV,c]; N=np.zeros_like(BV); fn=np.cross(BV[BF[:,2]]-BV[BF[:,0]],BV[BF[:,3]]-BV[BF[:,1]]); [np.add.at(N,BF[:,i],fn) for i in range(4)]; Nn=np.r_[N,fn]; Nn/=np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-12); kd=cKDTree(fine)
    e=np.unique(np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1),axis=0); r=np.linalg.norm(V2[e[:,0]]-V2[e[:,1]],axis=1); X=V0.copy(); a,b=e.T; cnt=np.bincount(e.ravel(),minlength=len(X)); w=1. if fixed is None else (~fixed)[:,None]
    for k in range(it):
        d=X[b]-X[a]; l=np.linalg.norm(d,axis=1); g=(d*((l-r)/np.maximum(l,1e-9)*.5)[:,None]); D=np.zeros_like(X); np.add.at(D,a,g); np.add.at(D,b,-g); X=X+D/cnt[:,None]*1.7*w; 
        if k%3==0 or k>it-4: q,i=kd.query(X); s_=((X-fine[i])*Nn[i]).sum(1); p=(s_<clear)&(q<.08); X[p]+=Nn[i[p]]*(clear-s_[p])[:,None]*.8
    l=np.linalg.norm(X[a]-X[b],axis=1); print('prerelax stretch',np.percentile(l/r,[1,50,98,99.8]).round(3),'n>1.7',int((l>1.7*r).sum())); return X
def simulate(name,V2,side,F,V0,anim,frames,pinV=None,pinw=None,params={},static=[],verbose=True,shrink=None):
    """anim: list of (frame, body verts), BF faces. pinV: list of per-key garment positions"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; keys,BF=anim
    sc.frame_start=1; sc.frame_end=frames; sc.render.fps=25
    bo=mesh_obj('col',keys[0][1],BF); sc.collection.objects.link(bo); bo.shape_key_add(name='Basis')
    def addkeys(o,ks,rel0=None):
        for i,(fr,VV) in enumerate(ks):
            k=o.shape_key_add(name='k%d'%i,from_mix=False); k.data.foreach_set('co',np.asarray(VV,np.float32).ravel()); k.slider_max=1
            for j,(f2,_) in enumerate(ks):
                if abs(j-i)<=1 : k.value=1. if j==i else 0.; k.keyframe_insert('value',frame=f2)
            fc=None
        act=o.data.shape_keys.animation_data.action
        for c in (act.fcurves if hasattr(act,'fcurves') else act.layers[0].strips[0].channelbags[0].fcurves):
            for kp in c.keyframe_points: kp.interpolation='LINEAR'
    addkeys(bo,keys); cm=bo.modifiers.new('c','COLLISION'); bo.collision.thickness_outer=params.get('outer',.004); bo.collision.cloth_friction=params.get('fric',8); bo.collision.use_culling=False; bo.collision.damping=.5
    for sv,sf in static:
        so=mesh_obj('st',sv,sf); sc.collection.objects.link(so); so.modifiers.new('c','COLLISION'); so.collision.thickness_outer=.003; so.collision.cloth_friction=15; so.collision.use_culling=False
    co=mesh_obj('cloth',V0,F); sc.collection.objects.link(co); co.shape_key_add(name='Basis'); rk=co.shape_key_add(name='Rest',from_mix=False)
    R=np.stack([V2[:,0],np.zeros(len(V2)),V2[:,1]],1)
    e=np.unique(np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1),axis=0); 
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
    seam=np.where(side==2)[0]; ds_,_=cKDTree(V2[seam]).query(V2); Rr=.03; yy=np.where(ds_<Rr,np.sqrt(np.maximum(0,2*Rr*ds_-ds_**2)),Rr)*.35; R[:,1]=np.where(side==0,-yy,np.where(side==1,yy,0))
    if shrink is not None: R=shrink(R,V2,side)
    rk.data.foreach_set('co',R.astype(np.float32).ravel()); rk.value=0
    if pinV is not None:
        addkeys(co,pinV); g=co.vertex_groups.new(name='pin')
        for i,w in enumerate(pinw):
            if w>0: g.add([i],float(w),'REPLACE')
    m=co.modifiers.new('cl','CLOTH'); s=m.settings; c=m.collision_settings
    if pinV is not None: s.vertex_group_mass='pin'; s.pin_stiffness=2.
    s.rest_shape_key=rk; print('rest key',s.rest_shape_key, s.use_dynamic_mesh); co.data.update_tag(); co.update_tag()
    P=dict(quality=7,mass=.18,tension_stiffness=18,compression_stiffness=14,shear_stiffness=8,bending_stiffness=.35,tension_damping=6,compression_damping=6,shear_damping=5,bending_damping=.6,air_damping=1.2); P.update({k:v for k,v in params.items() if hasattr(s,k)})
    for k,v in P.items(): setattr(s,k,v)
    c.collision_quality=params.get('cq',3); c.distance_min=.004; c.use_self_collision=params.get('self',True); c.self_distance_min=.0035; c.self_friction=4; c.impulse_clamp=0
    m.point_cache.frame_start=1; m.point_cache.frame_end=frames
    t=time.time(); out=None
    for f in range(1,frames+1):
        sc.frame_set(f)
        if verbose and (f%10==0 or f in (2,frames)):
            eo=co.evaluated_get(bpy.context.evaluated_depsgraph_get()); X=np.zeros(len(V2)*3,np.float32); eo.data.vertices.foreach_get('co',X); X=X.reshape(-1,3)
            L=np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1)/np.maximum(1e-6,np.linalg.norm(R[e[:,0]]-R[e[:,1]],axis=1)); print('f',f,round(time.time()-t,1),'z',X[:,2].min().round(3),X[:,2].max().round(3),'stretch',np.percentile(L,[2,50,98]).round(3),flush=True); out=X
            if not np.isfinite(X).all(): break
    return out
def nearest_weights(h,V0):
    """skin garment verts with averaged weights of the nearest body verts -> positions per key"""
    k=np.where(h.keep)[0]; d,i=cKDTree(h.P[k]).query(V0,k=6); w=1/(d+1e-3); w/=w.sum(1,keepdims=True); return k[i],w
def follow(h,T,ni,w,V0):
    A=(T[ni]*w[...,None,None]).sum(1); return np.einsum('nij,nj->ni',A[:,:3,:3],V0)+A[:,:3,3]
def run(nm,h,p,ds_t=.0105,ds_p=.012,which='pt',S=(12,42,28),nk=10):
    s0,s1,s2=S; keys=[]; Ts=[]; M1=p.M()
    for i in range(nk+1):
        t=i/nk; te=t*t*(3-2*t); q=pose.Poser(h); q.rot=pose.lerp_rot({},p.rot,te); q.root=p.root*te
        V,T=h.skin(q.M()); keys.append((s0+int(round(s1*t)),V)); Ts.append(T)
    o={}
    F=h.faces; reg=h.regions; fr=s0+s1+s2
    # keep the soles from being an issue: body faces needed only
    stat=[]
    if nm=='sit': 
        X=[-1,1]; sv=np.array([[-1,0.,-.1],[1,0,-.1],[1,0,.42],[-1,0,.42],[-1,1,.42],[1,1,.42]]); sv[2:4,1]=.0; stat=[(sv,[[0,1,2,3],[3,2,5,4]])]
    if 'p' in which:
        V2,side,Fc,tg=pants(ds_p,h); fk=np.isin(reg[F],(2,3,7,8,9)).all(1); BF=F[fk]; u=np.unique(BF); mp=np.full(len(h.P),-1); mp[u]=np.arange(len(u))
        V0=initial(V2,side,h.P[u],mp[BF],gap=.014); V0=prerelax(V0,V2,Fc,h.P[u],mp[BF]); ni,w=nearest_weights(h,V0); zt=V2[:,1].max(); pw=np.clip((V2[:,1]-(zt-.022))/.004,0,1); print('pants verts',len(V0))
        # waist pinned hugging the body
        hug=V0.copy()
        pin=[(k,follow(h,T,ni,w,hug)) for (k,_),T in zip(keys,Ts)]; pin=[(1,hug)]+pin
        bk=[(1,h.P[u])]+[(k,v[u]) for k,v in keys]
        X=simulate('pants',V2,side,Fc,V0,(bk,mp[BF]),fr,pin,pw,dict(mass=.32,bending_stiffness=1.6,tension_stiffness=30,compression_stiffness=25,shear_stiffness=14,bending_damping=1.,outer=.006,cq=5,quality=9),static=stat)
        o.update(pX=X,pF=Fc,pU=V2,pS=side); np.savez('/tmp/w/cl_%s_p.npz'%nm,**o,**{'tag%d_%s'%k:v for k,v in tg.items()})
    if 't' in which:
        d=np.load('/tmp/w/cl_%s_p.npz'%nm); V2,side,Fc,tg=tee(ds_t,h); fk=np.isin(reg[F],(1,2,3,4,5,7)).all(1); BF=F[fk]; u=np.unique(BF); mp=np.full(len(h.P),-1); mp[u]=np.arange(len(u))
        V0=initial(V2,side,h.P[u],mp[BF],gap=.022); print('tee verts',len(V0))
        # shoulders: the seam must start ABOVE the shoulder, never inside it
        bm_=np.isin(reg,(2,4,5)); bx=np.abs(h.P[bm_,0]); bz=h.P[bm_,2]; xs=np.linspace(0,.5,51); top=np.array([bz[np.abs(bx-x)<.012].max() if (np.abs(bx-x)<.012).any() else -9 for x in xs])
        ol=np.r_[tg[(0,'s_sh')],tg[(0,'s_top')]]; ol=ol[ol[:,0]>0]; ol=ol[np.argsort(ol[:,0])]; ax_=np.abs(V2[:,0]); zs=np.interp(ax_,ol[:,0],ol[:,1]); need=np.maximum(0,np.interp(ax_,xs,top)+.014-zs)*(ax_<=ol[-1,0]+.01)
        V0[:,2]+=need*np.clip(1-(zs-V2[:,1])/.16,0,1); print('shoulder lift mm',(1000*need.max()).round(1))
        # trousers as part of the collider: inflate hips a little instead of a second moving cloth
        nrm=vnormals(h.P,h.faces); infl=.007*np.where(np.isin(reg,(3,7)),1,0)*np.clip((h.J['upperleg01.L'][0][2]+.14-h.P[:,2])/.05,0,1)
        P2=h.P+nrm*infl[:,None]; bk=[(1,P2[u])]
        for (k,_),T in zip(keys,Ts): bk.append((k,(np.einsum('nij,nj->ni',T[:,:3,:3],P2)+T[:,:3,3])[u]))
        V0=prerelax(V0,V2,Fc,h.P[u],mp[BF],.012)
        # the rib collar stays where a crew neck sits: at the base of the neck, moving with the skin
        from mathutils.bvhtree import BVHTree; from mathutils import Vector
        kb=np.where(np.isin(reg[F],(1,2)).all(1))[0]; nb=BVHTree.FromPolygons(h.P.tolist(),F[kb].tolist()); npt=np.r_[tg[(0,'n')],tg[(1,'n')]]; dn,_=cKDTree(npt).query(V2); pw=np.clip((.030-dn)/.018,0,1)*.9; hug=V0.copy()
        for i in np.where(pw>0)[0]:
            q=nb.find_nearest(Vector(V0[i])); hug[i]=np.array(q[0])+np.array(q[1])*.0055
        ni,w=nearest_weights(h,V0); V0=np.where((pw>0)[:,None],hug,V0)
        pin=[(1,V0)]+[(k,follow(h,T,ni,w,V0)) for (k,_),T in zip(keys,Ts)]
        X=simulate('tee',V2,side,Fc,V0,(bk,mp[BF]),fr,pin,pw,TEE,static=stat)
        np.savez('/tmp/w/cl_%s_t.npz'%nm,X=X,F=Fc,U=V2,S=side,**{'tag%d_%s'%k:v for k,v in tg.items()})
TEE=dict(mass=.16,bending_stiffness=.7,tension_stiffness=16,compression_stiffness=12,shear_stiffness=6,outer=.004,fric=6)
def vnormals(V,F):
    n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); N=np.zeros_like(V)
    for i in range(4): np.add.at(N,F[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
if __name__=='__main__':
    nm=sys.argv[1]; h=Him(SMILE); p=getattr(pose,nm)(h); run(nm,h,p,which=sys.argv[2] if len(sys.argv)>2 else 'pt',ds_t=float(sys.argv[3]) if len(sys.argv)>3 else .0125,ds_p=float(sys.argv[4]) if len(sys.argv)>4 else .015)
