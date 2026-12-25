# surface pictures for the cooking props: CC0 photo textures (Poly Haven, ambientCG) worked over with soot, rust, char and weave
import numpy as np
from PIL import Image,ImageFilter
H='/home/claude/hm/';A=H+'npm2/aframe-enviropacks-0.10.0/package/asset/';O=H+'work_cook/build/t/'
rng=np.random.default_rng(5)
def load(p,w,h,rx=1,ry=1,rot=0):
    i=Image.open(p).convert('RGB')
    if rot:i=i.rotate(rot,expand=True)
    i=i.resize((max(1,int(w/rx)),max(1,int(h/ry))),Image.LANCZOS);a=np.asarray(i).astype(np.float32)/255;return np.tile(a,(int(np.ceil(ry))+1,int(np.ceil(rx))+1,1))[:h,:w]
def noise(w,h,fx,fy,oct=5,seed=0,per=True): # tileable in x
    r=np.random.default_rng(seed);s=np.zeros((h,w),np.float32);a=1;t=0
    for o in range(oct):
        nx,ny=max(1,int(fx*2**o)),max(1,int(fy*2**o));g=r.random((ny+3,nx)).astype(np.float32);x=np.arange(w)/w*nx;y=np.arange(h)/h*ny;i=x.astype(int);j=y.astype(int);u=x-i;v=y-j;u=u*u*(3-2*u);v=(v*v*(3-2*v))[:,None]
        s+=a*((g[j][:,i%nx]*(1-u)+g[j][:,(i+1)%nx]*u)*(1-v)+(g[j+1][:,i%nx]*(1-u)+g[j+1][:,(i+1)%nx]*u)*v);t+=a;a*=.5
    return s/t
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,t:a*(1-t[...,None])+np.asarray(b,np.float32)*t[...,None]
gray=lambda a:a@np.array([.3,.59,.11],np.float32)
def norm(h,s): # height to normal picture (OpenGL)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;dy[0]=dy[-1]=0;n=np.stack([-dx,dy,np.ones_like(h)],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)*.5+.5
def save(n,c,h=None,s=1,rough=None,metal=None,q=90):
    f=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8));f(c).save(O+n+'_c.jpg',quality=q)
    if h is not None:f(norm(h,s)).save(O+n+'_n.jpg',quality=92)
    if rough is not None:f(np.stack([np.ones_like(rough),rough,metal if metal is not None else np.zeros_like(rough)],-1)).save(O+n+'_r.jpg',quality=88)
def uv(w,h):return np.meshgrid((np.arange(w)+.5)/w,1-(np.arange(h)+.5)/h)

