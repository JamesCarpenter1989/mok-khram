# draws the textures used by street.py (own artwork; fonts OFL). run once.
import numpy as np,math,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
O='/home/claude/hm/env/street_tex/';T='/home/claude/hm/tex2/';R=random.Random(3);rng=np.random.default_rng(3)
Image.MAX_IMAGE_PIXELS=None
def F(n,s):return ImageFont.truetype(O+n+'.ttf',s,layout_engine=ImageFont.Layout.RAQM)
IT,MB='Itim-Regular','Mali-Bold'
def text(im,cx,cy,t,font,size,fill,stroke=0,sf=None,rot=0,maxw=None):
    f=F(font,size)
    while maxw and f.getbbox(t,stroke_width=stroke)[2]>maxw and size>10:size-=2;f=F(font,size)
    bb=f.getbbox(t,stroke_width=stroke);w,h=bb[2]-bb[0]+8,bb[3]-bb[1]+8;l=Image.new('RGBA',(w,h));ImageDraw.Draw(l).text((4-bb[0],4-bb[1]),t,font=f,fill=fill,stroke_width=stroke,stroke_fill=sf)
    if rot:l=l.rotate(rot,expand=True,resample=Image.BICUBIC)
    im.paste(l,(int(cx-l.width/2),int(cy-l.height/2)),l)
def noise(w,h,o=6,seed=0,b=3):
    r=np.random.default_rng(seed);a=np.zeros((h,w),'f');am=1;tot=0
    for k in range(o):
        n=b*2**k;g=Image.fromarray(r.random((max(2,int(n*h/w)+2),n+2)).astype('f'));a+=am*np.asarray(g.resize((w,h),Image.BICUBIC));tot+=am;am*=.55
    return a/tot
# ---- packaging atlas
A=Image.new('RGB',(2048,2048),(120,110,95))
def food(d,kind,x,y,s,c):
    for i in range({'ring':9,'ball':16,'stick':14,'chip':10}[kind]):
        a=R.random()*6.28;r=R.random()**.5*s;px,py=x+r*math.cos(a)*1.25,y+r*math.sin(a)*.6;q=s*.30;cc=tuple(int(v*R.uniform(.8,1.12)) for v in c);cc=tuple(min(255,v) for v in cc);dk=tuple(int(v*.55) for v in c)
        if kind=='ring':d.ellipse((px-q,py-q*.8,px+q,py+q*.8),outline=dk,width=int(q*.75));d.ellipse((px-q+2,py-q*.8+2,px+q-2,py+q*.8-2),outline=cc,width=int(q*.5))
        elif kind=='ball':d.ellipse((px-q*.7,py-q*.7,px+q*.7,py+q*.7),fill=cc,outline=dk,width=2);d.ellipse((px-q*.4,py-q*.5,px-q*.05,py-q*.2),fill=(255,240,205))
        elif kind=='stick':
            t=R.uniform(-.9,.9);dx,dy=math.cos(t)*q*1.3,math.sin(t)*q*1.3;d.line((px-dx,py-dy,px+dx,py+dy),fill=dk,width=int(q*.6));d.line((px-dx,py-dy,px+dx,py+dy),fill=cc,width=int(q*.4))
        else:
            pts=[(px+q*1.2*math.cos(k*.7+a)*R.uniform(.8,1.1),py+q*.8*math.sin(k*.7+a)) for k in range(9)];d.polygon(pts,fill=cc,outline=dk)
