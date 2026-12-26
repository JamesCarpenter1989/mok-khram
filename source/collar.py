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
# behind his neck a collar lies on his back: it must not tip with his head
names=[g.j['nodes'][q]['name'].replace('mixamorig','').strip(':') for q in g.j['skins'][0]['joints']];S2=names.index('Spine2');NK=[i for i,n in enumerate(names) if n in('Neck','Head')]
for m in g.j['meshes']:
    for p in m['primitives']:
        if m['name'] in('jacket_camo','jacket_hmong'):
            P=g.view(p['attributes']['POSITION'])[0].astype(float);J=g.view(p['attributes']['JOINTS_0'])[0];W=g.view(p['attributes']['WEIGHTS_0'])[0];full=np.iinfo(W.dtype).max if W.dtype.kind=='u' else 1.
            b=(1-ss(-.01,.065,P[:,2]))*.88;w=W.astype(float)/full;n=0
            for i in np.where((b>.01)&(P[:,1]>1.30))[0]:
                k=[c for c in range(4) if J[i,c] in NK and w[i,c]>0]
                if not k:continue
                t=[c for c in range(4) if J[i,c]==S2 and c not in k]or[c for c in range(4) if w[i,c]==0]
                if not t:t=[k[0]]if len(k)>1 else [];
                if not t:continue
                t=t[0];mv=sum(w[i,c] for c in k)*b[i]
                for c in k:w[i,c]*=1-b[i]
                if t in k:continue
                J[i,t]=S2;w[i,t]+=mv;n+=1
            w/=w.sum(1,keepdims=True);q=w*full
            if W.dtype.kind=='u':
                q=np.round(q);q[np.arange(len(q)),q.argmax(1)]+=full-q.sum(1)
            W[:]=q;print(m['name'],'collar points resettled',n,'of',len(P))
g.save('/home/claude/hm/live/site/assets/leng.glb')
