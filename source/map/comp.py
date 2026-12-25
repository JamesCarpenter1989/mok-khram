import cv2,numpy as np,re
from PIL import Image,ImageDraw,ImageFilter
rng=np.random.default_rng(3)
W,Hh=780,372
def noise0(h,w):return cv2.resize(rng.random((h//5+2,w//5+2)).astype(np.float32),(w,h))-.5
def load(n):
    a=np.asarray(Image.open(n+'.png').convert('RGBA')).astype(np.float32)/255;c=a[...,:3];lo=np.array([.27,.235,.22]) if n!='shop' else np.array([.25,.22,.21]);hi=np.array([.80,.745,.70]);c=np.clip((c-lo)/(hi-lo),0,1);g=c.mean(2,keepdims=True);c=np.clip(g+(c-g)*(.98 if n!='farm' else .92),0,1)**(.88 if n!='shop' else .95)
    return np.dstack([c,a[...,3]])
H=load('house')[55:470,112:722];SH=load('shop')[90:400,65:545] if False else load('shop');ys,xs=np.where(SH[...,3]>.2);SH=SH[ys.min():ys.max()+1,xs.min():xs.max()+1]
B=load('ban');ys,xs=np.where(B[...,3]>.2);B=B[ys.min():ys.max()+1,xs.min():xs.max()+1]
F=load('farm');P=[]
for x0,y0,x1,y1 in((272,368,354,457),(421,384,498,476),(2,310,80,400),(474,202,536,286),(78,330,144,416),(210,352,276,438)):
    q=F[y0:y1,x0:x1].copy();h,w=q.shape[:2];yy,xx=np.mgrid[0:h,0:w];r=((xx-w/2)/(w*.53))**2+((yy-h*.48)/(h*.55))**2;q[...,3]*=np.clip((1-r)*7+noise0(h,w)*1.6,0,1);P.append(q)
print('plants',len(P))

def put(D,s,cx,by,w):
    k=w/s.shape[1];s=cv2.resize(np.dstack([s[...,:3]*s[...,3:],s[...,3]]),(int(w),max(1,int(s.shape[0]*k))),interpolation=cv2.INTER_AREA);h,w=s.shape[:2];x,y=int(cx-w/2),int(by-h);x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(Hh,y+h);s=s[y0-y:y1-y,x0-x:x1-x];a=s[...,3:];D[y0:y1,x0:x1,:3]=D[y0:y1,x0:x1,:3]*(1-a)+s[...,:3];D[y0:y1,x0:x1,3:]=D[y0:y1,x0:x1,3:]*(1-a)+a
def noise(s,a=1):
    q=rng.random((Hh//s+3,W//s+3)).astype(np.float32);return (cv2.resize(q,(W,Hh),interpolation=cv2.INTER_CUBIC)-.5)*a
soil=np.array([.68,.47,.33]);road=np.array([.66,.61,.55]);grass=np.array([.36,.43,.22])
def ground():
    x=np.arange(W);top=176+8*np.sin(x/90+.6)+5*np.sin(x/37)+noise(6,5)[0];yy=np.arange(Hh)[:,None];a=np.clip((yy-top)/1.6,0,1).astype(np.float32)
    g=np.ones((Hh,W,3),np.float32)*soil;g*=1+noise(3,.16)[...,None]+noise(14,.18)[...,None]
    ed=np.clip(1-(yy-top)/16-noise(5,1.3),0,1)[...,None]*.75;g=g*(1-ed)+grass*(1+noise(3,.5)[...,None])*ed
    r0=300+9*np.sin(x/130);m=(np.clip((yy-r0+noise(12,7)+noise(4,2.5))/2,0,1))[...,None];g=g*(1-m)+road*(1+noise(3,.08)[...,None]+noise(20,.08)[...,None])*m
    return np.dstack([g*a[...,None],a]).astype(np.float32)
def shade(D,cx,cy,rx,ry,k=.42):
    yy,xx=np.mgrid[0:Hh,0:W];m=np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2)*1.3)*k;D[...,:3]*=1-m[...,None].astype(np.float32)
def scene():
    D=ground();
    T_=[(196,14,46,2,0,1.05),(199,58,38,4,1,.9),(203,112,52,0,0,1.0),(200,158,36,3,1,1.12),(213,86,42,5,0,.86),(219,20,60,1,1,.95),(224,146,58,2,1,1.0),(231,74,70,0,1,1.08),(240,192,44,5,0,.92),(248,8,56,4,0,1.04),(256,132,76,1,0,.97),(262,52,50,3,1,1.14),(277,92,42,2,0,.9),(281,18,66,0,0,1.0),(284,158,40,4,1,1.1)]
    for n_,(y,x,w_,p,f,l) in enumerate(T_):
        t=P[p].copy();h_,wd=t.shape[:2];ang=[-5,4,0,7,-3,2][n_%6];m_=cv2.getRotationMatrix2D((wd/2,h_*.95),ang,1);t=cv2.warpAffine(t,m_,(wd,h_));t=t[:,::-1] if f else t
        t=cv2.resize(t,(wd,int(h_*[.92,1.12,1.0,1.2,.86][n_%5])));c_=t[...,:3]*l*np.array([[1.05,1.,.9],[.94,1.,1.02],[1.12,1.03,.85]])[n_%3];t=np.dstack([np.clip(c_,0,1),t[...,3]]).astype(np.float32)
        shade(D,x+3,y-2,w_*.42,6,.45);put(D,t,x,y,w_)
    put(D,B,728,214,104);shade(D,384,262,170,22);put(D,H,372,284,330);shade(D,650,272,118,18);put(D,SH,646,290,224)
    return D
def save(D,n):
    a=np.clip(D[...,3:],1e-4,1);Image.fromarray((np.clip(np.dstack([D[...,:3]/a,D[...,3]]),0,1)*255).astype('uint8')).save(n+'.png')
D=scene();save(D,'k1')
# painted storybook: brush sized patches, edges kept
c=np.clip(D[...,:3]/np.clip(D[...,3:],1e-3,1),0,1);u=(np.where(D[...,3:]>.02,c,.6)*255).astype('uint8');big=cv2.resize(u,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
def oil(im,r,lv=14):
    g=(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(int)*lv//256);best=None;C=[];S=[]
    for l in range(lv):
        m=(g==l).astype(np.float32);C.append(cv2.boxFilter(m,-1,(2*r+1,2*r+1),normalize=False));S.append(cv2.boxFilter(im.astype(np.float32)*m[...,None],-1,(2*r+1,2*r+1),normalize=False))
    C=np.stack(C);S=np.stack(S);k=C.argmax(0);i,j=np.indices(k.shape);return S[k,i,j]/C[k,i,j][...,None]
o=oil(big,5)/255;hsv=cv2.cvtColor(o.astype(np.float32),cv2.COLOR_RGB2HSV);hsv[...,1]=np.clip(hsv[...,1]*1.08,0,1);hsv[...,2]=np.clip(hsv[...,2]*1.08+.02,0,1);o=cv2.resize(cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB),(W,Hh),interpolation=cv2.INTER_AREA);o*=1+(noise(2,.05)+noise(9,.06))[...,None];A=D[...,3:];save(np.dstack([np.clip(o,0,1)*A,A]),'k2')
# pen and watercolour on paper
gs=cv2.GaussianBlur(cv2.cvtColor(big,cv2.COLOR_RGB2GRAY),(0,0),1.1).astype(np.float32);d=gs-cv2.GaussianBlur(gs,(0,0),3.2);ink=np.clip((-d-5)/14,0,1);ae=cv2.resize(D[...,3],None,fx=2,fy=2);ink=np.maximum(ink,np.clip(np.abs(cv2.Laplacian(cv2.GaussianBlur(ae,(0,0),1.6),cv2.CV_32F))*9,0,1));ink=cv2.resize(ink,(W,Hh),interpolation=cv2.INTER_AREA)*(1+noise(4,.7))
paper=np.array([.97,.94,.87]);w=cv2.resize(cv2.edgePreservingFilter(big,flags=1,sigma_s=40,sigma_r=.45),(W,Hh)).astype(np.float32)/255;w=cv2.GaussianBlur(w,(0,0),1.5);w=np.clip(.5+w*.62,0,1)*np.clip(.9+w*.12,0,1);w=np.clip(w+(w-w.mean(2,keepdims=True))*.62,0,1);w*=1+(noise(18,.14)+noise(5,.06))[...,None]
yy=np.arange(Hh)[:,None];x=np.arange(W);tear=26+6*np.sin(x/61)+4*np.sin(x/23)+noise(4,6)[0]+noise(11,7)[0];pa=np.clip((yy-tear)/1.5,0,1).astype(np.float32);pap=paper*(1+noise(2,.035)[...,None]);R=pap*(1-A)+w*pap/paper.max()*A;R=R*(1-np.clip(ink,0,1)[...,None]*.82)+np.array([.2,.15,.13])*np.clip(ink,0,1)[...,None]*.82;save(np.dstack([np.clip(R,0,1)*pa[...,None],pa]),'k3')
c=Image.new('RGB',(W,Hh*3),(120,130,150))
for i in range(3):m=Image.open(f'k{i+1}.png');c.paste(m,(0,Hh*i),m)
c.save('/tmp/k.jpg',quality=93)
