"""Grow hair, brows, lashes, stubble as real strands in REST space. Saves strands.npz"""
import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from himlib import *
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.spatial import cKDTree
rng=np.random.default_rng(11)
h=Him(SMILE)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
me=bpy.data.meshes.new('b'); me.from_pydata(h.P.tolist(),[],[list(map(int,f)) if len(set(f))==4 else list(dict.fromkeys(map(int,f))) for f in h.faces]); o=bpy.data.objects.new('b',me); sc.collection.objects.link(o)
md=o.modifiers.new('s','SUBSURF'); md.levels=2; dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg).to_mesh()
n=len(ev.vertices); SV=np.zeros(n*3); ev.vertices.foreach_get('co',SV); SV=SV.reshape(-1,3); ev.calc_loop_triangles(); T=np.zeros(len(ev.loop_triangles)*3,int); ev.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3)
T=T[(SV[T][:,:,2].min(1)>1.40)]
bvh=BVHTree.FromPolygons(SV.tolist(),T.tolist())
def nz(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def vnoise(P,scale,seed):
    """cheap smooth random vector field: sum of random sinusoids"""
    r=np.random.default_rng(seed); o=np.zeros_like(P)
    for i in range(6):
        k=r.normal(size=(3,3))*scale; ph=r.random(3)*6.28; o+=np.sin(P@k.T+ph)
    return o/2.5
eyeL=h.J['eye.L'][0]; EZ=eyeL[2]; O=np.array([0,-.035,EZ+.035])
# ---- skull radial map around O
NT,NP=180,360
th=np.linspace(0.001,math.pi*.86,NT); ph=np.linspace(-math.pi,math.pi,NP)
RM=np.zeros((NT,NP))
for i,t in enumerate(th):
    for j,p in enumerate(ph):
        d=Vector((math.sin(t)*math.sin(p),-math.sin(t)*math.cos(p),math.cos(t)))
        # outermost hit: cast inwards
        hit=bvh.ray_cast(Vector(O)+d*.3,-d,.3); RM[i,j]=(hit[0]-Vector(O)).length if hit[0] else .09
from scipy.ndimage import map_coordinates,gaussian_filter
RMs=gaussian_filter(RM,3,mode=('nearest','wrap'))
def sph(P):
    v=P-O; r=np.linalg.norm(v,axis=-1); t=np.arccos(np.clip(v[...,2]/r,-1,1)); p=np.arctan2(v[...,0],-v[...,1]); return r,t,p
def surf(t,p,M=RM): return map_coordinates(M,[np.interp(t,th,np.arange(NT)).ravel(),((p+math.pi)/(2*math.pi)*(NP-1)).ravel()],order=1,mode='nearest').reshape(np.shape(t))
top=SV[T].reshape(-1,3)[:,2].max(); print('eye z',EZ,'top',top)
# ---- hairline: minimum z of hair by |azimuth| (deg)
AZ=[0,20,38,50,60,70,79,86,100,112,125,150,180]; HZ=np.array([.067,.064,.057,.040,.018,-.004,-.022,-.002,-.010,-.034,-.046,-.056,-.060])+EZ
def hairline(p): return np.interp(np.abs(np.degrees(p)),AZ,HZ)
# scalp samples (area weighted)
tri=SV[T]; ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2
def sample(N,cent_ok):
    ok=cent_ok(tri.mean(1)); w=ar*ok; i=rng.choice(len(T),N,p=w/w.sum()); a=rng.random((N,2)); a=np.where(a.sum(1,keepdims=True)>1,1-a,a)
    t=tri[i]; P=t[:,0]+(t[:,1]-t[:,0])*a[:,:1]+(t[:,2]-t[:,0])*a[:,1:]; Nn=nz(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])); return P,Nn
def headmask(P):
    r,t,p=sph(P); hl=hairline(p); rs=surf(t,p); return (P[:,2]>hl-.004)&(r>rs-.004)
