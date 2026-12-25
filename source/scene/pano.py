import bpy,sys,math,resource
from mathutils import Vector
mode,out,W,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
bpy.ops.wm.open_mainfile(filepath='/home/claude/hm/env/env2.blend');S=bpy.context.scene
LON,LO,HI=66,-34,32
cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);S.collection.objects.link(o);S.camera=o;o.location=(-1.0,-7.9,1.75);o.rotation_euler=(math.pi/2,0,0)
cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.longitude_min=math.radians(-LON);cam.longitude_max=math.radians(LON);cam.latitude_min=math.radians(LO);cam.latitude_max=math.radians(HI);cam.clip_end=900
S.render.resolution_x=W;S.render.resolution_y=round(W*(HI-LO)/(2*LON));S.cycles.samples=spp;S.cycles.use_auto_tile=True;S.cycles.tile_size=1024
S.view_settings.exposure=.62;S.render.filepath=out
if mode=='nosun':
    for l in bpy.data.objects:
        if l.type=='LIGHT':l.hide_render=True
if mode=='depth':
    S.cycles.use_denoising=False;S.view_layers[0].use_pass_z=True;S.render.image_settings.file_format='OPEN_EXR_MULTILAYER' if False else 'OPEN_EXR'
    t=S.compositing_node_group=bpy.data.node_groups.new('c','CompositorNodeTree');t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');r=t.nodes.new('CompositorNodeRLayers');g=t.nodes.new('NodeGroupOutput');t.links.new(r.outputs['Depth'],g.inputs[0]);S.render.use_compositing=True;S.render.image_settings.color_depth='32'
else:S.render.image_settings.file_format='PNG'
if len(sys.argv)>6:
    i,n=int(sys.argv[5]),int(sys.argv[6]);ov=24/W;S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x=max(0,i/n-ov);S.render.border_max_x=min(1,(i+1)/n+ov);S.render.border_min_y=0;S.render.border_max_y=1
bpy.ops.render.render(write_still=True);print('PEAK',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
