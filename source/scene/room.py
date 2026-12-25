exec(open('/home/claude/hm/env/prelude.py').read())
# His room, inside the stilt house. x 0..3.4, y 0..3.6, floor 0. Window on the y=0 wall looks over the street.
RX,RY,RZ=3.4,3.6,2.25
M['floor']=mat('floor','planks',(1,.74,.52),.62,var=.22,nrm=.9,rough=.5);M['inwall']=mat('inwall','planks',(1,.78,.58),.72,var=.28,nrm=1.0);M['cot']=mat('cot','linen',(.93,.90,.86),1.45,nrm=.7);M['bluec']=mat('bluec','linen',(.10,.17,.42),1.0,nrm=.7);M['black']=mat('black','linen',(.03,.03,.04),.8,nrm=.7);M['jean']=mat('jean','linen',(.13,.22,.40),1.0,nrm=.8);M['redc']=mat('redc','linen',(.62,.08,.12),1.0,nrm=.6)
M['steel']=flat('steel',(.5,.5,.52),.3,1);M['white']=flat('white',(.75,.74,.72),.4);M['bk']=flat('bk',(.015,.015,.017),.35);M['paper']=flat('paper',(.8,.76,.68),.8)
def emb():
    import numpy as np
    from PIL import Image
    p='/home/claude/hm/char/avatar';import glob
    c=[f for f in glob.glob('/home/claude/hm/char/**/*emb*.png',recursive=True)+glob.glob('/tmp/w/emb*.png')]
    m=bpy.data.materials.new('embro');m.use_nodes=True;n=m.node_tree
    if c:
        t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(sorted(c,key=len)[0]);n.links.new(t.outputs[0],n.nodes['Principled BSDF'].inputs[0]);print('EMB',c[0])
    n.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85;return m
M['embro']=emb()
W=B('shell',['inwall','floor','beam','pale','dark','fibre'])
x=0
while x<RX:
    w=min(R.uniform(.15,.22),RX-x);board(W,(x+w/2,-.05,-.012),(x+w/2,RY+.05,-.012),w-.004,.024,(0,0,1),1);x+=w
win=(1.05,1.95,.85,1.75)
def wall(p0,p1,nrm,skip=None,top=RZ):
    p0,p1=Vector(p0),Vector(p1);d=p1-p0;L=d.length;d/=L;s=0
    while s<L-.02:
        w=min(R.uniform(.15,.23),L-s);c=p0+d*(s+w/2);sg=[(0,top)]
        if skip and s+w>skip[0] and s<skip[1]:sg=[(0,skip[2]),(skip[3],top)]
        for a,b_ in sg:board(W,(c.x,c.y,a),(c.x,c.y,b_),w-.004,.022,Vector(nrm)+Vector((R.uniform(-.015,.015),R.uniform(-.015,.015),0)),0)
        s+=w
wall((0,0,0),(RX,0,0),(0,1,0),win);wall((RX,0,0),(RX,RY,0),(-1,0,0));wall((0,RY,0),(0,0,0),(1,0,0));wall((RX,RY,0),(0,RY,0),(0,-1,0))
# outer light-tight skin with window hole
for q in([(-.1,-.03,-.1),(win[0],-.03,-.1),(win[0],-.03,3),(-.1,-.03,3)],[(win[1],-.03,-.1),(RX+.1,-.03,-.1),(RX+.1,-.03,3),(win[1],-.03,3)],[(win[0],-.03,-.1),(win[1],-.03,-.1),(win[1],-.03,win[2]),(win[0],-.03,win[2])],[(win[0],-.03,win[3]),(win[1],-.03,win[3]),(win[1],-.03,3),(win[0],-.03,3)],[(RX+.03,-.1,-.1),(RX+.03,RY+.1,-.1),(RX+.03,RY+.1,3),(RX+.03,-.1,3)],[(-.03,-.1,-.1),(-.03,RY+.1,-.1),(-.03,RY+.1,3),(-.03,-.1,3)],[(-.1,RY+.03,-.1),(RX+.1,RY+.03,-.1),(RX+.1,RY+.03,3),(-.1,RY+.03,3)],[(-.1,-.1,-.05),(RX+.1,-.1,-.05),(RX+.1,RY+.1,-.05),(-.1,RY+.1,-.05)]):W.face(q,[(0,0)]*4,4)
for a,b_ in(((win[0],win[2]),(win[1],win[2])),((win[0],win[3]),(win[1],win[3])),((win[0],win[2]),(win[0],win[3])),((win[1],win[2]),(win[1],win[3]))):board(W,(a[0],.02,a[1]),(b_[0],.02,b_[1]),.07,.05,(0,1,0),3,.002)
for i in range(4):board(W,(win[0]-.06-i*.112,.045,win[2]+.02),(win[0]-.06-i*.112,.045,win[3]-.02),.108,.02,(0,1,0),3,.002) # open shutter
for y in(.9,1.9,2.9):board(W,(0,y,RZ-.06),(RX,y,RZ-.06),.12,.08,(0,-1,0),2)
for z in(.02,RZ-.02):
    for a,b_,n in(((0,.03,z),(RX,.03,z),(0,1,0)),((RX-.03,0,z),(RX-.03,RY,z),(-1,0,0)),((.03,0,z),(.03,RY,z),(1,0,0)),((0,RY-.03,z),(RX,RY-.03,z),(0,-1,0))):board(W,a,b_,.09,.04,n,2)
