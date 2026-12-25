"""avcloth.py <tshirt|jeans|jacket_hmong|jacket_camo>: cut, wrap, simulate from the flat pose into the relaxed A pose"""
import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
import cloth; from cloth import *; from avbase import flat,rest,mid,hang
OUT='/home/claude/hm/work_leng/build/avatar/'
def panels(pl,ds,seed=1):
    """like cloth.garment but any number of outlines per side: pl=[(k,outline)]"""
    V=[];side=[];F=[];Fk=[];seamidx={};tagpts={};rng=np.random.default_rng(seed)
    for k,ol in pl:
        idx=[];poly=[]
        for tag,q0 in ol:
            q=resample(q0,ds)
            for i,pt in enumerate(q[:-1]):
                key=(round(pt[0],5),round(pt[1],5)); sew=tag[0]=='s' or i==0
                if key in seamidx: j=seamidx[key]
                else:
                    j=len(V); V.append(pt); side.append(2 if tag[0]=='s' else k)
                    if sew: seamidx[key]=j
                if tag[0]=='s': side[j]=2
                idx.append(j); poly.append(pt); tagpts.setdefault((k,tag),[]).append(pt)
            tagpts[(k,tag)].append(q[-1])
        poly=np.array(poly); mp=MP(poly); lo,hi=poly.min(0),poly.max(0); gx=np.arange(lo[0],hi[0],ds); gz=np.arange(lo[1],hi[1],ds*.866)
        G=np.array([(x+(ds/2 if i%2 else 0),z) for i,z in enumerate(gz) for x in gx])+rng.normal(size=(len(gz)*len(gx),2))*ds*.10
        dn,_=cKDTree(resample(np.r_[poly,poly[:1]],ds/3)).query(G); G=G[mp.contains_points(G)&(dn>ds*.62)]; base=len(V); V+=list(G); side+=[k]*len(G); al=np.r_[poly,G]; ai=np.r_[idx,np.arange(base,base+len(G))].astype(int)
        T=Delaunay(al).simplices; T=T[mp.contains_points(al[T].mean(1))]; a=al[T]; e1=a[:,1]-a[:,0]; e2=a[:,2]-a[:,0]; cr=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]; T=np.where((cr>0)[:,None]==(k==0),T,T[:,::-1]); F.append(ai[T]); Fk+=[k]*len(T)
    return np.array(V),np.array(side),np.concatenate(F),np.array(Fk),{k:np.array(v) for k,v in tagpts.items()}
mir=lambda P:np.asarray(P)*np.array([-1,1])
def rev(h): return [(t,mir(np.asarray(p)[::-1])) for t,p in h[::-1]]
def frameJ(J):
    sh=J['shoulder']; el=J['elbow']; wr=J['wrist']; a=wr-sh; L=np.linalg.norm(a); a/=L; pn=np.array([a[1],-a[0]]); pn=pn if pn[1]<0 else -pn; return sh,a,pn,L
def sleeve(J,S,ln,cuff,bicep,wid):
    """top seam S->H1, cuff H1->H2, underarm: straight sleeve, tight curve into the side seam"""
    sh,a,pn,L=frameJ(J); H1=S+a*ln; H2=H1+pn*cuff; P1=S+a*.05+pn*bicep; d=P1-H2; C=H2+d*((wid+.004-H2[0])/d[0]); u=d/np.linalg.norm(d); q1=C-u*.055; e=np.array([wid,C[1]-.060]); return H1,H2,np.r_[[H2],bez(q1,C,e,12)],e
def tshirt(ds,J):
    sh,a,pn,L=frameJ(J); zt=sh[1]+.079; N=np.array([.066,zt]); S=np.array([.203,zt-.049]); H1,H2,un,U=sleeve(J,S,.215,.168,.160,.247); B=np.array([.231,zt-.590]); J['S'],J['U']=S,U
    half=[('s_sh',[N,S]),('s_top',[S,H1]),('h_sl',[H1,H2]),('s_un',un),('s_side',[U,B])]
    def ol(d): nl=bez(N,(.066*.72,zt-d),(0,zt-d)); return half+[('h_bot',[B,mir(B)])]+rev(half)+[('n',np.r_[mir(nl),nl[::-1][1:]])]
    return panels([(0,ol(.062)),(1,ol(.012))],ds)
