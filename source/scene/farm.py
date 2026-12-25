exec(open('/home/claude/hm/env/prelude.py').read())
# The family's coffee plot: contour rows up a hillside under shade trees. Camera at the bottom looking up the slope (+Y).
def H(x,y):
    s=.30*y+.0035*y*y*(y>0) if y<26 else .30*26+.0035*676+(y-26)*.42
    t=.10*math.sin((y%2.1)/2.1*6.283-1.2)*(1 if y>0 else .3)      # little terraces along the rows
    path=math.exp(-((x-1.15-.35*math.sin(y*.35))/.55)**2)
    return s+t*(1-path)-.07*path+.05*noise.fractal((x*.6,y*.6,2),1,2,4)-.018*x
exec(open('/home/claude/hm/env/scene2.py').read().split("def tuft(")[1].join(["def tuft(",""]).split("\n")[0]) if 0 else None
M['coffee']=mat('coffee','leaf_mango',(.62,.95,.40),.98,trans=.34,rough=.30,nrm=0,var=.35);M['coffeen']=mat('coffeen','leaf_mango',(.80,1,.45),1.15,trans=.42,rough=.35,nrm=0,var=.3)
xs=np.concatenate([np.linspace(-46,-11,50),np.linspace(-10.8,11,260),np.linspace(11.3,46,50)]);ys=np.concatenate([np.linspace(-9,-3.2,30),np.linspace(-3.1,12,190),np.linspace(12.2,60,120)])
grid('hill',xs,ys,H,M['mud'])
cc=[((.46,.022,.012),.26),((.55,.07,.014),.28),((.10,.16,.02),.4),((.36,.17,.02),.35)]
bs=[]
for i,(c,r_) in enumerate(cc):bs.append(bean('cb%d'%i,c,r_))
def bush(name,seed,h=1.75):
    "coffee shrub: upright stem, drooping horizontal pairs of branches, glossy opposite leaves, cherries hugging the branches"
    R.seed(seed);b=B(name,['coffee','coffeen','bark','cb0','cb1','cb2','cb3']);stems=[(Vector((math.cos(q)*.05,math.sin(q)*.05,-.15)),Vector((math.cos(q)*R.uniform(.10,.26),math.sin(q)*R.uniform(.10,.26),h*R.uniform(.82,1.0)))) for q in (.3,2.5,4.5)]
    for s0,s1 in stems:log(b,s0,s1,.019,.006,2,2,8,ends=False)
    for c_ in ('cb0','cb1','cb2','cb3'):M.setdefault(c_,bpy.data.materials[c_])
    ico=[Vector(p).normalized() for p in((0,0,1),(.89,0,.45),(.28,.85,.45),(-.72,.53,.45),(-.72,-.53,.45),(.28,-.85,.45),(.72,.53,-.45),(-.28,.85,-.45),(-.89,0,-.45),(-.28,-.85,-.45),(.72,-.53,-.45),(0,0,-1))];icf=((0,1,2),(0,2,3),(0,3,4),(0,4,5),(0,5,1),(1,6,2),(2,7,3),(3,8,4),(4,9,5),(5,10,1),(6,7,2),(7,8,3),(8,9,4),(9,10,5),(10,6,1),(11,7,6),(11,8,7),(11,9,8),(11,10,9),(11,6,10))
    n=int(h/.040)
    for k in range(n):
        z=.22+(h-.25)*k/n;s0,s1=stems[k%3];o0=s0.lerp(s1,min(1,(z+.15)/(s1.z+.15)));z=min(z,s1.z);L=(.66*math.sin(math.pi*(.16+.76*z/h))**.75+.06)*R.uniform(.72,1.12);a0=R.random()*6.28
        for s in(0,math.pi):
            a=a0+s;d=Vector((math.cos(a),math.sin(a),0));P=lambda t,o0=o0,d=d,L=L,z=z:Vector((o0.x,o0.y,z))+d*L*t+Vector((0,0,.20*t-.40*t*t*L))
            pts=[P(t/5) for t in range(6)]
            for u in range(5):log(b,pts[u],pts[u+1],.0055*(1-u*.14),.0055*(1-(u+1)*.14),2,2,5,ends=False,rough=0)
            m=max(4,int(L/.062))
            for i in range(m):
                t=(i+.8)/m;c=P(t);dr=(P(min(1,t+.05))-P(t-.05)).normalized();sd=dr.cross(Vector((0,0,1))).normalized()
                for g in(-1,1):
                    if R.random()<.07:continue
                    ld=(sd*g+dr*.55+Vector((0,0,R.uniform(-.55,.12)))).normalized();ln=R.uniform(.12,.19)*(1-.35*t*(t>.8));wv=ld.cross(Vector((R.uniform(-.25,.25),R.uniform(-.25,.25),1))).normalized();hw=ln*.21;up=wv.cross(ld);v=R.random();mi=1 if t>.86 and R.random()<.7 else 0
                    # single leaf cut from the middle of a photographed one
                    q0,q1,q2,q3=.055,.36,.60,.86
                    prf=((0,.12),(.25,.86),(.55,1.0),(.8,.62),(1,.02));pv=None
                    for f_,w_ in prf:
                        cp=c+ld*ln*f_-Vector((0,0,1))*ln*.20*f_*f_+up*.0;l_=cp-wv*hw*w_+up*hw*.18*w_;r_=cp+wv*hw*w_+up*hw*.18*w_;U=q0+(q1-q0)*f_;mm=(q2+q3)/2;ww=(q3-q2)/2*.42*w_
                        if pv:b.face([pv[0],pv[2],cp,l_],[(pv[3],mm-pv[4]),(pv[3],mm),(U,mm),(U,mm-ww)],mi,v,sm=True);b.face([pv[2],pv[1],r_,cp],[(pv[3],mm),(pv[3],mm+pv[4]),(U,mm+ww),(U,mm)],mi,v,sm=True)
                        pv=(l_,r_,cp,U,ww)
                if .12<t<.85 and z<h*.86 and R.random()<.55:
                    for _ in range(R.randrange(4,11)):
                        a2=R.random()*6.28;o=c+(sd*math.cos(a2)+Vector((0,0,1))*math.sin(a2))*.011+dr*R.uniform(-.014,.014);mi2=3+R.choices(range(4),(6,3,2.2,1))[0];r0=R.uniform(.0068,.0085);e=[o+q*r0 for q in ico];vv=R.random()
                        for f_ in icf:b.face([e[f_[0]],e[f_[1]],e[f_[2]]],[(0,0)]*3,mi2,vv,sm=True)
    o=b.done();ENV.objects.unlink(o);LIB.objects.link(o);return o
