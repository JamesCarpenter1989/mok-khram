# pack2.py view -> site/assets/<view>/ layers for the live shader
import sys,glob,os,json,numpy as np,cv2,OpenEXR
sys.path.insert(0,'/home/claude/hm/env');from views import VIEWS
v=sys.argv[1];L='/home/claude/hm/env/L/';O=f'/home/claude/hm/live/site/assets/{v}/';os.makedirs(O,exist_ok=True);V=VIEWS[v]
rd=lambda f:np.nan_to_num(OpenEXR.File(f).channels()['RGBA'].pixels.astype(np.float32))
st=[rd(f) for f in sorted(glob.glob(L+v+'.sky_*.exr'))];n=len(st)
if n==0:raise SystemExit('no sky')
if n>1:
    h=st[0].shape[0];ov=48;W=sum(s.shape[1] for s in st)-ov*(n-1);A=np.zeros((h,W,4),np.float32);K=np.zeros((1,W,1),np.float32);x=0
    for i,s in enumerate(st):
        w=s.shape[1];r=np.ones(w,np.float32)
        if i:r[:ov]=np.linspace(.02,1,ov)
        if i<n-1:r[-ov:]=np.linspace(1,.02,ov)
        A[:,x:x+w]+=s*r[None,:,None];K[:,x:x+w]+=r[None,:,None];x+=w-ov
    A/=K
else:A=st[0]
def paste(D,f): # drop a re-rendered patch in with a soft edge (lon 24..59, lat -31.5..-7)
    if v!='farm' or not os.path.exists(f):return D
    P=rd(f);h,w=D.shape[:2];x=round((24+V['lon'])/(2*V['lon'])*w);y=round((V['hi']+7)/(V['hi']-V['lo'])*h);ph,pw=P.shape[:2];ph=min(ph,h-y);pw=min(pw,w-x);k=max(6,w//140);m=np.ones((ph,pw),np.float32);r=np.linspace(0,1,k)
    m[:,:k]*=r;m[:,-k:]*=r[::-1];m[:k]*=r[:,None];m[-k:]*=r[::-1][:,None];D=D.copy();D[y:y+ph,x:x+pw]=D[y:y+ph,x:x+pw]*(1-m[...,None])+P[:ph,:pw]*m[...,None];return D
A=paste(A,L+'patch/sky.exr')
rgb,al=A[...,:3],np.clip(A[...,3:],0,1);un=np.where(al>.02,rgb/np.maximum(al,.02),0);smax=float(np.percentile(un[al[...,0]>.5],99.9))*1.15
def fill(x,a): # push foreground colour a little into the sky so edges do not go dark
    m=(a[...,0]>.5).astype(np.float32);b=cv2.GaussianBlur(x*m[...,None],(0,0),3);k=cv2.GaussianBlur(m,(0,0),3)[...,None];return np.where(a>.5,x,b/np.maximum(k,1e-3))
un=fill(un,al);im=np.concatenate([np.sqrt(np.clip(un/smax,0,1))[...,::-1],al],2);cv2.imwrite(O+'sky.webp',(im*255+.5).astype(np.uint8),[64,88])
suns=sorted(glob.glob(L+v+'.sun_*.exr'),key=lambda f:float(f.split('sun_')[1][:-4]));hrs=[float(f.split('sun_')[1][:-4]) for f in suns];lum=lambda x:x@np.array([.3,.55,.15],np.float32);S0=None;R=[]
for f in suns:
    s=paste(rd(f),L+'patch/'+os.path.basename(f).split('.',1)[1])
    if S0 is None:S0=lum(cv2.resize(A,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_AREA)[...,:3])
    R.append(lum(s[...,:3])/(S0+.004 if v!='room' else S0+.0004))
R=np.array(R);rmax=float(np.percentile(R[R>.05],99)) if v=='room' else 6.0;rmax=max(rmax,4);packs=[]
for i in range(0,len(R),3):
    c=[np.sqrt(np.clip(R[k]/rmax,0,1)) if k<len(R) else np.zeros_like(R[0]) for k in range(i,i+3)];cv2.imwrite(O+f'sun{i//3}.webp',(np.stack(c[::-1],2)*255+.5).astype(np.uint8),[64,86]);packs.append(f'sun{i//3}.webp')
lm=0
if os.path.exists(L+v+'.lamp.exr'):
    l=rd(L+v+'.lamp.exr')[...,:3];lm=float(np.percentile(l,99.7));cv2.imwrite(O+'lamp.webp',(np.sqrt(np.clip(l/lm,0,1))[...,::-1]*255+.5).astype(np.uint8),[64,90])
K=rd(L+v+'.mask.exr') if 'RGBA' in OpenEXR.File(L+v+'.mask.exr').channels() else np.nan_to_num(OpenEXR.File(L+v+'.mask.exr').channels()['RGB'].pixels.astype(np.float32))
d=np.where(K[...,2]<.5,400,np.clip(K[...,0],.3,400)).astype(np.float64);q=np.round(np.log(d/.3)/np.log(400/.3)*65535).astype(np.uint32);leaf=(K[...,1]>.5)&(K[...,2]>.5)
if v=='farm': # the picked cherries in the basket do not blow about
    h,w=d.shape;lo_=np.radians(np.linspace(-V['lon'],V['lon'],w))[None];la=np.radians(np.linspace(V['hi'],V['lo'],h))[:,None];X=V['pos'][0]+d*np.sin(lo_)*np.cos(la);Y=V['pos'][1]+d*np.cos(lo_)*np.cos(la);leaf&=~((X+.35)**2+(Y-.55)**2<.32**2)
z=np.zeros(d.shape+(3,),np.uint8);z[...,2]=q>>8;z[...,1]=q&255;z[...,0]=np.where(leaf,255,np.where(K[...,2]>.5,0,128));cv2.imwrite(O+'depth.png',z,[16,9])
m=dict(pos=V['pos'],head=V['head'],lon=V['lon'],lo=V['lo'],hi=V['hi'],hours=hrs,smax=smax,rmax=rmax,lmax=lm,packs=packs,w=A.shape[1],h=A.shape[0],lamps=[[list(p),e,list(c)] for p,e,c,r in V['lamps']])
json.dump(m,open(O+'view.json','w'));print(v,A.shape,{k:m[k] for k in('hours','smax','rmax','lmax')},'ratio p99',float(np.percentile(R,99)));os.system(f'du -sh {O}')
