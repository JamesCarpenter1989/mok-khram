"""build.py <sit|chop|rake> [render-only options]  -> assembles, packs and saves <name>.blend, renders <name>.png"""
import sys,os; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from parts import *; from render import *; import pose,props as PR
from mathutils.bvhtree import BVHTree; from mathutils import Vector
from cloth import vnormals
OUT='/home/claude/hm/char/'
def subd(V,F,lv=1):
    o=mesh_obj('tmp',V,F); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('s','SUBSURF'); m.levels=lv; dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); n=len(e.vertices); X=np.zeros(n*3,np.float32); e.vertices.foreach_get('co',X); P=[tuple(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); return X.reshape(-1,3).astype(float),P
def pushout(X,bvh,clear,maxd=.07,it=2):
    X=X.copy()
    for _ in range(it):
        n_=0
        for i in range(len(X)):
            q=bvh.find_nearest(Vector(X[i]),maxd)
            if q[0] is None: continue
            d=(Vector(X[i])-q[0]).dot(q[1]); c=clear if np.isscalar(clear) else clear[i]
            if d<c and c-d<.022: X[i]+=np.array(q[1])*(c-d); n_+=1
    print('pushed',n_); return X
def despike(X,F,U,S):
    """relax the few vertices that the solver left on over-stretched slivers"""
    X=X.copy(); e=np.unique(np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1),axis=0)
    ed=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); q,ct=np.unique(ed,axis=0,return_counts=True); bnd=np.zeros(len(X),bool); bnd[q[ct==1].ravel()]=True
    for _ in range(12):
        r=np.linalg.norm(U[e[:,0]]-U[e[:,1]],axis=1); l=np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1); av=np.zeros_like(X); c=np.zeros(len(X)); 
        for i in (0,1): np.add.at(av,e[:,i],X[e[:,1-i]]); np.add.at(c,e[:,i],1)
        av/=c[:,None]; bad=np.zeros(len(X),bool); k=(l>1.7*np.maximum(r,.006)); bad[e[k].ravel()]=True; dv=np.linalg.norm(X-av,axis=1); bad|=(dv>.013)&~bnd; n0=bad.sum() if _==0 else n0; X[bad]=X[bad]*.3+av[bad]*.7
    print('despiked first/last pass',n0,bad.sum()); return X
