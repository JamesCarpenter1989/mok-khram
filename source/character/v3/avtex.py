import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
import cv2,numpy as np,math
from scipy.spatial import cKDTree
A='/home/claude/hm/work_leng/build/avatar/'; SZ=2048
rng=np.random.default_rng(3)
def nz(sig,sh,aniso=1.):
    k=max(1,int(sig/2)); a=rng.normal(size=(sh[0]//k+3,sh[1]//k+3)).astype(np.float32); a=cv2.GaussianBlur(a,(0,0),sigmaX=max(.7,sig/k),sigmaY=max(.7,sig/k*aniso)); a=(a-a.mean())/a.std(); return cv2.resize(a,(sh[1],sh[0]),interpolation=cv2.INTER_CUBIC)
def srgb(l): l=np.clip(l,0,1); return np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-6)**(1/2.4)-.055)
def lin(*c): c=np.array(c,float)/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def save(nm,C,H,mpp,amp=1.):
    """H in metres, mpp metres per pixel"""
    gx=cv2.Sobel(H.astype(np.float32),cv2.CV_32F,1,0,ksize=3)/8/mpp*amp; gy=cv2.Sobel(H.astype(np.float32),cv2.CV_32F,0,1,ksize=3)/8/mpp*amp; n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    q=min(1.,(1024 if nm=='tshirt' else 2048)/max(C.shape[:2])); C=C.astype(np.float32); n=n.astype(np.float32)
    if q<1: sz=(int(C.shape[1]*q),int(C.shape[0]*q)); C=cv2.resize(C,sz,interpolation=cv2.INTER_AREA); n=cv2.resize(n,sz,interpolation=cv2.INTER_AREA)
    cv2.imwrite(A+nm+'_c.jpg',(srgb(C)[...,::-1]*255+rng.random(C.shape)*.9).clip(0,255).astype(np.uint8),[1,86]); cv2.imwrite(A+nm+'_n.jpg',((n[...,::-1]*.5+.5)*255).astype(np.uint8),[1,86])
class Pat:
    def __init__(s,nm):
        d=np.load(A+nm+'_sim.npz'); s.d=d; U=d['U']; s.lo=U.min(0)-.02; s.hi=U.max(0)+.02; s.W=s.hi-s.lo; s.vert=s.W[0]>s.W[1]; s.w=SZ if s.vert else SZ//2; s.h=int(round(s.w*s.W[1]/s.W[0])); s.mpp=s.W[0]/s.w; s.nm=nm
        yy,xx=np.mgrid[0:s.h,0:s.w]; s.x=xx*s.mpp+s.lo[0]; s.z=s.hi[1]-yy*s.mpp; s.T={k[3:]:d[k] for k in d.files if k.startswith('tag')}; s.zt=U[:,1].max(); s.S=d['mS']; s.Up=d['mU']
    def uv(s,P,k):
        if s.vert: return np.stack([(P[...,0]-s.lo[0])/s.W[0],((P[...,1]-s.lo[1])/s.W[1]+(1-k))/2],-1)
        return np.stack([((P[...,0]-s.lo[0])/s.W[0]+k)/2,(P[...,1]-s.lo[1])/s.W[1]],-1)
    def px(s,P): P=np.asarray(P,float); return np.stack([(P[:,0]-s.lo[0])/s.mpp,(s.hi[1]-P[:,1])/s.mpp],1)
    def dist(s,k,*tags):
        m=np.full((s.h,s.w),255,np.uint8)
        for t in tags:
            q=s.T.get('%d_%s'%(k,t)); 
            if q is None: continue
            p=s.px(q); j=np.where(np.linalg.norm(np.diff(p,axis=0),axis=1)>.05/s.mpp)[0]+1
            for a in np.split(p,j): cv2.polylines(m,[np.round(a).astype(np.int32)],False,0,1)
        return cv2.distanceTransform(m,cv2.DIST_L2,5)*s.mpp
    def line(s,P):
        m=np.full((s.h,s.w),255,np.uint8); cv2.polylines(m,[np.round(s.px(P)).astype(np.int32)],False,0,1); return cv2.distanceTransform(m,cv2.DIST_L2,5)*s.mpp
    def armhole(s,sg):
        t=np.linspace(0,1,14)[:,None]; a=s.S; b=s.Up+np.array([0,.035]); c=np.array([a[0]-.012,b[1]+.05]); return s.line(((1-t)**2*a+2*t*(1-t)*c+t*t*b)*[sg,1])
    def inside(s,P):
        m=np.zeros((s.h,s.w),np.uint8); cv2.fillPoly(m,[np.round(s.px(P)).astype(np.int32)],255); return cv2.distanceTransform(m,cv2.DIST_L2,5)*s.mpp
