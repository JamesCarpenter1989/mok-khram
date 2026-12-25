import bpy,sys,numpy as np
sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from himlib import *
h=Him(SMILE if 'smile' in sys.argv else None)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
mat=bpy.data.materials.new('clay'); mat.use_nodes=True; b=mat.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.45
im=mat.node_tree.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(A+'textures/skin_young_asian_male_bare.jpg'); mat.node_tree.links.new(im.outputs[0],b.inputs[0])
b.inputs['Subsurface Weight'].default_value=.15; b.inputs['Subsurface Radius'].default_value=(.01,.004,.002); b.inputs['Subsurface Scale'].default_value=1
def mesh(name,V,F,uv=None,mat=None,sub=1):
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],[list(map(int,f)) if len(set(f))==4 else list(dict.fromkeys(map(int,f))) for f in F]); 
    if uv is not None:
        l=me.uv_layers.new(); l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if sub: md=o.modifiers.new('s','SUBSURF'); md.levels=md.render_levels=sub
    return o
o=mesh('b',h.P,h.faces,h.m.uv[h.fuv.ravel()],mat)
px,ev=h.proxy('proxies/eyes_high-poly.pack')
import eyes
mt=eyes.mats()
T=(.1,-1.9,1.55)
for sd,sg in (('L',1),('R',-1)):
    E=ev[ev[:,0]*sg>0]; 
    c0,r=eyes.fit_sphere(E[E[:,1]>np.percentile(E[:,1],35)]); print(sd,c0,r)
    R=align((0,-1,0),np.array(T)-c0)
    for o in eyes.build('eye'+sd,c0,r,R,None,mt): sc.collection.objects.link(o)
from render import *
c=h.J['eye.L'][0]; tgt=(0,0.0,c[2]-.01)
light(sc)
for nm,cam in (('f',(0.0,-1.3,tgt[2]+.02)),('q',(.75,-1.05,tgt[2]+.02)),('s',(1.3,-.02,tgt[2]))):
    shot(sc,cam,tgt,'/tmp/w/face_%s.png'%nm,360,450,20,130)
from PIL import Image
W=Image.new('RGB',(1080,450)); [W.paste(Image.open(f'/tmp/w/face_{n}.png').convert('RGB'),(i*360,0)) for i,n in enumerate('fqs')]; W.save('/tmp/w/face.png')