hero=[bush('bush%d'%i,40+i,h) for i,h in enumerate((1.75,1.6,1.9,1.5))]
R.seed(5);A=[([],[],[]) for _ in hero]
for row in range(16):
    y=1.35+row*2.1;x=-22+R.random()
    while x<22:
        px=1.15+.35*math.sin(y*.35)
        if abs(x-px)>.85:
            w=R.randrange(4);yy=y+R.uniform(-.14,.14);A[w][0].append((x,yy,H(x,yy)-.03));A[w][1].append((R.uniform(-.05,.05),R.uniform(-.05,.05),R.random()*6.28));A[w][2].append(R.uniform(.82,1.12))
        x+=R.uniform(1.15,1.45)
for i,q in enumerate(A):gi('rows',hero[i],*q)
for x,y,h,s,n in((-5.5,5.2,8.5,3.0,2400),(6.2,7.5,9.5,3.4,2600),(-12,11,10,3.6,2400),(1.5,15,10,3.6,2400),(13,14,10.5,3.8,2400),(-7,21,11,4,2200),(8,24,11,4,2200),(-18,20,11,4,2000),(20,22,11,4,2000)):tree(x,y,h,s,n,'mango' if x>-10 else 'jac',.15,.36)
sp=[leafspray('spray%d'%i) for i in range(3)]
for x,y,n,h in((-15,30,22,10),(-4,33,24,11),(6,34,24,11),(16,32,22,10),(-26,30,22,11),(27,28,22,11)):bamboo(x,y,n,h)
# leaf litter, grass, pebbles
tf=[tuft('t0','straw',22,.13),tuft('t1','greeng',26,.15),tuft('t2','greeng',18,.09)];A=[([],[],[]) for _ in tf]
for i in range(12000):
    x=R.uniform(-16,16);y=R.uniform(-5,22);px=1.15+.35*math.sin(y*.35);p=.55 if abs(x-px)>.5 else .06
    if R.random()>p*(.4+.6*(noise.noise((x*.8,y*.8,3))>-.1)):continue
    w=R.choices((0,1,2),(3,3,3))[0];A[w][0].append((x,y,H(x,y)));A[w][1].append((0,0,R.random()*6.28));A[w][2].append(R.uniform(.5,1.2))
