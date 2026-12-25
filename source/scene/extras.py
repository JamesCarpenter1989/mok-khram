# lived-in details; exec'd inside scene.py before materials get haze
M['cloth1']=mat('cloth1','linen',(.95,.93,.9),1.5,var=.05,nrm=.6);M['cloth2']=mat('cloth2','linen',(.12,.2,.55),.9,nrm=.6);M['cloth3']=mat('cloth3','linen',(.9,.25,.2),1.0,nrm=.6);M['cloth4']=mat('cloth4','linen',(.10,.10,.12),.9,nrm=.6);M['cloth5']=mat('cloth5','linen',(.95,.72,.25),1.3,nrm=.6)
def plastic(n,c):
    m=flat(n,c,.35);return m
M['pblue']=plastic('pblue',(.02,.12,.45));M['pred']=plastic('pred',(.45,.02,.02));M['pgreen']=plastic('pgreen',(.02,.22,.10))
LN=B('line',['cloth1','cloth2','cloth3','cloth4','cloth5','bambd'])
def hang(x0,y,w,h,zt,mi,sl=False):
    nx,nz=22,16;ph=R.random()*9;u=R.random()
    P=lambda i,j:(x0+w*i/nx+.012*math.sin(j*.5+ph),y+(.035+.03*j/nz)*math.sin(i/nx*3.14*3.2+ph+.05*j)+.012*math.sin(i*1.3+ph),zt-h*j/nz-.02*math.sin(i/nx*3.14)*(1 if j==0 else .4)+(.0))
    for i in range(nx):
        for j in range(nz):LN.face([P(i,j+1),P(i+1,j+1),P(i+1,j),P(i,j)],[(u+a/nx*w*3,b_/nz*h*3) for a,b_ in((i,j+1),(i+1,j+1),(i+1,j),(i,j))],mi,.5,sm=True)
    if sl:
        for sg,x in((-1,x0),(1,x0+w)):
            for j in range(6):
                q=lambda a,b_:(x+sg*.17*a/4,y+.02*math.sin(a+b_),zt-.02-.16*a/4-.17*b_/6)
                for a in range(4):LN.face([q(a,j+1),q(a+1,j+1),q(a+1,j),q(a,j)][::sg],[(0,0),(.1,0),(.1,.1),(0,.1)],mi,.5,sm=True)
Lz=1.75;x=-6.9
for w,h,mi,sl in((.46,.62,0,1),(.72,.95,1,0),(.44,.60,4,1),(.50,.66,3,1),(.8,.55,2,0)):print('WASHING_LIVE',round(x,3),w,h,round(H(-6,-.7)+Lz,3),mi,sl);x+=w+R.uniform(.22,.34) if sl else w+.2
for px_ in(-7.3,-4.95):log(LN,(px_,-.75,H(px_,-.75)-.2),(px_+.03,-.75,H(-6,-.7)+Lz+.12),.028,.024,5,5,8)
log(LN,(-7.45,-.75,H(-6,-.7)+Lz+.015),(-4.8,-.75,H(-6,-.7)+Lz+.02),.016,.014,5,5,8)
LN.done()
def lathe(name,m,prof,loc,seg=40):
    v=[(r*math.cos(a*2*math.pi/seg),r*math.sin(a*2*math.pi/seg),z) for r,z in prof for a in range(seg)];f=[(i*seg+a,i*seg+(a+1)%seg,(i+1)*seg+(a+1)%seg,(i+1)*seg+a) for i in range(len(prof)-1) for a in range(seg)]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(M[m]);me.polygons.foreach_set('use_smooth',[1]*len(f));o=bpy.data.objects.new(name,me);o.location=loc;ENV.objects.link(o);return o
def bucket(m,x,y,r=.15,h=.26):lathe('bucket',m,[(0,.005),(r*.78,.005),(r,h),(r+.012,h),(r+.012,h-.02),(r-.006,h-.02),(r*.77,.02),(0,.02)],(x,y,H(x,y)))
bucket('pblue',-1.45,-1.0);bucket('pgreen',-5.2,-.35,.21,.17);bucket('pred',4.7,-.6,.14,.24)
def stool(x,y,m):
    z=H(x,y);b=bpy.data.meshes.new('stool');bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);[setattr(v.co,'xyz',(v.co.x*.27,v.co.y*.24,v.co.z*.03+.235)) for v in bm.verts]
    for sx in(-1,1):
        for sy in(-1,1):
            g=bmesh.ops.create_cube(bm,size=1)['verts']
            for v in g:k=.5-v.co.z;v.co=Vector((v.co.x*.035+sx*(.105+.03*k),v.co.y*.035+sy*(.09+.03*k),(v.co.z+.5)*.23))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.006,segments=2,affect='EDGES');bm.to_mesh(b);b.materials.append(M[m]);o=bpy.data.objects.new('stool',b);o.location=(x,y,z);o.rotation_euler=(0,0,R.random());ENV.objects.link(o)
stool(-1.15,-.62,'pred');stool(-.75,-1.05,'pblue')
# woven basket with picked cherries beside the mat
bk=lathe('basket','bambd',[(0,.01),(.15,.01),(.2,.12),(.235,.26),(.245,.27),(.225,.26),(.19,.12),(.14,.03)],(-1.75,-1.55,H(-1.75,-1.55)),28)
P_=[(-1.75+.2*math.sqrt(R.random())*math.cos(a),-1.55+.2*math.sqrt(R.random())*math.sin(a),H(-1.75,-1.55)+.235+R.random()*.03) for a in [R.random()*6.28 for _ in range(1500)]]
gi('bcher',bs[0],P_,[(R.random()*6,R.random()*6,0) for _ in P_],[1.1]*len(P_))
