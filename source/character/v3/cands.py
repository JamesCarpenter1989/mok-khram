import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from facegen import *
from PIL import Image,ImageDraw
def T(**k): d=dict(BASE); [d.__setitem__(a,(b,d[a][1])) for a,b in k.items()]; return d
C=dict(A=(T(),None,{}),B=(T(face_w=13.7,eyechin=11.4,gonial_w=10.7,nose_len=4.7,chin=3.45),1,dict(lid=.8)),C=(T(face_w=14.3,eyechin=10.9,gonial_w=11.0,cheek_z=-1.9,eye_h=.92,nose_w=2.8),2,dict(epi=1.2)),
 D=(T(gonial_w=11.4,chin=3.5,chin_z=-.4,bridge=1.35,bridge2=2.05,mouth_w=5.05),5,dict(lid=.7,epi=.7)),E=(T(face_w=14.0,eye_w=2.98,eye_h=.98,tilt=.32,uplip=.80,lolip=.92),8,{}),F=(T(face_w=14.5,eyechin=11.3,gonial_w=11.3,cheek_z=-1.8,bridge=1.2,lip_z=.35),12,dict(lid=1.1)))
for k in sys.argv[1]:
    tg,sd,p=C[k]; candidate(k,tg,sd,p,w=340,h=425,spp=16)
