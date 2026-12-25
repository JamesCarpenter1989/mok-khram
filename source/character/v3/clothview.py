import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from parts import *; from render import *; import pose,os
nm=sys.argv[1]; h=Him(SMILE); p=getattr(pose,nm)(h); V,_=h.skin(p.M())
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; lk=sc.collection.objects.link
m,_,_,b=newmat('c'); b.inputs[0].default_value=(.45,.30,.22,1); lk(mesh_obj('b',V,h.faces,None,m,1))
m,_,_,b=newmat('t'); b.inputs[0].default_value=(.18,.19,.21,1); b.inputs['Roughness'].default_value=.9
m2,_,_,b=newmat('p'); b.inputs[0].default_value=(.16,.13,.09,1); b.inputs['Roughness'].default_value=.9
d=np.load('/tmp/w/cl_%s_p.npz'%nm); lk(mesh_obj('p',d['pX'],d['pF'],None,m2,1))
if os.path.exists('/tmp/w/cl_%s_t.npz'%nm): d=np.load('/tmp/w/cl_%s_t.npz'%nm); lk(mesh_obj('t',d['X'],d['F'],None,m,1))
g,_,_,b=newmat('g'); b.inputs[0].default_value=(.25,.25,.25,1); lk(mesh_obj('g',np.array([[-3,-3,0],[3,-3,0],[3,3,0],[-3,3,0]]),[[0,1,2,3]],None,g))
if nm=='sit': lk(mesh_obj('s',np.array([[-1,0,0],[1,0,0],[1,0,.42],[-1,0,.42],[1,1,.42],[-1,1,.42]]),[[0,1,2,3],[3,2,4,5]],None,g))
light(sc)
views=[((.25,-3.0,1.0),(0,-.1,.62)),((3.0,-.8,1.0),(0,-.15,.62)),((.35,-1.9,1.1),(.03,-.1,.90))] if nm=='sit' else [((0,-4.6,1.1),(0,-.2,.95)),((4.6,-.4,1.1),(0,-.2,.95)),((-2.4,-3.2,1.6),(0,-.3,.9))]
from PIL import Image; W=Image.new('RGB',(540*len(views),630))
for i,(c,t) in enumerate(views): shot(sc,c,t,'/tmp/w/p%d.png'%i,540,630,12,60); W.paste(Image.open('/tmp/w/p%d.png'%i).convert('RGB'),(540*i,0))
W.save('/tmp/w/pose.png')