# --- galvanised bucket. u round it (opening at u=.5), v from foot to lip
w,h=2048,768;U,V=uv(w,h);m9=gray(load(A+'Metal009_2K-JPG/Metal009_2K_Color.jpg',w,h,2,1));rc=load(H+'tex2/rust_c.png',w,h,2,1);rg=load(H+'tex2/concf_c.png',w,h,2,1)
sp=noise(w,h,46,18,2,3);cells=noise(w,h,90,34,1,4);base=.40+.20*(sp-.5)+.16*(np.round(cells*5)/5-.5)+.35*(m9-m9.mean());c=np.stack([base*.97,base,base*1.03],-1)
st=noise(w,h,60,2,4,7);c*=(1-.35*sm(.5,.75,st))[...,None]                         # rain and wash streaks
rm=sm(.50,.66,noise(w,h,14,6,6,11)+.30*sm(.22,0,V)+.16*sm(.93,1,V)+.10*(st-.5)+.10*np.exp(-((V-.62)/.03)**2)+.10*np.exp(-((V-.80)/.03)**2));rust=rc*np.array([.62,.42,.30]);rust=rust*.6+np.array([.20,.085,.035])*.55;c=c*(1-rm[...,None]*.88)+rust*rm[...,None]*.88
du=np.abs(U-.5);so=sm(.38,.8,noise(w,h,9,4,5,21)*.55+.62*sm(.72,1.0,V)+.62*np.exp(-(du/.055)**2)*sm(.30,.45,V)*(1-.75*sm(.45,.85,V))) # smoke over the mouth and under the rim
c=mix(c,[.018,.016,.015],so*.93);mudm=sm(.17,0,V+.12*(noise(w,h,24,4,4,33)-.5));c=mix(c,[.21,.115,.06],mudm*.75)
hh=1.3*noise(w,h,9,4,3,41)+.05*m9+.10*rm*noise(w,h,120,40,3,5)
save('galv',c,hh*14,1,np.clip(.40+.42*rm+.5*so+.3*mudm+.18*(sp-.5),.2,1),np.clip(.92-.95*rm-.9*so-mudm,0,1))
# --- cement rim and fired clay. v from outside to inside, soot grows inward
w,h=1024,512;U,V=uv(w,h);p=load(H+'tex2/plaster_c.png',w,h,3,1);n=noise(w,h,12,5,5,51);c=p*np.array([.62,.58,.54])
so=sm(.28,.85,V*.95+.7*(n-.5)+.25*np.exp(-(np.abs(U-.5)/.09)**2));c=mix(c,[.022,.019,.018],so*.95);ash=sm(.60,.74,noise(w,h,30,14,4,53));c=mix(c,[.42,.40,.385],ash*.35)
cr=np.abs(noise(w,h,7,3,4,57)-.5);crk=sm(.012,.002,cr)*sm(.45,.6,noise(w,h,4,2,2,58));c*=(1-.75*crk)[...,None];save('cement',c,(gray(p)*1.2+n*.6-crk*.8)*5,1,.93+0*n)
p=load(H+'tex2/plaster_c.png',w,h,2,1);n=noise(w,h,10,5,5,61);c=p/p.mean()*np.array([.36,.17,.10])*(.8+.4*n)[...,None];so=sm(.35,.75,n+.18*(noise(w,h,30,12,4,62)-.5)+.04);c=mix(c,[.05,.036,.03],so*.75);save('clay',c,(gray(p)*1.2+n)*5,1,.92+0*n)
# --- aluminium rice pot: bright neck, fire-blackened belly. v from foot to lip
w,h=1536,768;U,V=uv(w,h);m9=gray(load(A+'Metal009_2K-JPG/Metal009_2K_Color.jpg',w,h,2,1));b=.60+.55*(m9-m9.mean())+.10*(noise(w,h,20,3,4,71)-.5);c=np.stack([b,b*.985,b*.955],-1)
n=noise(w,h,11,4,6,73);dr=noise(w,h,34,2,4,74);so=sm(.36,.60,.98-1.05*V+.55*(n-.5)+.07*(dr-.5));c=mix(c,[.30,.22,.14],sm(.12,.42,.98-1.05*V+.6*(n-.5))*.55);c=mix(c,[.015,.014,.014],so*.95)
dn=noise(w,h,7,3,3,75);save('alu',c,(dn*1.6+.05*m9+.06*so*noise(w,h,140,50,2,76))*12,1,np.clip(.30+.55*so+.18*(n-.5),.16,1),np.clip(.95-1.0*so,0,1))
c2=np.stack([b,b*.985,b*.955],-1)*.98;c2=mix(c2,[.24,.18,.12],sm(.55,.75,n)*.5);save('alu2',c2,(dn*1.2+.05*m9)*10,1,np.clip(.33+.3*sm(.5,.8,n),.16,1),.95+0*n)
# --- split bamboo weave, over two under two
def weave(name,w,h,nx,ny,dark,seed,warm=(1,1,1),stain=None,band=None):
    U,V=uv(w,h);ix=(U*nx).astype(int);iy=(V*ny).astype(int);fx=U*nx-ix;fy=V*ny-iy;over=((ix+iy)%4<2)
    r=np.random.default_rng(seed);kx=r.random(nx+1);ky=r.random(ny+1);tx=np.asarray(Image.open(H+'tex2/planks2_c.png').convert('L').resize((w,h))).astype(np.float32)/255;ty=np.asarray(Image.open(H+'tex2/planks2_c.png').convert('L').rotate(90,expand=True).resize((w,h))).astype(np.float32)/255
    ed=lambda f:sm(0,.12,f)*sm(1,.88,f);pv=lambda f:np.sqrt(np.clip(1-((f-.5)*1.7)**2,0,1))
    hv=pv(fx)*(.62+.38*np.where(over,1,0));hh=pv(fy)*(.62+.38*np.where(over,0,1));t=over;tone=np.where(t,kx[ix],ky[iy]);g=np.where(t,ty,tx);g=g/g.mean();fib=np.where(t,noise(w,h,nx*9,6,2,seed+1),noise(w,h,6,ny*9,2,seed+2))
    b=(.72+.42*tone)*(.55+.45*g)*(.82+.36*fib)*np.where(t,ed(fx),ed(fy))*.92+.03;c=np.stack([b*.56*warm[0],b*.385*warm[1],b*.185*warm[2]],-1)
    if band:
        for q,cc in band:
            m=((iy%ny==q)&~t).astype(np.float32);c=c*(1-m[...,None])+np.array(cc)*(b*1.2)[...,None]*m[...,None]
    c*=(1-dark*noise(w,h,6,3,4,seed+5))[...,None]
    if stain is not None:s=stain(U,V,noise(w,h,8,4,5,seed+6));c=mix(c,[.085,.045,.03],s)
    save(name,c,np.where(t,hv,hh)*6+.5*fib,.9,.62+.2*noise(w,h,20,20,2,seed+8))