def seamline(H,C,d,at,w=.0011,dep=.0005,col=None,dash=None,s=None):
    e=np.exp(-((d-at)/w)**2); H-=e*dep
    if col is not None:
        dd=1. if dash is None else (np.sin((s.x*1.0+s.z*1.7)*2*math.pi/dash)>-.35); e=np.exp(-((d-at)/.0006)**2)*dd; C[:]=C*(1-e[...,None]*.85)+np.array(col)*e[...,None]*.85
    return H
def fin(s,parts,nm,scale=1.):
    ax=0 if s.vert else 1; C=np.concatenate([p[0] for p in parts],ax); H=np.concatenate([p[1] for p in parts],ax); save(nm,C,H,s.mpp); np.save(A+nm+'_ext.npy',np.r_[s.lo,s.hi]); print(nm,C.shape)
def tshirt():
    s=Pat('tshirt'); out=[]
    for k in (0,1):
        sh=(s.h,s.w); C=np.ones(sh+(3,))*lin(236,233,226); H=np.zeros(sh); dn=s.dist(k,'n'); b=1/(1+np.exp(np.clip((dn-.019)/.0006,-50,50))); ang=np.arctan2(s.x,s.zt+.02-s.z); H+=b*(.0009+.0003*np.sin(ang*150)); seamline(H,C,dn,.0205)
        for t,w in (('h_bot',.020),('h_sl',.018)): d=s.dist(k,t); H+=.0005/(1+np.exp(np.clip((d-w)/.0006,-50,50))); seamline(H,C,d,w-.0015,col=C.mean((0,1))*.9,dash=.0035,s=s); seamline(H,C,d,w-.005,col=C.mean((0,1))*.9,dash=.0035,s=s)
        for t in (('s_sh',),('s_side','s_un')): d=s.dist(k,*t); seamline(H,C,d,0,.0014,.0007)
        S=s.T['0_s_sh']; 
        for sg in (-1,1): d=s.armhole(sg); seamline(H,C,d,0,.0013,.0008); H+=.0004*np.exp(-((d-.004)/.003)**2)
        H+=.00030*nz(18,sh)+.00004*nz(5,sh)+.000012*nz(1.,sh); C*=(1+.012*nz(40,sh)+.012*nz(1.,sh))[...,None]; out.append((C,H))
    fin(s,out,'tshirt')
