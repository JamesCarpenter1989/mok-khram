from himlib import *
def nz(a): a=np.asarray(a,float); return a/np.linalg.norm(a)
def frame(d,n):
    d=nz(d); n=np.asarray(n,float); n=nz(n-d*(n@d)); return np.stack([d,n,np.cross(d,n)],1)
class Poser:
    def __init__(s,h): s.h=h; s.rot={}; s.root=np.zeros(3)
    def par(s,n): return next(b['parent'] for b in s.h.bones if b['name']==n)
    def M(s): return s.h.pose(s.rot,s.root)
    def world(s,n): return s.M()[n]
    def head(s,n): return (s.world(n)@np.r_[s.h.J[n][0],1])[:3]
    def setw(s,n,W):
        """set world rotation"""
        p=s.par(n); P=s.M()[p][:3,:3] if p else np.eye(3); s.rot[n]=P.T@W
    def rel(s,n,axis,deg):  s.rot[n]=rotm(axis,deg)@s.rot.get(n,np.eye(3))
    def limb(s,a,b,c,T,pole,rest_n):
        """two-bone IK. a,b,c joint-start bone names; T target of c; pole: world dir the middle joint points to"""
        h=s.h; A=s.head(a); l1=np.linalg.norm(h.J[b][0]-h.J[a][0]); l2=np.linalg.norm(h.J[c][0]-h.J[b][0]); T=np.asarray(T,float)
        D=np.linalg.norm(T-A); D2=min(D,(l1+l2)*.9985); u=nz(T-A); T=A+u*D2
        x=(l1*l1-l2*l2+D2*D2)/(2*D2); y=math.sqrt(max(0,l1*l1-x*x)); pv=np.asarray(pole,float); pv=nz(pv-u*(pv@u)); E=A+u*x+pv*y
        d1r=h.J[b][0]-h.J[a][0]; d2r=h.J[c][0]-h.J[b][0]
        n=np.cross(E-A,T-E); rn=rest_n
        if np.linalg.norm(n)<1e-6: n=np.cross(u,pv)
        W1=frame(E-A,n)@frame(d1r,rn).T; s.setw(a,W1); W2=frame(T-E,n)@frame(d2r,rn).T; s.setw(b,W2)
        return E,T,D
    def arm(s,sd,T,pole):
        J=s.h.J; a,b,c=('upperarm01.'+sd,'lowerarm01.'+sd,'wrist.'+sd); n=np.cross(J[b][0]-J[a][0],J[c][0]-J[b][0]); return s.limb(a,b,c,T,pole,n)
    def leg(s,sd,T,pole):
        J=s.h.J; a,b,c=('upperleg01.'+sd,'lowerleg01.'+sd,'foot.'+sd); d=J[b][0]-J[a][0]; n=np.cross(d,np.array([0,-1.,0]))*-1  # knee toward -Y
        n=np.cross(d+np.array([0,-.2,0]),(J[c][0]-J[b][0])+np.array([0,.2,0])); return s.limb(a,b,c,T,pole,n)
    def hand(s,sd,fing,palm):
        """fing: world direction of the fingers; palm: world direction the palm faces"""
        J=s.h.J; f=nz(J['finger3-1.'+sd][0]-J['wrist.'+sd][0]); a=J['finger2-1.'+sd][0]-J['wrist.'+sd][0]; b=J['finger5-1.'+sd][0]-J['wrist.'+sd][0]
        pn=np.cross(a,b); pn=nz(pn)*(1 if sd=='R' else -1); s.pn=getattr(s,'pn_',{}) ; s.pn_=s.pn; s.pn_[sd]=pn
        W=frame(fing,palm)@frame(f,pn).T
        # spread the twist over the forearm
        lo='lowerarm01.'+sd; W0=s.world(lo)[:3,:3]; rel=W@W0.T; ax=nz(J['wrist.'+sd][0]-J[lo][0]); axw=W0@ax
        q=np.array([rel[2,1]-rel[1,2],rel[0,2]-rel[2,0],rel[1,0]-rel[0,1]]); w=1+np.trace(rel); tw=2*math.atan2(q@axw,w); 
        s.setw('lowerarm02.'+sd,rotm(axw,math.degrees(tw)*.55)@W0); s.setw('wrist.'+sd,W); s.twist=math.degrees(tw)
    def curl(s,sd,ang,thumb=(10,10,10),spread=(0,0,0,0),opp=0):
        J=s.h.J; pn=s.pn_[sd]
        for i,k in enumerate((2,3,4,5)):
            A=ang[i] if isinstance(ang[0],(tuple,list)) else ang
            for q in range(3):
                n='finger%d-%d.%s'%(k,q+1,sd); d=nz(J[n][1]-J[n][0]); ax=np.cross(d,pn); R=rotm(ax,A[q])
                if q==0: R=R@rotm(pn,spread[i]*(1 if sd=='R' else -1))
                s.rot[n]=R
        # thumb flexes across the palm
        for q in range(3):
            n='finger1-%d.%s'%(q+1,sd); d=nz(J[n][1]-J[n][0]); toidx=J['finger4-1.'+sd][0]-J['finger1-1.'+sd][0]; ax=np.cross(d,nz(toidx+pn*.03)); s.rot[n]=rotm(ax,thumb[q])
        if opp: n='finger1-1.'+sd; s.rot[n]=rotm(nz(J['finger3-1.'+sd][0]-J['wrist.'+sd][0]),opp*(1 if sd=='L' else -1))@s.rot[n]
    def look(s,target,neck=.45,roll=0):
        """turn neck+head so the face points at target"""
        H=s.head('eye.L')*.5+s.head('eye.R')*.5; d=nz(np.asarray(target)-H); W0=s.world('spine01')[:3,:3]
        f0=nz(W0@np.array([0,-1,0])); W=frame(d,(0,0,1))@frame((0,-1,0),(0,0,1)).T; W=W@rotm((0,-1,0),roll)
        from scipy.spatial.transform import Rotation as Ro, Slerp
        sl=Slerp([0,1],Ro.from_matrix([W0,W])); 
        for n,t in (('neck01',neck*.35),('neck02',neck*.7),('neck03',neck),('head',1)): s.setw(n,sl(t).as_matrix())
