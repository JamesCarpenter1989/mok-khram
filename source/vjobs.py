# vjobs.py kind ppd spp lon0 lon1 nstrips prefix [per-process]  -> renders strips L/v/<prefix>_<i>.exr that are still missing
import sys,os,json,subprocess
from views import VIEWS
kinds,ppd,spp,l0,l1,n,pre=sys.argv[1],int(sys.argv[2]),sys.argv[3],float(sys.argv[4]),float(sys.argv[5]),int(sys.argv[6]),sys.argv[7];per=int(sys.argv[8]) if len(sys.argv)>8 else 1
VN=os.environ.get('VIEW','village');V=VIEWS[VN];LA=[float(q) for q in os.environ['LAT'].split(',')] if 'LAT' in os.environ else V['mid'];LON=V['lon'];W=round(ppd*2*LON);x0=round((l0+LON)*ppd);x1=round((l1+LON)*ppd);ov=24 if n>1 else 0;js=[]
for i0 in range(n):
  for kind in kinds.split(','):
    i=i0+int(os.environ.get('OFF','0'));pr=pre+(('_'+kind[4:]) if kind.startswith('sun') else '');a=max(0,x0+round((x1-x0)*i0/n)-ov);b=min(W,x0+round((x1-x0)*(i0+1)/n)+ov);f=f'/home/claude/hm/env/L/v/{pr}_{i}.exr';json.dump(dict(x=a,w=b-a,ppd=ppd),open(f[:-4]+'.json','w'))
    if not os.path.exists(f):js.append([kind,f,ppd,spp,(a+.02)/ppd-LON,(b+.02)/ppd-LON,LA[0]+.02/ppd,LA[1]+.02/ppd,VN])
for k in range(0,len(js),per):
    json.dump(js[k:k+per],open(f'/tmp/vj_{pre}.json','w'));subprocess.run(f"flock /tmp/render.lock python3 vlayers.py /tmp/vj_{pre}.json 2>&1 | grep --line-buffered -E 'DONE|Error'",shell=True)