for i,q in enumerate(A):gi('tufts',tf[i],*q)
M['dleaf']=mat('dleaf','leaf_periwinkle',(1,.62,.35),.8,trans=.1,nrm=0,var=.3)
lt=[litter('l0','dleaf',(.31,.86,.60,.98),.05),litter('l1','dleaf',(.62,.13,.92,.24),.042)];A=[([],[],[]) for _ in lt]
for i in range(30000):
    x=R.uniform(-13,13);y=R.uniform(-5,16);w=i%2;A[w][0].append((x,y,H(x,y)+.012));A[w][1].append((R.uniform(-.4,.4),R.uniform(-.4,.4),R.random()*6.28));A[w][2].append(R.uniform(.6,1.4))
for i,q in enumerate(A):gi('litter',lt[i],*q)
# two full sacks and a woven basket at the foot of the path
exec(open('/home/claude/hm/env/room.py').read().split('def soft(')[1].join(['def soft(','']).split('# low wooden bed')[0])
M['sack']=mat('sack','linen',(.80,.62,.38),.95,nrm=1.6)
def sack(x,y,h,r,seed):
    z=H(x,y)-.03;b=B('sack',['sack','bark']);n=72;k=34
    prof=((0,.80),(.10,1.0),(.30,1.08),(.55,1.0),(.72,.80),(.82,.36),(.86,.17),(.90,.24),(1.0,.46))
    def P(i,j):
        a=i/n*6.283;t=j/k
        for (t0,p0),(t1,p1) in zip(prof,prof[1:]):
            if t<=t1:u=(t-t0)/(t1-t0);u=u*u*(3-2*u);q=p0+(p1-p0)*u;break
        g=max(0,t-.62)/.38;q*=r*(1+.10*g*math.sin(a*11+seed)+.05*g*math.sin(a*23)+.05*math.sin(a*2+seed)+.07*noise.noise((math.cos(a)*1.5,math.sin(a)*1.5,t*3+seed)));lean=.05*t*t
        return Vector((x+q*math.cos(a)+lean*math.cos(seed),y+q*.82*math.sin(a)+lean*math.sin(seed),z+h*t+.02*noise.noise((a,t*4,seed))))
    for i in range(n):
        for j in range(k):b.face([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],[(i/n*5,j/k*3),((i+1)/n*5,j/k*3),((i+1)/n*5,(j+1)/k*3),(i/n*5,(j+1)/k*3)],0,.5,sm=True)
    b.done()
sack(2.35,.35,.62,.24,1);sack(2.85,.62,.55,.23,4)
exec(open('/home/claude/hm/env/room.py').read().split('exec("""')[1].split('""")')[0])
bx,by=-.35,.55;lathe('fbasket','bambd',[(0,.01),(.15,.01),(.2,.12),(.235,.28),(.25,.30),(.225,.28),(.19,.12),(.14,.03)],(bx,by,H(bx,by)-.01),32)
P_=[(bx+.21*math.sqrt(R.random())*math.cos(a),by+.21*math.sqrt(R.random())*math.sin(a),H(bx,by)+.235+R.random()*.035) for a in [R.random()*6.28 for _ in range(1700)]];gi('bch',bs[0],P_,[(R.random()*6,R.random()*6,0) for _ in P_],[1.05]*len(P_))
hill('h1',95,58,1.3,(.055,.075,.030));hill('h2',170,95,4.1,(.045,.062,.035))
exec(open('/home/claude/hm/env/light.py').read())
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/hm/env/farm.blend',compress=False);print('saved',len(bpy.data.objects))
import json;json.dump({'x0':-6,'y0':-3,'d':.25,'h':[[round(H(-6+i*.25,-3+j*.25),4) for i in range(49)] for j in range(33)]},open('/home/claude/hm/live/ground_farm.json','w'))
