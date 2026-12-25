import numpy as np, os
D='/home/claude/hm/face/model/'
def load():
    c='/home/claude/hm/face/ict.npz'
    if os.path.exists(c): z=np.load(c,allow_pickle=True); return {k:z[k] for k in z.files}
    rv=lambda f:np.array([l.split()[1:4] for l in open(D+f) if l.startswith('v ')],float)
    V=[];VT=[];F=[];FT=[];M=[];m=-1;names=[]
    for l in open(D+'generic_neutral_mesh.obj'):
        if l.startswith('v '): V.append(l.split()[1:4])
        elif l.startswith('vt '): VT.append(l.split()[1:3])
        elif l.startswith('usemtl'): m+=1; names.append(l.split()[1])
        elif l.startswith('f '):
            q=[p.split('/') for p in l.split()[1:]]; F.append([int(p[0])-1 for p in q]+[-1]*(4-len(q))); FT.append([int(p[1])-1 for p in q]+[-1]*(4-len(q))); M.append(m)
    V=np.array(V,float); I=np.stack([rv('identity%03d.obj'%i)-V for i in range(100)]).astype(np.float32)
    o=dict(V=V,VT=np.array(VT,float),F=np.array(F),FT=np.array(FT),M=np.array(M),names=np.array(names),I=I); np.savez(c,**o); return o
