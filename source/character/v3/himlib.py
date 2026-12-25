"""Body shape + numpy skinning. Output coordinates: Blender metres, Z up, facing -Y."""
from mh import *
import math
FACE={}
exec(open('/home/claude/hm/work_leng/build/scripts/face_weights.py').read())
class Him:
    def __init__(s,extra=None):
        m=s.m=MH(); s.p0=m.shape({**WEIGHTS,**(extra or {})})
        s.keep=m.b['regions']!=255; b=s.p0[s.keep]
        s.lo=b[:,1].min(); s.k=1.70/(b[:,1].max()-s.lo)
        s.P=s.tob(s.p0)
        s.bones=m.meta['bones']; s.bi={b['name']:i for i,b in enumerate(s.bones)}
        s.J={}
        for b in s.bones: s.J[b['name']]=(s.P[m.meta['joints'][b['head']]].mean(0),s.P[m.meta['joints'][b['tail']]].mean(0))
        # dense-ish weights (n x 4+)
        off=m.b['wOff'].astype(int); s.wv=np.repeat(np.arange(len(off)-1),np.diff(off)); s.wb=m.b['wBone'].astype(int); s.ww=m.b['wVal']
        s.order=[]; done=set()
        while len(s.order)<len(s.bones):
            for b in s.bones:
                if b['name'] not in done and (b['parent'] is None or b['parent'] in done): s.order.append(b); done.add(b['name'])
        fk=s.keep[m.faces].all(1); s.faces=m.faces[fk]; s.fuv=m.fuv[fk]
        s.regions=m.b['regions']
    def tob(s,q):
        q=(q-np.array([0,s.lo,0]))*s.k; return np.stack([q[:,0],-q[:,2],q[:,1]],1)
    def proxy(s,f):
        px=pack(f); return px,s.tob(fit(px,s.p0))
    def pose(s,rot,root=(0,0,0)):
        """rot: {bone: 3x3 WORLD-frame delta rotation applied on top of the parent's delta}. returns per-bone 4x4"""
        M={}
        for b in s.order:
            n=b['name']; h=s.J[n][0]; Pm=M[b['parent']] if b['parent'] else np.eye(4)
            R=rot.get(n)
            L=np.eye(4)
            if R is not None: L[:3,:3]=R; L[:3,3]=h-R@h
            M[n]=Pm@L
            if b['parent'] is None: 
                T=np.eye(4); T[:3,3]=root; M[n]=T@M[n]
        return M
    def skin(s,M,V=None,wv=None,wb=None,ww=None,N=None):
        V=s.P if V is None else V
        zc=np.interp(V[:,1],[-.15,-.10,-.05,.02],[1.492,1.502,1.525,1.545]); f=np.clip((V[:,2]-zc)/.022,0,1); f=f*f*(3-2*f)   # face, mouth cavity and skull move rigidly with the head
        wv=s.wv if wv is None else wv; wb=s.wb if wb is None else wb; ww=s.ww if ww is None else ww
        A=np.stack([M[b['name']] for b in s.bones])
        # linear blend + quaternion rotation blend for the volume of twists
        T=np.zeros((len(V),4,4)); np.add.at(T,wv,A[wb]*ww[:,None,None])
        T=T/np.maximum(T[:,3:4,3:4],1e-6); T=T*(1-f[:,None,None])+M['head'][None]*f[:,None,None]
        return np.einsum('nij,nj->ni',T[:,:3,:3],V)+T[:,:3,3], T
def rotm(axis,deg):
    a=np.asarray(axis,float); a=a/np.linalg.norm(a); t=math.radians(deg); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]])
    return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def align(a,b):
    a=np.asarray(a,float);b=np.asarray(b,float);a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); c=a@b; v=np.cross(a,b)
    if np.linalg.norm(v)<1e-9: return np.eye(3)
    return rotm(v,math.degrees(math.atan2(np.linalg.norm(v),c)))