def spine(p,pitch,yaw=0,roll=0,root=0):
    """distribute forward bend over the spine (deg, + = forward)"""
    p.setw('root',rotm((0,0,1),yaw*.2)@rotm((1,0,0),root))
    for i,n in enumerate(('spine05','spine04','spine03','spine02','spine01')):
        f=(i+1)/5; p.setw(n,rotm((0,0,1),yaw*(.2+.8*f))@rotm((0,1,0),roll*f)@rotm((1,0,0),root+pitch*f))
def lerp_rot(ra,rb,t):
    from scipy.spatial.transform import Rotation as Ro, Slerp
    o={}
    for n in set(ra)|set(rb):
        A=ra.get(n,np.eye(3)); B=rb.get(n,np.eye(3)); o[n]=Slerp([0,1],Ro.from_matrix([A,B]))(t).as_matrix()
    return o
SOLE=.018
# ------------------------------------------------------------------ poses
def sit(h):
    p=Poser(h); hip=(h.J['upperleg01.L'][0]+h.J['upperleg01.R'][0])/2
    tgt=np.array([.015,.135,.492]); spine(p,29,yaw=3,roll=1.5,root=6); p.root=np.zeros(3); p.root=tgt-(p.head('upperleg01.L')+p.head('upperleg01.R'))/2
    al=h.J['foot.L'][0][2]+SOLE
    p.leg('L',(.165,-.335,al),(.32,-1,.9)); p.leg('R',(-.175,-.27,al),(-.36,-1,.9))
    for sd,yaw in (('L',14),('R',-17)): p.setw('foot.'+sd,rotm((0,0,1),yaw))
    # clavicles forward a touch
    p.rel('clavicle.L',(0,0,1),-8); p.rel('clavicle.R',(0,0,1),8)
    p.arm('L',(.062,-.408,.560),(1,.1,-.25)); p.arm('R',(-.066,-.338,.560),(-1,.1,-.25))
    p.hand('L',(-.78,-.22,-.50),(-.22,.95,-.05)); p.curl('L',[(20,26,16),(24,30,18),(28,32,20),(32,34,22)],thumb=(6,10,14),spread=(-5,-1,3,7))
    p.hand('R',(.74,-.30,-.52),(.30,.92,-.10)); p.curl('R',[(30,34,18),(36,40,20),(42,42,22),(46,44,24)],thumb=(4,10,14),spread=(-6,-1,4,9))
    p.look((.25,-1.9,1.05),roll=-4); p.gaze=np.array([.25,-1.9,1.05])
    return p
