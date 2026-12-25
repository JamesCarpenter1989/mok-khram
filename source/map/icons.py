import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
exec(open('comp.py').read().split("print('plants'")[0])
def im(a):return Image.fromarray((np.clip(a,0,1)*255).astype('uint8'),'RGBA')
house=im(H);house.save('house_cut.png');Z=1024
def sky(top,bot,h=.72):
    y=np.linspace(0,1,Z)[:,None,None]**1.1;return np.repeat(np.array(top)*(1-y)+np.array(bot)*y,Z,1)
def ground(b,c1,c2,y0=700,curve=70):
    x=np.arange(Z);t=(x-Z/2)/(Z/2);top=y0+curve*t*t;yy=np.arange(Z)[:,None];a=np.clip((yy-top)/2,0,1)[...,None];n=cv2.resize(rng.random((90,90)).astype(np.float32),(Z,Z),interpolation=cv2.INTER_CUBIC)[...,None]*.16+.92;b=b*(1-a)+np.array(c1)*n*a
    t2=y0+165+curve*1.2*t*t;a=np.clip((yy-t2)/2,0,1)[...,None];return b*(1-a)+np.array(c2)*n*a
def comp(bg,hs,w,cx,by,sh=.5):
    B_=Image.fromarray((np.clip(bg,0,1)*255).astype('uint8')).convert('RGBA');k=w/hs.width;s=hs.resize((w,int(hs.height*k)),3);x,y=int(cx-w/2),int(by-s.height);S=Image.new('RGBA',(Z,Z));S.paste((30,18,12,255),(x,y+14),s.split()[3]);S=S.filter(ImageFilter.GaussianBlur(26));al=np.asarray(S).copy();al[...,3]=(al[...,3]*sh).astype('uint8');B_.alpha_composite(Image.fromarray(al));B_.alpha_composite(s,(max(0,x),y)) if x>=0 else B_.alpha_composite(s.crop((-x,0,s.width,s.height)),(0,y));return B_
def pin(d,cx,by,s,body='#fff6e6',dot='#cf7a5c'):
    S=4;L=Image.new('RGBA',(Z*2,Z*2));q=ImageDraw.Draw(L);r=14*s*2;x,y=cx*2,by*2;c=y-25*s*2;q.ellipse((x-r,c-r,x+r,c+r),fill=body);q.polygon([(x-r*.93,c+r*.38),(x,y),(x+r*.93,c+r*.38)],fill=body);q.ellipse((x-6*s*2,c-6*s*2,x+6*s*2,c+6*s*2),fill=dot);L=L.resize((Z,Z),3);sh=Image.new('RGBA',(Z,Z));sh.paste((40,20,10,255),(0,10),L.split()[3]);sh=sh.filter(ImageFilter.GaussianBlur(20));a=np.asarray(sh).copy();a[...,3]=(a[...,3]*.45).astype('uint8');d.alpha_composite(Image.fromarray(a));d.alpha_composite(L);return d
bg=ground(sky((.90,.66,.64),(.98,.86,.76)),(.68,.47,.33),(.66,.61,.55));A1=comp(bg,house,900,520,850);A1.convert('RGB').save('ic1.png')
nb=ground(sky((.07,.12,.29),(.20,.27,.47)),(.27,.20,.24),(.30,.29,.42));st=np.random.default_rng(8)
for _ in range(46):
    x,y=int(st.random()*Z),int(st.random()*430);r=st.choice([2,3,4]);cv2.circle(nb,(x,y),int(r),(.93,.92,.85),-1,cv2.LINE_AA)
hn=np.asarray(house).astype(np.float32);hn[...,:3]=hn[...,:3]@np.array([[.50,.05,.0],[.04,.53,.03],[.05,.10,.74]]).T
h_,w_=hn.shape[:2];yy,xx=np.mgrid[0:h_,0:w_]
wx,wy=w_*.527,h_*.505
g=np.exp(-(((xx-wx)/20)**2+((yy-wy)/24)**2)*1.1)[...,None];hn[...,:3]+=g*np.array([255,185,80]);g=np.exp(-(((xx-wx)/110)**2+((yy-wy)/90)**2)*1.3)[...,None];hn[...,:3]+=g*np.array([120,70,20])*.8
A2=comp(nb,Image.fromarray(hn.clip(0,255).astype('uint8'),'RGBA'),900,520,850);A2.convert('RGB').save('ic2.png')
A3=Image.fromarray((np.clip(ground(sky((.90,.66,.64),(.98,.86,.76)),(.68,.47,.33),(.66,.61,.55),760),0,1)*255).astype('uint8')).convert('RGBA');A3=comp(np.asarray(A3.convert('RGB'))/255.,house,820,512,890);A3=pin(A3,470,690,9.5);A3.convert('RGB').save('ic3.png')

def word(font,size,fill,out):
    f=ImageFont.truetype(font,size,layout_engine=ImageFont.Layout.RAQM);b=f.getbbox('เล้ง');L=Image.new('RGBA',(b[2]-b[0]+40,b[3]-b[1]+40));ImageDraw.Draw(L).text((20-b[0],20-b[1]),'เล้ง',font=f,fill=fill);L.save(out);return L
word('../f/anuphan-thai-700.ttf',420,'#fffaf0','wm_a.png');word('../../env/street_tex/Mali-Bold.ttf',420,'#fffaf0','wm_h.png')
r=Image.open('../p/v_night.jpg').convert('RGB');k=1.55;r=r.resize((int(r.width*k),int(r.height*k)),3).crop((0,900-330,Z,900-330+Z)).convert('RGBA');w=word('../../env/street_tex/Mali-Bold.ttf',420,'#fff6e6','/tmp/w.png');w=w.resize((640,int(w.height*640/w.width)),3);r.alpha_composite(w,(192,70));r.convert('RGB').save('ic4.png')
c=Image.new('RGB',(2048,512))
for i,n in enumerate(('ic1','ic2','ic3','ic4')):q=Image.open(n+'.png').convert('RGB').resize((512,512),3);q.save(n+'.jpg',quality=90);c.paste(q,(512*i,0))
c.save('/tmp/ic.jpg',quality=92)
