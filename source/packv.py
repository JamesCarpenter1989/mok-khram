# packv.py village_lo | village | farm | room [webp quality] : renders in env/L and env/L/v -> work_scene/site/assets/<view>
import sys,glob,os,json,numpy as np,cv2,OpenEXR
sys.path.insert(0,'/home/claude/hm/env');from views import VIEWS
mode=sys.argv[1];Q=int(sys.argv[2]) if len(sys.argv)>2 else 86;D='/home/claude/hm/env/L/';L=D+'v/';QI=int(os.environ.get('QI','80'))
C={'village_lo':dict(v='village',out='village',lo=-46,hi=32,split=-41,tiles=[('losky','lomaskb'),('losky','lomaskb')],sun='losun_',lamp=['lolamp']),
   'village':dict(v='village',out='village',lo=-58,hi=62,mid=(-46,32),k=1/3,split=-41,tiles=[('shop_sky','shop_mask'),('yard_sky','yard_mask')],caps='cap',sun='sun_',lamp=['lampall','lampshop'],lampppd=20),
   'village_try':dict(v='village',out='village',lo=-58,hi=62,mid=(-46,32),k=1/3,split=-41,tiles=[('shop_sky','shop_mask'),('yard_sky','yard_mask')],caps='cap',sun='losun_',lamp=[]),
   'farm':dict(v='farm2',out='farm',lo=-58,hi=62,mid=(-32,34),k=.5,tiles=[('F','F')],caps='f',sun='F',lamp=[]),
   'room':dict(v='room2',out='room',lo=-62,hi=62,tiles=[('rm_sky','rm_mask')],sun='rmsun_',lamp=['rm_lamp'],lampppd=16)}[mode]
V=VIEWS[C['v']];LON=V['lon'];LO,HI=C['lo'],C['hi'];O=f"/home/claude/hm/work_scene/site/assets/{C['out']}/";os.makedirs(O,exist_ok=True)
for f in glob.glob(O+'*'):os.remove(f)
lum=lambda x:x@np.array([.3,.55,.15],np.float32)
def rd(f):
    c=OpenEXR.File(f).channels();return np.nan_to_num((c['RGBA'] if 'RGBA' in c else c['RGB']).pixels.astype(np.float32))
