import json
from ict import *
from scipy.spatial import cKDTree
o=load(); V0=o['V']; I=o['I'].astype(float); LM=np.array(json.load(open(D+'vertex_indices.json'))['idx_to_landmark_verts'])
NF=14062
_,MIR=cKDTree(V0).query(V0*[-1,1,1]); S=np.array([-1,1,1.])
Is=(I+I[:,MIR]*S)/2; Ia=I-Is; V0s=(V0+V0[MIR]*S)/2
fr=np.arange(9409)
def near(p): return fr[np.argmin(((V0[fr]-p)**2).sum(1))]
yec=V0[LM][[36,39,42,45],1].mean()
c=fr[(np.abs(V0[fr,1]-(yec-2.6))<.5)&(V0[fr,2]>1.5)&(V0[fr,0]>0)]; z=c[np.argmax(V0[c,0]-.25*np.abs(V0[c,2]-4))]; ZYG=(z,MIR[z])
CHZ=near(np.array([0,V0[LM[8],1]+.9,V0[LM[8],2]+.5])); CK=np.array([near([4.4,yec-2.7,8.5]),near([-4.4,yec-2.7,8.5])]); HAIR=near([0,yec+7.0,9]); FH=near([0,yec+4.6,10])
allv=np.arange(NF); c=allv[(np.abs(V0[allv,1]+12.5)<.6)]; nk=c[np.argmax(V0[c,0])]; NK=(nk,MIR[nk])
def M(P):
    l=P[LM]; n=lambda a,b:np.linalg.norm(l[a]-l[b]); m={}; ec=(l[36]+l[39]+l[42]+l[45])/4
    m['face_w']=P[ZYG[0],0]-P[ZYG[1],0]; m['gonial_w']=l[12,0]-l[4,0]
    m['icd']=l[42,0]-l[39,0]; m['eye_w']=n(42,45); m['eye_h']=(l[43,1]+l[44,1]-l[46,1]-l[47,1])/2; m['tilt']=l[45,1]-l[42,1]
    m['nose_w']=l[35,0]-l[31,0]; m['nose_len']=ec[1]-l[33,1]; m['nose_proj']=l[30,2]-l[33,2]; m['bridge']=l[27,2]-(l[42,2]+l[39,2])/2; m['bridge2']=l[28,2]-(l[42,2]+l[39,2])/2
    m['mouth_w']=l[54,0]-l[48,0]; m['uplip']=(l[50,1]+l[52,1])/2-l[62,1]; m['lolip']=l[66,1]-l[57,1]; m['philtrum']=l[33,1]-l[51,1]; m['chin']=l[57,1]-l[8,1]
    m['lip_part']=l[62,1]-l[66,1]; m['browh']=(l[24,1]+l[23,1])/2-(l[43,1]+l[44,1])/2; m['browtilt']=l[26,1]-l[22,1]; m['eyechin']=ec[1]-l[8,1]
    m['lip_z']=l[51,2]-l[33,2]; m['chin_z']=P[CHZ,2]-l[57,2]; m['cheek_z']=(P[CK,2].mean()-l[33,2]); m['fore']=P[HAIR,1]-ec[1]; m['neck_w']=P[NK[0],0]-P[NK[1],0]; m['fore_z']=P[FH,2]-l[27,2]
    return m
if __name__=='__main__':
    print(np.abs(V0[MIR]*S-V0).max())
    for k,v in M(V0s).items():
        g=np.array([M(V0s+3*Is[i])[k]-v for i in range(100)])/3; print(k,round(v,2),'sd',round(np.sqrt((g**2).sum()),2))
    print('verts',V0[[ZYG[0],CHZ,CK[0],HAIR,FH,NK[0]]].round(1).tolist())
BASE=dict(face_w=(14.0,.2),gonial_w=(10.9,.25),icd=(3.42,.08),eye_w=(2.90,.07),eye_h=(.93,.03),tilt=(.27,.04),nose_w=(2.72,.08),nose_len=(4.55,.12),nose_proj=(1.38,.08),bridge=(1.10,.12),bridge2=(1.82,.12),
 mouth_w=(4.95,.12),uplip=(.84,.05),lolip=(.98,.05),philtrum=(1.30,.06),chin=(3.30,.12),lip_part=(.02,.03),browh=(2.25,.1),browtilt=(-.62,.08),eyechin=(11.05,.2),lip_z=(.42,.12),chin_z=(-.65,.15),cheek_z=(-2.05,.15),fore=(7.1,.15),fore_z=(-.35,.2))
def fit(tg,seed=None,prior=.55,reg=.55):
    r=np.random.default_rng(seed); w0=np.zeros(100) if seed is None else np.clip(r.normal(size=100)*prior,-1.1,1.1); ks=list(tg); w=w0.copy()
    for it in range(4):
        P=V0s+np.tensordot(w,Is,1); m=M(P); f=np.array([(m[k]-tg[k][0])/tg[k][1] for k in ks])
        J=np.array([[(a[k]-m[k])/.5/tg[k][1] for k in ks] for a in (M(P+.5*Is[i]) for i in range(100))]).T
        A=np.r_[J,np.eye(100)/reg]; b=np.r_[-f+J@w,w0/reg]; w=np.clip(np.linalg.lstsq(A,b,rcond=None)[0],-1.5,1.5)
    P=V0s+np.tensordot(w,Is,1); m=M(P); print('fit seed',seed,'|w|max',np.abs(w).max().round(2),{k:(round(float(m[k]),2),tg[k][0]) for k in ks if abs(m[k]-tg[k][0])>1.3*tg[k][1]}); return w,P