# roof underside: rafters and sheets
for i in range(6):board(W,(0,i*.72,RZ+.30),(RX,i*.72,RZ+.62),.10,.05,(0,-1,0),2)
W.face([(-.1,-.1,RZ+.36),(RX+.1,-.1,RZ+.70),(RX+.1,RY+.1,RZ+.70),(-.1,RY+.1,RZ+.36)],[(0,0),(2,0),(2,2),(0,2)],5)
W.done()
def box(name,m,loc,size,rot=0,bev=.008,uvs=1.0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,affect='EDGES')
    uv=bm.loops.layers.uv.new('uv')
    for f in bm.faces:
        n=f.normal;a=0 if abs(n.x)>.7 else 1 if abs(n.y)>.7 else 2
        for l in f.loops:c=l.vert.co;l[uv].uv=((c.y,c.z),(c.x,c.z),(c.x,c.y))[a][0]*uvs,((c.y,c.z),(c.x,c.z),(c.x,c.y))[a][1]*uvs
        f.smooth=True
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.append(M[m]);o=bpy.data.objects.new(name,me);o.location=loc;o.rotation_euler=(0,0,rot);ENV.objects.link(o);return o
def soft(name,m,loc,sz,puff=.5,rot=0,n=26,noise_=.012,uvs=3,seed=0):
    "pillow / mattress / folded cloth: superellipsoid with creases"
    v=[];f=[];uv=[]
    for j in range(n+1):
        for i in range(n+1):
            a,b_=i/n*2-1,j/n*2-1;e=max(0,(1-abs(a)**4)*(1-abs(b_)**4))**puff
            z=e*sz[2]+noise_*noise.fractal((a*3+seed,b_*3,seed),1,2,4)*e;v.append((a*sz[0]/2*(1-.03*e),b_*sz[1]/2*(1-.03*e),z));uv.append((a*uvs/2*sz[0],b_*uvs/2*sz[1]))
    for j in range(n):
        for i in range(n):q=j*(n+1)+i;f.append((q,q+1,q+n+2,q+n+1))
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);u=me.uv_layers.new(name='uv');[setattr(u.data[l.index],'uv',uv[l.vertex_index]) for l in me.loops];me.polygons.foreach_set('use_smooth',[1]*len(f));me.materials.append(M[m]);o=bpy.data.objects.new(name,me);o.location=loc;o.rotation_euler=(0,0,rot);ENV.objects.link(o);return o
# low wooden bed platform along the back wall, mattress, sheet, pillow. Head end at x=.35
BY=2.62
BD=B('bed',['beam','pale'])
for i in range(8):board(BD,(.12+.0,BY-.50+i*.145,.24),(2.28,BY-.50+i*.145,.24),.14,.03,(0,0,1),0)
for y in(BY-.56,BY+.56):board(BD,(.10,y,.20),(2.30,y,.20),.14,.04,(0,-1 if y<BY else 1,0),0)
for xx in(.10,2.30):board(BD,(xx,BY-.58,.20),(xx,BY+.58,.20),.14,.04,(-1 if xx<1 else 1,0,0),0)
for xx in(.16,2.24):
    for y in(BY-.5,BY+.5):log(BD,(xx,y,0),(xx,y,.22),.045,.045,0,0,10)
