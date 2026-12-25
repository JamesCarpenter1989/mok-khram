"""edge stretch of each garment in a pose vs rest: avstretch.py file.glb"""
import sys; src=open('/home/claude/hm/work_leng/build/scripts/avtest.py').read(); i=src.index("R=lambda"); j=src.index("VW=dict(")
import math,bpy,numpy as np; from mathutils import Matrix
exec(src[i:j])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
def co(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; X=np.zeros(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',X); return X.reshape(-1,3)
G=[o for o in bpy.data.objects if o.name in('jacket_hmong','jacket_camo','tshirt','jeans')]; rest={o.name:co(o) for o in G}
for ps in ('up','sit','stride'):
    for b in arm.pose.bones: b.rotation_mode='QUATERNION'; b.rotation_quaternion=(1,0,0,0)
    for b,r in POSES[ps].items(): pb=arm.pose.bones[b]; q=pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion=(q.inverted()@r@q).to_quaternion()
    bpy.context.view_layer.update()
    for o in G:
        e=np.array([x.vertices[:] for x in o.data.edges]); a,b=rest[o.name],co(o); l0=np.linalg.norm(a[e[:,0]]-a[e[:,1]],axis=1); k=l0>.002; l1=np.linalg.norm(b[e[:,0]]-b[e[:,1]],axis=1); r=(l1/np.maximum(l0,1e-6))[k]; print('STR',ps,o.name,'p50/95/99',np.percentile(r,[50,95,99]).round(2),'share over 1.5x %.1f%%'%((r>1.5).mean()*100))
