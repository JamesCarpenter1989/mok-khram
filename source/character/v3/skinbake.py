"""paint the ICT face + back-head skin textures (colour, height, roughness). usage: skinbake.py <size>"""
import sys,cv2; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from idfit import *
from scipy.interpolate import LinearNDInterpolator,RBFInterpolator
N=int(sys.argv[1]) if len(sys.argv)>1 else 2048; OUT='/home/claude/hm/char/ict/'
rng=np.random.default_rng(5)
_,P0=fit(BASE)
def posmap(mi):
    f=o['F'][o['M']==mi]; t=o['FT'][o['M']==mi]; k=t>=0; uv=o['VT'][t[k]]-[mi,0]; v=P0[f[k]]; uq,i=np.unique(uv.round(6),axis=0,return_index=True); g=(np.arange(1024)+.5)/1024; U,V=np.meshgrid(g,1-g); L=LinearNDInterpolator(uq,v[i])(np.stack([U,V],-1))
    m=np.isnan(L[...,0]); 
    if m.any():
        from scipy.ndimage import distance_transform_edt; j=distance_transform_edt(m,return_distances=False,return_indices=True); L=L[tuple(j)]
    return cv2.resize(L.astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)
def nz(sig,sh=(N,N),r=rng):
    sig=max(sig,.5); k=max(1,int(sig/2)); a=r.normal(size=(sh[0]//k+3,sh[1]//k+3)).astype(np.float32); a=cv2.GaussianBlur(a,(0,0),max(.7,sig/k)); a=(a-a.mean())/a.std(); return cv2.resize(a,(sh[1],sh[0]),interpolation=cv2.INTER_CUBIC)
def pores(spacing,rad,jit=.42):
    """jittered pits, spacing/rad in px -> 0..1 depth"""
    n=int(N/spacing); gx,gy=np.meshgrid(np.arange(n),np.arange(n)); gx=gx+(gy%2)*.5; c=np.stack([gx,gy],-1).reshape(-1,2)+.5+rng.normal(size=(n*n,2))*jit*.6; c*=spacing; im=np.zeros((N,N),np.float32); amp=np.clip(rng.gamma(2.2,.33,len(c)),.05,1.8)
    x=np.clip(c[:,0].astype(int),0,N-1); y=np.clip(c[:,1].astype(int),0,N-1); im[y,x]=amp; g=cv2.GaussianBlur(im,(0,0),rad); return g/(1/(2*math.pi*rad*rad))
import math
mm=N/240. # px per mm on the central face
uvl=np.zeros((9409,2)); f=o['F'][o['M']==0]; t=o['FT'][o['M']==0]; uvl[f[f>=0]]=o['VT'][t[t>=0]]; L2=uvl[LM]; px=np.stack([L2[:,0]*N,(1-L2[:,1])*N],1)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
def el(c,r,p=1.): return np.exp(-((((xx-c[0])/r[0])**2+((yy-c[1])/r[1])**2)**p))
def poly(pts,blur):
    from scipy.interpolate import splprep,splev
    q=np.r_[pts,pts[:1]]; tck,_=splprep(q.T,s=0,per=True); q=np.array(splev(np.linspace(0,1,200),tck)).T; m=np.zeros((N,N),np.uint8); cv2.fillPoly(m,[np.round(q).astype(np.int32)],255); return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),blur)