BD.done()
box('mattress','cot',(1.2,BY,.335),(2.06,1.02,.15),bev=.045,uvs=2);soft('sheet','cot',(1.2,BY,.405),(2.10,1.06,.012),.35,noise_=.010,uvs=4,seed=3)
soft('pillow','bluec',(.40,BY+.03,.405),(.40,.62,.115),.55,rot=.04,noise_=.022,uvs=4,seed=8);soft('pillow2','redc',(.30,BY-.42,.405),(.30,.34,.10),.55,rot=.5,noise_=.02,uvs=4,seed=5)
# mosquito net gathered up on a hook over the bed
N_=B('net',['cot']);
for i in range(40):
    a0,a1=i/40*6.283,(i+1)/40*6.283
    for k in range(12):
        def P(a,t):q=.05+.085*math.sin(min(1,t*1.15)*2.6)+.05*t*t;r=q*(1+.22*math.sin(a*9+t*2)+.12*math.sin(a*17-t*5));return(.55+r*math.cos(a)+.04*math.sin(t*4),RY-.17+r*.6*math.sin(a),RZ-.02-.95*t-.03*math.sin(a*5)*t)
        N_.face([P(a0,k/12),P(a1,k/12),P(a1,(k+1)/12),P(a0,(k+1)/12)],[(a0,k/3),(a1,k/3),(a1,k/3+.3),(a0,k/3+.3)],0,.5,sm=True)
N_.done()
# crate bedside table: phone charging, water, headphones
CR=B('crate',['pale','beam']);cx0,cy0=2.62,2.95
for z in(.03,.16,.29):
    for s_ in(-1,1):board(CR,(cx0-.24,cy0+s_*.19,z+.03),(cx0+.24,cy0+s_*.19,z+.03),.09,.014,(0,s_,0),0);board(CR,(cx0+s_*.24,cy0-.19,z+.03),(cx0+s_*.24,cy0+.19,z+.03),.09,.014,(s_,0,0),0)
for i in range(4):board(CR,(cx0-.25,cy0-.15+i*.1,.38),(cx0+.25,cy0-.15+i*.1,.38),.095,.014,(0,0,1),0)
CR.done()
box('phone','bk',(cx0-.1,cy0-.05,.392),(.075,.155,.009),.4,.004);box('speaker','bk',(cx0+.12,cy0+.07,.43),(.17,.07,.075),.1,.02);box('book','paper',(cx0+.1,cy0-.1,.40),(.15,.21,.022),-.2,.002);box('book2','redc',(cx0+.1,cy0-.1,.418),(.14,.2,.014),.15,.002)
exec("""def lathe(name,m,prof,loc,seg=40):
    v=[(r*math.cos(a*2*math.pi/seg),r*math.sin(a*2*math.pi/seg),z) for r,z in prof for a in range(seg)];f=[(i*seg+a,i*seg+(a+1)%seg,(i+1)*seg+(a+1)%seg,(i+1)*seg+a) for i in range(len(prof)-1) for a in range(seg)]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(M[m]);me.polygons.foreach_set('use_smooth',[1]*len(f));o=bpy.data.objects.new(name,me);o.location=loc;ENV.objects.link(o);return o""")
lathe('mug','white',[(0,.0),(.038,.0),(.04,.09),(.036,.09),(.034,.01),(0,.01)],(cx0-.17,cy0+.1,.387))
# standing fan
fx,fy=2.75,2.25;lathe('fanb','white',[(0,0),(.17,0),(.17,.02),(.04,.045),(.014,.06),(.014,.78),(0,.78)],(fx,fy,0));
FN=B('fan',['white','steel']);C_=Vector((fx,fy,.92));ax=Vector((-.86,.22,-.05)).normalized();u_=ax.cross(Vector((0,0,1))).normalized();v_=ax.cross(u_)
def ring(r,off,t=.004,m=0,n=44):
    for i in range(n):
        a,b_=i/n*6.283,(i+1)/n*6.283;log(FN,C_+ax*off+(u_*math.cos(a)+v_*math.sin(a))*r,C_+ax*off+(u_*math.cos(b_)+v_*math.sin(b_))*r,t,t,m,m,6,ends=False,rough=0)
for r in(.05,.09,.13,.17):ring(r,.055,.0018,1)
ring(.195,0,.006);ring(.195,.03,.003)
for i in range(30):
    a=i/30*6.283;d_=u_*math.cos(a)+v_*math.sin(a);log(FN,C_+d_*.03+ax*.06,C_+d_*.195+ax*.02,.0016,.0016,1,1,5,ends=False,rough=0);log(FN,C_+d_*.03-ax*.05,C_+d_*.195-ax*.0,.0016,.0016,1,1,5,ends=False,rough=0)
for i in range(3):
    a=i*2.094;d0=u_*math.cos(a)+v_*math.sin(a);d1=u_*math.cos(a+.75)+v_*math.sin(a+.75);FN.face([C_+d0*.03,C_+d0*.17+ax*.018,C_+d1*.17-ax*.018,C_+d1*.03],[(0,0)]*4,0,.5)
