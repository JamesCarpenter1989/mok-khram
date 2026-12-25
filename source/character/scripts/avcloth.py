"""avcloth.py <tshirt|jeans|jacket_hmong|jacket_camo>: cut, wrap, simulate from the flat pose into the relaxed A pose"""
import sys; sys.path.insert(0,'/home/claude/hm/char/scripts')
import cloth; from cloth import *; from avbase import flat,rest
OUT='/home/claude/hm/char/avatar/'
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
def tshirt(ds,J):
    sh,a,pn,L=frameJ(J); zt=sh[1]+.077; N=np.array([.064,zt]); S=np.array([.205,zt-.050]); H1=S+a*.215; H2=H1+pn*.180; U=np.array([.236,zt-.265]); B=np.array([.243,zt-.590])
    half=[('s_sh',[N,S]),('s_top',[S,H1]),('h_sl',[H1,H2]),('s_un',bez(H2,U+np.array([.015,.02]),U+np.array([0,-.03]),12)),('s_side',[U+np.array([0,-.03]),B])]
    def ol(d): nl=bez(N,(.064*.72,zt-d),(0,zt-d)); return half+[('h_bot',[B,mir(B)])]+rev(half)+[('n',np.r_[mir(nl),nl[::-1][1:]])]
    return panels([(0,ol(.060)),(1,ol(.012))],ds)
def jacket(ds,J,hem,wid,sl_len,w_arm,w_cuff,nk,fd,open0,open1,hemw):
    sh,a,pn,L=frameJ(J); zt=sh[1]+.086; N=np.array([nk,zt]); S=np.array([.222,zt-.054]); H1=S+a*sl_len; H2=H1+pn*w_cuff; U=np.array([wid,zt-.290]); B=np.array([hemw,zt-hem])
    un=np.array([bez(H2,U+a*.16+pn*.0+np.array([0,-.005]),U+np.array([0,-.035]),24)])[0]
    half=[('s_sh',[N,S]),('s_top',[S,H1]),('h_sl',[H1,H2]),('s_un',un),('s_side',[U+np.array([0,-.035]),B])]
    nb=bez(N,(nk*.72,zt-.012),(0,zt-.012)); C0=np.array([open0,zt-fd]); C1=np.array([open1,zt-hem]); nf=bez(N,(nk*.95,zt-fd*.75),C0)
    back=half+[('h_bot',[B,mir(B)])]+rev(half)+[('n',np.r_[mir(nb),nb[::-1][1:]])]
    left=half+[('h_bot',[B,C1]),('c',[C1,C0]),('n',nf[::-1])]
    right=[('n',mir(nf)),('c',mir([C0,C1])),('h_bot',mir([C1,B]))]+rev(half)
    return panels([(0,left),(0,right),(1,back)],ds)
def jacket_hmong(ds,J): return jacket(ds,J,.475,.262,J['L']-.012,.19,.128,.068,.062,.040,.062,.252)
def jacket_camo(ds,J): return jacket(ds,J,.665,.272,J['L']*.60,.2,.150,.070,.070,.035,.052,.272)
def jeans(ds,J):
    hp,kn,an=J['hip'],J['knee'],J['ankle']; zw=hp[1]+.118; d1=(kn-hp)/np.linalg.norm(kn-hp); d2=(an-kn)/np.linalg.norm(an-kn); o1=np.array([-d1[1],d1[0]]); o2=np.array([-d2[1],d2[0]]); end=an+d2*.012
    W=np.array([.188,zw]); HI=np.array([.222,hp[1]-.03]); K1=kn+o1*.108; K2=kn-o1*.100; E1=end+o2*.103; E2=end-o2*.099; C=np.array([0.,hp[1]-.100])
    outer=np.r_[bez(W,HI+np.array([-.006,.05]),HI),bez(HI,K1+np.array([.010,.16]),K1),[E1]]; inn=np.r_[[E2],bez(K2,K2+(C-K2)*.5+np.array([.010,0]),C)]; half=[('s_out',outer),('h_leg',[E1,E2]),('s_in',inn)]; ol=half+rev(half)+[('w',[mir(W),W])]; return panels([(0,ol),(1,ol)],ds)
def joints2d(h,M):
    g=lambda n:(M[n]@np.r_[h.J[n][0],1])[[0,2]]; J=dict(shoulder=g('upperarm01.L'),elbow=g('lowerarm01.L'),wrist=g('wrist.L'),hip=g('upperleg01.L'),knee=g('lowerleg01.L'),ankle=g('foot.L')); J['L']=np.linalg.norm(J['wrist']-J['shoulder']); return J