def face():
    P=posmap(0); base=np.array([.400,.211,.128],np.float32); C=np.ones((N,N,3),np.float32)*base; H=np.zeros((N,N),np.float32); R=np.full((N,N),.50,np.float32)
    mul=lambda w,c: np.multiply(C,1-w[...,None]*(1-np.array(c,np.float32)),out=C)
    s=N/900.; ec=[(px[36]+px[39])/2,(px[42]+px[45])/2]; nt=px[30]; 
    # ---- photo layer: band-passed MakeHuman skin
    a=cv2.imread('/home/claude/hm/npm/ara3d-data-1.4.0/package/assets/textures/skin_young_asian_male_bare.jpg'); c=cv2.rotate(a[830:1290,1590:2048],cv2.ROTATE_90_CLOCKWISE)[:,:,::-1].astype(np.float32)/255; c=c**2.2
    src={0:(50,140),2:(58,250),4:(95,345),8:(231,385),12:(367,345),14:(404,250),16:(410,140),17:(105,90),19:(150,72),21:(205,86),22:(257,86),24:(312,72),26:(357,90),27:(230,125),28:(230,145),30:(230,180),31:(203,205),33:(230,216),35:(258,205),36:(133,127),39:(186,131),42:(274,131),45:(330,127),48:(187,268),51:(231,240),54:(278,268),57:(231,306),50:(217,238),52:(245,238),59:(200,292),55:(262,292)}
    kp=np.array(list(src)); dst=np.array(list(src.values()),float); sp=np.r_[px[kp],[[N*.5,N*.03],[N*.1,N*.12],[N*.9,N*.12],[N*.5,N*.85],[N*.15,N*.8],[N*.85,N*.8]]]; dp=np.r_[dst,[[231,8],[60,20],[400,20],[231,440],[110,415],[350,415]]]
    g=np.stack(np.meshgrid(np.linspace(0,N,97),np.linspace(0,N,97)),-1).reshape(-1,2); w=RBFInterpolator(sp/N,dp,kernel='thin_plate_spline',smoothing=1e-5)(g/N).reshape(97,97,2).astype(np.float32); w=cv2.resize(w,(N,N),interpolation=cv2.INTER_CUBIC)
    lo=cv2.GaussianBlur(c,(0,0),26); ph=c/np.maximum(lo,.02); ph=np.clip(ph,.6,1.5); ph=cv2.remap(ph,w[...,0],w[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    eyem=np.maximum(el(ec[0],(75*s,45*s),2),el(ec[1],(75*s,45*s),2)); nosem=np.maximum(el(px[33],(75*s,42*s),2),0); lipm=poly(np.r_[px[48:60]],2.2*s); lipw=poly(np.r_[px[48:60]],9*s)
    ph=cv2.GaussianBlur(ph,(0,0),3.*mm); k=.40*(1-eyem)*(1-nosem)*(1-lipw)*np.clip((px[8][1]+20*s-yy)/(70*s),0,1); C*=1+(ph-1)*k[...,None]
    # ---- anatomical colour zones, all soft
    for i in (0,1):
        sg=-1 if i==0 else 1; ck=ec[i]+np.array([sg*28*s,105*s]); mul(el(ck,(95*s,70*s))*.55,(1.06,.86,.82)); mul(el(ec[i]+[0,24*s],(58*s,13*s))*.40,(.84,.80,.84)); mul(el(ec[i]-[0,12*s],(62*s,14*s))*.35,(.86,.80,.78)); mul(el(px[31 if i==0 else 35]+[sg*-4*s,-6*s],(20*s,20*s))*.5,(.95,.80,.76))
        lid=el(ec[i],(48*s,8*s),2); mul(lid*.45,(.80,.62,.58))
    mul(el(nt,(34*s,40*s))*.5,(1.05,.86,.82)); mul(el(px[8]+[0,-14*s],(60*s,30*s))*.3,(1.02,.90,.87)); mul(el((N/2,px[27][1]-150*s),(300*s,110*s))*.30,(.95,.90,.86))
    mul(el((px[33]+px[51])/2,(52*s,12*s))*.22,(.80,.82,.88))       # barely-there moustache shadow
    mul(el(px[8]+[0,-25*s],(40*s,16*s))*.12,(.84,.86,.9))
    # ears a little redder
    for ex in (.045,.955): mul(el((ex*N,N*.42),(70*s,120*s))*.45,(1.05,.80,.76))
    # melanin mottling at several scales, faint
    for sg_,am in ((9*mm,.030),(3.2*mm,.030),(1.1*mm,.028),(.45*mm,.030)): n=nz(sg_); C*=np.exp(n[...,None]*am*np.array([.7,1.,1.15],np.float32))
    b_=nz(5*mm); C[...,1:]*=np.exp(-.035*np.clip(b_,0,3))[...,None]
    # few freckles / two small moles
    for j in range(46):
        q=np.array([rng.normal(N/2,150*s),rng.normal(N*.40,70*s)]); r=rng.uniform(.35,.8)*mm; x0,y0=int(q[0]),int(q[1]); w_=int(4*r)+2
        if lipw[min(N-1,max(0,y0)),min(N-1,max(0,x0))]>.02: continue
        sl=np.s_[max(0,y0-w_):y0+w_,max(0,x0-w_):x0+w_]; e=np.exp(-((xx[sl]-q[0])**2+(yy[sl]-q[1])**2)/(2*(r*.7)**2)); C[sl]*=1-e[...,None]*rng.uniform(.06,.20)*np.array([.6,1.,1.1])
    # ---- lips: natural brown-pink, soft edge
    lp=np.array([.350,.128,.088],np.float32); up=np.clip((px[60][1]+px[64][1])/2-yy,-20*s,20*s)/(20*s)*.5+.5; lc=lp*(1-.16*up[...,None]); w3=(lipm*.80)[...,None]; ln=nz(.5*mm)*.0+1; C[:]=C*(1-w3)+lc*w3*(1+.05*nz(2*mm)[...,None])
    seam=el(((px[48]+px[54])/2),(100*s,10*s),2)*0
    # ---- height (mm)
    Tz=np.clip(el(nt,(48*s,60*s))+el(ec[0]+[10*s,95*s],(80*s,60*s))*.8+el(ec[1]+[-10*s,95*s],(80*s,60*s))*.8+el((N/2,px[27][1]-120*s),(230*s,80*s))*.55+el(px[8]+[0,-10*s],(60*s,35*s))*.6,0,1)
    p1=pores(1.15*mm,.13*mm); p2=pores(.72*mm,.10*mm); p3=pores(1.9*mm,.17*mm)
    por=p1*(.35+.65*Tz)+p2*.45+p3*.5*Tz; por*=(1-lipw)*(1-.6*eyem)
    cell=np.abs(nz(.33*mm))-.8+.6*(np.abs(nz(.62*mm))-.8); H+=-.085*por+.016*cell*(1-lipm)+.012*nz(1.6*mm)+.02*nz(4*mm)
    C*=1-np.clip(por,0,1.4)[...,None]*np.array([.13,.19,.21])
    H*=1-.75*np.clip((yy-.76*N)/(.08*N),0,1)
    # forehead: only a hint of horizontal texture
    H+=.012*cv2.GaussianBlur(rng.normal(size=(N,N)).astype(np.float32),(0,0),sigmaX=9*mm,sigmaY=.5*mm)*20*el((N/2,px[27][1]-140*s),(230*s,70*s))
    # lips: vertical creases following the lip surface
    cr=cv2.GaussianBlur(rng.normal(size=(N,N)).astype(np.float32),(0,0),sigmaX=.23*mm,sigmaY=2.0*mm); cr/=cr.std(); H+=lipm*(-.040*np.clip(cr,0,3)+.018*nz(.8*mm)); C*=1-(lipm*np.clip(cr,0,2.5)*.055)[...,None]
    H-=.05*np.clip(1-np.abs(lipm-.5)*2,0,1)*0
    # ---- roughness: oilier T zone
    R=.56-.13*np.clip(el(nt,(40*s,60*s))+el((N/2,px[27][1]-110*s),(190*s,75*s))*.8+el(px[8]+[0,-12*s],(45*s,26*s))*.5+el(ec[0]+[0,75*s],(60*s,34*s))*.5+el(ec[1]+[0,75*s],(60*s,34*s))*.5,0,1)+.03*nz(2.5*mm)+.04*nz(.6*mm)+.06*np.clip(por,0,1); R=R*(1-lipm)+(.40+.03*nz(.7*mm))*lipm
    return C,H,R,P
def back():
    P=posmap(1); C=np.ones((N,N,3),np.float32)*np.array([.390,.203,.122],np.float32); m2=mm
    for sg_,am in ((9*m2,.03),(3*m2,.03),(1.1*m2,.03),(.45*m2,.03)): C*=np.exp(nz(sg_)[...,None]*am*np.array([.7,1,1.15],np.float32))
    por=pores(1.1*m2,.12*m2); H=-.035*por+.011*(np.abs(nz(.35*m2))-.8)+.012*nz(1.6*m2); return C,H,.56+.03*nz(2.5*m2)+.02*nz(.6*m2),P
def save(nm,C,H,R):
    C=np.clip(C,0,1); s=np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-6)**(1/2.4)-.055); cv2.imwrite(OUT+nm+'_c.png',(s[...,::-1]*255+rng.random(s.shape)*.99).astype(np.uint8)); cv2.imwrite(OUT+nm+'_h.png',(np.clip(H/.5+.5,0,1)*65535).astype(np.uint16)); cv2.imwrite(OUT+nm+'_r.png',(np.clip(R,0,1)*255).astype(np.uint8))
if __name__=='__main__':
    C,H,R,Pf=face(); D_,H2,R2,Pb=back()
    save('face',C,H,R); save('back',D_,H2,R2); print(H.min(),H.max(),C.mean((0,1)))
    cv2.imwrite('/tmp/w/f.png',cv2.resize(cv2.imread(OUT+'face_c.png'),(1000,1000),interpolation=cv2.INTER_AREA))
