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
rgb,al=A[...,:3],np.clip(A[...,3:],0,1);un=np.where(al>.02,rgb/np.maximum(al,.02),0);smax=float(np.percentile(un[al[...,0]>.5],99.9))*1.15
def fill(x,a): # push foreground colour a little into the sky so edges do not go dark
    m=(a[...,0]>.5).astype(np.float32);b=cv2.GaussianBlur(x*m[...,None],(0,0),3);k=cv2.GaussianBlur(m,(0,0),3)[...,None];return np.where(a>.5,x,b/np.maximum(k,1e-3))
un=fill(un,al);im=np.concatenate([np.sqrt(np.clip(un/smax,0,1))[...,::-1],al],2);cv2.imwrite(O+'sky.webp',(im*255+.5).astype(np.uint8),[64,88])
suns=sorted(glob.glob(L+v+'.sun_*.exr'),key=lambda f:float(f.split('sun_')[1][:-4]));hrs=[float(f.split('sun_')[1][:-4]) for f in suns];lum=lambda x:x@np.array([.3,.55,.15],np.float32);S0=None;R=[]
for f in suns:
    s=rd(f)
    if S0 is None:S0=lum(cv2.resize(A,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_AREA)[...,:3])
    R.append(lum(s[...,:3])/(S0+.004 if v!='room' else S0+.0004))
R=np.array(R);rmax=float(np.percentile(R[R>.05],99)) if v=='room' else 6.0;rmax=max(rmax,4);packs=[]
for i in range(0,len(R),3):
    c=[np.sqrt(np.clip(R[k]/rmax,0,1)) if k<len(R) else np.zeros_like(R[0]) for k in range(i,i+3)];cv2.imwrite(O+f'sun{i//3}.webp',(np.stack(c[::-1],2)*255+.5).astype(np.uint8),[64,86]);packs.append(f'sun{i//3}.webp')
lm=0
if os.path.exists(L+v+'.lamp.exr'):
    l=rd(L+v+'.lamp.exr')[...,:3];lm=float(np.percentile(l,99.7));cv2.imwrite(O+'lamp.webp',(np.sqrt(np.clip(l/lm,0,1))[...,::-1]*255+.5).astype(np.uint8),[64,90])
d=OpenEXR.File(L+v+'.depth.exr').channels()['RGBA'].pixels[...,0];d=np.clip(d,.3,400).astype(np.float64);q=np.round(np.log(d/.3)/np.log(400/.3)*65535).astype(np.uint32);z=np.zeros(d.shape+(3,),np.uint8);z[...,2]=q>>8;z[...,1]=q&255;cv2.imwrite(O+'depth.png',z,[16,9])
m=dict(pos=V['pos'],head=V['head'],lon=V['lon'],lo=V['lo'],hi=V['hi'],hours=hrs,smax=smax,rmax=rmax,lmax=lm,packs=packs,w=A.shape[1],h=A.shape[0],lamps=[[list(p),e,list(c)] for p,e,c,r in V['lamps']])
json.dump(m,open(O+'view.json','w'));print(v,A.shape,{k:m[k] for k in('hours','smax','rmax','lmax')},'ratio p99',float(np.percentile(R,99)));os.system(f'du -sh {O}')