P,Nn=sample(60000,headmask)
Pb,Nb=sample(46000,lambda P:headmask(P)&(P[:,2]<EZ+.085)&(np.abs(np.degrees(sph(P)[2]))>42)); P=np.r_[P,Pb]; Nn=np.r_[Nn,Nb]  # the short sides are dense
r,t,p=sph(P); hl=hairline(p); jit=.004*vnoise(P,160,5)[:,0]+.003*rng.normal(size=len(P)); inside=(P[:,2]-hl+jit)/np.interp(np.abs(np.degrees(p)),[0,45,60],[.012,.018,.030])
keep=rng.random(len(P))<np.clip(inside,0,1)**1.0*.98+.0
# not on the ears
earn=np.abs(P[:,0])>np.interp(P[:,2],[EZ-.05,EZ+.03],[.079,.086]); keep&=~(earn&(np.abs(np.degrees(p))>60)&(np.abs(np.degrees(p))<115)&(P[:,2]<EZ+.012))
P=P[keep];Nn=Nn[keep];hl=hl[keep];N=len(P); r,t,p=sph(P); ap=np.abs(np.degrees(p)); print('hair roots',N)
WH=np.array([-.012,.048,top]); 
dz=P[:,2]-EZ
topm=np.clip((dz-.052-.014*np.clip((ap-40)/40,0,1))/.026,0,1) # 1 on the top panel, 0 on sides
topm=topm*topm*(3-2*topm)
backm=np.clip((ap-115)/45,0,1)
# length: long top, short tapered sides
edge=np.clip((P[:,2]-hl)/.030,0,1); Ls=.0045+.021*np.clip((dz+.03)/.08,0,1)*edge+.004*edge
Lt=.066+.012*np.clip(1-ap/60,0,1)*0
Lt=Lt-.022*backm-.030*np.clip((ap-42)/40,0,1)*np.clip((.112-dz)/.035,0,1)
front=np.clip(1-ap/65,0,1)*np.clip((.115-dz)/.05,0,1)
Lt=Lt*(1-.22*front)
L=Ls*(1-topm)+Lt*topm; 
# clumps
def clumps(P,k,seed): 
    r_=np.random.default_rng(seed); c=P[r_.choice(len(P),k,replace=False)]; d,i=cKDTree(c).query(P); return i,c
c1,C1=clumps(P,420,1); c2,C2=clumps(P,4200,2)
cl_len=1+.26*rng.normal(size=len(C1)).clip(-1.6,1.6); L=L*np.where(topm>.3,cl_len[c1],1+.1*(cl_len[c1]-1))*(1+.10*rng.normal(size=N)); L=np.maximum(L,.003)
STEPS=14
def flow(X,idx_top,seedshift=0):
    """tangential direction at point X"""
    v=X-WH; v[:,2]*=.4
    rad=nz(v)                                  # away from the whorl
    fwd=np.array([.42,-1,-.10])                # top hair combed forward and slightly to his left
    a=np.clip((.02-X[:,1])/.06,0,1)[:,None]    # further forward -> more combed
    d=nz(rad*(1-.6*a)+fwd*(.75*a))
    return d
def grow(P,Nn,L,topm,c_off,u,wild):
    N=len(P); X=P.copy(); pts=[X.copy()]; ds=(L/STEPS)[:,None]
    side=1-topm
    f=flow(P.copy(),None); sdir=nz(np.stack([np.sign(P[:,0])*.05,.35+.0*P[:,0],-1+0*P[:,0]],1))
    sdir=np.where((ap2:=np.abs(np.degrees(sph(P)[2])))[:,None]>140,np.array([[0,.05,-1.]]),sdir)
    nearw=np.clip(1-np.linalg.norm(P[:,:2]-WH[:2],axis=1)/.030,0,1)
    d=nz(Nn*(1.0*topm*(1-.6*nearw)+.16*side)[:,None]+(f*topm[:,None]+sdir*side[:,None])*.75+c_off*.62*topm[:,None])
    base_h=(.0015+u*(.0255*topm*(1-.45*np.clip((ap-55)/40,0,1)*np.clip((.115-dz)/.03,0,1))+.0062*side*np.clip((dz+.03)/.07,.12,1)))
    for k in range(STEPS):
        s=(k+1)/STEPS
        r,t,p=sph(X); n=nz(X-O)
        f=flow(X.copy(),None); f=nz(f*topm[:,None]+sdir*side[:,None]); f=nz(f-n*(f*n).sum(1,keepdims=True))
        g=np.array([[0,0,-1.]])*(.10+.30*s)*topm[:,None]
        d=nz(d*.72+f*.30+g+c_off*(.15+.14*s)*topm[:,None]+vnoise(X+c_off*.02,55,9)*.06*topm[:,None]+(wild+.12)[:,None]*vnoise(X,120,4)*.16)
        X=X+d*ds
        r,t,p=sph(X); rs=surf(t,p,RMs)
        hh=r-rs; hmin=base_h*np.minimum(1,s*3.2); # layer thickness: hairs pile on each other
        hmin=np.where(topm>.3,hmin*np.clip(1.25-.75*np.clip((hairline(p)+.004-X[:,2])/.03,0,1),.3,1.2),hmin)
        push=np.maximum(0,hmin-hh); X=X+nz(X-O)*push[:,None]
        # soft ceiling so nothing stands off like a helmet edge
        ce=base_h+.012*topm+.0035*side+wild*.012; over=np.maximum(0,hh-ce); X=X-nz(X-O)*(over*.5)[:,None]
        pts.append(X.copy())
    return np.stack(pts,1)
