import bpy
import json,struct,numpy as np,math,sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S='/home/claude/hm/live/site/assets/'
b=open(S+'leng.glb','rb').read();l=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+l]);D=b[28+l:]
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];n=NC[a['type']];t=np.dtype(CT[a['componentType']]);st=v.get('byteStride') or t.itemsize*n;o=v.get('byteOffset',0)+a.get('byteOffset',0)
    r=np.lib.stride_tricks.as_strided(np.frombuffer(D,t,offset=o,count=(st*(a['count']-1)+t.itemsize*n)//t.itemsize),(a['count'],n),(st,t.itemsize)).astype('f8')
    return r/np.iinfo(t).max if a.get('normalized') else r
P={}
for m in j['meshes']:P[m['name']]=[(acc(p['attributes']['POSITION']),acc(p['attributes']['NORMAL']),acc(p['indices']).astype(int).reshape(-1,3)) for p in m['primitives']]
def bvh(names):
    V=[];F=[];o=0
    for n in names:
        for p,_,f in P[n]:V+=p.tolist();F+=(f+o).tolist();o+=len(p)
    return BVHTree.FromPolygons(V,F)
base=['body','head','jeans','shoes','tshirt'];T={'jacket_hmong':bvh(base+['jacket_hmong']),'jacket_camo':bvh(base+['jacket_camo'])}
N=56;g=(1+5**.5)/2;dirs=[]
for i in range(N):
    z=1-(i+.5)/N;r=math.sqrt(1-z*z);a=6.28318*i/g;dirs.append((r*math.cos(a),r*math.sin(a),z))
out=[];ix={}
for n in ['head','body','jeans','shoes','tshirt','jacket_hmong','jacket_camo']:
    t=T.get(n,T['jacket_hmong']);ix[n]=[]
    for p,nr,f in P[n]:
        A=np.zeros(len(p))
        for i in range(len(p)):
            q=Vector(nr[i]);
            if q.length<.1:continue
            q.normalize();u=q.orthogonal().normalized();w=q.cross(u);s=Vector(p[i])+q*.005;o=W=0
            for x,y,z in dirs:
                h=t.ray_cast(s,u*x+w*y+q*z,.42);W+=z
                if h[0]:o+=z*(1-h[3]/.42)**.6
            A[i]=1-o/W
        # smooth once along edges
        for _ in range(2):
            s_=A.copy();c=np.ones(len(A))
            for a,b_ in((0,1),(1,2),(2,0)):np.add.at(s_,f[:,a],A[f[:,b_]]);np.add.at(c,f[:,a],1);np.add.at(s_,f[:,b_],A[f[:,a]]);np.add.at(c,f[:,b_],1)
            A=s_/c
        ix[n].append([sum(map(len,out)),len(p)]);out.append((np.clip(A,0,1)*255).astype('u1'));print(n,len(p),A.min().round(2),A.mean().round(2),flush=True)
open(S+'ao.bin','wb').write(b''.join(x.tobytes() for x in out));json.dump(ix,open(S+'ao.json','w'))
