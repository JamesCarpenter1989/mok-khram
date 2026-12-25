import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from parts import *; from render import *; import pose
nm=sys.argv[1]; h=Him(SMILE); p=getattr(pose,nm)(h); M=p.M(); V,_=h.skin(M)
print('eye',xf(M['head'],h.J['eye.L'][0]),'minz',V[h.keep][:,2].min(), 'foot', V[h.regions==9][:,2].min(),'butt z', V[(h.regions==3)][:,2].min())
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; lk=sc.collection.objects.link
m,N,L,b=newmat('c'); b.inputs[0].default_value=(.45,.30,.22,1); b.inputs['Roughness'].default_value=.6
lk(mesh_obj('b',V,h.faces,None,m,1)); 
if hasattr(pose,'props') : 
    for o in pose.props(nm,p): lk(o)
g,_,_,b=newmat('g'); b.inputs[0].default_value=(.25,.25,.25,1)
lk(mesh_obj('g',np.array([[-3,-3,0],[3,-3,0],[3,3,0],[-3,3,0]]),[[0,1,2,3]],None,g))
if nm=='sit': lk(mesh_obj('s',np.array([[-1,0,0],[1,0,0],[1,0,.42],[-1,0,.42],[1,1,.42],[-1,1,.42]]),[[0,1,2,3],[3,2,4,5]],None,g))
light(sc)
views=[((.25,-3.2,1.0),(0,-.1,.62)),((3.2,-.4,1.0),(0,-.15,.62)),((-1.2,-1.8,1.4),(0,-.4,.55))] if nm=='sit' else [((0,-4.6,1.1),(0,-.2,.95)),((4.6,-.4,1.1),(0,-.2,.95)),((-2.4,-3.2,1.6),(0,-.3,.9))]
if len(sys.argv)>2: views=[eval(sys.argv[2])]
from PIL import Image; W=Image.new('RGB',(480*len(views),560))
for i,(c,t) in enumerate(views): shot(sc,c,t,'/tmp/w/p%d.png'%i,480,560,12,60); W.paste(Image.open('/tmp/w/p%d.png'%i).convert('RGB'),(480*i,0))
W.save('/tmp/w/pose.png')
