"""Leng avatar: base body in the relaxed A rest pose, target skeleton, smooth weight field"""
import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from himlib import *; import pose
from pose import Poser,nz
def flat(h,ang=65,foot=0):
    """arms straight in the frontal plane, ang deg from vertical; toes pointed so trouser legs can go on over the shoe"""
    p=Poser(h)
    for sd,sg in (('L',1),('R',-1)):
        A=p.head('upperarm01.'+sd); d=nz([sg*np.sin(np.radians(ang)),0,-np.cos(np.radians(ang))]); L=sum(np.linalg.norm(h.J[b][0]-h.J[a][0]) for a,b in (('upperarm01.'+sd,'lowerarm01.'+sd),('lowerarm01.'+sd,'wrist.'+sd)))
        p.arm(sd,A+d*L*.996,(0,1,.0)); p.hand(sd,d,(-sg*.35,.75,-.5)); p.curl(sd,(4,6,4),thumb=(2,3,3))
        if foot: p.setw('foot.'+sd,rotm((1,0,0),foot))
    return p
def rest(h):
    """relaxed A pose"""
    p=Poser(h); al=h.J['foot.L'][0][2]; hip=(h.J['upperleg01.L'][0]+h.J['upperleg01.R'][0])/2
    p.root=np.array([0,0,0.]); kn=0
    for sd,sg in (('L',1),('R',-1)):
        H=p.head('upperleg01.'+sd); p.leg(sd,(sg*.135,H[1]+.018,al),(sg*.12,-1,0)); p.setw('foot.'+sd,rotm((0,0,1),0))
        A=p.head('upperarm01.'+sd); L=sum(np.linalg.norm(h.J[b][0]-h.J[a][0]) for a,b in (('upperarm01.'+sd,'lowerarm01.'+sd),('lowerarm01.'+sd,'wrist.'+sd)))
        d=nz([sg*np.sin(np.radians(35)),-.14,-np.cos(np.radians(35))]); p.arm(sd,A+d*L*.985,(sg*.45,1,-.1)); p.hand(sd,nz([sg*.42,-.22,-1]),(-sg*.80,.18,-.35)); p.curl(sd,((8,12,8),(11,15,10),(14,17,11),(17,19,12)),thumb=(4,8,8),spread=(-2,0,1,3))
    return p
def hang(h,out=15):
    """arms hanging beside the body, elbows soft: the pose the tops are draped in (un-posed to the bind pose afterwards)"""
    p=rest(h)
    for sd,sg in (('L',1),('R',-1)):
        A=p.head('upperarm01.'+sd); L=sum(np.linalg.norm(h.J[b][0]-h.J[a][0]) for a,b in (('upperarm01.'+sd,'lowerarm01.'+sd),('lowerarm01.'+sd,'wrist.'+sd))); o=np.radians(out)
        d=nz([sg*np.sin(o),-.13,-np.cos(o)]); p.arm(sd,A+d*L*.985,(sg*.35,1,-.1)); p.hand(sd,nz([sg*.15,-.22,-1]),(-sg*.85,.10,-.15)); p.curl(sd,((8,12,8),(11,15,10),(14,17,11),(17,19,12)),thumb=(4,8,8),spread=(-2,0,1,3))
    return p
def mid(h):
    """arms bent, knees soft: worked into the cloth so that creases stay at elbow, knee and seat"""
    p=rest(h); al=h.J['foot.L'][0][2]
    p.root=np.array([0,.0,-.045])
    for sd,sg in (('L',1),('R',-1)):
        H=p.head('upperleg01.'+sd); p.leg(sd,(sg*.14,H[1]+.02,al),(sg*.15,-1,0)); p.setw('foot.'+sd,np.eye(3)); A=p.head('upperarm01.'+sd); p.arm(sd,A+np.array([sg*.17,-.26,-.27]),(sg*.8,.5,-.6)); p.hand(sd,nz([sg*.05,-1,-.35]),(-sg,.0,-.2)); p.curl(sd,(12,15,10),thumb=(4,8,8))
    return p
NAMES={}
def jmap():
    m={'root':'Hips','spine05':'Spine','spine04':'Spine','spine03':'Spine1','spine02':'Spine2','spine01':'Spine2','neck01':'Neck','neck02':'Neck','neck03':'Neck'}
    for s,S in (('L','Left'),('R','Right')):
        m.update({f'pelvis.{s}':'Hips',f'breast.{s}':'Spine2',f'clavicle.{s}':S+'Shoulder',f'shoulder01.{s}':S+'Shoulder',f'upperarm01.{s}':S+'Arm',f'upperarm02.{s}':S+'Arm',f'lowerarm01.{s}':S+'ForeArm',f'lowerarm02.{s}':S+'ForeArm',f'wrist.{s}':S+'Hand',f'upperleg01.{s}':S+'UpLeg',f'upperleg02.{s}':S+'UpLeg',f'lowerleg01.{s}':S+'Leg',f'lowerleg02.{s}':S+'Leg',f'foot.{s}':S+'Foot'})
        for i in range(1,5): m[f'metacarpal{i}.{s}']=S+'Hand'
        for i,f in enumerate(('Thumb','Index','Middle','Ring','Pinky')):
            for k in (1,2,3): m[f'finger{i+1}-{k}.{s}']=f'{S}Hand{f}{k}'; 
        for i in range(1,6):
            for k in (1,2,3): m[f'toe{i}-{k}.{s}']=S+'Toe'
    return m