def blend(ims,xs,feather):
    o=48;x0=min(xs);x1=max(x+a.shape[1] for x,a in zip(xs,ims));A=np.zeros((ims[0].shape[0],x1-x0,ims[0].shape[2]),np.float32);K=np.zeros((1,x1-x0,1),np.float32);n=len(ims)
    for k,(a,x) in enumerate(zip(ims,xs)):
        r=np.ones(a.shape[1],np.float32)
        if k:r[:o]=np.linspace(.02,1,o) if feather else np.repeat([0,1],o//2)
        if k<n-1:r[-o:]=np.linspace(1,.02,o) if feather else np.repeat([1,0],o//2)
        A[:,x-x0:x-x0+a.shape[1]]+=a*r[None,:,None];K[:,x-x0:x-x0+a.shape[1]]+=r[None,:,None]
    return A/np.maximum(K,1e-6),x0
def strips(pre,feather=True):
    fs=sorted(glob.glob(L+pre+'_*.exr'),key=lambda f:int(f.rsplit('_',1)[1][:-4]));fs=[f for f in fs if f[len(L+pre)+1:-4].isdigit()];js=[json.load(open(f[:-4]+'.json')) for f in fs];ims=[rd(f) for f in fs]
    for a,j in zip(ims,js):assert abs(a.shape[1]-j['w'])<2,(pre,a.shape,j)
    A,x0=blend(ims,[j['x'] for j in js],feather);return A,x0,js[0]['ppd']
def patchin(A,f):
    if not os.path.exists(f):return A
    P=rd(f);h,w=A.shape[:2];x=round((24+60)/120*w);y=round((34+7)/66*h);ph,pw=P.shape[:2];ph=min(ph,h-y);pw=min(pw,w-x);k=max(6,w//140);m=np.ones((ph,pw),np.float32);r=np.linspace(0,1,k);m[:,:k]*=r;m[:,-k:]*=r[::-1];m[:k]*=r[:,None];m[-k:]*=r[::-1][:,None];A=A.copy();A[y:y+ph,x:x+pw]=A[y:y+ph,x:x+pw]*(1-m[...,None])+P[:ph,:pw]*m[...,None];return A
def get(kind,pre,feather=True): # whole-width middle band
    if pre!='F':return strips(pre,feather)
    if kind=='sky':ims=[rd(D+f'farm.sky_{i}.exr') for i in range(4)];xs=[0];[xs.append(xs[-1]+a.shape[1]-48) for a in ims[:-1]];A,_=blend(ims,xs,True);return patchin(A,D+'patch/sky.exr'),0,30
    if kind=='mask':return rd(D+'farm.mask.exr'),0,30
    return patchin(rd(D+f'farm.sun_{kind}.exr'),D+f'patch/sun_{kind}.exr'),0,12
mid=C.get('mid');k_=C.get('k');warp=None
if mid:cl,ch=(mid[0]-LO)*k_,(HI-mid[1])*k_;tot=cl+ch+mid[1]-mid[0];warp=[mid[0],mid[1],cl/tot,1-ch/tot]
def tall(A,u0,u1,ppd,top,bot,near=False): # squeeze the top and bottom pictures on to the middle one
    if not mid:return A
    w=A.shape[1];o=[]
    for T_,deg in((top,HI-mid[1]),(None,0),(bot,mid[0]-LO)):
        if T_ is None:o.append(A);continue
        W=T_.shape[1];a,b=u0*W,u1*W;mx=(a+(np.arange(w)+.5)*(b-a)/w-.5).astype(np.float32);n=round(deg*ppd*k_);sm_=T_ if near else cv2.resize(T_,(W,n),interpolation=cv2.INTER_AREA if n<T_.shape[0] else cv2.INTER_LINEAR)
        if near:mx=np.clip(np.round(mx),0,W-1).astype(int);my=np.clip(((np.arange(n)+.5)*T_.shape[0]/n).astype(int),0,T_.shape[0]-1);o.append(T_[my][:,mx])
        else:my=np.repeat(np.arange(n,dtype=np.float32)[:,None],w,1);o.append(cv2.remap(sm_,np.repeat(mx[None],n,0),my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
    return np.concatenate(o,0)
pre=C.get('caps');capS=[strips(f'{pre}{q}_sky')[0] for q in(('T','B') if pre=='cap' else ('t','b'))] if mid else [None,None];capM=[strips(f'{pre}{q}_mask',False)[0] for q in(('T','B') if pre=='cap' else ('t','b'))] if mid else [None,None]
sp=(C['split']+LON)/(2*LON) if 'split' in C else 2;spans=[(0,sp),(sp,1)] if sp<1 else [(0,1)];tiles=[];raws=[]
def load(i):
    (sk,mk),(a,b)=C['tiles'][i],spans[i];A,x0,ppd=get('sky',sk);K,m0,mp=get('mask',mk,False);assert mp==ppd,(mp,ppd);W=round(2*LON*ppd);l0=max(0,round(a*W)-6) if i else 0;l1=min(W,round(b*W)+6);A=A[:,l0-x0:l1-x0].copy();K=K[:,l0-m0:l1-m0,:3].copy();h=min(len(A),len(K));u0,u1=l0/W,l1/W;A=A[:h];K=K[:h]
    if mode=='village': # little clumps of leaves left hanging in the air, their twigs too thin to be drawn, are taken away
        so=((A[...,3]>.35)|(K[...,2]>.5)).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(cv2.dilate(so,np.ones((5,5),np.uint8)),connectivity=8);lf=np.bincount(lb.ravel(),weights=((K[...,1]>.5)&(so>0)).ravel(),minlength=n);al=np.bincount(lb.ravel(),weights=so.ravel(),minlength=n);bad=(st[:,4]<ppd*ppd*6)&(lf>al*.5);bad[0]=False;bad[np.argmax(st[1:,4])+1]=False;g=bad[lb];print('clumps',int(bad.sum()),'pixels',int(g.sum()));A[g]=0;K[g]=0
    return A,K,u0,u1,ppd
ENC=.25 if mode=='room' else .5 # dark rooms get finer steps in the shadows
sub=[];half=[]
for i in range(len(spans)):
    A,K,u0,u1,ppd=load(i);q=A[::3,::3];m=q[...,3]>.5;sub.append((q[...,:3][m]/q[...,3:][m]).max(1));half.append((cv2.resize(A,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),u0,u1));del A,K
smax=float(np.percentile(np.concatenate(sub),99.9))*1.15
def fill(x,a):
    m=(a>.5).astype(np.float32);b=cv2.GaussianBlur(x*m[...,None],(0,0),3);k=cv2.GaussianBlur(m,(0,0),3)[...,None];return np.where(a[...,None]>.5,x,b/np.maximum(k,1e-3))
last=None
for i in range(len(spans)):
    A,K_,u0,u1,ppd=load(i);r0=tall(A,u0,u1,ppd,*capS);K=tall(K_,u0,u1,ppd,*[None if c is None else c[...,:3] for c in capM],near=True);del A,K_
    l=np.clip(r0[...,3],0,1);u=np.where(l[...,None]>.02,r0[...,:3]/np.maximum(l[...,None],.02),0);del r0
    n='ab'[i];u=fill(u,l);im=np.concatenate([np.clip(u/smax,0,1)[...,::-1]**ENC,l[...,None]],2);del u;im=(im*255+.5).astype(np.uint8);cv2.imwrite(O+f'sky_{n}.webp',im,[64,Q]);last=im.shape[:2]+(ppd,);del im;solid=K[...,2]>.5;d=np.where(solid,np.clip(K[...,0],.3,399),400).astype(np.float32)
    leaf=(K[...,1]>.5)&solid
    if mode=='farm':h,w=d.shape;v_=1-(np.arange(h)+.5)/h;la=np.radians(np.where(v_<warp[2],LO+(warp[0]-LO)*v_/warp[2],np.where(v_>warp[3],warp[1]+(HI-warp[1])*(v_-warp[3])/(1-warp[3]),warp[0]+(warp[1]-warp[0])*(v_-warp[2])/(warp[3]-warp[2]))))[:,None];lo_=np.radians(np.linspace(-LON,LON,w))[None];X=V['pos'][0]+d*np.sin(lo_)*np.cos(la);Y=V['pos'][1]+d*np.cos(lo_)*np.cos(la);leaf&=~((X+.35)**2+(Y-.55)**2<.32**2)
    # far things need no fine steps: coarser numbers there pack much smaller
    q=np.log(d/.3)/np.log(400/.3)*65535;st=np.where(d<11,8,np.where(d<25,32,128));q=(np.round(q/st)*st).astype(np.uint32);q=np.minimum((q//2)*2,65400);q[~solid]=65535;z=np.zeros(d.shape+(3,),np.uint8);z[...,2]=q>>8;z[...,1]=q&255;z[...,0]=np.where(leaf,255,0);cv2.imwrite(O+f'depth_{n}.png',z,[16,9]);tiles.append(dict(u0=u0,u1=u1,sky=f'sky_{n}.webp',depth=f'depth_{n}.png'));print(n,last)
sp_=C['sun']
if sp_=='F':hrs=sorted(float(os.path.basename(f)[9:-4]) for f in glob.glob(D+'farm.sun_*.exr'))
else:hrs=sorted({float(os.path.basename(f)[len(sp_):].split('_')[0]) for f in glob.glob(L+sp_+'*.exr')})
R_=[];x=None
for h in hrs:
    a,_,ppd=get(f'{h}',sp_ if sp_=='F' else sp_+f'{h}');H,W=a.shape[:2]
    if x is None:
        base=np.zeros((H,W,4),np.float32)
        for a_,u0,u1 in half:s=round(u0*W);e=round(u1*W);base[:,s:e]=cv2.resize(a_,(e-s,H),interpolation=cv2.INTER_AREA)
        e0=.0004 if mode=='room' else .004;x=lum(base[...,:3])+e0
        if mid:xc=[None if c is None else c for c in capS]
    q=lum(a[...,:3])/x
    if mid:
        cs=[]
        for c,n in zip(capS,(('T','B') if pre=='cap' else ('t','b'))):s=strips(f'{pre}{n}sun_{h}')[0];cs.append(np.ascontiguousarray(lum(s[...,:3])/(lum(cv2.resize(c,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_AREA)[...,:3])+e0))[...,None])
        cs=[np.repeat(c,2,2) for c in cs];q=tall(np.repeat(q[...,None],2,2),0,1,ppd,*cs)[...,0]
    R_.append(q)
rmax=max(4,float(np.percentile(np.array(R_)[np.array(R_)>.05],99))) if mode=='room' else 6.0;packs=[];pr=[]
for i in range(0,len(R_),3):
    c=np.stack([np.sqrt(np.clip(R_[k]/rmax,0,1)) if k<len(R_) else np.zeros_like(R_[0]) for k in range(i,i+3)][::-1],2);im=(c*255+.5).astype(np.uint8);cv2.imwrite(O+f'sun{i//3}.webp',im,[64,80]);cv2.imwrite(O+f'p{i//3}.webp',cv2.resize(im,(720,round(720*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA),[64,92]);packs.append(f'sun{i//3}.webp');pr.append(f'p{i//3}.webp')
lm=0
if C['lamp']:
    A,x0,ppd=strips(C['lamp'][0]);A=A[...,:3];P=C.get('lampppd',ppd);full=(not mid)
    def rs(a,deg0,deg1,n,W):
        h=a.shape[0];d=HI-LO;return cv2.resize(a[round((HI-deg1)/d*h):round((HI-deg0)/d*h)],(W,n),interpolation=cv2.INTER_LINEAR)
    W=round(2*LON*P)
    if mid:
        m=rs(A,*mid,round((mid[1]-mid[0])*P),W)
        if len(C['lamp'])>1:
            B_,bx,bp=strips(C['lamp'][1]);w=round(B_.shape[1]*P/bp);b=cv2.resize(B_[...,:3],(w,m.shape[0]),interpolation=cv2.INTER_AREA);s=round(bx*P/bp);f=np.ones(w,np.float32);f[-40:]=np.linspace(1,0,40);m[:,s:s+w]=m[:,s:s+w]*(1-f[None,:,None])+b*f[None,:,None]
        A=np.concatenate([rs(A,mid[1],HI,round((HI-mid[1])*P*k_),W),m,rs(A,LO,mid[0],round((mid[0]-LO)*P*k_),W)],0)
    # kept as light, not as picture: the page multiplies it by the sharp picture, so lamplit wood and cloth keep their detail
    bq=lambda t,n:cv2.resize(t[...,:3],(W,n),interpolation=cv2.INTER_AREA if n<=t.shape[0] else cv2.INTER_LINEAR);le=.006
    if mid:nt=round((HI-mid[1])*P*k_);nb=round((mid[0]-LO)*P*k_);bs=np.concatenate([bq(capS[0],nt),bq(base,A.shape[0]-nt-nb),bq(capS[1],nb)],0)
    else:bs=bq(base,A.shape[0]);A=cv2.resize(A,(W,A.shape[0]))
    A=np.maximum(A,0)/(np.maximum(bs,0)+le);tone=.12 if mode=='village' else 0;A=A*(1-tone)+(A@np.array([.3,.6,.1],np.float32))[...,None]*tone
    lm=float(np.percentile(A,99.8));print('lamp light',np.percentile(A,[50,90,99,99.8,100]));cv2.imwrite(O+'lamp.webp',(np.sqrt(np.clip(A/lm,0,1))[...,::-1]*255+.5).astype(np.uint8),[64,88])
m=dict(gam=1/ENC,pos=V['pos'],head=V['head'],lon=LON,lo=LO,hi=HI,hours=hrs,smax=smax,rmax=rmax,lmax=lm,lamplight=(le if C['lamp'] else 0),packs=packs,probe=pr,w=round(2*LON*last[2]),h=last[0],split=sp,tiles=tiles,lamps=[[list(p),e,list(c)] for p,e,c,r in V['lamps']])
if warp:m['warp']=warp
# sharper pictures for the spots where he stands and talks: colour and distance only, lit by the same light layers
INS={'village':[('sit',['sit','cook'],-30,6),('shop',['shop'],-23,9),('rake',['rake'],-26,10),('chop',['chop'],-19,10)],'farm':[('farm',['farm'],-28,15)]}.get(mode,[])
vert=lambda b:(b-LO)/(HI-LO) if not warp else warp[2]*(b-LO)/(warp[0]-LO) if b<warp[0] else warp[2]+(warp[3]-warp[2])*(b-warp[0])/(warp[1]-warp[0])
def dep(K):
    solid=K[...,2]>.5;d=np.where(solid,np.clip(K[...,0],.3,399),400).astype(np.float32);leaf=(K[...,1]>.5)&solid;q=np.log(d/.3)/np.log(400/.3)*65535;st=np.where(d<11,8,np.where(d<25,32,128));q=(np.round(q/st)*st).astype(np.uint32);q=np.minimum((q//2)*2,65400);q[~solid]=65535;z=np.zeros(d.shape+(3,),np.uint8);z[...,2]=q>>8;z[...,1]=q&255;z[...,0]=np.where(leaf,255,0);return z
m['insets']=[]
for n,ts,b0,b1 in INS:
    if not glob.glob(L+f'in_{n}_sky_*.exr') or os.path.exists('/tmp/skip_'+n):continue
    try:A,x0,p=strips(f'in_{n}_sky')
    except Exception as e:print('inset',n,'not ready',e);continue
    K,m0,_=strips(f'in_{n}_mask',False);A=A[:,m0-x0:m0-x0+K.shape[1]];x0=m0;h=min(len(A),len(K));A=A[:h];w=A.shape[1];l=np.clip(A[...,3],0,1);u=np.where(l[...,None]>.02,A[...,:3]/np.maximum(l[...,None],.02),0);u=fill(u,l);im=(np.concatenate([np.sqrt(np.clip(u/smax,0,1))[...,::-1],l[...,None]],2)*255+.5).astype(np.uint8);cv2.imwrite(O+f'near_{n}.webp',im,[64,QI]);cv2.imwrite(O+f'near_{n}.png',dep(K[:h,:w,:3]),[16,9]);W_=2*LON*p
    m['insets'].append(dict(tasks=ts,ppd=p,u0=x0/W_,u1=(x0+w)/W_,v0=vert(b0),v1=vert(b0+h/p),sky=f'near_{n}.webp',depth=f'near_{n}.png'));print('inset',n,w,h,os.path.getsize(O+f'near_{n}.webp')//1024,'KB',os.path.getsize(O+f'near_{n}.png')//1024,'KB')
json.dump(m,open(O+'view.json','w'));print({k:m[k] for k in('smax','rmax','lmax','hours','split')},warp);os.system('ls -la '+O+' | awk \'{print $5,$9}\'; du -sh '+O)
