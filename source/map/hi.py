# the village map at phone sharpness (S x the mockup), day and night
import cv2,numpy as np,sys
S=1.5
src=open('comp.py').read();src=src[:src.index("D=scene();save(D,'k1')")]
def sub(a,b,n=1):
    global src
    assert src.count(a)>=1,a;src=src.replace(a,b)
sub("W,Hh=780,372","W,Hh=780,372;S=%r"%S)
# physical size, logical coordinates
i=src.index("def put(");head=src[:i];body=src[i:]
exec(head);LW,LH=780,372;W,Hh=int(780*S),int(372*S)
def put(D,s,cx,by,w):
    cx,by,w=cx*S,by*S,w*S;k=w/s.shape[1];s=cv2.resize(np.dstack([s[...,:3]*s[...,3:],s[...,3]]).astype(np.float32),(int(w),max(1,int(s.shape[0]*k))),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);s=np.clip(s,0,1);h,w=s.shape[:2];x,y=int(cx-w/2),int(by-h);x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(Hh,y+h);s=s[y0-y:y1-y,x0-x:x1-x];a=s[...,3:];D[y0:y1,x0:x1,:3]=D[y0:y1,x0:x1,:3]*(1-a)+s[...,:3];D[y0:y1,x0:x1,3:]=D[y0:y1,x0:x1,3:]*(1-a)+a
def noise(s,a=1):
    c=s*S;q=rng.random((int(Hh/c)+3,int(W/c)+3)).astype(np.float32);return (cv2.resize(q,(W,Hh),interpolation=cv2.INTER_CUBIC)-.5)*a
g=body[body.index("soil="):body.index("def shade(")].replace("x=np.arange(W);","x=np.arange(W)/S;").replace("yy=np.arange(Hh)[:,None]","yy=(np.arange(Hh)/S)[:,None]");exec(g)
exec(body[body.index("def shade("):body.index("def scene(")].replace("yy,xx=np.mgrid[0:Hh,0:W]","yy,xx=np.mgrid[0:Hh,0:W]/S"))
sc=body[body.index("def scene("):];sc=sc[:sc.index("return D")+8];exec(sc)
D=scene();PH=int(440*S);base=np.zeros((PH,W,4),np.float32);base[PH-Hh:]=D;base[-3:]=base[-4]
yy,xx=np.mgrid[0:PH,0:W].astype(np.float32);t=(xx-W/2)/(W/2);dy=(30*t*t-6)*S;b=cv2.remap(base,xx,yy-dy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);b=np.clip(b,0,1);b[-int(8*S):]=np.where(b[-int(8*S):,:,3:]>.9,b[-int(8*S):],b[-int(8*S)-1])
P2=int(60*S);Q=int(90*S);B=lambda a,q:cv2.GaussianBlur(np.pad(a,((P2,0),(Q,Q)),mode='edge'),(0,0),q*S)[P2:,Q:-Q];r=int(6*S);E=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
A=b[...,3];a=cv2.dilate(A,E);sh=np.clip(np.maximum(B(np.roll(a,-int(10*S),0),22)*.53,B(a,6)*.30),0,.9);shd=np.dstack([np.ones((PH,W,3),np.float32)*np.array([.05,.03,.02])*sh[...,None],sh]);r_=b+shd*(1-A[...,None])
from PIL import Image
al=np.clip(r_[...,3:],1e-4,1);day=np.clip(np.dstack([r_[...,:3]/al,r_[...,3]]),0,1)*255
n=day.copy();n[...,:3]=day[...,:3]@np.array([[.44,.05,.0],[.04,.47,.03],[.05,.10,.66]]).T
for(x,y,rx,ry,k) in((383,244,9,11,1),(652,308,64,28,.55),(285,268,60,22,.3)):
    gg=np.exp(-(((xx/S-x)/rx)**2+((yy/S-y-dy/S)/ry)**2)*1.2)[...,None]*k;n[...,:3]=np.clip(n[...,:3]+gg*np.array([255,190,95])*(.9 if k==1 else .55),0,255)
O='/home/claude/hm/live/site/ui/'
for m,f in((day,'map_day'),(n,'map_night')):Image.fromarray(m.clip(0,255).astype('uint8')).save(O+f+'.webp',quality=88,method=6)
c=Image.new('RGB',(W,PH*2),(152,128,108));m=Image.open(O+'map_day.webp');c.paste(m,(0,0),m);m=Image.open(O+'map_night.webp');c.paste(m,(0,PH),m);c.save('/tmp/hi.jpg',quality=90)