def run(nm,ds):
    h=Him(SMILE); fp,rp=flat(h),rest(h); M0=fp.M(); P0,T0=h.skin(M0); inv=np.linalg.inv(T0); nk_=10; S=(10,26,34); keys=[];Ts=[]
    for i in range(nk_+1):
        t=i/nk_; te=t*t*(3-2*t); q=pose.Poser(h); q.rot=pose.lerp_rot(fp.rot,rp.rot,te); q.root=fp.root*(1-te)+rp.root*te; V,T=h.skin(q.M()); keys.append((S[0]+int(round(S[1]*t)),V)); Ts.append(T@inv)
    J=joints2d(h,M0); fr=sum(S); reg=h.regions; F=h.faces; V2,side,Fc,Fk,tg=globals()[nm](ds,J)
    hN=vnormals(P0,F); isj=nm.startswith('jacket')
    infl=np.zeros(len(P0)); 
    if isj: infl=.009*np.isin(reg,(2,3,4)).astype(float)+.002*(reg==5)
    if nm=='jeans': infl=.001*np.ones(len(P0))
    if nm=='tshirt': infl=.0015*np.isin(reg,(2,3,4))
    if isj:   # the T-shirt and waistband underneath
        z=P0[:,2]; infl+=.004*np.isin(reg,(2,3,7))*np.clip((J['hip'][1]+.16-z)/.05,0,1)
    if nm=='tshirt': infl+=.007*np.isin(reg,(2,3,7))*np.clip((J['hip'][1]+.14-P0[:,2])/.05,0,1)
    Pi=P0+hN*infl[:,None]; rg=(2,3,7,8,9) if nm=='jeans' else (1,2,3,4,5,6,7); fk=np.isin(reg[F],rg).all(1)
    if nm!='jeans': fk&=~np.isin(reg[F],(6,)).any(1)|isj
    BF=F[fk]; u=np.unique(BF); mp=np.full(len(P0),-1); mp[u]=np.arange(len(u)); BF=mp[BF]
    gap=dict(tshirt=.016,jeans=.012).get(nm,.022); V0=initial(V2,side,Pi[u],BF,gap=gap)
    cl=.007 if nm=='jeans' else .010
    V0=prerelax(V0,V2,Fc,Pi[u],BF,cl,900)
    kb=np.where(h.keep)[0]; d,i=cKDTree(P0[kb]).query(V0,k=6); w=1/(d+1e-3); w/=w.sum(1,keepdims=True); ni=kb[i]
    if nm=='jeans': pw=np.clip((V2[:,1]-(V2[:,1].max()-.030))/.006,0,1); hug=V0
    else:
        from mathutils.bvhtree import BVHTree; from mathutils import Vector
        kk=np.where(np.isin(reg[F],(1,2)).all(1))[0]; nb=BVHTree.FromPolygons(Pi.tolist(),F[kk].tolist()); npt=np.concatenate([v for k,v in tg.items() if k[1]=='n']); dn,_=cKDTree(npt).query(V2); pw=np.clip((.026-dn)/.016,0,1)*.9; hug=V0.copy()
        for i_ in np.where(pw>0)[0]:
            q=nb.find_nearest(Vector(V0[i_])); hug[i_]=np.array(q[0])+np.array(q[1])*(.004 if nm=='tshirt' else .008)
        V0=np.where((pw>0)[:,None],hug,V0)
    pin=[(1,V0)]+[(k,follow(h,T,ni,w,V0)) for (k,_),T in zip(keys,Ts)]
    bk=[(1,Pi[u])]+[(k,(np.einsum('nij,nj->ni',T[:,:3,:3],Pi)+T[:,:3,3])[u]) for (k,_),T in zip(keys,Ts)]
    par=dict(tshirt=dict(TEE,bending_stiffness=.5,mass=.17),jeans=dict(mass=.42,bending_stiffness=5.,tension_stiffness=40,compression_stiffness=32,shear_stiffness=20,bending_damping=1.,outer=.004,cq=4,quality=8),jacket_hmong=dict(mass=.32,bending_stiffness=4.,tension_stiffness=35,compression_stiffness=30,shear_stiffness=16,outer=.004,fric=6,quality=8),jacket_camo=dict(mass=.32,bending_stiffness=3.,tension_stiffness=35,compression_stiffness=28,shear_stiffness=15,outer=.004,fric=6,quality=8))[nm]
    X=simulate(nm,V2,side,Fc,V0,(bk,BF),fr,pin,pw,par)
    np.savez(OUT+nm+'_sim.npz',X=X,F=Fc,U=V2,S=side,K=Fk,**{'tag%d_%s'%k:v for k,v in tg.items()})
if __name__=='__main__': run(sys.argv[1],float(sys.argv[2]))
