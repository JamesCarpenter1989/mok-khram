"""load leng2.glb, pose it, render. avtest.py <out.png> <view,view..> [jacket] [pose] [w,h,spp] [morph=v,...]"""
import sys,math; sys.path.insert(0,'/home/claude/hm/work_leng/build/scripts')
import bpy,numpy as np; from mathutils import Matrix,Vector; from PIL import Image
import render; render.EXPO=0.
R=lambda ax,d: Matrix.Rotation(math.radians(d),3,ax)   # blender axes: X right(his left), -Y forward, Z up
POSES=dict(rest={},
 up={'LeftShoulder':R('Y',-14),'RightShoulder':R('Y',14),'LeftArm':R('Y',-118)@R('X',8),'RightArm':R('Y',118)@R('X',8),'LeftForeArm':R('Y',-12)@R('X',-0),'RightForeArm':R('Y',12)},
 bend={'Hips':R('X',20),'Spine':R('X',10),'Spine1':R('X',8),'Spine2':R('X',7),'LeftUpLeg':R('X',-30),'RightUpLeg':R('X',-26),'LeftLeg':R('X',14),'RightLeg':R('X',10),'LeftArm':R('X',-62)@R('Y',22),'RightArm':R('X',-52)@R('Y',-22),'LeftForeArm':R('X',-30),'RightForeArm':R('X',-40),'Neck':R('X',-14),'Head':R('X',-10)},
 sit={'LeftUpLeg':R('X',-84)@R('Y',-6),'RightUpLeg':R('X',-84)@R('Y',6),'LeftLeg':R('X',80),'RightLeg':R('X',80),'Spine':R('X',8),'LeftArm':R('X',-34)@R('Y',20),'RightArm':R('X',-34)@R('Y',-20),'LeftForeArm':R('X',-34),'RightForeArm':R('X',-34)},
 stride={'LeftUpLeg':R('X',-30),'LeftLeg':R('X',12),'RightUpLeg':R('X',22),'RightLeg':R('X',38),'RightFoot':R('X',10),'LeftArm':R('Y',28)@R('X',24),'RightArm':R('Y',-28)@R('X',-26),'LeftForeArm':R('X',-14),'RightForeArm':R('X',-28),'Spine1':R('Z',-6),'Head':R('Z',4)})
VW=dict(hair=((.55,-1.2,1.72),(0,-.06,1.66),230),torso=((1.0,-2.4,1.35),(0,0,1.15),75),legs=((.9,-2.6,.8),(0,0,.45),75),front=((0,-4.6,1.15),(0,0,.90),62),q=((2.4,-3.9,1.3),(0,0,.90),62),back=((-1.4,4.4,1.3),(0,0,.9),62),face=((.12,-1.55,1.62),(0,-.09,1.585),175),chest=((.45,-1.9,1.45),(0,-.05,1.36),95),side=((4.6,-.3,1.2),(0,0,.9),62),up=((.9,-3.3,1.6),(0,0,1.35),62),upb=((-1.2,3.2,1.6),(0,0,1.35),62),hands=((.9,-1.2,1.1),(.42,-.12,.95),110),neck=((.9,-1.3,1.55),(0,-.03,1.46),170),throat=((.3,-1.2,1.62),(0,-.05,1.44),330))
def main():
    a=sys.argv; out,views=a[1],a[2].split(','); jk=a[3]; ps=a[4]; w,h,s=map(int,a[5].split(',')); mo=dict((x.split('=')[0],float(x.split('=')[1])) for x in (a[6].split(',') if len(a)>6 else []))
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='/home/claude/hm/work_leng/build/leng2.glb'); sc=bpy.context.scene; arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    for o in list(bpy.data.objects):
        n=o.name
        if n.startswith('jacket_') and n!=jk: o.hide_render=True
        if o.type=='MESH' and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks:
                if k.name in mo: k.value=mo[k.name]
    for b,r in POSES[ps].items():
        pb=arm.pose.bones[b]; q=pb.bone.matrix_local.to_3x3(); pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(q.inverted()@r@q).to_quaternion()
    W_=bpy.data.worlds.new('W'); sc.world=W_; bg=W_.node_tree.nodes['Background']; bg.inputs[0].default_value=(.62,.68,.76,1); bg.inputs[1].default_value=.7
    l=bpy.data.lights.new('s','SUN'); l.energy=2.6; l.angle=.05; l.color=(1,.93,.84); o=bpy.data.objects.new('s',l); o.rotation_euler=Vector((-.75,-1,1.0)).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
    me=bpy.data.meshes.new('g'); me.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]); m=bpy.data.materials.new('g'); m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.32,.31,.29,1); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('g',me))
    im=Image.new('RGB',(w*len(views),h))
    for i,v in enumerate(views): c,t,ln=VW[v]; render.shot(sc,c,t,'/tmp/w/at.png',w,h,s,ln); im.paste(Image.open('/tmp/w/at.png').convert('RGB'),(i*w,0))
    im.save(out)
main()