bags=[('มันทอด',(214,32,28),(255,214,40),'chip',(240,190,80),'รสเค็ม'),('ข้าวเกรียบกุ้ง',(238,120,24),(255,245,215),'stick',(245,170,110),'กรอบอร่อย'),('กล้วยฉาบ',(34,130,62),(255,225,60),'chip',(245,205,90),'หวานมัน'),('ถั่วอบ',(20,70,150),(255,255,255),'ball',(205,150,85),'รสกระเทียม'),('ขนมขาไก่',(250,200,30),(190,24,30),'stick',(200,120,50),'รสงา'),('ข้าวโพดอบ',(120,40,130),(255,220,60),'ball',(250,200,60),'รสชีส'),('ปลาเส้น',(20,140,160),(255,255,235),'stick',(230,130,80),'รสเผ็ด'),('โดนัทจิ๋ว',(236,80,140),(255,255,255),'ring',(210,140,70),'ช็อกโกแลต'),
('สาหร่ายกรอบ',(16,88,48),(240,240,200),'chip',(40,90,45),'รสดั้งเดิม'),('ข้าวแต๋น',(196,140,60),(120,20,20),'ring',(235,200,140),'น้ำแตงโม'),('ปลาหมึกอบ',(200,24,60),(255,240,200),'stick',(240,190,140),'รสพริก'),('มันเทศกรอบ',(90,50,140),(255,190,60),'chip',(180,100,170),'หวานน้อย'),('ลูกอมนม',(240,240,235),(40,90,190),'ball',(250,235,200),'รสนมสด'),('ถั่วลิสงทอด',(150,60,20),(255,220,120),'ball',(200,130,70),'เกลือ'),('ขนมปังแท่ง',(250,170,60),(110,40,10),'stick',(215,150,80),'รสเนย'),('เม็ดขนุน',(60,150,200),(255,240,80),'ball',(240,180,50),'หวานหอม')]
def bag(i,b):
    n,bg,fg,k,fc,sub=b;w,h=256,340;im=Image.new('RGB',(w*2,h*2),bg);d=ImageDraw.Draw(im);cx,cy=w,h*1.36
    lt=tuple(min(255,int(v*1.25+22)) for v in bg)
    if i%3==0:
        for q in range(24):
            a0,a1=q*math.pi/12,(q+.5)*math.pi/12;d.polygon([(cx,cy),(cx+900*math.cos(a0),cy+900*math.sin(a0)),(cx+900*math.cos(a1),cy+900*math.sin(a1))],fill=lt)
    elif i%3==1:d.ellipse((-140,h*.95,w*2+140,h*2.6),fill=lt)
    else:
        for q in range(-10,24):d.polygon([(q*70,0),(q*70+30,0),(q*70-270,h*2),(q*70-300,h*2)],fill=lt)
    d.ellipse((w-190,h*1.05,w+190,h*1.72),fill=tuple(int(v*.45+130) for v in fg));food(d,k,w,h*1.38,118,fc)
    text(im,w,h*.66,n,MB,118,fg,9,tuple(int(v*.35) for v in bg) if sum(fg)>400 else (255,255,255),rot=R.uniform(-5,7),maxw=440);text(im,w,h*.30,sub,IT,50,fg if sum(fg)>400 else (60,20,10),maxw=300)
    d=ImageDraw.Draw(im);d.rounded_rectangle((w*2-170,h*2-104,w*2-26,h*2-56),14,fill=(255,235,60));text(im,w*2-98,h*2-81,'5 บาท',IT,42,(180,20,20));text(im,110,h*2-80,'30 กรัม',IT,30,fg if sum(fg)>400 else (60,20,10))
    for y0 in(0,h*2-34):
        d.rectangle((0,y0,w*2,y0+34),fill=tuple(int(v*.8+30) for v in bg))
        for q in range(0,w*2,12):d.line((q,y0,q,y0+34),fill=tuple(int(v*.6) for v in bg),width=3)
    return im.resize((w,h),Image.LANCZOS)