PAR={'Hips':None,'Spine':'Hips','Spine1':'Spine','Spine2':'Spine1','Neck':'Spine2','Head':'Neck','EyeL':'Head','EyeR':'Head'}
for S in ('Left','Right'):
    PAR.update({S+'Shoulder':'Spine2',S+'Arm':S+'Shoulder',S+'ForeArm':S+'Arm',S+'Hand':S+'ForeArm',S+'UpLeg':'Hips',S+'Leg':S+'UpLeg',S+'Foot':S+'Leg',S+'Toe':S+'Foot'})
    for f in ('Thumb','Index','Middle','Ring','Pinky'):
        for k in (1,2,3): PAR[f'{S}Hand{f}{k}']=S+'Hand' if k==1 else f'{S}Hand{f}{k-1}'
JN=list(PAR)
class Base:
    def __init__(s):
        s.h=h=Him(SMILE); s.p=rest(h); s.M=s.p.M(); s.V,s.T=h.skin(s.M); s.lift=-s.V[h.keep][:,2].min(); 
        jm=jmap(); W=np.zeros((len(h.P),len(JN))); 
        for v,b,w in zip(h.wv,h.wb,h.ww): W[v,JN.index(jm.get(h.bones[b]['name'],'Head'))]+=w
        sp=[JN.index(n) for n in ('Hips','Spine','Spine1','Spine2')]; tot=W[:,sp].sum(1); z=s.V[:,2]; st=lambda c,r:np.clip((z-c+r)/(2*r),0,1)**2*(3-2*np.clip((z-c+r)/(2*r),0,1))
        a,b_,c_=st(1.0,.075),st(1.11,.065),st(1.225,.07); W[:,sp]=tot[:,None]*np.stack([1-a,a*(1-b_),a*b_*(1-c_),a*b_*c_],1)
        s.W=W/np.maximum(W.sum(1,keepdims=True),1e-9)
        g=lambda n:(s.M[n]@np.r_[h.J[n][0],1])[:3]; s.J={}
        src={'Hips':'root','Spine':'spine05','Spine1':'spine03','Spine2':'spine02','Neck':'neck01','Head':'head'}
        for sd,S in (('L','Left'),('R','Right')):
            src.update({S+'Shoulder':'clavicle.'+sd,S+'Arm':'upperarm01.'+sd,S+'ForeArm':'lowerarm01.'+sd,S+'Hand':'wrist.'+sd,S+'UpLeg':'upperleg01.'+sd,S+'Leg':'lowerleg01.'+sd,S+'Foot':'foot.'+sd,S+'Toe':'toe2-1.'+sd})
            for i,f in enumerate(('Thumb','Index','Middle','Ring','Pinky')):
                for k in (1,2,3): src[f'{S}Hand{f}{k}']=f'finger{i+1}-{k}.{sd}'
        for k,v in src.items(): s.J[k]=g(v)
        s.J['Hips']=np.array([0,s.J['LeftUpLeg'][1],s.J['LeftUpLeg'][2]+.03])
        s.J['Spine']=np.array([0,.012,1.0]); s.J['Spine1']=np.array([0,.022,1.11]); s.J['Spine2']=np.array([0,.028,1.225])
        from scipy.spatial import cKDTree; k=np.where(h.keep&(h.regions!=0))[0]; s.fi=k; s.kd=cKDTree(s.V[k])
    def field(s,X,sig=.022,k=40,block=None):
        """smooth weight field shared by every garment layer"""
        d,i=s.kd.query(X,k=k); w=np.exp(-((d-d[:,:1])/sig)**2); w/=w.sum(1,keepdims=True); return (s.W[s.fi[i]]*w[...,None]).sum(1)
if __name__=='__main__':
    from parts import mesh_obj,newmat; from render import *; import bpy
    b=Base(); h=b.h; print('lift',b.lift,{k:v.round(3).tolist() for k,v in b.J.items() if 'Hand' not in k or k.endswith('Hand')})
    f=flat(h); VF,_=h.skin(f.M()); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; m,_,_,bs=newmat('c'); bs.inputs[0].default_value=(.5,.33,.24,1)
    for X,dx in ((b.V,0),(VF,1.3)): sc.collection.objects.link(mesh_obj('b',X+[dx,0,0],h.faces,None,m,1))
    light(sc); shot(sc,(.65,-5.4,1.1),(.65,0,.85),'/tmp/w/base.png',640,480,10,70)