def jacket(ds,J,hem,wid,sl_len,bicep,w_cuff,nk,fd,open0,open1,hemw,sx=.225,sd=.058):
    sh,a,pn,L=frameJ(J); zt=sh[1]+.086; N=np.array([nk,zt]); S=np.array([sx,zt-sd]); H1,H2,un,U=sleeve(J,S,sl_len,w_cuff,bicep,wid); B=np.array([hemw,zt-hem]); J['S'],J['U']=S,U
    half=[('s_sh',[N,S]),('s_top',[S,H1]),('h_sl',[H1,H2]),('s_un',un),('s_side',[U,B])]
    nb=bez(N,(nk*.72,zt-.012),(0,zt-.012)); C0=np.array([open0,zt-fd]); C1=np.array([open1,zt-hem]); nf=bez(N,(nk*.95,zt-fd*.75),C0)
    back=half+[('h_bot',[B,mir(B)])]+rev(half)+[('n',np.r_[mir(nb),nb[::-1][1:]])]
    left=half+[('h_bot',[B,C1]),('c',[C1,C0]),('n',nf[::-1])]
    right=[('n',mir(nf)),('c',mir([C0,C1])),('h_bot',mir([C1,B]))]+rev(half)
    return panels([(0,left),(0,right),(1,back)],ds)
def jacket_hmong(ds,J): return jacket(ds,J,.490,.268,J["L"]-.004,.150,.122,.069,.064,.036,.046,.254,.208,.053)
def jacket_camo(ds,J): return jacket(ds,J,.585,.281,J["L"]*.62,.170,.154,.077,.080,.032,.040,.274,.216,.057)
def jeans(ds,J):
    hp,kn,an=J['hip'],J['knee'],J['ankle']; zw=hp[1]+.118; d1=(kn-hp)/np.linalg.norm(kn-hp); d2=(an-kn)/np.linalg.norm(an-kn); o1=np.array([-d1[1],d1[0]]); o2=np.array([-d2[1],d2[0]]); end=an+d2*.066
    W=np.array([.188,zw]); HI=np.array([.236,hp[1]-.02]); TH=np.array([.272,hp[1]-.165]); K1=kn+o1*.128; K2=kn-o1*.124; E1=end+o2*.116; E2=end-o2*.112; C=np.array([0.,hp[1]-.122]); J['S'],J['U']=HI,C
    from scipy.interpolate import PchipInterpolator
    q=np.array([W,HI,TH,K1,E1]); z=np.linspace(W[1],E1[1],40); outer=np.stack([PchipInterpolator(q[::-1,1],q[::-1,0])(z),z],1); q=np.array([C,[.006,hp[1]-.20],K2,E2]); z=np.linspace(E2[1],C[1],40); inn=np.stack([PchipInterpolator(q[::-1,1],q[::-1,0])(z),z],1); inn[-1]=C; inn[0]=E2; outer[0]=W; outer[-1]=E1
    half=[('s_out',outer),('h_leg',[E1,E2]),('s_in',inn)]; ol=half+rev(half)+[('w',[mir(W),W])]; return panels([(0,ol),(1,ol)],ds)
def joints2d(h,M):
    g=lambda n:(M[n]@np.r_[h.J[n][0],1])[[0,2]]; J=dict(shoulder=g('upperarm01.L'),elbow=g('lowerarm01.L'),wrist=g('wrist.L'),hip=g('upperleg01.L'),knee=g('lowerleg01.L'),ankle=g('foot.L')); J['L']=np.linalg.norm(J['wrist']-J['shoulder']); return J
def shoemesh(h,V):
    from mh import pack,fit
    px=pack('proxies/shoes_shoes02.pack'); Pm=np.stack([V[:,0]/h.k,V[:,2]/h.k+h.lo,-V[:,1]/h.k],1); f=px[1]['faceVerts'].reshape(-1,4); return h.tob(fit(px,Pm)),f
FLATP=dict(ang=65)
def flatpose(h,nm): return flat(h,65,62 if nm=='jeans' else 0)
def outline_roll(R,V2,side,tg):
    """rest shape of the open fronts curls outwards over the last 6 cm"""
    c=tg[(0,'c')]; r,Lr=.075,.060
    for sg in (1,-1):
        q=c[c[:,0]*sg>0]; d,_=cKDTree(resample(q[np.argsort(q[:,1])],.004)).query(V2); i=(side==0)&(V2[:,0]*sg>0)&(d<Lr); s=Lr-d[i]; R[i,0]+=sg*(s-r*np.sin(s/r)); R[i,1]-=r*(1-np.cos(s/r))
    return R
PAR=dict(tshirt=dict(mass=.17,bending_stiffness=.25,tension_stiffness=16,compression_stiffness=12,shear_stiffness=6,outer=.004,fric=5),
 jeans=dict(mass=.40,bending_stiffness=1.3,tension_stiffness=40,compression_stiffness=30,shear_stiffness=16,bending_damping=.8,outer=.004,cq=4,quality=8,fric=6),
 jacket_hmong=dict(mass=.32,bending_stiffness=.5,tension_stiffness=30,compression_stiffness=24,shear_stiffness=10,outer=.004,fric=4,quality=8),
 jacket_camo=dict(mass=.40,bending_stiffness=.9,tension_stiffness=35,compression_stiffness=28,shear_stiffness=13,outer=.004,fric=4,quality=8))