def jeans():
    s=Pat('jeans'); out=[]; or_=lin(196,138,70); U=s.d['U']; 
    for k in (0,1):
        sh=(s.h,s.w); base=lin(66,88,120); C=np.ones(sh+(3,))*base; H=np.zeros(sh); x,z,zt=s.x,s.z,s.zt; ax=np.abs(x)
        legx=np.interp(-z,[-(zt-.12),-(zt-.45),-(zt-.92)],[.115,.150,.190]); f=np.zeros(sh)
        f+= .55*np.exp(-((ax-legx+.01)/.045)**2)*np.clip((zt-.10-z)/.12,0,1)*np.clip((z-(zt-.80))/.25,0,1)*(1. if k==0 else .55); f+=.25*np.exp(-(((ax-legx)/.05)**2+((z-(zt-.52))/.07)**2))*(k==0)
        if k==1: f+=.35*np.exp(-(((ax-.10)/.07)**2+((z-(zt-.19))/.08)**2))
        if k==0:
            for i in range(6):   # whiskers at the hip crease
                z0=zt-.155-.022*i; d=np.abs((z-z0)-(ax-.05)*(.42-.12*i)); f+=.24*np.exp(-(d/.0045)**2)*np.exp(-((ax-.10)/.055)**2)*(1-.1*i)
        f*=.62*(1+.07*nz(60,sh)); 
        slub=nz(1.1,sh,14.)*.055+nz(.7,sh)*.09+nz(30,sh)*.03; tw=np.sin((x*1.15+z)*2*math.pi/.0023)*.07; 
        C=C*(1+slub+tw)[...,None]; C=C*(1-f[...,None])+ (lin(134,155,180)*(1+slub*.8+tw)[...,None])*f[...,None]; H+=.00013*tw/.07+.00005*nz(.8,sh)+.00009*nz(1.1,sh,14.)
        do,di,dl,dw=s.dist(k,'s_out'),s.dist(k,'s_in'),s.dist(k,'h_leg'),s.dist(k,'w')
        def edge(d,w,am): 
            e=np.exp(-(d/w)**2)*am*.42*(1+.35*nz(1.6,sh)*(1+.3*nz(9,sh))); C[:]=C*(1-np.clip(e,0,1)[...,None]*.5)+lin(165,185,208)*np.clip(e,0,1)[...,None]*.5
        for d in (do,di): seamline(H,C,d,0,.0014,.0009); H+=.0006*np.exp(-((d-.004)/.0035)**2); edge(d-.004,.0025,.8)
        for a in (.0025,.0085): seamline(H,C,di,a,.0008,.0003,or_,.0036,s)
        H+=.0010/(1+np.exp(np.clip((dl-.017)/.0006,-50,50))); seamline(H,C,dl,.0155,.0008,.0003,or_,.0036,s); edge(dl,.004,1.); edge(dl-.017,.002,.5)
        wb=1/(1+np.exp(np.clip((dw-.040)/.0006,-50,50))); H+=wb*.0014; 
        for a in (.0025,.0375): seamline(H,C,dw,a,.0008,.0003,or_,.0036,s)
        cdark=1-.18*wb[...,None]; C*=cdark
        cs=s.line([[0,zt],[0,zt-.27]]); seamline(H,C,cs,0,.0013,.0009); seamline(H,C,cs,.0035,.0008,.0003,or_,.0036,s)
        if k==0:
            J=[[ .036,zt-.04],[.036,zt-.145],[.030,zt-.165],[.012,zt-.182],[0,zt-.186]]; d=s.line(J); seamline(H,C,d,0,.0009,.0003,or_,.0036,s); d=s.line([[a-.006 if i<3 else a-.002,b+.004] for i,(a,b) in enumerate(J)]); seamline(H,C,d,0,.0009,.0003,or_,.0036,s)
            for sg in (-1,1):
                th=np.linspace(0,math.pi/2,20); P=np.stack([sg*(.105+.107*np.sin(th)),zt-.04-.105*(1-np.cos(th))],1); d=s.line(P); below=np.zeros(sh); H+=.0012*np.exp(-(d/.0018)**2)-.0008*np.exp(-((d-.003)/.002)**2)*0; 
                for a in (.003,.0085): seamline(H,C,np.abs(d),a,.0008,.0003,or_,.0036,s)
                edge(d,.0025,.8)
                for q in (P[0]+[sg*.004,-.004],P[-1]+[-sg*.006,.004]): r=np.hypot(x-q[0],z-q[1]); m=np.clip((.0042-r)/.0006,0,1)[...,None]; C=C*(1-m)+lin(168,112,70)*m; H+=.0012*m[...,0]
            # coin pocket inside his right pocket opening
            th=np.linspace(0,math.pi/2,40); fc=s.inside(np.r_[np.stack([-(.105+.107*np.sin(th)),zt-.04-.105*(1-np.cos(th))],1),[[-.240,zt-.145],[-.215,zt-.04]]]); c0=fc>0; H-=.0008*np.clip(fc/.0012,0,1); q=np.array([[-.140,zt-.056],[-.2,zt-.056],[-.215,zt-.14],[-.150,zt-.14]]); d=s.inside(q); H+=np.clip(d/.0012,0,1)*.0012*c0; st=np.where((d>0)&c0,d,1.)
            for a in (.0025,.0075): seamline(H,C,st,a,.0008,.0003,or_,.0036,s)
            C*=(1-.10*c0*(d<=0))[...,None]
            r=np.hypot(x-.0,z-(zt-.020)); m=np.clip((.0085-r)/.0007,0,1)[...,None]; C=C*(1-m)+lin(150,140,122)*m*(.8+.4*np.clip((r[...,None])/.0085,0,1)); H+=m[...,0]*.0025
        else:
            for sg in (-1,1):
                P=np.array([[sg*.036,zt-.090],[sg*.182,zt-.090],[sg*.177,zt-.225],[sg*.109,zt-.252],[sg*.042,zt-.225]]); d=s.inside(P); e=np.clip(d/.0016,0,1); H+=e*.0013
                for a in (.003,.0085): st=np.where(d>0,d,1.); seamline(H,C,st,a,.0008,.0003,or_,.0036,s)
                edge(np.where(d>0,d,1.),.0025,.9)
                yk=s.line([[sg*0,zt-.088-.0],[sg*.11,zt-.070],[sg*.225,zt-.050]]) ; seamline(H,C,yk,0,.0013,.0008); seamline(H,C,yk,.004,.0008,.0003,or_,.0036,s)
        for lx in ((-.125,-.06,.06,.125) if k==0 else (-.15,0,.15)):
            q=np.array([[lx-.0055,zt-.001],[lx+.0055,zt-.001],[lx+.0055,zt-.048],[lx-.0055,zt-.048]]); d=s.inside(q); H+=np.clip(d/.0014,0,1)*.0018; edge(np.where(d>0,d,1.),.0018,1.5); C*=(1+.16*(d>0))[...,None]; H+=0; seamline(H,C,np.where(d>0,d,1.),.0022,.0007,.0002,or_,.0036,s)
        H+=.00022*nz(12,sh); out.append((C,H))
    fin(s,out,'jeans')
