import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
import avbuild; from avbuild import *
import props as PR
EM=lambda c,r:np.array([c/256.,1-r/256.])
def bvof(V,F): return BVHTree.FromPolygons(np.asarray(V).tolist(),[list(map(int,f)) for f in F])
def remap(W,frm,to):
    for f,t in zip(frm,to): W[:,jI(t)]+=W[:,jI(f)]; W[:,jI(f)]=0
    return W
def wf(X,kind):
    W=neckfix(X,B.field(X,.030,60)); 
    hands=[n for n in JN if 'Hand' in n]; W=remap(W,hands,['LeftForeArm' if n[0]=='L' else 'RightForeArm' for n in hands])
    if kind=='jeans': W=remap(W,['LeftFoot','LeftToe','RightFoot','RightToe','Spine'],['LeftLeg','LeftLeg','RightLeg','RightLeg','Hips'])
    return W
def shoes():
    px=pack('proxies/shoes_shoes02.pack'); V=B.V; Pm=np.stack([V[:,0]/h.k,V[:,2]/h.k+h.lo,-V[:,1]/h.k],1); P=h.tob(fit(px,Pm)); a=px[1]; fs=a['faceSizes']; fv=a['faceVerts'].reshape(-1,4) if len(a['faceVerts'])==4*len(fs) else None; fu=a['faceUVs'].reshape(-1,4); uv=a['uvs'].reshape(-1,2)
    im=cv2.imread(TX+'outfit_shoes02.jpg').astype(np.float32)/255; g=im.mean(2); bl=cv2.GaussianBlur(g,(0,0),18); det=np.clip(g/np.maximum(bl,.05),.45,1.5); m=(g>.03).astype(np.float32); m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),3); H_,W_=g.shape; yy,xx=np.mgrid[0:H_,0:W_]/float(H_); sole=(yy<.27)&(xx>.20); sock=((yy>.84)&(xx>.75))
    C=np.ones((H_,W_,3),np.float32)*np.array([.60,.65,.68]); C=np.where(sole[...,None],np.array([.42,.46,.48]),C); C=np.where(sock[...,None],np.array([.72,.74,.75]),C); C*=(det**.55)[...,None]; C=np.where(m[...,None]>.02,C,np.array([.60,.65,.68])); cv2.imwrite(A+'shoes_c.jpg',cv2.resize((np.clip(C,0,1)**(1/2.2)*255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA),[1,92])
    hh=cv2.GaussianBlur(np.log(det),(0,0),1.2); gx=cv2.Sobel(hh,cv2.CV_32F,1,0)*.55; gy=cv2.Sobel(hh,cv2.CV_32F,0,1)*.55; n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); cv2.imwrite(A+'shoes_n.jpg',cv2.resize(((n[...,::-1]*.5+.5)*255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA),[1,92])
    F=[]; U=[]
    for q,u in zip(fv,fu): 
        if len(set(q))==4: F.append(q);U.append(uv[u])
        else: k=[i for i in range(4) if q[i] not in q[:i]]; F.append(q[k]); U.append(uv[u[k]])
    return P,F,np.concatenate(U)
def jacket_h(g):
    acc=Acc(); t=g.p.T; c=t['0_c']; c=c[c[:,0]>0]; c=c[np.argsort(-c[:,1])]; nf=t['0_n']; nf=nf[nf[:,0]>=0]; nf=nf[np.argsort(nf[:,0])]; hb=c[-1,1]; cx=lambda z:np.interp(-z,-c[:,1],c[:,0])
    for sg,wd,c0,nu in ((1,.072,0,9),(-1,.033,48,5)):
        us=np.linspace(-.0008,wd,nu); nv=44; P=np.zeros((nv,nu,2)); U=np.zeros((nv,nu,2))
        for j,u in enumerate(us):
            x0=c[0,0]+u; top=np.interp(x0,nf[:,0],nf[:,1])-.0015; z=np.linspace(top,hb+.0012,nv); P[:,j,0]=(cx(z)+u)*sg; P[:,j,1]=z; w=(48 if sg==1 else 22); U[:,j,0]=(c0+.3+(w-.6)*j/(nu-1))/256; U[:,j,1]=1-(g.p.zt-z)/.0015/256
        acc.add(*strip(g,P,0,U,.0024))
    tp=t['0_s_top']; tp=tp[tp[:,0]>0]; S=tp[np.argmin(tp[:,0])]; H1=tp[np.argmax(tp[:,0])]; a=(H1-S)/np.linalg.norm(H1-S); un=t['0_s_un']; un=un[un[:,0]>0]; pu=(un-H1)@a; o=np.argsort(pu); pu=pu[o]; un=un[o]; rows=int(np.load(A+'emb_rows.npy')); ts=np.linspace(-.0008,rows*.0015,16); nu=12
    for sg in (1,-1):
        for k in (0,1):
            P=np.zeros((16,nu,2)); U=np.zeros((16,nu,2))
            for i,tt in enumerate(ts):
                p0=H1-a*tt; p1=np.array([np.interp(-tt,pu,un[:,0]),np.interp(-tt,pu,un[:,1])]); f=np.linspace(0,1,nu)[:,None]; P[i]=(p0*(1-f)+p1*f)*[sg,1]; uu=f[:,0]*.5 if k==0 else 1-f[:,0]*.5; U[i,:,0]=(72+180*uu)/256; U[i,:,1]=1-np.clip(tt/.0015,.1,rows)/256
            acc.add(*strip(g,P,k,U,.0022))
    Q,s=collar(g,0,0,0); V,F,Uq=stand(g,Q,[(0,0),(.011,0),(.022,-.0008),(.0325,-.002)],.0018); 
    U=np.array([[(48.3+21.4*q[0]/.0325)/256,1-(q[1]/.0015)/256] for q in Uq]); acc.add(V,F,[U[f] for f in F]) if False else acc.add(V,F,np.concatenate([U[list(f)] for f in F])[None])
    return acc
def stand(g,Q,prof,th):
    """collar band: prof = [(height, outward)] ; closed shell. returns V,F and per-vertex (height,length)"""
    m=len(Q); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); kd=cKDTree(g.X); d,i=kd.query(Q,k=8); N=g.N[i].mean(1); N-=T*(N*T).sum(1,keepdims=True); N/=np.linalg.norm(N,axis=1,keepdims=True); up=np.cross(N,T); up*=np.sign((up*(Q-g.X[kd.query(Q,k=40)[1]].mean(1))).sum(1,keepdims=True)); up=up*.45+np.array([0,0,1.])*.75; up/=np.linalg.norm(up,axis=1,keepdims=True)
    from scipy.ndimage import gaussian_filter1d
    up=gaussian_filter1d(up,3,axis=0,mode='nearest'); up/=np.linalg.norm(up,axis=1,keepdims=True); ax=np.array([0,.0,0]); out=Q-np.array([0,Q[:,1].mean()*.5+.0,0]); out[:,2]=0; out/=np.linalg.norm(out,axis=1,keepdims=True); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; L=len(prof); V=[];UV=[]
    for side in (1,0):
        for hh,o in prof: V.append(Q+up*(hh-.002)+out*(o+.0012+th*side)); UV+=[(hh,x) for x in s]
    V=np.concatenate(V); G=grid(m,L); F=[tuple(f) for f in G]+[tuple(f+m*L)[::-1] for f in G]
    for j in range(m-1): F.append(((L-1)*m+j,(L-1)*m+j+1,(2*L-1)*m+j+1,(2*L-1)*m+j)); F.append((j+1,j,j+m*L,j+1+m*L))
    for i in range(L-1): F.append((i*m,(i+1)*m,(i+1)*m+m*L,i*m+m*L)); F.append(((i+1)*m+m-1,i*m+m-1,i*m+m-1+m*L,(i+1)*m+m-1+m*L))
    a=V[list(F[m//2])]; nn=np.cross(a[1]-a[0],a[2]-a[0]); 
    if nn@out[m//2]<0: F=[f[::-1] for f in F]
    return V,F,UV
def jacket_c(g):
    acc=Acc(); t=g.p.T; zc=g.p.zt-.33; pat=lambda x,z:g.p.uv(np.stack([np.asarray(x,float),np.asarray(z,float)],-1),1)
    Q,s=collar(g,0,0,0); prof=[(0,0),(.013,.001),(.026,.002),(.031,.006),(.027,.0115),(.012,.0165),(-.006,.0205),(-.026,.0235)]; V,F,Uq=stand(g,Q,prof,.0016); m=len(Q); L=len(prof); al=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(prof),axis=0).T))]
    # collar points: pull the front ends forward/down a touch
    e=np.minimum(np.arange(m),np.arange(m)[::-1])/8.; 
    U=pat([q[1]-s[-1]/2 for q in Uq],[zc+al[(i//m)%L] for i in range(len(Uq))]); acc.add(V,F,np.concatenate([U[list(f)] for f in F])[None])
    tp=t['0_s_top']; tp=tp[tp[:,0]>0]; S=tp[np.argmin(tp[:,0])]; H1=tp[np.argmax(tp[:,0])]; a=(H1-S)/np.linalg.norm(H1-S); un=t['0_s_un']; un=un[un[:,0]>0]; pu=(un-H1)@a; o=np.argsort(pu); pu=pu[o]; un=un[o]
    for sg in (1,-1):
        for lay,(t0,t1,of) in enumerate(((-.004,.052,.0065),(-.002,.046,.0098))):
            for k in (0,1):
                nu=11; ts=np.linspace(t0,t1,5); P=np.zeros((5,nu,2)); U=np.zeros((5,nu,2))
                for i,tt in enumerate(ts):
                    p0=H1-a*tt; p1=np.array([np.interp(-tt,pu,un[:,0]),np.interp(-tt,pu,un[:,1])]); f=np.linspace(0,1,nu)[:,None]; P[i]=(p0*(1-f)+p1*f)*[sg,1]; U[i]=pat(sg*.02+.13*(f[:,0] if k==0 else 2-f[:,0])-.13,np.full(nu,zc-.10-tt-lay*.02))
                acc.add(*strip(g,P,k,U,of+.0015*0))
    return acc
def buttons(g):
    acc=Acc(); t=g.p.T; c=t['0_c']; c=c[c[:,0]<0]; c=c[np.argsort(-c[:,1])]
    for z in np.linspace(c[0,1]-.02,c[-1,1]+.09,6):
        x=np.interp(-z,-c[:,1],c[:,0]); Q,N=g.at(np.array([[x-.016,z]]),0,.0016); q,n=Q[0],N[0]; a=np.cross(n,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(n,a); R=[(.0062,0),(.0066,.0012),(.0060,.0024),(.0046,.0022),(.0001,.0019)]; k=16; V=np.array([q+a*math.cos(6.2832*j/k)*r+b*math.sin(6.2832*j/k)*r+n*hh for r,hh in R for j in range(k)]); F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(R)-1) for j in range(k)]; f=F[0]; nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]); F=[f[::-1] for f in F] if nn@(V[f[0]]-q)<0 else F; acc.add(V,F,np.zeros((len(F)*4,2))[None])
    return acc
def proxies(gs,lift):
    import json,avcloth
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
    out={}; ds=dict(jacket_hmong=.0385,jacket_camo=.0385,jeans=.0435,tshirt=.0400)
    for g in gs:
        nm=g.nm; J=avcloth.joints2d(h,avcloth.flatpose(h,nm).M()); U,side,F,K,tg=getattr(avcloth,nm)(ds[nm],J); P=np.zeros((len(U),3)); k0=np.full(len(U),-1)
        for k in (1,0): k0[np.unique(F[K==k])]=k
        for k in (0,1): i=k0==k; P[i],_=g.at(U[i],k,.0)
        e=np.unique(np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1),axis=0); ln=np.linalg.norm(U[e[:,0]]-U[e[:,1]],axis=1); n=len(U); A_=coo_matrix((np.r_[ln,ln],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
        near=lambda *t:np.unique(np.concatenate([np.where((cKDTree(v).query(U)[0]<1e-4)&((side==q[0])|(side==2)|(k0==q[0])))[0] for q,v in tg.items() if q[1] in t]))
        dist=lambda s:dijkstra(A_,indices=s,min_only=True)
        if nm=='jeans': held=np.where(U[:,1]>U[:,1].max()-.045)[0]; fr=near('h_leg')
        else:
            t=near('s_top'); t=t[np.linalg.norm(U[t]*[1,1]-np.stack([np.sign(U[t,0])*J['S'][0],np.full(len(t),J['S'][1])],1),axis=1)<.075]; held=np.unique(np.r_[near('s_sh','n'),t]); fr=np.setdiff1d(near('h_bot','h_sl','c'),near('n'))
        d,dh=dist(held),dist(fr); f=d/(d+dh+1e-9); f=f*f*(3-2*f)
        if nm!='jeans': f*=1-.55*np.exp(-(dist(near('s_top'))/.05)**2)*np.clip(dh/.12,0,1)
        dg=np.asarray((A_>0).sum(1)).ravel()
        for _ in range(3): q=f*.5+((A_>0)@f)/dg*.5; q[held]=0; q[fr]=1; f=q
        W=g_w4(g.wat(P)); jn=[[JN[j] for j in np.argsort(-w)[:4]] for w in W]; wt=[[round(float(w[j]),4) for j in np.argsort(-w)[:4]] for w in W]
        G=np.stack([P[:,0],P[:,2]+lift,-P[:,1]],1); el=np.linalg.norm(G[e[:,0]]-G[e[:,1]],axis=1); out[nm]=dict(pos=G.round(5).tolist(),tri=F.tolist(),free=f.round(4).tolist(),joints=jn,weights=wt)
        fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); on=np.array([g.at(U[t].mean(0)[None],k,0)[1][0] for t,k in zip(F,K)]); print('PROXY',nm,n,'verts',len(F),'tris edge cm',(np.percentile(el,[5,50,95])*100).round(1),'free',np.percentile(f,[0,25,50,75,100]).round(2),'outward',round(float(((fn*on).sum(1)>0).mean()),3),'pieces',len(np.unique(dijkstra(A_,indices=0)<9)))
    p='/home/claude/hm/work_leng/build/cloth2.json'; json.dump(out,open(p+'.tmp','w'),separators=(',',':')); os.replace(p+'.tmp',p); print('PROXY json KB',os.path.getsize(p)//1024)
def g_w4(W):
    k=np.argsort(-W,1)[:,:4]; q=np.zeros_like(W); np.put_along_axis(q,k,np.take_along_axis(W,k,1),1); q[q<.01]=0; return q/q.sum(1,keepdims=True)
def slim(path,names):
    """store skin weights as normalised bytes and uvs as normalised shorts for the named meshes (core glTF 2.0, no extension)"""
    import json,struct
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bn=b[20+n+8:]; bv=j['bufferViews']; data=[bn[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in bv]
    for me in j['meshes']:
        if me['name'] not in names: continue
        for p in me['primitives']:
            for k,q,ct,mx in (('WEIGHTS_0',4,5121,255),('TEXCOORD_0',2,5123,65535)):
                a=j['accessors'][p['attributes'][k]]
                if a['componentType']!=5126: continue
                v=np.frombuffer(data[a['bufferView']],'<f4').reshape(-1,q); assert len(v)==a['count'] and v.min()>=0 and v.max()<=1.0001
                w=np.round(v*mx).astype('u1' if mx==255 else '<u2')
                if k=='WEIGHTS_0': assert (w.astype(int).sum(1)==255).all()
                data[a['bufferView']]=w.tobytes(); a['componentType']=ct; a['normalized']=True; a.pop('min',None); a.pop('max',None)
    off=0; out=b''.join(x+bytes(-len(x)%4) for x in data)
    for v,x in zip(bv,data): v['byteOffset']=off; v['byteLength']=len(x); off+=len(x)+(-len(x)%4)
    j['buffers'][0]['byteLength']=len(out); js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,20+len(js)+8+len(out))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x004E4942)+out)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); 
    sP,sF,sU=shoes(); lift=-sP[:,2].min(); print('sole lift',lift); 
    bk=h.keep; Fb=h.faces; bodyb=bvof(B.V,Fb)
    je=Garm('jeans',.0014); je.push([(bodyb,.0035),(bvof(sP,sF),.0055)]); jb=bvof(je.X,je.F); fl=[(bodyb,.0025),(jb,.0055)]
    te=Garm('tshirt',.0009); hm=Garm('jacket_hmong',.0014); cm=Garm('jacket_camo',.0015)
    for g in (te,hm,cm): g.unpose()
    te.push(fl)
    for g in (hm,cm): g.push([(bodyb,.0060),(jb,.0085)])
    te.tuck([bvof(g.X,g.F) for g in (hm,cm)],fl); tb=bvof(te.X,te.F)
    for g in (hm,cm): g.push([(tb,.0075 if g is hm else .0055),(bodyb,.0050),(jb,.0070)])
    for _ in range(2): te.tuck([bvof(g.X,g.F) for g in (hm,cm)],[(bodyb,.0015),(jb,.0015)],.0055)
    te.X=despike(te.X,te.F,te.U,te.p.d['S']); te.N=te.norm()
    je.weights()
    proxies([hm,cm,je,te],lift)
    # T-shirt: the whole body of the shirt, closed all round; only the sleeves are left out (always inside a jacket)
    c=te.U[te.F].mean(1); S_,U_=te.p.S,te.p.Up; lim=np.interp(c[:,1],[U_[1]+.02,S_[1]],[U_[0]-.006,S_[0]-.010]); full=(te.X.copy(),te.F.copy()); k=(np.abs(c[:,0])<lim)|(c[:,1]<U_[1]+.02); te.F=te.F[k];te.K=te.K[k]; print('tshirt faces kept',k.sum(),'of',len(k))
    # everything stands on the soles: shift geometry through a wrapped obj()
    o0=avbuild.obj; avbuild.obj=lambda name,V,*a,**k:o0(name,np.asarray(V,float)+[0,0,lift],*a,**k); 
    for k_ in B.J: B.J[k_]=B.J[k_]+np.array([0,0,lift])
    avbuild.skeleton(); 
    for k_ in B.J: B.J[k_]=B.J[k_]-np.array([0,0,lift])
    O=avbuild.obj
    avbuild.head(None); avbuild.body(full)
    for g,rg,ns in ((te,.92,1.),(je,.88,1.),(hm,.95,1.),(cm,.90,1.)):
        V,F,U=g.mesh(); m=[mat(g.nm+'_fabric',A+g.nm+'_c.jpg',A+g.nm+'_n.jpg',rough=rg,double=True,nstr=ns)]; mi=np.zeros(len(F),int); FF=[list(f) for f in F]; UU=[U]; VV=[V]; n=len(V); mis=[mi]
        ex=[]
        if g is hm: ex=[(jacket_h(g),mat('embroidery',A+'embroidery_c.jpg',A+'embroidery_n.jpg',rough=.72,nstr=1.))]
        if g is cm: ex=[(jacket_c(g),None),(buttons(g),mat('buttons',factor=(.035,.036,.022),rough=.45))]
        for acc,mt in ex:
            v,f,u=acc.out(); VV.append(v); FF+=[[a+n for a in q] for q in f]; UU.append(np.asarray(u).reshape(-1,2)); n+=len(v)
            if mt: m.append(mt)
            mis.append(np.full(len(f),len(m)-1 if mt else 0))
        X=np.concatenate(VV); O(g.nm,X,FF,np.concatenate(UU),m,g.wat(X),np.concatenate(mis)); print(g.nm,'tris',sum(len(f)-2 for f in FF))
    W=B.field(sP,.03,40); 
    for S_ in ('Left','Right'): W=remap(W,[S_+'Leg'],[S_+'Foot'])
    # rigid, flexing only at the ball of the foot
    W[:]=0
    for S_,sg in (('Left',1),('Right',-1)):
        i=sP[:,0]*sg>0; ty=B.J[S_+'Toe'][1]; w=sm((ty+.012-sP[:,1])/.035); W[i,jI(S_+'Toe')]=w[i]; W[i,jI(S_+'Foot')]=1-w[i]; top=sm((sP[:,2]-.115)/.05); W[i,jI(S_+'Leg')]=0; W[i]=W[i]*(1-top[i,None]); W[i,jI(S_+'Leg')]=top[i]
    # the ankle collar is always inside the trouser leg: leave it out so it can never poke through
    of=np.r_[0,np.cumsum([len(f) for f in sF])]; kp=[i for i,f in enumerate(sF) if sP[list(f)][:,2].min()+lift<.118]; sU=np.concatenate([np.asarray(sU)[of[i]:of[i+1]] for i in kp]); sF=[sF[i] for i in kp]; uq=np.unique(np.concatenate([np.asarray(f) for f in sF])); mpp=np.full(len(sP),-1); mpp[uq]=np.arange(len(uq)); sF=[mpp[np.asarray(f)] for f in sF]; sP=sP[uq]; W=W[uq]; print('shoe faces',len(sF),'of',len(of)-1)
    O('shoes',sP,sF,sU,[mat('shoes',A+'shoes_c.jpg',A+'shoes_n.jpg',rough=.62,double=True)],W)
    tot=0
    for o in bpy.data.objects:
        if o.type=='MESH': n=sum(len(p.vertices)-2 for p in o.data.polygons); tot+=n; print('  ',o.name,n)
    print('TOTAL TRIS',tot)
    tmp='/home/claude/hm/work_leng/build/leng2.glb.tmp.glb'; bpy.ops.export_scene.gltf(filepath=tmp,export_format='GLB',export_yup=True,export_apply=False,export_skins=True,export_morph=True,export_morph_normal=True,export_morph_tangent=False,export_tangents=False,export_animations=False,export_def_bones=False,export_try_sparse_sk=True,export_image_format='AUTO',export_all_influences=False); slim(tmp,('hair',)); os.replace(tmp,'/home/claude/hm/work_leng/build/leng2.glb'); print('GLB MB',os.path.getsize('/home/claude/hm/work_leng/build/leng2.glb')/1e6)
    bpy.ops.wm.save_as_mainfile(filepath='/home/claude/hm/work_leng/build/avatar/leng2_src.blend',compress=True)
if __name__=='__main__': main()