def fabric(kind,ext):
    m,N,L,b=newmat('Him_'+kind); uv=N.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; um=N.new('ShaderNodeUVMap'); um.uv_map='metric'
    c=img(N,TEX+kind+'_c.jpg'); L.new(uv.outputs[0],c.inputs[0]); h=img(N,TEX+kind+'_h.png','Non-Color'); L.new(uv.outputs[0],h.inputs[0])
    mp=N.new('ShaderNodeMapping'); t={'tee':16.,'pants':9.}[kind]; mp.inputs['Scale'].default_value=(t,t,t); L.new(um.outputs[0],mp.inputs[0])
    lc=img(N,TEX+'linen_c.png','Non-Color'); L.new(mp.outputs[0],lc.inputs[0]); ln=img(N,TEX+'linen_n.png','Non-Color'); L.new(mp.outputs[0],ln.inputs[0])
    bw=N.new('ShaderNodeRGBToBW'); L.new(lc.outputs[0],bw.inputs[0]); col=mixc(N,L,'MULTIPLY',1.,c.outputs[0],mixc(N,L,'MIX',ramp(N,L,bw.outputs[0],.55,.78),(.72,.72,.74),(1.28,1.27,1.25)))
    L.new(col,b.inputs[0]); b.inputs['Roughness'].default_value=.92; b.inputs['Specular IOR Level'].default_value=.22; b.inputs['Sheen Weight'].default_value=.22 if kind=='tee' else .10; b.inputs['Sheen Roughness'].default_value=.45; b.inputs['Sheen Tint'].default_value=(.75,.75,.78,1)
    nm=N.new('ShaderNodeNormalMap'); nm.uv_map='metric'; nm.inputs[0].default_value=.75; L.new(ln.outputs[0],nm.inputs[1])
    # small crumples the simulation is too coarse for
    m2=N.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(1,.45,1); m2.inputs['Rotation'].default_value=(0,0,.5); L.new(um.outputs[0],m2.inputs[0]); n=noise(N,L,m2.outputs[0],38,4,.5); n2=noise(N,L,um.outputs[0],7,2); cr=math_(N,L,'MULTIPLY',n,ramp(N,L,n2,.42,.66,.15,1))
    b0=N.new('ShaderNodeBump'); b0.inputs['Strength'].default_value=.55; b0.inputs['Distance'].default_value=.0045 if kind=='tee' else .0055; L.new(cr,b0.inputs['Height']); L.new(nm.outputs[0],b0.inputs['Normal'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=.0042; L.new(h.outputs[0],bp.inputs['Height']); L.new(b0.outputs[0],bp.inputs['Normal']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def loop_shell(X,F,uvs,thick):
    """one level of Loop subdivision, then a real thickness: outer shell, inner shell, rim. uvs: list of per-corner arrays (nf,3,2)"""
    n=len(X); E=np.sort(np.stack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1).reshape(-1,2),1); ue,inv=np.unique(E,axis=0,return_inverse=True); inv=inv.reshape(-1,3); cnt=np.bincount(inv.ravel(),minlength=len(ue)); bd=cnt==1
    opp=np.zeros((len(ue),3)); np.add.at(opp,inv.ravel(),X[F[:,[2,0,1]].ravel()]); mid=X[ue].sum(1); ev=np.where(bd[:,None],mid/2,mid*.375+opp*(.25/np.maximum(cnt,1))[:,None])
    ns=np.zeros((n,3)); k=np.zeros(n)
    for i in (0,1): np.add.at(ns,ue[:,i],X[ue[:,1-i]]); np.add.at(k,ue[:,i],1)
    be=np.where(k>3,3/(8*np.maximum(k,1)),3/16)[:,None]; vv=X*(1-k[:,None]*be)+ns*be
    bs=np.zeros((n,3)); isb=np.zeros(n,bool); 
    for i in (0,1): np.add.at(bs,ue[bd,i],X[ue[bd,1-i]]); isb[ue[bd,i]]=True
    nb_=np.bincount(ue[bd].ravel(),minlength=n); vv=np.where(isb[:,None],X*.75+bs*(.25/np.maximum(nb_,1))[:,None],vv); Y=np.r_[vv,ev]; m=inv+n
    G=np.concatenate([np.stack([F[:,0],m[:,0],m[:,2]],1),np.stack([m[:,0],F[:,1],m[:,1]],1),np.stack([m[:,2],m[:,1],F[:,2]],1),m]); out=[]
    for u in uvs:
        a,b,c=u[:,0],u[:,1],u[:,2]; ab,bc,ca=(a+b)/2,(b+c)/2,(c+a)/2; out.append(np.concatenate([np.stack([a,ab,ca],1),np.stack([ab,b,bc],1),np.stack([ca,bc,c],1),np.stack([ab,bc,ca],1)]))
    fn=np.cross(Y[G[:,1]]-Y[G[:,0]],Y[G[:,2]]-Y[G[:,0]]); N=np.zeros_like(Y); [np.add.at(N,G[:,i],fn) for i in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
    M_=len(Y); Z=np.r_[Y+N*thick,Y]; d=np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]); fi=np.tile(np.arange(len(G)),3); ci=np.repeat([0,1,2],len(G)); key=np.sort(d,1); key=key[:,0]*M_+key[:,1]; _,ix,c_=np.unique(key,return_index=True,return_counts=True); r=ix[c_==1]
    rim=np.concatenate([np.stack([d[r,0],d[r,0]+M_,d[r,1]],1),np.stack([d[r,1],d[r,0]+M_,d[r,1]+M_],1)]); H=np.concatenate([G,G[:,::-1]+M_,rim]); fin=[]
    for u in out: p=u[fi[r],ci[r]]; q=u[fi[r],(ci[r]+1)%3]; fin.append(np.concatenate([u,u[:,::-1],np.stack([p,p,q],1),np.stack([q,p,q],1)]))
    return Z,H,fin
def bake(co):
    """replace every modifier with its evaluated mesh, so the file opens cheaply"""
    for o in co.objects:
        if o.type!='MESH' or not o.modifiers: continue
        for m in o.modifiers:
            if m.type=='SUBSURF': m.levels=m.render_levels
        bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get()); old=o.data; o.modifiers.clear(); o.data=me; print('baked',o.name,len(me.vertices))
        n=old.name; bpy.data.meshes.remove(old); me.name=n