def run(nm,ds,S=(6,20,20,46)):
    h=Him(SMILE); fp,mp_,rp=flatpose(h,nm),mid(h),(rest(h) if nm=='jeans' else hang(h)); M0=fp.M(); P0,T0=h.skin(M0); inv=np.linalg.inv(T0); keys=[];Ts=[]; f0=S[0]; nk_=7
    for A,Bp,n in ((fp,mp_,S[1]),(mp_,rp,S[2])):
        for i in range(nk_+1):
            if i==0 and keys: continue
            t=i/nk_; te=t*t*(3-2*t); q=pose.Poser(h); q.rot=pose.lerp_rot(A.rot,Bp.rot,te); q.root=A.root*(1-te)+Bp.root*te; V,T=h.skin(q.M()); keys.append((f0+int(round(n*t)),V)); Ts.append(T@inv)
        f0+=n
    J=joints2d(h,M0); fr=sum(S); reg=h.regions; F=h.faces; V2,side,Fc,Fk,tg=globals()[nm](ds,J); hN=vnormals(P0,F); isj=nm.startswith('jacket'); infl=np.zeros(len(P0)); z=P0[:,2]
    if isj: infl=.007*np.isin(reg,(2,3)).astype(float)+.005*(reg==4)+.002*(reg==5)+.007*np.isin(reg,(2,3,7))*np.clip((J['hip'][1]+.16-z)/.05,0,1)
    if nm=='jeans': infl=.001*np.ones(len(P0))
    if nm=='tshirt': infl=.0015*np.isin(reg,(2,3,4))+.009*np.isin(reg,(2,3,7))*np.clip((J['hip'][1]+.14-z)/.05,0,1)
    Pi=P0+hN*infl[:,None]; rg=(2,3,7,8,9) if nm=='jeans' else (1,2,3,4,5,6,7); BF=F[np.isin(reg[F],rg).all(1)]; u=np.unique(BF); mp=np.full(len(P0),-1); mp[u]=np.arange(len(u)); BF=mp[BF]
    V0=initial(V2,side,Pi[u],BF,gap=dict(tshirt=.016,jeans=.014).get(nm,.022)); V0=prerelax(V0,V2,Fc,Pi[u],BF,.008 if nm=='jeans' else .010,900); Vflat=V0.copy()
    kb=np.where(h.keep)[0]; d,i=cKDTree(P0[kb]).query(V0,k=6); w=1/(d+1e-3); w/=w.sum(1,keepdims=True); ni=kb[i]
    if nm=='jeans': pw=np.clip((V2[:,1]-(V2[:,1].max()-.030))/.006,0,1)
    else:
        from mathutils.bvhtree import BVHTree; from mathutils import Vector
        kk=np.where(np.isin(reg[F],(1,2)).all(1))[0]; nb=BVHTree.FromPolygons(Pi.tolist(),F[kk].tolist()); npt=np.concatenate([v for k,v in tg.items() if k[1]=='n']); dn,_=cKDTree(npt).query(V2); pw=np.clip((.020-dn)/.012,0,1)*.9; hug=V0.copy(); off=dict(tshirt=.004,jacket_hmong=.009,jacket_camo=.014)[nm]
        for i_ in np.where(pw>0)[0]:
            q=nb.find_nearest(Vector(V0[i_])); hug[i_]=np.array(q[0])+np.array(q[1])*off
        V0=np.where((pw>0)[:,None],hug,V0)
    pin=[(1,V0)]+[(k,follow(h,T,ni,w,V0)) for (k,_),T in zip(keys,Ts)]
    col=lambda V,T: (np.einsum('nij,nj->ni',T[:,:3,:3],Pi)+T[:,:3,3])[u]
    bk=[(1,Pi[u])]+[(k,col(V,T)) for (k,V),T in zip(keys,Ts)]
    if nm=='jeans':     # the trainers take part, so the hem breaks and stacks on them
        s0,sf=shoemesh(h,P0); n=len(u); BF=np.r_[BF,sf+n]; bk=[(1,np.r_[bk[0][1],s0])]+[(k,np.r_[X,shoemesh(h,V)[0]]) for (k,X),(_,V) in zip(bk[1:],keys)]
    X=simulate(nm,V2,side,Fc,V0,(bk,BF),fr,pin,pw,PAR[nm],shrink=lambda R,V2,side:(outline_roll(Vflat.copy(),V2,side,tg) if isj else Vflat.copy()))
    np.savez(OUT+nm+'_sim.npz',X=X,F=Fc,U=V2,S=side,K=Fk,V0=Vflat,mS=J['S'],mU=J['U'],**{'tag%d_%s'%k:v for k,v in tg.items()})
if __name__=='__main__': run(sys.argv[1],float(sys.argv[2]))