def cloth_dark():
    s=Pat('jacket_hmong'); out=[]
    for k in (0,1):
        sh=(s.h,s.w); C=np.ones(sh+(3,))*lin(27,27,33); H=np.zeros(sh); C*=(1+.09*nz(.8,sh)+.05*nz(1.,sh,8.)+.05*nz(1.,sh,.15)+.05*nz(50,sh))[...,None]; H+=.00007*nz(.9,sh)
        for t in ('h_bot',): d=s.dist(k,t); H+=.0009/(1+np.exp(np.clip((d-.022)/.0006,-50,50))); seamline(H,C,d,.0205,.0009,.0004)
        for t in (('s_sh',),('s_side','s_un')): d=s.dist(k,*t); seamline(H,C,d,0,.0014,.0009); seamline(H,C,d,.005,.0008,.0003)
        for sg in (-1,1): d=s.armhole(sg); seamline(H,C,d,0,.0014,.0010); H+=.0004*np.exp(-((d-.004)/.003)**2)
        H+=.00030*nz(13,sh)+.00012*nz(5,sh); out.append((C,H))
    fin(s,out,'jacket_hmong')
def camofab(sh,mpp,seed=9):
    global rng; keep=rng; rng=np.random.default_rng(seed); u=1/mpp
    def bl(sig,an,ridge=0.): 
        a=nz(sig*u,sh,an)+.45*nz(sig*u*.42,sh,an)+.22*nz(sig*u*.18,sh); return a
    C=np.ones(sh+(3,))*lin(112,118,78); e=lambda a,t:np.clip((a-t)*u*.004+.5,0,1)
    for a,t,c in ((bl(.030,.55),.35,(76,86,54)),(bl(.026,.5),.62,(104,82,58)),(bl(.017,.38),1.12,(46,45,40)),(bl(.018,.5),1.45,(163,152,112))):
        m=np.clip((a-t)*14+.5,0,1)[...,None]; C=C*(1-m)+lin(*c)*m
    C=C*.86+lin(128,128,108)*.14; rng=keep; return C
def camo():
    s=Pat('jacket_camo'); out=[]
    for k in (0,1):
        sh=(s.h,s.w); C=camofab(sh,s.mpp,9+k); H=np.zeros(sh); C*=(1+.07*nz(.8,sh)+.05*nz(60,sh))[...,None]; H+=.00006*nz(.9,sh)+.00005*np.sin((s.x-s.z)*2*math.pi/.002)
        dk=np.array([.10,.11,.07])
        def fade(d,w,a): C[:]=C*(1+np.exp(-(d/w)**2)*a*(1+.4*nz(4,sh)))[...,None]
        for t,w in (('h_bot',.024),('h_sl',.02),('c',.030)): d=s.dist(k,t); H+=.0009/(1+np.exp(np.clip((d-w)/.0006,-50,50))); seamline(H,C,d,w-.0015,.0009,.0004,dk,.0034,s); fade(d,.003,.35)
        for t in (('s_sh',),('s_side','s_un')): d=s.dist(k,*t); seamline(H,C,d,0,.0014,.0009); seamline(H,C,d,.006,.0008,.0003,dk,.0034,s); fade(d-.003,.003,.2)
        for sg in (-1,1): d=s.armhole(sg); seamline(H,C,d,0,.0014,.0010); seamline(H,C,d,.006,.0008,.0003,dk,.0034,s)
        if k==0:
            for sg in (-1,1):
                for P,h_ in ((np.array([[sg*.080,s.zt-.205],[sg*.205,s.zt-.205],[sg*.205,s.zt-.335],[sg*.192,s.zt-.348],[sg*.093,s.zt-.348],[sg*.080,s.zt-.335]]),.0014),(np.array([[sg*.077,s.zt-.190],[sg*.208,s.zt-.190],[sg*.208,s.zt-.232],[sg*.1425,s.zt-.252],[sg*.077,s.zt-.232]]),.0016)):
                    d=s.inside(P); H+=np.clip(d/.0016,0,1)*h_; C[:]=C*(1-.35*np.exp(-((d-.0)/.0015)**2)*((d>0)|(cv2.dilate((d>0).astype(np.uint8),np.ones((5,5)))>0)))[...,None]; st=np.where(d>0,d,1.); seamline(H,C,st,.0045,.0008,.0003,dk,.0034,s); fade(np.where(d>0,d,1.),.0025,.35)
                r=np.hypot(s.x-sg*.1425,s.z-(s.zt-.238)); m=np.clip((.0058-r)/.0006,0,1)[...,None]; C[:]=C*(1-m)+lin(60,62,44)*m; H+=m[...,0]*.0018
        H+=.00040*nz(13,sh)+.00016*nz(5,sh); out.append((C,H))
    fin(s,out,'jacket_camo')