def garment_obj(kind,X,F,U,S,thick):
    ext=np.load(TEX+kind+'_ext.npy'); lo,hi=ext[:2],ext[2:]; W=hi-lo
    k=np.array([ (1 if 1 in S[f] else 0 if 0 in S[f] else -1) for f in F]); 
    if (k<0).any():
        c=X[F].mean(1); j=np.where(k<0)[0]; g=np.where(k>=0)[0]; from scipy.spatial import cKDTree; k[j]=k[g[cKDTree(c[g]).query(c[j])[1]]]
    u=U[F]; uv=np.stack([((u[...,0]-lo[0])/W[0]+k[:,None])/2,(u[...,1]-lo[1])/W[1]],-1); met=np.stack([u[...,0]+k[:,None]*1.37,u[...,1]],-1); X,F,(uv,met)=loop_shell(X,F,[uv,met],thick); o=mesh_obj('Him_'+kind,X,F,uv,fabric(kind,ext),0)
    o.data.uv_layers.new(name='metric').data.foreach_set('uv',met.astype(np.float32).ravel()); o.data.uv_layers.active=o.data.uv_layers['UVMap']
    return o
def sandals(h,M):
    """rubber slides: sole follows the outline of the foot, strap follows the section over the instep"""
    from scipy.spatial import ConvexHull; out=[]
    m,N,L,b=newmat('Him_rubber'); at=N.new('ShaderNodeTexCoord'); co=at.outputs['Object']; n=noise(N,L,co,45,5,.65); g=N.new('ShaderNodeNewGeometry')
    L.new(mixc(N,L,'MIX',ramp(N,L,n,.35,.75,.10,.75),(.030,.027,.026),(.22,.155,.10)),b.inputs[0]); L.new(ramp(N,L,n,.3,.7,.5,.85),b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.4; bp.inputs['Distance'].default_value=.0008; L.new(noise(N,L,co,700,3,.6),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    for sd,sg in (('L',1),('R',-1)):
        ft=(h.regions==9)&(h.P[:,0]*sg>0); P=h.P[ft]; low=P[P[:,2]<.030]; c=low[:,:2].mean(0); d=low[:,:2]-c; w,v=np.linalg.eigh(d.T@d); ax=v[:,1]; ax=ax*np.sign(-ax[1]); sx=np.array([-ax[1],ax[0]])
        q=np.stack([d@ax,d@sx],1); hl=q[ConvexHull(q).vertices]; 
        # smooth offset outline in polar form
        th=np.linspace(-math.pi,math.pi,97)[:-1]; a=np.arctan2(hl[:,1],hl[:,0]*.5); D=np.stack([np.cos(th)/.5,np.sin(th)],1); D/=np.linalg.norm(D,axis=1,keepdims=True); sup=np.array([max(1e-3,min(((e:=hl[(i+1)%len(hl)]-hl[i])[0]*hl[i][1]-e[1]*hl[i][0])/(x if abs(x:=(e[0]*dd[1]-e[1]*dd[0]))>1e-9 else 1e-9) if ((e[0]*hl[i][1]-e[1]*hl[i][0])/(x if abs(x)>1e-9 else 1e-9))>0 and x<0 else 9 for i in range(len(hl)))) for dd in D]) if False else None
        from matplotlib.path import Path as MP; pp=MP(hl); r=np.zeros(len(th))
        for i,dd in enumerate(D):
            t=np.linspace(0,.2,401); ins=pp.contains_points(dd*t[:,None]); r[i]=t[ins].max() if ins.any() else .02
        r=np.convolve(np.r_[r[-4:],r,r[:4]],np.ones(5)/5,'same')[4:-4]+.007; O=D*r[:,None]; k=len(O)
        prof=[(-.004,.0),(-.001,.0015),(0,.005),(0,.0135),(-.0015,.0168),(-.004,.0178),(-.013,.0168),(-.03,.0160)]; V=[];F=[]
        for ins,z in prof:
            for e in O: ln=np.linalg.norm(e); e2=e*(ln+ins)/ln; V.append(np.r_[c+ax*e2[0]+sx*e2[1],z-.018])
        for i in range(len(prof)-1):
            for j in range(k): F.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
        F.append(tuple(range(k))[::-1]); F.append(tuple(range((len(prof)-1)*k,len(prof)*k))); V=np.array(V); B=M['foot.'+sd]; o=mesh_obj('Him_sandal_sole_'+sd,xf(B,V),F,None,m); out.append(o)
        # strap
        Q=np.stack([(P[:,:2]-c)@ax,(P[:,:2]-c)@sx,P[:,2]],1); s1=q[:,0].max()-.062; s0=s1-.070; ns=15; na=26; G=[]
        for s in np.linspace(s0,s1,ns):
            sl=Q[np.abs(Q[:,0]-s)<.011][:,1:]; ht=sl[:,1].max(); edge=[]
            for sgn in (-1,1): 
                x=np.linspace(0,.09,181); y=np.array([np.interp(0,[0],[0])]*1); ii=MP(O).contains_points(np.stack([np.full(181,s),sgn*x],1)); edge.append(sgn*((x[ii].max() if ii.any() else .04)-.0015))
            pts=np.r_[sl,[[edge[0],-.012],[edge[1],-.012]]]; H=pts[ConvexHull(pts).vertices]; i0=np.argmin(np.hypot(*(H-[edge[1],-.012]).T)); H=np.roll(H,-i0,0); # ccw from right-bottom over the top to left-bottom
            i1=np.argmin(np.hypot(*(H-[edge[0],-.012]).T)); H=H[:i1+1]; L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H,axis=0),axis=1))]; t=np.linspace(0,L_[-1],na); G.append(np.stack([np.full(na,s+ .012*math.sin(math.pi*0)),np.interp(t,L_,H[:,0]),np.interp(t,L_,H[:,1])],1))
        G=np.array(G); 
        from scipy.ndimage import gaussian_filter1d; G[:,:,1:]=gaussian_filter1d(G[:,:,1:],2.2,axis=0,mode='nearest'); G[:,1:-1,1:]=gaussian_filter1d(G[:,:,1:],1.0,axis=1,mode='nearest')[:,1:-1]
        mid=G[:,:,1:].mean(1,keepdims=True); nn=G[:,:,1:]-mid; nn/=np.linalg.norm(nn,axis=2,keepdims=True); G[:,:,1:]+=nn*.0022
        V=np.array([np.r_[c+ax*g[0]+sx*g[1],g[2]] for g in G.reshape(-1,3)]); F=[(i*na+j,(i+1)*na+j,(i+1)*na+j+1,i*na+j+1) for i in range(ns-1) for j in range(na-1)]
        o=mesh_obj('Him_sandal_strap_'+sd,xf(B,V),F,None,m); s=o.modifiers.new('t','SOLIDIFY'); s.thickness=.0042; s.offset=1; s.use_even_offset=True; bv=o.modifiers.new('b','BEVEL'); bv.width=.0014; bv.segments=3; bv.limit_method='ANGLE'; o.modifiers.new('s','SUBSURF').render_levels=1
        import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); top=max(bm.verts,key=lambda v:v.co.z)
        if top.normal.z<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
        bm.to_mesh(o.data); bm.free(); out.append(o)
    return out
