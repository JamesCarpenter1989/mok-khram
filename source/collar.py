# fuller neck, collar and neckline drawn in to it
import sys;sys.path.insert(0,'/tmp')
import numpy as np
from glb import G
g=G('/home/claude/hm/live/before_collar/leng.glb');CZ=.02
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fatter(P):
    x,y,z=P.T;w=ss(1.40,1.435,y)*(1-ss(1.485,1.535,y))*(1-ss(.045,.085,z))*(1-ss(.075,.10,np.hypot(x,z-CZ)))
    P[:,0]*=1+.19*w;P[:,2]=.012+(z-.012)*(1+.13*w*(z<.012))
def draw(P):
    x,y,z=P[:,0].copy(),P[:,1],P[:,2].copy();r=np.hypot(x,z-CZ);w=ss(1.395,1.452,y)*(1-ss(.105,.19,r));f=1-.235*w;P[:,0]=x*f;P[:,2]=CZ+(z-CZ)*f
for m in g.j['meshes']:
    for p in m['primitives']:
        n=m['name']
        if n in('head','body','jacket_camo','jacket_hmong','tshirt'):
            v,a=g.view(p['attributes']['POSITION']);P=v.astype(float).copy();(fatter if n in('head','body') else draw)(P);print(n,round(float(abs(P-v).max()*1000),1),'mm');v[:]=P;a['min']=[float(q) for q in v.min(0)];a['max']=[float(q) for q in v.max(0)]
g.save('/home/claude/hm/live/site/assets/leng.glb')
