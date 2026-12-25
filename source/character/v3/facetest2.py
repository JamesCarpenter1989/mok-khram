import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from parts import *; from render import *
h=Him(SMILE); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; lk=sc.collection.objects.link
lk(body_obj(h,h.P,skin_mat(),2)); z=h.J['eye.L'][0][2]
sc.cycles_curves.shape='RIBBONS' if hasattr(sc,'cycles_curves') else None
cams=dict(f=(.12,-1.6,z-.02),q=(.95,-1.25,z+.0),b=(-1.4,.7,z+.15),c=(.05,-1.6,z-.01))
which=sys.argv[1] if len(sys.argv)>1 else 'fq'
head_parts(h,np.eye(4),(.12,-1.6,z-.02),lk); light(sc)
for n in which:
    w,hh=(360,450); shot(sc,cams[n],(0,-.03 if n!='c' else 0,z-.005 if n!='c' else z-.012),'/tmp/w/h_%s.png'%n,w,hh,14,150 if n!='c' else 330)
