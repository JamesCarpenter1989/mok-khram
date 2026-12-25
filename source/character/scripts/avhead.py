"""bake Leng's head for real time: geometry, morphs, strand-painted textures, hair ribbons -> avatar/head.npz + textures"""
import sys; sys.path.insert(0,'/home/claude/hm/char/scripts')
import os
from facegen import *
import facegen, cv2
from scipy.interpolate import LinearNDInterpolator
A='/home/claude/hm/char/avatar/'
MORPHS={'jawOpen':['jawOpen'],'mouthClose':['mouthClose'],'mouthFunnel':['mouthFunnel'],'mouthPucker':['mouthPucker'],'mouthRollLower':['mouthRollLower'],'mouthRollUpper':['mouthRollUpper'],'mouthShrugUpper':['mouthShrugUpper'],'browInnerUp':['browInnerUp_L','browInnerUp_R']}
for n in ('mouthSmile','mouthStretch','mouthPress','mouthLowerDown','mouthUpperUp','cheekSquint','browDown','browOuterUp','eyeBlink','eyeSquint','eyeWide'):
    for s,S_ in (('L','Left'),('R','Right')): MORPHS[n+S_]=[n+'_'+s]
rv=lambda f:np.array([l.split()[1:4] for l in open(D+f) if l.startswith('v ')],float)
def main():
    Z=np.load('/home/claude/hm/char/ict/leng_face.npz') if os.path.exists('/home/claude/hm/char/ict/leng_face.npz') else np.load('/tmp/w/cand_final.npz'); P=Z['P']
    bpy.ops.wm.read_factory_settings(use_empty=True); g=grow_all(P,hp=dict(extra=True)); V=tob(P); out=dict(V=V)
    dm={k:sum((rv(f+'.obj')-V0)[:, [0,2,1]]*[1,-1,1]/100 for f in fs).astype(np.float32) for k,fs in MORPHS.items()}
    out['mn']=np.array(list(dm)); md=np.stack(list(dm.values())); mg=np.linalg.norm(md,axis=2,keepdims=True); out['md']=(md*np.clip((mg-.00012)/.00015,0,1)).astype(np.float32)
    F=o['F'];FT=o['FT'];Mm=o['M']; 
    # ------------- textures: strands painted into the skin
    bv={}
    for mi,nm,N in ((0,'face',4096),(1,'back',2048)):
        C=cv2.imread(ICT+nm+'_c.png').astype(np.float32)/255; C=cv2.resize(C,(N,N),interpolation=cv2.INTER_AREA); q=F[Mm==mi]; t=FT[Mm==mi]; tri=[];tuv=[]
        for a,b in zip(q,t):
            k=a>=0; a=a[k]; b=o['VT'][b[k]]-[mi,0]
            for i in range(1,len(a)-1): tri.append((a[0],a[i],a[i+1])); tuv.append((b[0],b[i],b[i+1]))
        tri=np.array(tri);tuv=np.array(tuv); B=BVHTree.FromPolygons(V.tolist(),tri.tolist())
        def uvof(X,md=.006):
            r=B.find_nearest(Vector(X),md)
            if r[0] is None: return None
            i=r[2]; a,b,c=V[tri[i]]; p=np.array(r[0]); v0,v1,v2=b-a,c-a,p-a; d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1; de=d00*d11-d01*d01+1e-20; v=(d11*d20-d01*d21)/de; w=(d00*d21-d01*d20)/de; return np.array([1-v-w,v,w])@tuv[i]
        # vertex masks -> texture
        aux=np.zeros((NF,2)); X=V[:NF]; r_,t_,p_=g['sph'](X); hl=g['hairline'](p_); aux[:,0]=np.clip((X[:,2]-hl+.004)/.026,0,1)*((np.abs(X[:,0])<.078)|(X[:,2]>g['EZ']+.02)); nb=V[LM[33]]
        for sg in (1,-1): c=nb+np.array([sg*.0062,.004,.0048]); aux[:,1]=np.maximum(aux[:,1],np.clip(.95*np.exp(-(((X-c)/[.0034,.0060,.0022])**2).sum(1)),0,1))
        uq,ii=np.unique(tuv.reshape(-1,2).round(6),axis=0,return_index=True); gx=(np.arange(768)+.5)/768; U_,V_=np.meshgrid(gx,1-gx); a2=np.nan_to_num(LinearNDInterpolator(uq,aux[tri.reshape(-1)[ii]])(np.stack([U_,V_],-1))); a2=cv2.resize(a2.astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC).clip(0,1)
        L=C**2.2; L=L*(1-a2[...,1:2]*(1-np.array([.045,.055,.10]))); L=L*np.array([.70,.755,.81])
        sa=a2[...,0]; ns=cv2.GaussianBlur(np.random.default_rng(6).normal(size=(N,N)).astype(np.float32),(0,0),N/900.); ns/=ns.std(); sa=np.clip(sa*1.25-.12+.16*ns*sa*(1-sa)*4,0,1); sa=(sa*sa*(3-2*sa))[...,None]; L=L*(1-.975*sa)+np.array([.0065,.0075,.0095])*.975*sa
        lay=np.zeros((N,N),np.uint8); lay2=np.zeros((N,N),np.uint8); r=np.random.default_rng(1)
        if mi==0:
            for st in g['brow']:
                pts=[uvof(x) for x in st[:6]]; pts=[p for p in pts if p is not None]
                if len(pts)>2: cv2.polylines(lay,[np.round(np.array(pts)*[N*16,-N*16]+[0,N*16]).astype(np.int32)],False,235,1,cv2.LINE_AA,4)
        S_=g['hair']; ln=np.linalg.norm(S_[:,-1]-S_[:,0],axis=1); sh=np.where(ln<.020)[0]; sh=r.choice(sh,min(len(sh),22000),replace=False)
        for i in sh:
            a=uvof(S_[i,0],.002); b=uvof(S_[i,8],.004)
            if a is None or b is None or np.linalg.norm(a-b)>.06: continue
            cv2.line(lay2,tuple(np.round((a*[N*16,-N*16]+[0,N*16])).astype(int).tolist()),tuple(np.round((b*[N*16,-N*16]+[0,N*16])).astype(int).tolist()),200,1,cv2.LINE_AA,4)
        bl=lay.astype(np.float32)/255; soft=cv2.GaussianBlur(bl,(0,0),N*9/4096); w=np.clip(bl*.85+soft*.35,0,.93)[...,None]; L=L*(1-w)+np.array([.012,.017,.026])*w; w=(lay2.astype(np.float32)/255*.8)[...,None]; L=L*(1-w)+np.array([.012,.015,.020])*w
        s=np.clip(L,0,1)**(1/2.2); cv2.imwrite(A+'head_%s_c.jpg'%nm,cv2.resize((s*255).astype(np.uint8),(2048,2048) if mi==0 else (1024,1024),interpolation=cv2.INTER_AREA),[1,88 if mi==0 else 85]); 
        H=cv2.imread(ICT+nm+'_h.png',-1).astype(np.float32)/65535*.0005; Nn=H.shape[0]; H=cv2.resize(H,(2048,2048),interpolation=cv2.INTER_AREA); mpp=.24/2048
        gx_=cv2.Sobel(H,cv2.CV_32F,1,0)/8/mpp*1.15; gy_=cv2.Sobel(H,cv2.CV_32F,0,1)/8/mpp*1.15; n=np.stack([-gx_,gy_,np.ones_like(gx_)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); cv2.imwrite(A+'head_%s_n.jpg'%nm,cv2.resize(((n[...,::-1]*.5+.5)*255).astype(np.uint8),(2048,2048) if mi==0 else (1024,1024),interpolation=cv2.INTER_AREA),[1,86])
        R=cv2.imread(ICT+nm+'_r.png',0); R=cv2.resize(R,(512,512),interpolation=cv2.INTER_AREA); mr=np.zeros((512,512,3),np.uint8); mr[...,1]=R; mr[...,2]=255; cv2.imwrite(A+'head_%s_r.jpg'%nm,mr,[1,90])
        out['mean_'+nm]=L[int(N*.86):int(N*.95),int(N*.35):int(N*.65)].mean((0,1))[::-1]
    # ------------- hair as thin ribbons following the real strands
    S_=g['hair']; hr=g['hr']; ln=np.linalg.norm(np.diff(S_,axis=1),axis=2).sum(1); r=np.random.default_rng(9); root=S_[:,0]; long_=ln>.026; EZ=g['EZ']
    il=np.where(long_)[0]; is_=np.where(~long_&(ln>.006))[0]; il=r.choice(il,min(len(il),5200),replace=False); is_=r.choice(is_,min(len(is_),4600),replace=False); RV=[];RN=[];RU=[];RF=[]; O=np.array([0,-.035,EZ+.035]); nv=0
    for ids,seg,w0 in ((il,6,.0023),(is_,3,.0021)):
        for i in ids:
            P_=S_[i][np.round(np.linspace(0,14,seg+1)).astype(int)]; T_=np.gradient(P_,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9; n=P_-O; n/=np.linalg.norm(n,axis=1,keepdims=True); sd=np.cross(T_,n); sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-9; a=r.normal()*.45; sd=sd*math.cos(a)+np.cross(T_,sd)*math.sin(a); w=w0*r.uniform(.7,1.3); wp=w*np.interp(np.linspace(0,1,seg+1),[0,.15,.7,1],[.75,1,1,.55]); u0=r.integers(8)/8.; nn=np.cross(sd,T_); nn*=np.sign((nn*n).sum(1,keepdims=True)); nn=nn*.55+n*.6+r.normal(size=3)*.035; nn/=np.linalg.norm(nn,axis=1,keepdims=True)
            for j in range(seg+1):
                for e in (-1,1): RV.append(P_[j]+sd[j]*wp[j]*e/2*1.0); RN.append(nn[j]); RU.append((u0+(.004 if e<0 else .121),1-j/seg))
            for j in range(seg): b=nv+2*j; RF+= [(b,b+1,b+3),(b,b+3,b+2)]
            nv+=2*(seg+1)
    out.update(hV=np.array(RV),hN=np.array(RN),hU=np.array(RU),hF=np.array(RF)); print('hair tris',len(RF))
    # ribbon texture: 8 variants
    W_=1024;H_=512; al=np.zeros((H_,W_),np.float32); cl=np.zeros((H_,W_),np.float32)+.5
    for v in range(8):
        for s in range(13):
            x0=v*128+8+r.uniform(0,112); amp=r.uniform(-9,9); top=r.uniform(0,.03); end=r.uniform(.72,1.) if s else 1.; ys=np.arange(H_); f=ys/H_; x=x0+amp*np.sin(f*r.uniform(1,3)+r.uniform(0,3)); x=np.clip(x,v*128+4,v*128+123); th=r.uniform(4.2,7.5)*np.clip((end-f)/.34,0,1)**.7; sh=r.uniform(.7,1.3)
            for y in ys: 
                if th[y]>.05: xx=np.arange(max(0,int(x[y]-7)),min(W_,int(x[y]+8))); a=np.clip(th[y]/2+.5-np.abs(xx-x[y]),0,1); al[y,xx]=np.maximum(al[y,xx],a); cl[y,xx]=np.where(a>.4,sh*(1-.25*np.abs(xx-x[y])/4),cl[y,xx])
    # solid body from the root to beyond the middle, wispy only at the tip
    fy=(np.arange(H_)/H_)[:,None]; ux=np.abs(((np.arange(W_)%128)+.5)/64-1)[None]; core=np.clip((.93-.55*np.clip((fy-.45)/.35,0,1)-ux)/.06,0,1)*np.clip((.74-fy)/.12,0,1); al=np.maximum(al,core.astype(np.float32)); 
    im=np.zeros((H_,W_,4),np.uint8); base=np.array([26,23,24]); im[...,:3]=np.clip(base*cv2.GaussianBlur(cl,(0,0),.6)[...,None]*1.15,0,255); im[...,3]=al*255; cv2.imwrite(A+'hair.png',im)
    # ------------- brows (a light layer of 3D hairs over the painted ones) and lashes
    r=np.random.default_rng(4)
    def rib(S,w,seg,face):
        V_=[];N_=[];U__=[];F_=[];base=[];tt=[];n0=0
        for st in S:
            P_=st[np.round(np.linspace(0,len(st)-1,seg+1)).astype(int)]; T_=np.gradient(P_,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9; sd=np.cross(T_,face); sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-9
            for j in range(seg+1):
                for e in (-1,1): V_.append(P_[j]+sd[j]*e*w*(1-.75*j/seg)/2); N_.append(np.array([0,-.9,.43])); U__.append((.5,.5)); base.append(st[1]); tt.append(j/seg)
            for j in range(seg): b=n0+2*j; F_+=[(b,b+1,b+3),(b,b+3,b+2)]
            n0+=2*(seg+1)
        return np.array(V_),np.array(N_),np.array(F_),np.array(base),np.array(tt)
    from scipy.spatial import cKDTree
    fk=np.arange(9409); kd=cKDTree(V[fk])
    for nm,S,w,seg in (('brow',g['brow'][r.choice(len(g['brow']),620,replace=False)],.00016,3),('lash',np.array(g['LASH']),.00020,4)):
        a,n,f,b,t=rib(S,w,seg,np.array([0,-1.,0.])); d,i=kd.query(b,k=3); wt=1/(d+2e-4); wt/=wt.sum(1,keepdims=True); mdx=np.stack([(out['md'][m][fk[i]]*wt[...,None]).sum(1) for m in range(len(dm))])
        if nm=='lash':
            for m,k in enumerate(dm):
                if 'Blink' in k: mdx[m]*=(1+.55*t)[:,None]
        out.update({nm+'V':a,nm+'N':n,nm+'F':f,nm+'M':mdx.astype(np.float32)})
    out.update(EYL=g['EYC'][1],EYR=g['EYC'][-1],er=g['EYR'],EZ=EZ,neckc=np.array([0,0,0]))
    np.savez(A+'head.npz',**out)
    # ------------- eye texture (planar from the front)
    N=1024; yy,xx=np.mgrid[0:N,0:N]; X=(xx+.5)/N*2-1; Y=1-(yy+.5)/N*2; er=g['EYR']; rho=np.hypot(X,Y)*er*1.02; th=np.arctan2(Y,X); r=np.random.default_rng(3); IR=eyes.IR*1.03; PUP=.0021
    def an(n,k): z=r.random(n); z=np.convolve(np.tile(z,3),np.ones(k)/k,'same')[n:2*n]; z=(z-z.mean())/z.std(); return np.interp((th+math.pi)/(2*math.pi)*n,np.arange(n),z,period=n)
    f=np.clip((rho-PUP)/(IR-PUP),0,1); fb=.55*an(260,2)+.35*an(520,1)*(.5+f)+.4*an(70,3); iris=np.array([.060,.022,.0085])*(1.05+.28*fb*(1-.5*f))[...,None]; iris=iris*(1+.45*np.exp(-((f-.18)/.14)**2))[...,None]; iris*=(1-.80*np.clip((f-.74)/.26,0,1)**1.3)[...,None]; iris*=(.55+.45*np.clip((-Y*er/IR+.9)/1.4,0,1))[...,None]*1.15
    sc=np.array([.60,.545,.50])*np.ones((N,N,1)); far=np.clip((rho-IR)/.0078,0,1)[...,None]; sc=sc*(1-far*np.array([.10,.26,.30])); ve=np.zeros((N,N),np.float32)
    for i in range(46):
        a=r.choice([0,math.pi])+r.normal()*.55; q=np.array([math.cos(a),math.sin(a)])*.98; d=-q/np.linalg.norm(q); pts=[q]
        for j in range(30): d=d+r.normal(size=2)*.22; d/=np.linalg.norm(d); q=q+d*.014; pts.append(q)
        p=np.array(pts); cv2.polylines(ve,[np.round(np.stack([(p[:,0]+1)/2*N,(1-p[:,1])/2*N],1)).astype(np.int32)],False,float(r.uniform(.2,.6)),1,cv2.LINE_AA)
    ve=cv2.GaussianBlur(ve,(0,0),.9)[...,None]; sc=sc*(1-ve*np.array([.18,.55,.55])); e=np.clip((rho-IR+.0005)/.0009,0,1)[...,None]; C=iris*(1-e)+sc*e; p=np.clip((rho-PUP+.0001)/.00022,0,1)[...,None]; C=C*p+.0015*(1-p); C[Y>.0]*=1
    cv2.imwrite(A+'eye_c.jpg',(np.clip(C,0,1)[...,::-1]**(1/2.2)*255).astype(np.uint8),[1,94])
main()
