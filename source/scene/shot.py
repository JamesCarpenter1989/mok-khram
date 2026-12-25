import bpy,sys,math
from mathutils import Vector
# usage: shot.py out w h spp  camx camy camz  tx ty tz  lens [char.blend x y z rotdeg]  [fstop focusdist] [exp]
a=sys.argv[1:];out,w,h,spp=a[0],int(a[1]),int(a[2]),int(a[3]);v=[float(q) for q in a[4:11]]
bpy.ops.wm.open_mainfile(filepath='/home/claude/hm/env/env.blend');S=bpy.context.scene
kv=dict(q.split('=',1) for q in a[11:])
cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);S.collection.objects.link(o);S.camera=o;o.location=v[:3];o.rotation_euler=(Vector(v[3:6])-Vector(v[:3])).to_track_quat('-Z','Y').to_euler();cam.lens=v[6];cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.clip_end=900
if 'f' in kv:cam.dof.use_dof=True;cam.dof.aperture_fstop=float(kv['f']);cam.dof.focus_distance=float(kv['fd'])
if 'char' in kv:
    f,x,y,z,r=kv['char'].split(',')
    with bpy.data.libraries.load(f) as (s,d):d.collections=['Him']
    e=bpy.data.objects.new('h',None);e.instance_type='COLLECTION';e.instance_collection=d.collections[0];e.location=(float(x),float(y),float(z));e.rotation_euler=(0,0,math.radians(float(r)));S.collection.objects.link(e)

S.view_settings.exposure=float(kv.get('exp',0));S.render.resolution_x=w;S.render.resolution_y=h;S.cycles.samples=spp;S.render.filepath=out
if out.endswith('.jpg'):S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
S.cycles_curves.shape='RIBBONS';S.cycles_curves.subdivisions=1;S.cycles.debug_use_spatial_splits=False;S.render.use_simplify=True;S.cycles.texture_limit_render='2048'
S.cycles.use_auto_tile=True;S.cycles.tile_size=512
if 'cull' in kv:
    for q in list(bpy.data.collections['Env'].objects):
        if q.name.split('.')[0] in kv['cull'].split(','):bpy.data.objects.remove(q)
bpy.ops.render.render(write_still=True)