# ---------------- embroidery: a cross-stitch chart, 256 x 256 stitches, 8 px per stitch
PAL=dict(k=(24,23,28),r=(196,28,36),p=(226,44,122),o=(238,112,34),y=(244,190,48),g=(42,140,82),w=(240,236,224),b=(48,96,176),s=(120,190,226))
def chart():
    G=np.full((256,256),'k'); 
    def tile(w,h): return np.full((h,w),'k')
    yy=lambda w,h:np.mgrid[0:h,0:w]
    def diamond(T,cx,cy,r,cols):
        y,x=np.mgrid[0:T.shape[0],0:T.shape[1]]; d=np.abs(x-cx)+np.abs(y-cy)
        for i,c in enumerate(cols):
            if c!='.': T[(d<=r-i*2)&(d>r-(i+1)*2)]=c
    def star(T,cx,cy,c,c2):
        for a in range(-4,5):
            for q in ((cy+a,cx),(cy,cx+a),(cy+a,cx+a),(cy+a,cx-a)):
                if abs(a)<=3 or q[0]==cy or q[1]==cx: T[q[0]%T.shape[0],q[1]%T.shape[1]]=c
        T[cy,cx]=c2
    def spiral(T,cx,cy,c,flip=1,n=11):
        x,y=0,0; d=[(1,0),(0,1),(-1,0),(0,-1)]; L_=1; k=0; pts=[(0,0)]
        while max(abs(x),abs(y))<n//2:
            for _ in range(2):
                for _ in range(L_*2 if k else 2): x+=d[k%4][0]; y+=d[k%4][1]; pts.append((x,y))
                k+=1
            L_+=1
        for x,y in pts:
            if abs(x)<=n//2 and abs(y)<=n//2: T[(cy+y)%T.shape[0],(cx+flip*x)%T.shape[1]]=c
    # A: main panel, 48 wide, period 64
    A_=tile(48,64)
    for e,c in ((0,'r'),(1,'r'),(3,'y'),(5,'p'),(6,'p')): A_[:,e]=c; A_[:,47-e]=c
    for y in range(64):          # stepped mountains pointing inwards from both borders
        h_=5-abs((y//2)%10-5)
        for x in range(h_+1): 
            c='o' if (y//20)%2==0 else 'p'
            if y//2%10!=5 or True: A_[y,8+x]=c if x<h_ or h_==0 else 'y'; A_[y,39-x]=c if x<h_ or h_==0 else 'y'
    diamond(A_,23.5,16,13,['r','r','k','p','o','k','w']); star(A_,23,16,'y','r') if False else None
    diamond(A_,23.5,48,13,['p','p','k','r','y','k','g'])
    for cy in (32,0): spiral(A_,23,cy%64,'w' if cy else 's',1,9)
    for cy,c in ((32,'g'),(0,'b')):
        for sx in (15,32): A_[(cy+np.array([-1,0,0,0,1]))%64,np.array([sx,sx-1,sx,sx+1,sx])]=c
    # B: narrow band, 22 wide, period 32
    B_=tile(22,32)
    for e,c in ((0,'r'),(1,'r'),(3,'y')): B_[:,e]=c; B_[:,21-e]=c
    diamond(B_,10.5,8,7,['p','r','k','w']); diamond(B_,10.5,24,7,['o','r','k','s'])
    for cy,c in ((0,'g'),(16,'b')): B_[cy%32,9:13]=c; B_[(cy-1)%32,10:12]=c; B_[(cy+1)%32,10:12]=c
    G[:,0:48]=np.tile(A_,(4,1)); G[:,48:70]=np.tile(B_,(8,1))
    # C: sleeve stack (period 36 round the arm), row 0 = cuff
    w=180; row=0; C_=np.full((92,w),'k')
    def put(rows,fn):
        nonlocal row
        for i in range(rows):
            for x in range(w): C_[row+i,x]=fn(x%36,i)
        row+=rows
    put(3,lambda x,i:'s'); put(1,lambda x,i:'k'); put(2,lambda x,i:'r'); put(1,lambda x,i:'y')
    put(9,lambda x,i:('o' if (x//18)%2 else 'p') if (abs((x%18)-9)//2)+i//2<=4 else 'k'); put(1,lambda x,i:'y'); put(2,lambda x,i:'r'); put(2,lambda x,i:'k')
    T=np.full((25,36),'k'); diamond(T,8.5,12,11,['r','r','k','p','o','k']); diamond(T,26.5,12,11,['p','p','k','r','y','k']); spiral(T,8,12,'w',1,5); spiral(T,26,12,'s',-1,5)
    for x in (17,35): 
        for a,c in ((-2,'g'),(0,'y'),(2,'g')): T[12+a,x]=c
        T[2:5,x]='b'; T[20:23,x]='b'
    put(25,lambda x,i:T[i,x]); put(2,lambda x,i:'k'); put(2,lambda x,i:'r'); put(1,lambda x,i:'y'); put(3,lambda x,i:'p' if (x+i)%6<3 else 'k'); put(1,lambda x,i:'y'); put(2,lambda x,i:'r'); put(2,lambda x,i:'k')
    T2=np.full((15,36),'k'); 
    for q in range(4): cx=4+9*q; star(T2,cx,7,('o','p','r','y')[q],'w')
    put(15,lambda x,i:T2[i,x]); put(1,lambda x,i:'k'); put(1,lambda x,i:'y'); put(2,lambda x,i:'r'); put(9,lambda x,i:('p' if (x//12)%2 else 'o') if (abs((x%12)-6)//1)+i<=6 else 'k'); print('cuff rows',row)
    G[0:92,72:252]=C_; return G,row
def embroidery():
    G,row=chart(); n=8; N=256*n; col=np.zeros((256,256,3)); 
    for k,c in PAL.items(): col[G==k]=lin(*c)
    bg=(G=='k'); C=np.repeat(np.repeat(col,n,0),n,1); yy,xx=np.mgrid[0:N,0:N]; u=(xx%n+.5)/n-.5; v=(yy%n+.5)/n-.5
    var=np.repeat(np.repeat(1+.13*rng.normal(size=(256,256)),n,0),n,1); B=np.repeat(np.repeat(bg,n,0),n,1); d1=np.abs(u-v)/1.414; d2=np.abs(u+v)/1.414; t1=np.clip(1-(d1/.20)**2,0,1); t2=np.clip(1-(d2/.20)**2,0,1); top=np.where(t1>0,1.0*t1**.5+.35,.0); und=np.where(t2>0,.8*t2**.5,0); hh=np.maximum(top,und)
    st=np.sin((np.where(t1>0,u+v,u-v))*2*math.pi*2.6)*.10; sh=.42+.62*np.clip(hh,0,1.2)/1.2+st*(hh>0); sh=np.where(B,1.+.10*np.sin(xx*2*math.pi/3)*np.sin(yy*2*math.pi/3),sh*var); C=C*sh[...,None]; H=np.where(B,.00004*np.sin(xx*2*math.pi/3)*np.sin(yy*2*math.pi/3),.00045*hh+.00006*st)+.0
    C*=(1+.04*nz(30,(N,N)))[...,None]; save('embroidery',C,H,.0015/n,.8); cv2.imwrite('/tmp/w/emb.png',(srgb(C[:900,:])[...,::-1]*255).clip(0,255).astype(np.uint8)); np.save(A+'emb_rows.npy',row)
if __name__=='__main__':
    for f in sys.argv[1:]: globals()[f]()
