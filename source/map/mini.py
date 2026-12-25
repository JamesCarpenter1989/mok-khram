import bpy,sys,math
from mathutils import Vector
jobs=sys.argv[2:];bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);S=bpy.context.scene;S.render.film_transparent=True
nt=S.world.node_tree
for n in nt.nodes:
    if n.type=='OUTPUT_WORLD':
        for l in list(n.inputs['Volume'].links):nt.links.remove(l)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;cam.type='ORTHO';cam.clip_end=300;cam.sensor_fit='HORIZONTAL'
S.cycles.samples=40;S.cycles.use_denoising=True;S.cycles.texture_limit_render='1024';S.render.use_simplify=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.resolution_percentage=100
sun=[o for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN']
for j in jobs:
    out,names,cx,cy,cz,az,el,sc,w,h,sa=j.split(',');names=names.split('+');az,el,sa=[math.radians(float(v)) for v in(az,el,sa)];c=Vector((float(cx),float(cy),float(cz)))
    for o in S.objects:
        if o.type in('MESH','CURVE','CURVES'):
            n=o.name.split('.')[0];k=n in names or o.name in names;o.hide_render=not k
    d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)));co.location=c+d*60;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.ortho_scale=float(sc)
    q=Vector((math.sin(az+sa)*.7,-math.cos(az+sa)*.7,.75));
    for s in sun:s.rotation_euler=q.to_track_quat('Z','Y').to_euler()
    S.render.resolution_x=int(w);S.render.resolution_y=int(h);S.render.filepath='/home/claude/hm/ui/mini/'+out;bpy.ops.render.render(write_still=True)