for i,b in enumerate(bags):A.paste(bag(i,b),(i%8*256,i//8*340))
labs=[('ปลากระป๋อง',(205,30,28),(255,230,90),'ซอสมะเขือเทศ'),('นมข้นหวาน',(235,238,240),(24,60,150),'หวานมัน'),('ผักกาดดอง',(34,120,50),(255,240,170),'รสเปรี้ยว'),('หอยลาย',(240,150,30),(130,20,20),'ผัดพริก'),('กะทิ',(245,245,235),(20,110,60),'เข้มข้น'),('ข้าวโพดหวาน',(250,205,40),(20,100,50),'เม็ดเต็ม'),('ปลาทูน่า',(20,80,150),(255,255,255),'ในน้ำเกลือ'),('กาแฟดอย',(74,38,20),(245,215,160),'คั่วกลาง'),
('น้ำปลาแท้',(240,220,120),(160,24,24),'ตราเรือน้อย'),('ซีอิ๊วขาว',(230,60,40),(255,240,170),'สูตรบ้าน'),('น้ำมันพืช',(250,190,40),(150,30,20),'๑ ลิตร'),('ซอสพริก',(200,24,24),(255,255,255),'เผ็ดกลาง')]
for i,(n,bg,fg,s) in enumerate(labs):
    im=Image.new('RGB',(1024,256),bg);d=ImageDraw.Draw(im);d.rectangle((0,0,1024,22),fill=fg);d.rectangle((0,234,1024,256),fill=fg)
    for x in(256,768):
        d.ellipse((x-225,38,x+225,218),fill=tuple(int(v*.82+45) for v in bg));text(im,x,106,n,MB,84,fg,4,bg,maxw=380);text(im,x,196,s,IT,38,fg)
    A.paste(im.resize((512,128),Image.LANCZOS),(i%4*512,680+i//4*128))
sq=[('บะหมี่','หมูสับ',(240,60,30),(255,230,60)),('บะหมี่','ต้มยำกุ้ง',(225,30,60),(255,255,255)),('บะหมี่','ผักรวม',(50,150,60),(255,240,120)),('วุ้นเส้น','ถั่วเขียวแท้',(120,190,150),(20,70,60)),('ผงซักฟอก','กลิ่นดอกไม้',(30,90,190),(255,255,255)),('ผงซักฟอก','ขาวสะอาด',(236,90,150),(255,255,255)),('แชมพู','ดอกอัญชัน',(110,60,170),(255,235,255)),('ยาสีฟัน','สมุนไพร',(230,245,235),(20,130,70)),
('กาแฟ ๓ อิน ๑','หอมเข้ม',(110,40,20),(255,215,120)),('ชาไทย','ใบชาแท้',(235,110,30),(255,245,220)),('เกลือ','ป่นละเอียด',(60,130,210),(255,255,255)),('น้ำตาลทราย','๑ กิโลกรัม',(250,245,235),(200,30,40)),('สบู่','ขมิ้น',(245,190,60),(120,50,10)),('ไม้ขีดไฟ','๕๐ ก้าน',(190,30,30),(255,225,120)),('เทียนไข','ขาว',(80,60,130),(255,250,235)),('ผงปรุงรส','รสหมู',(30,140,80),(255,235,80))]
for i,(n,s,bg,fg) in enumerate(sq):
    im=Image.new('RGB',(512,512),bg);d=ImageDraw.Draw(im);lt=tuple(min(255,int(v*.7+75)) for v in bg)
    d.polygon([(0,512),(0,330),(512,210),(512,512)],fill=lt);d.ellipse((150,270,362,440),fill=fg);food(d,['stick','ball','chip','ring'][i%4],256,352,58,tuple(int(v*.6+60) for v in bg))
    text(im,256,130,n,MB,140,fg,8,tuple(int(v*.4) for v in bg) if sum(fg)>420 else (255,255,255),maxw=450);text(im,256,470,s,IT,58,(30,20,20) if sum(lt)>330 else (255,255,255),maxw=460)
    A.paste(im.resize((256,256),Image.LANCZOS),(i%8*256,1064+i//8*256))
ln=Image.open(T+'linen_c.png').convert('L').resize((512,472));la=np.asarray(ln,'f')/np.asarray(ln).mean()
for i,(n,s,c) in enumerate([('ข้าวเหนียว','ใหม่ ๔๕ กก.',(170,24,30)),('ข้าวสาร','ดอยน่าน ๔๕ กก.',(24,90,50)),('อาหารไก่','๓๐ กก.',(30,60,140))]):
    im=Image.new('RGB',(512,472),(226,220,204));d=ImageDraw.Draw(im);d.rectangle((0,60,512,72),fill=c);d.rectangle((0,400,512,412),fill=c);d.ellipse((186,190,326,320),outline=c,width=7);
    for q in range(-3,4):d.line((256,316,256+q*20,205+abs(q)*10),fill=c,width=5);d.ellipse((250+q*20,196+abs(q)*10,262+q*20,222+abs(q)*10),fill=c)
    text(im,256,130,n,MB,92,c,maxw=430);text(im,256,362,s,IT,50,c);a=np.asarray(im,'f')*la[...,None]*(.86+.28*noise(512,472,5,i)[...,None])
    w=np.sin(np.arange(512)*1.6)[None,:]*np.sin(np.arange(472)*1.6)[:,None];A.paste(Image.fromarray(np.clip(a*(1+.06*w[...,None]),0,255).astype('u1')),(i*512,1576))
cal=Image.new('RGB',(512,472),(245,243,236));d=ImageDraw.Draw(cal);text(cal,256,60,'ธันวาคม',MB,80,(190,30,40));
for i in range(31):x,y=60+(i+2)%7*65,140+(i+2)//7*62;text(cal,x,y,str(i+1),IT,44,(190,30,40) if (i+2)%7==0 else (30,40,90))
A.paste(cal,(1536,1576));a=np.asarray(A,'f');n=noise(2048,2048,7,5,8);a=a*(.90+.2*n[...,None])*.90+8;Image.fromarray(np.clip(a,0,255).astype('u1')).save(O+'pack_c.png')
# ---- sign: paint on real planks
def sign():
    W,H=2048,560;p=Image.open(T+'planks2_c.png').convert('RGB').crop((100,42,1900,534)).resize((W,H),Image.LANCZOS);q=Image.open(T+'planks2_n.png').convert('RGB').crop((100,42,1900,534)).resize((W,H),Image.LANCZOS);q.save(O+'sign_n.png')
    base=np.asarray(p,'f')/255;g=base.mean(2);loc=g/np.asarray(Image.fromarray((g*255).astype('u1')).filter(ImageFilter.GaussianBlur(30)),'f')*255
    im=Image.new('RGB',(W,H),(236,222,186));d=ImageDraw.Draw(im);d.rectangle((26,24,W-26,H-24),outline=(26,70,120),width=11)
    def T_(s,size,x,y,c,font):
        l=Image.new('RGBA',(W,H));f=F(font,size);bb=f.getbbox(s);ImageDraw.Draw(l).text((x-(bb[0]+bb[2])/2,y-(bb[1]+bb[3])/2),s,font=f,fill=c)
        nx=(noise(W,H,4,size,5)-.5)*9;ny=(noise(W,H,4,size+1,5)-.5)*9;yy,xx=np.mgrid[0:H,0:W];arr=np.asarray(l)[np.clip(yy+ny,0,H-1).astype(int),np.clip(xx+nx,0,W-1).astype(int)];l=Image.fromarray(arr).filter(ImageFilter.GaussianBlur(1.1))
        im.paste(l,(0,0),l)
    T_('ร้านป้าหมี่',222,W/2+7,196+6,(210,170,110,255),MB);T_('ร้านป้าหมี่',222,W/2,196,(172,30,28,255),MB);T_('ของชำ   กาแฟ   น้ำมัน',92,W/2,434,(24,66,118,255),MB)
    im.save('/tmp/sign_flat.png');pa=np.asarray(im,'f')/255
    n=noise(W,H,8,11,6);w=np.clip(np.clip((n-.60)*9,0,1)*.8+(1.0-loc)*2.6-.35,0,1);e=np.minimum.reduce([np.minimum(np.arange(W),W-1-np.arange(W))[None,:].repeat(H,0),np.minimum(np.arange(H),H-1-np.arange(H))[:,None].repeat(W,1)]).astype('f');w=np.clip(w+np.clip(1-e/16,0,1)*np.clip((n-.42)*6,0,1),0,1)*.85
    gr=.80+.25*noise(W,H,5,4,4);out=(pa*gr[...,None]*(.75+.25*np.clip(loc,0,1.2)[...,None]))*(1-w[...,None])+base*.75*w[...,None];Image.fromarray(np.clip(out*255,0,255).astype('u1')).save(O+'sign_c.png')
sign()
# ---- cloths
e=Image.open('/home/claude/hm/leng-face-and-embroidery.jpg').convert('RGB');s=720/533;v=e.crop((int(0*s),int(672*s),int(148*s),int(900*s)));h=e.crop((int(151*s),int(676*s),int(524*s),int(842*s)));v.resize((400,616)).save('/tmp/v.png')
E_=Image.new('RGB',(1024,1024),(18,17,24));hh=h.resize((1024,456));E_.paste(hh,(0,0));E_.paste(hh.transpose(Image.FLIP_TOP_BOTTOM),(0,512));lin=np.asarray(Image.open(T+'linen_c.png').convert('L').resize((1024,1024)),'f');lin/=lin.mean();Image.fromarray(np.clip(np.asarray(E_,'f')*lin[...,None]**1.5*1.05,0,255).astype('u1')).save(O+'emb_c.png')
def batik():
    W=1024;im=Image.new('L',(W,W),0);d=ImageDraw.Draw(im);jj=lambda:R.uniform(-1.3,1.3)
    def ln_(p,w=3):d.line([(x+jj(),y+jj()) for x,y in p],fill=235,width=w)
    y=10
    for band in range(6):
        for q in(0,9,18):ln_([(x,y+q) for x in range(0,W+1,64)],3)
        y+=30;n=16;c=W/n;hgt=96
        for i in range(n):
            cx,cy=(i+.5)*c,y+hgt/2
            if band%3==0:
                for k in(44,32,20,8):ln_([(cx-k*.72,cy),(cx,cy-k),(cx+k*.72,cy),(cx,cy+k),(cx-k*.72,cy)],2)
            elif band%3==1:
                pts=[(cx+(3+a*2.1)*math.cos(a+(i%2)*3.14),cy+(3+a*2.1)*math.sin(a+(i%2)*3.14)) for a in np.arange(0,13,.4)];ln_(pts,3)
                ln_([((i)*c,y),((i)*c,y+hgt)],2)
            else:
                for a in range(4):t=a*math.pi/4;ln_([(cx-28*math.cos(t),cy-38*math.sin(t)),(cx+28*math.cos(t),cy+38*math.sin(t))],3)
                for sx in(-1,1):
                    for sy in(-1,1):d.ellipse((cx+sx*25-3,cy+sy*40-3,cx+sx*25+3,cy+sy*40+3),fill=230)
        y+=hgt+10
    m=np.asarray(im.filter(ImageFilter.GaussianBlur(1.0)),'f')/255;n=noise(W,W,7,8,6);cr=np.abs(noise(W,W,6,9,5)-.5)<.004;m=np.clip(m*(.75+.5*n)+cr*.25,0,1)[...,None];a=np.array([20,26,70.])*(.7+.6*n[...,None]);a=a*(1-m)+np.array([168,190,222.])*m;a*=lin[...,None]**1.3
    im=Image.fromarray(np.clip(a,0,255).astype('u1'));b=h.resize((1024,220));im.paste(b,(0,804));im.save(O+'batik_c.png')
batik()
# ---- leaves
def save(rgb,al,n):Image.fromarray(np.dstack([np.clip(rgb,0,255),np.clip(al,0,1)*255]).astype('u1')).save(O+n+'_c.png')
W,H=512,2048;yy,xx=np.mgrid[0:H,0:W].astype('f');u=(xx/W-.5)*2;t=yy/H
prof=np.clip(np.sin(np.pi*np.clip(t,0,1)**.8),0,1)**.42*.95;n=noise(W,H,7,21,6);side=np.abs(u);vein=np.sin((yy+side*150)*.42+n*3);al=(side<prof).astype('f')
for sg in(-1,1):
    y=120
    while y<H-60:
        y+=R.uniform(30,150)
        if R.random()<.75:
            dep=R.uniform(.05,.75);wd=R.uniform(4,20);line=y-side*150;k=np.clip((side-dep)/(1-dep+1e-3),0,1);al*=1-((np.sign(u)==sg)&(np.abs(yy-line)<wd*k)&(side>dep))
g=np.array([74,112,34.])*(.70+.6*n[...,None])*(1+.10*vein[...,None]);yl=np.clip((noise(W,H,7,22,9)-.62)*4+np.clip((side/prof-.86)*6,0,1),0,1)[...,None];g=g*(1-yl*.75)+np.array([150,116,48.])*yl*.75;mr=np.clip(1-side/.045,0,1)[...,None];g=g*(1-mr)+np.array([170,182,100.])*mr;save(g,al,'banana')
W=1024;yy,xx=np.mgrid[0:W,0:W].astype('f');u,v=(xx/W-.5)*2,(yy/W-.5)*2;al=np.zeros((W,W));vv=np.zeros((W,W))
for k in range(9):
    a=math.pi/2+(k-4)*.62;L=.95 if abs(k-4)<3 else .72;c,s_=math.cos(a),math.sin(a);p=u*c-v*s_;q=u*s_+v*c;f=np.clip(p/L,0,1);lob=.022+.10*np.sin(np.pi*f**.9)*(1+.75*np.abs(np.sin(f*9+k)))*(1-f*.3);m=(p>0)&(p<L)&(np.abs(q)<lob*(1-f**5));al=np.maximum(al,m);vv=np.maximum(vv,m*np.clip(1-np.abs(q)/.012,0,1))
n=noise(W,W,7,31,6);g=np.array([70,104,38.])*(.65+.7*n[...,None]);g=g*(1-.6*vv[...,None])+np.array([165,176,110.])*.6*vv[...,None];save(g,al,'papaya')
W=512;yy,xx=np.mgrid[0:W,0:W].astype('f');u,v=(xx/W-.5)*2,1-yy/W;th=np.arctan2(u,v*1.0+.02);r=np.hypot(u*1.05,(v-.48)*2);n=noise(W,W,6,41,5);al=(r<.88+.08*np.sin(np.arctan2(u,v-.48)*17)+.12*(n-.5)).astype('f')
vv=np.clip(1-np.abs(u)/(.035+.05*(1-v)),0,1)
for k in range(1,7):
    for sg in(-1,1):b=k*.13;vv=np.maximum(vv,np.clip(1-np.abs((v-b)-sg*u*.75)/.012,0,1)*(sg*u>0)*.8)
g=np.array([104,140,62.])*(.7+.6*n[...,None])*(1.25-.35*np.clip(r,0,1)[...,None]);g=g*(1-.7*vv[...,None])+np.array([205,214,165.])*.7*vv[...,None];save(g,al,'cabb')
