"""Reader for ara3d-data .pack files (MakeHuman CC0 data)."""
import gzip,json,struct,numpy as np
A='/home/claude/hm/npm/ara3d-data-1.4.0/package/assets/'
def pack(f):
    b=gzip.decompress(open(A+f,'rb').read())
    n=struct.unpack('<I',b[4:8])[0]
    h=json.loads(b[8:8+n].rstrip(b'\0 ')); o=8+n
    return h['meta'],{a['name']:np.frombuffer(b,np.dtype({'Uint32Array':'<u4','Uint16Array':'<u2','Int16Array':'<i2','Uint8Array':'u1','Float32Array':'<f4'}[a['type']]),a['length'],o+a['offset']).copy() for a in h['arrays']}
class MH:
    def __init__(s):
        s.meta,s.b=pack('base.pack'); s.tm,s.t=pack('targets.pack')
        s.pos=s.b['positions'].reshape(-1,3).astype(float)
        s.faces=s.b['faceVerts'].reshape(-1,4); s.fuv=s.b['faceUVs'].reshape(-1,4); s.uv=s.b['uvs'].reshape(-1,2)
    def target(s,name):
        o,n,sc=s.tm['targets'][name]; i=np.cumsum(s.t['idx'][o:o+n],dtype=np.uint16).astype(int); d=np.zeros((n,3))
        for k,c in enumerate('xyz'):
            v=(s.t[c+'lo'][o:o+n].astype(np.uint16)|(s.t[c+'hi'][o:o+n].astype(np.uint16)<<8))
            d[:,k]=np.cumsum(v,dtype=np.uint16).astype(np.int16)*sc
        return i,d
    def shape(s,w):
        p=s.pos.copy()
        for k,v in w.items():
            if abs(v)<1e-6: continue
            i,d=s.target(k); p[i]+=v*d
        return p
def fit(px,p):
    """fit proxy pack onto morphed base coords"""
    m,a=px; r=a['refs'].reshape(-1,3).astype(int); w=a['weights'].reshape(-1,3); o=a['offsets'].reshape(-1,3).astype(float).copy()
    for k in range(3):
        if m['scale'][k]:
            i,j,d=m['scale'][k]; o[:,k]*=abs(p[i,k]-p[j,k])/d
    return (p[r]*w[...,None]).sum(1)+o
