import re,sys,numpy as np,cv2
def load(f):
    t=open(f).read().split('MOTION');J=[];st=[];
    for l in t[0].splitlines():
        w=l.split()
        if not w:continue
        if w[0] in('ROOT','JOINT','End'):J.append(dict(n=w[1] if w[0]!='End' else J[st[-1]]['n']+'_e',p=st[-1] if st else -1,ch=[]));cur=len(J)-1
        elif w[0]=='{':st.append(cur)
        elif w[0]=='}':st.pop()
        elif w[0]=='OFFSET':J[cur]['o']=np.array(list(map(float,w[1:4])))
        elif w[0]=='CHANNELS':J[cur]['ch']=w[2:]
    L=t[1].strip().splitlines();n=int(L[0].split()[1]);dt=float(L[1].split()[2]);D=np.array([list(map(float,x.split())) for x in L[2:2+n]]);return J,D,dt
def R(a,d):
    a=np.radians(d);c,s=np.cos(a_:=a),np.sin(a);return None
def rot(ax,deg):
    a=np.radians(deg);c,s=np.cos(a),np.sin(a);z=np.zeros_like(a);o=z+1
    m={'X':[[o,z,z],[z,c,-s],[z,s,c]],'Y':[[c,z,s],[z,o,z],[-s,z,c]],'Z':[[c,-s,z],[s,c,z],[z,z,o]]}[ax];return np.moveaxis(np.array(m),2,0)
def fk(J,D):
    k=0;W=[];P=[];n=len(D)
    for j in J:
        l=np.tile(np.eye(3),(n,1,1));t=np.tile(j['o'],(n,1)).astype(float)
        for c in j['ch']:
            if 'position' in c:t[:,'XYZ'.index(c[0])]=D[:,k] if j['p']<0 else t[:,'XYZ'.index(c[0])]+0
            else:l=l@rot(c[0],D[:,k])
            k+=1
        if j['p']<0:W.append(l);P.append(t)
        else:W.append(W[j['p']]@l);P.append(P[j['p']]+(W[j['p']]@t[:,:,None])[:,:,0])
    return np.array(W),np.array(P)
if __name__=='__main__':
    f=sys.argv[1];J,D,dt=load(f);n=len(D);a=int(sys.argv[2]) if len(sys.argv)>2 else 1;b=int(sys.argv[3]) if len(sys.argv)>3 else n;ix=np.linspace(a,b-1,24).astype(int);W,P=fk(J,D[ix]);im=np.full((900,1560,3),255,np.uint8)
    for i in range(24):
        q=P[:,i];c=q[0].copy();x0=(i%12)*130+65;y0=(i//12)*450+400
        for view in(0,1):
            for j,s in enumerate(J):
                if s['p']<0:continue
                pr=lambda v:(int(x0+(v[0 if view==0 else 2]-c[0 if view==0 else 2])*3.6),int(y0-(200 if view else 0)-(v[1]-P[:,i,1].min())*5.2))
                cv2.line(im,pr(P[s['p'],i]),pr(P[j,i]),(200,60,40) if 'Left' in s['n'] or s['n'].startswith('L') else (40,60,200) if 'Right' in s['n'] or s['n'].startswith('R') else (0,0,0),2)
        cv2.putText(im,str(ix[i]),(x0-40,y0+30),0,.45,(0,0,0))
    cv2.imwrite(sys.argv[1]+'.png',im);print(f,n,dt,round(n*dt,1),'s',[j['n'] for j in J][:6],np.ptp(P[0],axis=0))