def grip(p,sd,pt,thumb,fh,pole,ang=((52,72,42),(54,74,42),(56,74,42),(60,72,40)),th=(18,22,22),d=(.080,.030),opp=25):
    """close a hand round a handle passing through pt; thumb = world direction the thumb points along the handle"""
    a=nz(thumb); f=np.asarray(fh,float); f=nz(f-a*(f@a)); pn=np.cross(a,f) if sd=='R' else np.cross(f,a)
    W=np.asarray(pt,float)-f*d[0]-pn*d[1]; E,T,D=p.arm(sd,W,pole); p.hand(sd,f,pn); p.curl(sd,ang,thumb=th,opp=opp)
    print(sd,'reach',round(D,3),'miss mm',round(1000*np.linalg.norm(p.head('wrist.'+sd)-W),1),'hand',(W).round(3),'twist',round(p.twist)); return pn
CHOP=dict(a=np.array([-.50,.06,.86]),p0=np.array([-.005,-.400,1.095]),L=.74)
def chop(h):
    p=Poser(h); spine(p,5,yaw=-7,roll=-1,root=2); al=h.J['foot.L'][0][2]+SOLE
    hip=np.array([0,.03,h.J['upperleg01.L'][0][2]-.028]); p.root=np.zeros(3); p.root=hip-(p.head('upperleg01.L')+p.head('upperleg01.R'))/2
    p.leg('L',(.21,-.09,al),(.30,-1,0)); p.leg('R',(-.21,.10,al),(-.42,-1,0)); p.setw('foot.L',rotm((0,0,1),10)); p.setw('foot.R',rotm((0,0,1),-24))
    a=nz(CHOP['a']); q=CHOP['p0']
    p.rel('clavicle.R',(0,1,0),6); 
    grip(p,'L',q+a*.055,a,(-.25,-1,.10),(.8,.35,-.7)); grip(p,'R',q+a*.36,a,(.25,-1,.0),(-.9,.25,-.6))
    p.look((.0,-1.45,.80),neck=.5); p.gaze=np.array([0,-.75,.35]); return p
RAKE=dict(tip=np.array([-.24,-1.32,.035]),end=np.array([.10,-.25,1.06]))
def rake(h):
    p=Poser(h); spine(p,24,yaw=12,roll=-3,root=11); al=h.J['foot.L'][0][2]+SOLE
    hip=np.array([.0,.10,h.J['upperleg01.L'][0][2]-.035]); p.root=np.zeros(3); p.root=hip-(p.head('upperleg01.L')+p.head('upperleg01.R'))/2
    p.leg('L',(.15,-.20,al),(.22,-1,0)); p.leg('R',(-.15,.14,al),(-.3,-1,0)); p.setw('foot.L',rotm((0,0,1),8)); p.setw('foot.R',rotm((0,0,1),-20))
    e=RAKE['end']; b=nz(e-RAKE['tip']); L=np.linalg.norm(e-RAKE['tip']); 
    grip(p,'L',e-b*.13,b,(-.8,-.45,-.45),(1,.35,-.1)); grip(p,'R',e-b*.33,b,(.75,-.5,-.5),(-1,.25,-.2))
    p.look((1.15,-2.6,1.12),neck=.5,roll=3); p.gaze=np.array([1.6,-2.6,1.4]); return p
def props(nm,p):
    import props as PR
    return PR.axe(nz(CHOP['a']),CHOP['p0'],CHOP['L']) if nm=='chop' else PR.rake(RAKE['tip'],RAKE['end']) if nm=='rake' else []
