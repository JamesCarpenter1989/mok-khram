"""fast check of head only from the assembled pose (no garments needed)"""
import sys; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
from parts import *; from render import *
from PIL import Image
h=Him(SMILE); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; lk=sc.collection.objects.link
lk(body_obj(h,h.P,skin_mat(),2)); z=h.J['eye.L'][0][2]; head_parts(h,np.eye(4),(.12,-1.6,z-.02),lk); light(sc); W=Image.new('RGB',(1500,625))
for i,c in enumerate(((.12,-1.6,z),(1.2,-1.0,z+.02),(-1.35,.85,z+.05))): shot(sc,c,(0,-.03,z+.0),'/tmp/w/hv.png',360,450,14,150); W.paste(Image.open('/tmp/w/hv.png').convert('RGB').resize((500,625)),(i*500,0))
W.save('/tmp/w/h.png')
