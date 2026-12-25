"""pattern-space colour + height maps for the garments (panel images: left half front, right half back)"""
import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from cloth import *; import cv2
PX=1600 # px per metre
def draw(kind):
    h=Him(SMILE); V,s,F,tg=(tee if kind=='tee' else pants)(.0125,h); lo=V.min(0)-.03; hi=V.max(0)+.03; W=int((hi[0]-lo[0])*PX); H=int((hi[1]-lo[1])*PX)
    rng=np.random.default_rng(2)
    def nz2(sig,amp,sh=(H,2*W)):
        k=max(1,int(sig/3)); a=rng.normal(size=(sh[0]//k+2,sh[1]//k+2)).astype(np.float32); a=cv2.GaussianBlur(a,(0,0),max(.6,sig/k)); a=(a-a.mean())/a.std(); return cv2.resize(a,(sh[1],sh[0]),interpolation=cv2.INTER_CUBIC)*amp
    ht=np.full((H,2*W),.5,np.float32); al=np.ones((H,2*W,3),np.float32); wearm=np.zeros((H,2*W),np.float32)
    def P(p,k): p=np.asarray(p,float); return np.stack([(p[:,0]-lo[0])*PX+k*W,(hi[1]-p[:,1])*PX],1)
    def dist(tags,k):
        m=np.full((H,W),255,np.uint8)
        for t in tags:
            if (k,t) in tg:
                pts=P(tg[(k,t)],0)
                # polylines may hold two mirrored pieces: split at jumps
                j=np.where(np.linalg.norm(np.diff(pts,axis=0),axis=1)>.06*PX)[0]+1
                for q in np.split(pts,j): cv2.polylines(m,[np.round(q).astype(np.int32)],False,0,1)
        return cv2.distanceTransform(m,cv2.DIST_L2,5)/PX
    def stitch(d,at,k,ht,al,sl):
        l=np.exp(-((d-at)/.0006)**2); ht[:,sl]-=l*.10; ph=np.sin(np.add.outer(np.arange(H),np.arange(W))*2*math.pi/ (.0032*PX)*.5)>-.2; al[:,sl]*=(1+l*ph*.45)[...,None]
    for k in (0,1):
        sl=slice(k*W,(k+1)*W)
        if kind=='tee':
            dn=dist(['n'],k); dh=dist(['h_bot'],k); ds=dist(['h_sl'],k); dsh=dist(['s_sh','s_top'],k); dsd=dist(['s_side','s_un'],k)
            band=1/(1+np.exp((dn-.0175)/.0006)); ang=np.arctan2(*(np.mgrid[0:H,0:W]-np.array([(hi[1]-V[:,1].max()-.0)*PX,W/2])[:,None,None])); rib=np.sin(ang*170)*.5
            ht[:,sl]+=band*(.20+.10*rib); stitch(dn,.0200,k,ht,al,sl)
            for d,w in ((dh,.021),(ds,.019)): b=1/(1+np.exp((d-w)/.0006)); ht[:,sl]+=b*.10; stitch(d,w-.0015,k,ht,al,sl); stitch(d,w-.0045,k,ht,al,sl); wearm[:,sl]+=.8*np.exp(-d/.0025)
            for d in (dsh,dsd): ht[:,sl]-=np.exp(-(d/.0012)**2)*.12; ht[:,sl]+=np.exp(-((d-.004)/.003)**2)*.06; wearm[:,sl]+=.35*np.exp(-d/.004)
            # sleeve seam
            J=h.J; zt=V[:,1].max()
            for sg in (-1,1):
                a,b=P([[sg*.215,zt-.052],[sg*.258,zt-.285]],0); m=np.full((H,W),255,np.uint8); cv2.polylines(m,[np.round(bez(a,(a+b)/2+np.array([-sg*22,0]),b)).astype(np.int32)],False,0,1); d=cv2.distanceTransform(m,cv2.DIST_L2,5)/PX
                ht[:,sl]-=np.exp(-(d/.0011)**2)*.16; ht[:,sl]+=np.exp(-((d-.004)/.003)**2)*.07; wearm[:,sl]+=.35*np.exp(-d/.004)
            wearm[:,sl]+=.5*band*0+.45*np.exp(-np.abs(dn-.0175)/.002)
            yy,xx=np.mgrid[0:H,0:W]; z=hi[1]-yy/PX; al[:,sl]*=(1+.16*np.clip((z-(zt-.30))/.25,0,1))[...,None]  # sun-faded shoulders
            # narrow indigo batik band on his left sleeve hem
            left=(xx/PX+lo[0])>0; hs=tg[(k,'h_sl')]; hs=hs[hs[:,0]>0]; q0=hs[np.argmax(hs[:,1])]; q1=hs[np.argmin(hs[:,1])]; dq=q1-q0; tt=((xx/PX+lo[0]-q0[0])*dq[0]+((hi[1]-yy/PX)-q0[1])*dq[1])/(dq@dq); insl=(tt>-.05)&(tt<1.0)&(((xx/PX+lo[0]-q1[0])*dq[1]-((hi[1]-yy/PX)-q1[1])*dq[0])*((0-q1[0])*dq[1]-(1.2-q1[1])*dq[0])>0); bd=((ds>.0245)&(ds<.0375)&left&insl).astype(np.float32); bd=cv2.GaussianBlur(bd,(0,0),.8)
            pn=P([[.39,0]],0)[0]; u=(xx*.62+yy*.78)/PX; v=(ds-.031)/.0065; tri=np.abs(((u/.0085)%1)-.5)*2; mot=((np.abs(np.abs(v)-tri*.62)<.13)|(np.abs(np.abs(v)-.86)<.07)).astype(np.float32); mot=cv2.GaussianBlur(mot,(0,0),.9)
            ind=np.array([.42,.85,2.5]); wh=np.array([3.6,3.9,4.4]); c=(ind*(1-mot[...,None])+wh*mot[...,None]*1.0); al[:,sl]=al[:,sl]*(1-bd[...,None])+c*bd[...,None]; ht[:,sl]+=bd*.10
        else:
            dl=dist(['h_leg'],k); do=dist(['s_out'],k); di=dist(['s_in'],k); dw=dist(['w'],k)
            b=1/(1+np.exp((dl-.026)/.0006)); ht[:,sl]+=b*.10; stitch(dl,.0245,k,ht,al,sl); wearm[:,sl]+=1.0*np.exp(-dl/.003)
            for d in (do,di): ht[:,sl]-=np.exp(-(d/.0014)**2)*.16; stitch(d,.0035,k,ht,al,sl); stitch(d,.0095,k,ht,al,sl); wearm[:,sl]+=.5*np.exp(-((d-.006)/.005)**2)
            # cargo pocket on the outer thigh
            J=h.J; hp=J['upperleg01.L'][0][[0,2]]; kn=J['lowerleg01.L'][0][[0,2]]; ax=(kn-hp)/np.linalg.norm(kn-hp); o=np.array([-ax[1],ax[0]])
            for sg in (-1,1):
                c0=hp+ax*.255+o*.088; R=lambda u,v:(c0+ax*u+o*v)*np.array([sg,1])
                def poly(u0,u1,v0,v1): 
                    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(P([R(u0,v0),R(u0,v1),R(u1,v1),R(u1,v0)],0)).astype(np.int32)],255); return m
                for (u0,u1,v0,v1,up) in ((-.08,.115,-.075,.12,.22),(-.095,-.035,-.082,.12,.24)):
                    m=poly(u0,u1,v0,v1); d=cv2.distanceTransform(m,cv2.DIST_L2,5)/PX; ed=np.clip(d/.0016,0,1); ht[:,sl]+=ed*up; st=np.where(d>0,d,1); stitch(st,.0035,k,ht,al,sl); stitch(st,.0095,k,ht,al,sl); wearm[:,sl]+=(d>0)*.7*np.exp(-d/.003)
            yy,xx=np.mgrid[0:H,0:W]; x=xx/PX+lo[0]; z=hi[1]-yy/PX; knz=kn[1]; dust=.75*np.exp(-((z-lo[1]-.03)/.16)**2)+(.36*np.exp(-(((np.abs(x)-kn[0])/.085)**2+((z-knz-.02)/.11)**2)) if k==0 else 0)
            dust=np.clip(dust*(1+nz2(26,.35)[:,sl]+nz2(6,.22)[:,sl]),0,1); wearm[:,sl]+=0; al[:,sl]=al[:,sl]*(1-dust[...,None]*.62)+np.array([5.0,3.75,2.4])*dust[...,None]*.62
    wearm=np.clip(wearm*(1+nz2(5,.45)+nz2(1.6,.3)),0,1.2); fade=1+nz2(70,.055)+nz2(9,.045)+nz2(1.2,.05); al*=fade[...,None]*(1+wearm[...,None]*(.55 if kind=='tee' else .75)); ht+=nz2(2.2,.012)+wearm*nz2(3.5,.05)
    # long soft creases from being worn / folded
    ht+=nz2(9,.02)
    base=np.array([.050,.051,.055]) if kind=='tee' else np.array([.046,.041,.032]); lin=np.clip(al*base,0,1); s8=np.where(lin<=.0031308,lin*12.92,1.055*lin**(1/2.4)-.055)
    rs=lambda q:cv2.resize(q.astype(np.float32),(2048,int(2048*H/(2*W))),interpolation=cv2.INTER_AREA)
    cv2.imwrite(TEX+kind+'_c.jpg',(rs(s8)[:,:,::-1]*255).astype(np.uint8),[1,93]); cv2.imwrite(TEX+kind+'_h.png',(np.clip(rs(ht),0,1)*65535).astype(np.uint16)); np.save(TEX+kind+'_ext.npy',np.r_[lo,hi]); print(kind,W*2,H)
draw('tee'); draw('pants')