coff=nz(rng.normal(size=(len(C1),3)))*.95; u1=rng.random(len(C1))
wild=(rng.random(N)<.055)*rng.random(N)
u=np.clip(.55*u1[c1]+.45*rng.random(N),0,1); u=np.where(topm>.3,u,rng.random(N))
S=grow(P,Nn,L,topm,coff[c1]+.12*rng.normal(size=(N,3)),u,wild)
# clump guides: mean strand of each clump
s=np.linspace(0,1,STEPS+1)[None,:,None]
def clumpto(S,ci,k,amt,pw,m):
    G=np.zeros((k,)+S.shape[1:]); c=np.zeros(k); np.add.at(G,ci,S); np.add.at(c,ci,1); G/=np.maximum(c,1)[:,None,None]
    return S+(G[ci]-S)*(amt*m)[:,None,None]*s**pw
ca=.45+.5*rng.random(len(C1))
S=clumpto(S,c1,len(C1),ca[c1]*(1-wild),1.3,topm*.95+.1)
S=clumpto(S,c2,len(C2),.55*(1-wild),1.0,topm*.8+.2)
# fine individual frizz
S+=rng.normal(size=(N,1,3))*.0012*s**1.5*(topm[:,None,None]*.8+.25)
hair=S; hr=np.full(N,.000048)*(1+.18*rng.normal(size=N)).clip(.6,1.5)
# ---- brows
def brow(which='eyebrows_eyebrow012'):
    px,V=h.proxy('proxies/%s.pack'%which); from PIL import Image
    al=np.asarray(Image.open(A+'textures/%s.png'%which).convert('RGBA'))[:,:,3]/255.; H,Wd=al.shape
    F=px[1]['faceVerts'].reshape(-1,4); U=px[1]['uvs'].reshape(-1,2)[px[1]['faceUVs']].reshape(-1,4,2)
    out=[]
    for sg in (1,-1):
        sel=[i for i in range(len(F)) if V[F[i]].mean(0)[0]*sg>0]; pts=[]
        while len(pts)<840:
            i=sel[rng.integers(len(sel))]; a,b=rng.random(2); w=np.array([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b]); uv=w@U[i]; q=al[min(H-1,int((1-uv[1])*H)),min(Wd-1,int(uv[0]*Wd))]
            if q>rng.random()*.9+.1: pts.append(w@V[F[i]])
        pts=np.array(pts); x=np.abs(pts[:,0]); lo,hi=np.percentile(x,[1,99]); f=np.clip((x-lo)/(hi-lo),0,1)
        mid=np.poly1d(np.polyfit(f,pts[:,2],3)); e=pts[:,2]-mid(f)
        ang=np.radians(np.interp(f,[0,.12,.35,.7,1],[82,58,30,8,-14]))-e*70*np.clip(1-f*.6,0,1)
        for q,an,ff in zip(pts,ang,f):
            loc,nn,_,_=bvh.find_nearest(Vector(q)); loc=np.array(loc);nn=np.array(nn); an+=rng.normal()*.17
            dd=np.array([sg*math.cos(an),0,math.sin(an)]); dd=nz(dd-nn*(dd@nn)); l=(.0085-.003*ff)*(.75+.4*rng.random())
            st=[loc-nn*.0003]; dcur=nz(dd+nn*.38)
            for k in range(6): st.append(st[-1]+dcur*l/6); dcur=nz(dcur-nn*.085+dd*.02+np.array([0,0,-.02]))
            out.append(st)
    return np.array(out)