def build(nm):
    h=Him(SMILE); p=getattr(pose,nm)(h); M=p.M(); V,T=h.skin(M); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.unit_settings.system='METRIC'
    co=bpy.data.collections.new('Him'); sc.collection.children.link(co); lk=co.objects.link
    sv,sf=subd(V,h.faces,1); bv=BVHTree.FromPolygons(sv.tolist(),sf)
    dp=np.load('/home/claude/hm/char/cloth/%s_p.npz'%nm); dt=np.load('/home/claude/hm/char/cloth/%s_t.npz'%nm); fixT=lambda X:X
    tX=pushout(despike(dt['X'],dt['F'],dt['U'],dt['S']),bv,.0055); tn=np.zeros_like(tX); Ft=dt['F']; fn=np.cross(tX[Ft[:,1]]-tX[Ft[:,0]],tX[Ft[:,2]]-tX[Ft[:,0]]); [np.add.at(tn,Ft[:,i],fn) for i in range(3)]; 
    pX=pushout(despike(dp['pX'],dp['pF'],dp['pU'],dp['pS']),bv,.0045); zz=dp['pU'][:,1].max()-dp['pU'][:,1]   # waistband lies flat under the shirt
    for i in np.where(zz<.20)[0]:
        q=bv.find_nearest(Vector(pX[i]),.12)
        if q[0] is None: continue
        d=(Vector(pX[i])-q[0]).dot(q[1]); lim=.0025+.05*max(0,(zz[i]-.12)/.08)**2
        if d>lim: pX[i]=np.array(q[0])+np.array(q[1])*lim
    pass; tb=BVHTree.FromPolygons(tX.tolist(),Ft.tolist()); zt=dp['pU'][:,1].max(); up=np.where(dp['pU'][:,1]>zt-.42)[0]; c=0
    for _ in range(2):
        for i in up:
            q=tb.find_nearest(Vector(pX[i]),.05)
            if q[0] is None: continue
            d=(Vector(pX[i])-q[0]).dot(q[1]); 
            # only where the point really sits under/through the shirt (not beyond its hem)
            f=Ft[q[2]]; ctr=q[0]
            lat=((Vector(pX[i])-q[0])-q[1]*d).length
            if d>-.004 and lat<.004: pX[i]-=np.array(q[1])*(d+.004); c+=1
    print('trousers tucked',c)
    lk(garment_obj('tee',tX,Ft,dt['U'],dt['S'],.0011)); lk(garment_obj('pants',pX,dp['pF'],dp['pU'],dp['pS'],.0014))
    R=h.regions; cull=np.isin(R,(3,7))|((R==2)&(h.P[:,2]<1.24)); 
    # remove skin hidden under the shirt, except a margin by the collar, sleeves and hem
    from scipy.spatial import cKDTree; ed=np.sort(np.concatenate([Ft[:,[0,1]],Ft[:,[1,2]],Ft[:,[2,0]]]),1); q_,ct=np.unique(ed,axis=0,return_counts=True); rim=cKDTree(tX[np.unique(q_[ct==1])]); hid=np.zeros(len(V),bool)
    sj=np.minimum(*(np.linalg.norm(h.P-h.J['upperarm01.'+k][0],axis=1) for k in 'LR'))
    for i in np.where(np.isin(R,(2,3))|((R==4)&(sj<.085)))[0]:
        q=tb.find_nearest(Vector(V[i]),.08)
        if q[0] is not None and (Vector(V[i])-q[0]).dot(q[1])<.004: hid[i]=rim.query(V[i])[0]>.040 and rim.query(np.array(q[0]))[0]>.016 and q[3]<.05
    print('hidden skin verts',hid.sum()); cull|=hid; lk(body_obj(h,V,skin_mat(),2,cull))
    # collar etc. must clear the subdivided skin, done by pushout; now head
    head_parts(h,M['head'],p.gaze,lk)
    for o in sandals(h,M): lk(o)
    for o in pose.props(nm,p): lk(o)
    bake(co); return sc,co,h,p,M