weave('cone',1536,768,96,40,.35,81,stain=lambda U,V,n:sm(.62,.05,V+.5*(n-.5))*.80)
weave('box',1024,512,72,28,.25,91,warm=(1.05,1.0,.9),band=[(8,(.30,.07,.04)),(9,(.30,.07,.04)),(20,(.30,.07,.04))])
weave('fan',512,512,26,26,.3,101,warm=(1.05,1.02,.92),stain=lambda U,V,n:sm(.25,.0,V+.4*(n-.5))*.6)
# --- plain split bamboo, burnt at one end (v=0)
w,h=256,1024;U,V=uv(w,h);t=np.asarray(Image.open(H+'tex2/planks_c.png').convert('L').rotate(90,expand=True).resize((w,h))).astype(np.float32)/255;b=(.6+.4*t/t.mean())*(.8+.4*noise(w,h,40,3,3,111));c=np.stack([b*.50,b*.33,b*.15],-1);ch=sm(.24,.02,V+.12*(noise(w,h,6,8,4,112)-.5));c=mix(c,[.022,.017,.014],ch);save('bam',c,noise(w,h,40,3,3,111)*3+.5*t,1,.6+.3*ch)
# --- banana leaf, toasted. veins run across
w,h=1024,1024;U,V=uv(w,h);vein=.5+.5*np.sin((V*70+1.2*noise(w,h,3,3,3,120))*6.283);n=noise(w,h,5,5,6,121);n2=noise(w,h,18,18,5,122);b=(.72+.5*n)*(.86+.18*vein);g=np.stack([b*.30,b*.345,b*.11],-1)
g=mix(g,[.30,.215,.085],sm(.46,.66,n)*.8);g=mix(g,[.15,.085,.035],sm(.52,.66,n2)*.75);g=mix(g,[.012,.010,.009],sm(.56,.66,.6*n+.4*n2)*.96);save('leaf',g,vein*.7+n2*3+n*3,1.6,np.clip(.42+.4*sm(.5,.65,n2),0,1))
b=(.75+.45*n)*(.84+.2*vein);g=np.stack([b*.17,b*.33,b*.07],-1);g=mix(g,[.21,.19,.06],sm(.60,.75,n)*.6);save('fresh',g,vein*.8+n*2,1.4,.36+.2*n2)
# --- white enamel, blue lip (v=1), chipped
w,h=512,512;U,V=uv(w,h);n=noise(w,h,16,16,5,131);b=.80+.05*(n-.5);c=np.stack([b,b*.985,b*.94],-1);c=mix(c,[.015,.045,.20],sm(.905,.915,V));cp=sm(.795,.805,n+.13*sm(.90,1,V));c=mix(c,[.02,.016,.016],cp);save('enamel',c,-cp*2,1,.16+.6*cp)
# --- fired mortar, charcoal, log, sack, cloth
w,h=1024,512;r=load(A+'rock_05_2k_jpg/rock_05_diff_2k.jpg',w,h,2,1);U,V=uv(w,h);g=gray(r);c=np.stack([g*.60,g*.40,g*.29],-1)*(.75+.5*noise(w,h,4,14,4,141))[...,None];c=mix(c,[.10,.055,.035],sm(.35,.1,V)*.4);save('mortar',c,g*5+3*noise(w,h,3,30,2,142),1,.8+0*g)
w,h=1024,512;U,V=uv(w,h);b=load(H+'tex2/bark_c.png',w,h,2,1,90);g=gray(b);f=noise(w,h,50,5,4,151);k=.016+.030*f*g/g.mean();c=np.stack([k,k*.97,k*.96],-1);c=mix(c,[.30,.29,.28],sm(.64,.76,noise(w,h,20,10,5,152))*.35);save('char',c,g*4+f*7,1.2,.62+.3*f)
w,h=1024,512;b=load(H+'tex2/bark_c.png',w,h,2,1,90);save('bark',b*np.array([.95,.82,.7]),gray(b)*10,1,.95+0*gray(b))
w,h=512,512;U,V=uv(w,h);d=np.hypot(U-.5,V-.5)*2;a=np.arctan2(V-.5,U-.5);wv=noise(w,h,6,6,4,161);rg=noise(w,h,1,1,1,1)*0+np.interp((d*30+2.6*wv).ravel(),np.arange(60),np.random.default_rng(9).random(60)).reshape(d.shape);k=(.62+.2*rg+.25*(wv-.5));c=np.stack([k*.56,k*.37,k*.20],-1);c=mix(c,[.055,.035,.022],sm(.90,.97,d));ck=np.minimum(np.abs(((a+.35*wv)/6.283*5)%1-.5),1);c*=(1-.6*sm(.014,.004,ck)*sm(.1,.5,d))[...,None];kn=noise(w,h,60,60,2,163);c=mix(c,[.05,.04,.035],sm(.55,.75,noise(w,h,5,5,5,164))*.5);save('rings',c,rg*1.0+kn*.8,1,.88+0*d)
w,h=1024,1024;U,V=uv(w,h);ix=(U*150).astype(int);iy=(V*150).astype(int);fx=U*150-ix;fy=V*150-iy;ov=(ix+iy)%2;l=np.where(ov,np.sin(fx*np.pi),np.sin(fy*np.pi))**.5;tt=np.where(ov,rng.random(151)[ix],rng.random(151)[iy]);n=noise(w,h,6,6,6,171);b=.50*(.7+.3*l)*(.85+.2*tt)*(.82+.3*n);c=np.stack([b,b*.97,b*.88],-1);c=mix(c,[.030,.028,.027],sm(.42,.8,.75*sm(.62,1,V)+.45*n));c=mix(c,[.20,.11,.06],sm(.14,0,V+.1*(n-.5))*.7);save('sack',c,l*1.2+n*9,1,.78+0*n)
w,h=512,512;f=load(H+'tex2/linen_c.png',w,h,2,2);g=gray(f);n=noise(w,h,4,4,5,181);k=.62*g/g.mean()*(.8+.3*n);c=np.stack([k,k*.95,k*.85],-1);c=mix(c,[.10,.045,.07],sm(.55,.75,n)*.5);save('cloth',c,g*8+n*5,1,.95+0*n)
w,h=256,256;n=noise(w,h,20,20,4,191);k=.26+.24*n;c=np.stack([k,k*.96,k*.92],-1);c=mix(c,[.03,.028,.027],sm(.60,.68,noise(w,h,40,40,3,192)));save('ash',c,n*6+3*noise(w,h,60,60,2,193),1,.97+0*n)
