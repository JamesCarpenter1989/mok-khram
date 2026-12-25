# bind visible garments to their coarse cloth proxies -> assets/cloth.json + cloth.bin
import json,struct,numpy as np,sys
from scipy.spatial import cKDTree
G='/home/claude/hm/live/site/assets/leng.glb';f=open(G,'rb').read();n=struct.unpack('<I',f[12:16])[0];j=json.loads(f[20:20+n]);bn=f[28+n:]
def acc(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}[a['componentType']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride');sz=np.dtype(t).itemsize*c
    if st and st!=sz:return np.array([np.frombuffer(bn,t,c,o+k*st) for k in range(a['count'])])
    return np.frombuffer(bn,t,a['count']*c,o).reshape(-1,c)
C=json.load(open(sys.argv[1]));out={};blob=[];off=0
for nd in j['nodes']:
    if 'mesh' not in nd or nd['name'] not in C:continue
    nm=nd['name'];c=C[nm];P=np.array(c['pos'],float);T=np.array(c['tri']);pr=j['meshes'][nd['mesh']]['primitives']
    sizes=[j['accessors'][p['attributes']['POSITION']]['count'] for p in pr];V=np.concatenate([acc(p['attributes']['POSITION']).astype(float) for p in pr]);cen=P[T].mean(1);d,ix=cKDTree(cen).query(V,k=14);best=np.full(len(V),1e9);bi=np.zeros((len(V),3),np.uint16);bw=np.zeros((len(V),3),np.float32)
    for k in range(14):
        t=T[ix[:,k]];a,b,cc=P[t[:,0]],P[t[:,1]],P[t[:,2]];v0,v1,v2=b-a,cc-a,V-a;d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1);de=d00*d11-d01*d01+1e-12;v=(d11*d20-d01*d21)/de;w=(d00*d21-d01*d20)/de;B=np.clip(np.stack([1-v-w,v,w],1),0,1);B/=B.sum(1,keepdims=True);q=B[:,:1]*a+B[:,1:2]*b+B[:,2:]*cc;e=((q-V)**2).sum(1);m=e<best;best[m]=e[m];bi[m]=t[m];bw[m]=B[m]
    # edges: structural + bending (opposite corners)
    E={};
    for t in T:
        for a,b,o in((t[0],t[1],t[2]),(t[1],t[2],t[0]),(t[2],t[0],t[1])):E.setdefault((min(a,b),max(a,b)),[]).append(o)
    ed=[list(map(int,k)) for k in E];be=[[int(v[0]),int(v[1])] for v in E.values() if len(v)==2 and v[0]!=v[1]]
    out[nm]={'n':len(P),'pos':P.round(4).tolist(),'free':[round(x,3) for x in c['free']],'joints':c['joints'],'weights':[[round(x,4) for x in w] for w in c['weights']],'tri':T.tolist(),'edge':ed,'bend':be,'parts':[]}
    s0=0
    for c0 in sizes:
        b=bi[s0:s0+c0].tobytes();b+=b'\0'*((-len(b))%4);out[nm]['parts'].append({'count':c0,'idx':off,'wt':off+len(b)});b+=bw[s0:s0+c0].astype('<f4').tobytes();blob.append(b);off+=len(b);s0+=c0
    print(nm,len(V),sizes,'max bind dist cm',round(best.max()**.5*100,1),'mean',round((best**.5).mean()*100,2),len(ed),len(be))
json.dump(out,open('/home/claude/hm/live/site/assets/cloth.json','w'),separators=(',',':'));open('/home/claude/hm/live/site/assets/cloth.bin','wb').write(b''.join(blob))