VIEW=dict(sit=((.25,-1.9,1.05),(.05,-.14,1.0),82),chop=((1.35,-4.1,1.25),(-.02,-.2,.93),62),rake=((1.6,-3.5,1.4),(0,-.45,.82),58))
def finish(nm,sc,co):
    for i in bpy.data.images:
        if i.source=='FILE' and not i.packed_file: i.pack()
    for b in (bpy.data.meshes,bpy.data.materials,bpy.data.images): 
        for x in list(b):
            if x.users==0: b.remove(x)
    bpy.data.orphans_purge(do_recursive=True); tmp=OUT+'.'+nm+'.tmp.blend'; bpy.ops.wm.save_as_mainfile(filepath=tmp,compress=True,copy=True); os.replace(tmp,OUT+nm+'.blend')   # atomic
def stage(nm,sc):
    if nm=='sit':
        m=PR.wood('step_wood',scale=(1,1)); o=mesh_obj('step',np.array([[-1.2,0,.36],[1.2,0,.36],[1.2,0,.42],[-1.2,0,.42],[1.2,.6,.42],[-1.2,.6,.42]]),[[0,1,2,3],[3,2,4,5]],[(0,0),(0,2.4),(.06,2.4),(.06,0),(.06,0),(.06,2.4),(.27,2.4),(.27,0)],m); PR.wear(o,[.1]*6); sc.collection.objects.link(o)
    g,N,L,b=newmat('ground'); tc=N.new('ShaderNodeTexCoord'); n=noise(N,L,tc.outputs['Object'],3,8,.65); L.new(mixc(N,L,'MIX',n,(.20,.14,.09),(.36,.27,.19)),b.inputs[0]); b.inputs['Roughness'].default_value=.95; sc.collection.objects.link(mesh_obj('ground',np.array([[-40,-40,0],[40,-40,0],[40,40,0],[-40,40,0]]),[[0,1,2,3]],None,g)); light(sc)
if __name__=='__main__':
    nm=sys.argv[1]; w,hh,spp=(int(x) for x in (sys.argv[2].split(',') if len(sys.argv)>2 else (480,640,48))); sc,co,h,p,M=build(nm); 
    if 'nosave' not in sys.argv: finish(nm,sc,co); print('saved',os.path.getsize(OUT+nm+'.blend')/1e6,'MB',flush=True)
    if 'norender' in sys.argv: sys.exit()
    stage(nm,sc); sc.cycles_curves.shape='RIBBONS'; c,t,l=VIEW[nm]; out=OUT+nm+'.png'
    for a in sys.argv:
        if a.startswith('view='): c,t,l=eval(a[5:])
        if a.startswith('out='): out=a[4:]
    shot(sc,c,t,out,w,hh,spp,l)
    import resource; print('peak MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