B=brow()
# ---- lids: silhouette of the eye opening
def lids(sg):
    cx=abs(eyeL[0]); c=np.array([sg*cx,eyeL[1],EZ]); up=[];dn=[]; r=.0150
    for x in np.linspace(-.021,.021,85):
        col=[]
        for z in np.linspace(-.014,.014,140):
            # hit skin before the eyeball?
            org=Vector((c[0]+x,-.30,c[2]+z)); hit=bvh.ray_cast(org,Vector((0,1,0)),.5)
            d2=EYR**2-(x-(EYC[sg][0]-c[0]))**2-(c[2]+z-EYC[sg][2])**2
            if d2<=0: col.append(0); continue
            ye=EYC[sg][1]-math.sqrt(d2); col.append(1 if (hit[0] is None or hit[0][1]>ye) else 0)
        col=np.array(col); zz=np.linspace(-.014,.014,140)
        if col.sum()>=3:
            i=np.where(col)[0]; up.append((c[0]+x,c[2]+zz[i.max()])); dn.append((c[0]+x,c[2]+zz[i.min()]))
    return np.array(up),np.array(dn)
import eyes
px,evv=h.proxy('proxies/eyes_high-poly.pack'); EYC={}
for sg in (1,-1):
    E=evv[evv[:,0]*sg>0]; EYC[sg],EYR=eyes.fit_sphere(E[E[:,1]>np.percentile(E[:,1],35)])
print('eye r',EYR,EYC); LASH=[];LID={}
for sg in (1,-1):
    u_,d_=lids(sg); print('lid',sg,u_[:,0].min(),u_[:,0].max(),'open mm',1000*(u_[:,1]-d_[:,1]).max()); LID[sg]=(u_,d_)
    for arr,cnt,ln,upv in ((u_,170,.0074,1),(d_,70,.0040,-1)):
        x0,x1=arr[:,0].min(),arr[:,0].max(); pz=np.poly1d(np.polyfit(arr[:,0]-x0,arr[:,1],5))
        for _ in range(cnt):
            f=rng.random(); 
            inn=f if sg==1 else 1-f # 0 inner ->1 outer
            if inn<.10+.05*rng.random(): continue
            x=x0+f*(x1-x0); z=pz(x-x0)+upv*(.0004+.0006*rng.random())
            hit=bvh.ray_cast(Vector((x,-.3,z)),Vector((0,1,0)),.5)
            if hit[0] is None: continue
            b=np.array(hit[0]); fan=(inn-.45)*sg*1.1+rng.normal()*.12
            d=nz(np.array([fan,-1,(-.30 if upv>0 else -.55)+rng.normal()*.10])); l=ln*(.65+.45*rng.random())*(.65+.5*inn)
            st=[b+np.array([0,.0006,0])]
            for k in range(7): st.append(st[-1]+d*l/7); d=nz(d+np.array([0,0,(.17 if upv>0 else .03)]))
            LASH.append(st)
LASH=np.array(LASH)
# ---- barely-there moustache / chin fuzz + face peach fuzz
def fuzz(N,ok,ln,dirf):
    P,Nn=sample(N,ok); out=[]
    d=nz(dirf(P)); d=nz(d-Nn*(d*Nn).sum(1,keepdims=True)); l=ln*(.5+rng.random(N)); st=[P]; dc=nz(d+Nn*.5+.25*rng.normal(size=P.shape))
    for k in range(3): st.append(st[-1]+dc*l[:,None]/3); dc=nz(dc-Nn*.15)
    return np.stack(st,1)
lipz=EZ-.0665
nosez=EZ-.045
np.savez('/home/claude/hm/char/strands.npz',hair=hair,hr=hr,brow=B,lash=LASH,lidu=LID[1][0],lidd=LID[1][1],lidu_r=LID[-1][0],lidd_r=LID[-1][1],EYR=EYR,EYL=EYC[1],EYRc=EYC[-1],SV=SV,T=T,EZ=EZ)
