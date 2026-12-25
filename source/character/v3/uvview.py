import cv2,numpy as np
from ict import *; import json
a=cv2.imread('/home/claude/hm/npm/ara3d-data-1.4.0/package/assets/textures/skin_young_asian_male_bare.jpg')
c=a[830:1290,1590:2048]; r=cv2.rotate(c,cv2.ROTATE_90_CLOCKWISE); print(r.shape); r=cv2.resize(r,None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC)
for i in range(0,460,20):
    q=int(i*2.4); cv2.line(r,(q,0),(q,r.shape[0]),(0,0,0) if i%100==0 else (200,200,200),1); cv2.line(r,(0,q),(r.shape[1],q),(0,0,0) if i%100==0 else (200,200,200),1); cv2.putText(r,str(i),(q,10),0,.35,(0,0,255)); cv2.putText(r,str(i),(0,q+10),0,.35,(0,0,255))
cv2.imwrite('/tmp/w/mhf.png',r)
o=load(); LM=np.array(json.load(open(D+'vertex_indices.json'))['idx_to_landmark_verts']); f=o['F'][o['M']==0]; ft=o['FT'][o['M']==0]; vt=np.zeros((9409,2)); k=ft>=0; vt[f[k]]=o['VT'][ft[k]]
im=np.full((900,900,3),255,np.uint8)
for q in ft:
    p=(o['VT'][q[q>=0]]*[900,-900]+[0,900]).astype(int); cv2.polylines(im,[p],True,(200,200,200),1)
for i,v in enumerate(LM): p=(vt[v]*[900,-900]+[0,900]).astype(int); cv2.circle(im,tuple(map(int,p)),2,(0,0,255),-1); cv2.putText(im,str(i),tuple(map(int,p)),0,.35,(255,0,0))
cv2.imwrite('/tmp/w/ictuv.png',im)