FN.done()
# clothes on pegs, trainers, rolled mat, guitar-free corner: basket, helmet
PG=B('pegs',['beam','black','jean','cot','embro','bluec'])
board(PG,(2.05,RY-.035,1.62),(3.25,RY-.035,1.62),.09,.025,(0,-1,0),0)
def hung(xc,w,h,m,ph,band=None):
    nx,nz=20,22
    def P(i,j):
        a=i/nx*2-1;t=j/nz;wd=w*(.35+.65*min(1,t*3.2)**.6);fold=math.sin(a*8+ph)*.022*t+math.sin(a*17+ph*2)*.008*t;return(xc+a*wd/2+.01*math.sin(t*5+ph),RY-.085-.05*(1-a*a)**.5*min(1,t*3)-fold,1.60-h*t-.03*abs(a)*(1-t))
    for i in range(nx):
        for j in range(nz):
            mi=m;a=(i+.5)/nx*2-1
            if band and (abs(a-.10)<.10 or j>=nz-2):mi=4
            PG.face([P(i,j+1),P(i+1,j+1),P(i+1,j),P(i,j)],[(i/nx*w*3,j/nz*h*3),((i+1)/nx*w*3,j/nz*h*3),((i+1)/nx*w*3,(j+1)/nz*h*3),(i/nx*w*3,(j+1)/nz*h*3)],mi,.5,sm=True)
hung(2.28,.42,.56,1,1.0,True);hung(2.72,.40,.92,2,2.2);hung(3.08,.36,.62,3,4.0)
for xx in(2.28,2.72,3.08):log(PG,(xx,RY-.03,1.62),(xx,RY-.11,1.645),.011,.009,0,0,8)
PG.done()
soft('mat1','bambd',(1.55,1.55,.002),(1.7,1.1,.008),.2,rot=.05,noise_=.002,uvs=1.2);soft('pile','jean',(3.05,1.35,.0),(.42,.36,.14),.6,rot=.6,noise_=.05,uvs=3,seed=11)
for s_ in(-1,1):soft('shoe','white',(2.35+s_*.06,1.75,.0),(.095,.27,.085),.5,rot=.1*s_+.25,noise_=.004,seed=s_)
lathe('basket','bambd',[(0,.01),(.13,.01),(.17,.12),(.19,.24),(.20,.25),(.18,.24),(.15,.12),(.12,.03)],(3.1,.45,0),28)
lathe('helmet','bk',[(.135,.0),(.15,.05),(.148,.12),(.125,.185),(.08,.22),(0,.235)],(3.08,.95,0),40)
# shelf with small things, a string of little lights over the bed
SH=B('shelf',['beam','pale','wire']);board(SH,(.03+.09,.45,1.35),(.12,1.45,1.35),.18,.022,(0,0,1),0)
for y in(.6,1.3):board(SH,(.03,y,1.28),(.19,y,1.34),.03,.03,(0,-1,0),0)
pr=None
for i in range(41):
    t=i/40;p=Vector((.10+2.2*t,RY-.05,1.90-.16*math.sin(t*math.pi*3)**2))
    if pr:log(SH,pr,p,.0022,.0022,2,2,5,ends=False,rough=0)
    pr=p
SH.done()
for i,(y,m,s_) in enumerate(((.55,'paper',(.03,.13,.2)),(.6,'redc',(.03,.12,.19)),(.645,'bluec',(.03,.13,.21)),(.70,'paper',(.03,.12,.18)))):box('bk%d'%i,m,(.13,y,1.361+s_[2]/2),(s_[1],s_[0],s_[2]),0,.002)
lathe('jar','white',[(0,0),(.04,0),(.045,.05),(.035,.1),(.03,.11),(0,.11)],(.12,1.05,1.361));lathe('cup2','pblue' if 'pblue' in M else 'bluec',[(0,0),(.05,0),(.055,.13),(.05,.13),(0,.01)],(.12,1.28,1.361))
# outside: ground and a line of trees so the window shows something
grid('out',np.linspace(-40,40,30),np.linspace(-60,-.3,30),lambda x,y:-1.9+.02*y,M['mud'])
H=lambda x,y:-1.9+.02*y
for x,y,h,s_ in((-3,-14,6,2.6),(3,-17,7,3),(8,-13,5.5,2.4),(-9,-18,8,3.2),(13,-20,8,3.4)):tree(x,y,h,s_,900,'mango',.14,.4)
hill('h1',-120,24,1.3,(.055,.075,.030))
exec(open('/home/claude/hm/env/light.py').read())
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/hm/env/room.blend',compress=False);print('saved',len(bpy.data.objects))
