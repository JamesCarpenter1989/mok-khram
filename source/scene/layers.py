# layers.py view kind out width spp [strip n]  kind: sky | lamp | sun:<hour> | depth | look
import bpy,sys,math,resource
sys.path.insert(0,'/home/claude/hm/env')
from views import VIEWS
vw=VIEWS[sys.argv.pop(1)]
from mathutils import Vector
kind,out,W,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
bpy.ops.wm.open_mainfile(filepath='/home/claude/hm/env/'+vw['blend']);S=bpy.context.scene
for n in bpy.data.node_groups['Haze'].nodes:
    if n.type=='EMISSION':n.inputs[1].default_value=0
    if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value+1/430)<1e-4:n.inputs[1].default_value=0
LON,LO,HI=vw['lon'],vw['lo'],vw['hi']
cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);S.collection.objects.link(o);S.camera=o;o.location=vw['pos'];o.rotation_euler=(math.pi/2,0,-math.radians(vw['head']))
cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.longitude_min=math.radians(-LON);cam.longitude_max=math.radians(LON);cam.latitude_min=math.radians(LO);cam.latitude_max=math.radians(HI);cam.clip_end=900
S.render.resolution_x=W;S.render.resolution_y=round(W*(HI-LO)/(2*LON));S.cycles.samples=spp;S.cycles.use_auto_tile=True;S.cycles.tile_size=1024;S.render.film_transparent=True
S.render.use_simplify=True;S.cycles.texture_limit_render='2048'
sun=[q for q in bpy.data.objects if q.type=='LIGHT'][0];w=S.world.node_tree;bg=[n for n in w.nodes if n.type=='BACKGROUND'][0]
for l in list(bg.inputs[0].links):w.links.remove(l)
bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1 if kind=='sky' else 0
sun.hide_render=not kind.startswith('sun')
def pos(h): # Nan, late December; the scene's +Y is compass 310
    la,de=math.radians(19.4),math.radians(-23.3);H=math.radians((h-12.33)*15);el=math.asin(math.sin(la)*math.sin(de)+math.cos(la)*math.cos(de)*math.cos(H))
    az=math.atan2(-math.cos(de)*math.sin(H),math.sin(de)*math.cos(la)-math.cos(de)*math.cos(H)*math.sin(la));return az-math.radians(310),el
if kind.startswith('sun'):
    a,e=pos(float(kind[4:]));e=max(e,math.radians(1.2));d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));sun.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sun.data.energy=math.pi;sun.data.color=(1,1,1);sun.data.angle=math.radians(1.2);S.cycles.max_bounces=3;S.cycles.diffuse_bounces=2;print('SUN',kind,[round(x,3) for x in d])
if kind=='lamp':
    def L(p,e,c,r=.04):
        l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r;q=bpy.data.objects.new('l',l);q.location=p;S.collection.objects.link(q)
    for p,e,c,r in vw['lamps']:L(p,e,c,r)
    S.cycles.sample_clamp_indirect=3
S.view_settings.view_transform='Raw';S.view_settings.look='None';S.view_settings.exposure=0;S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_mode='RGBA';S.render.image_settings.color_depth='16'
if kind=='depth':
    S.cycles.use_denoising=False;S.view_layers[0].use_pass_z=True;t=S.compositing_node_group=bpy.data.node_groups.new('c','CompositorNodeTree');t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');r=t.nodes.new('CompositorNodeRLayers');g=t.nodes.new('NodeGroupOutput');t.links.new(r.outputs['Depth'],g.inputs[0]);S.render.use_compositing=True;S.render.image_settings.color_depth='32'
if kind=='look': # quick preview: soft sky plus the sun at 3 pm
    sun.hide_render=False;a,e=pos(15);d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));sun.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sun.data.energy=6;sun.data.color=(1,.8,.58);bg.inputs[0].default_value=(.62,.78,1,1);bg.inputs[1].default_value=.8;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=vw.get('ex',.6);S.render.image_settings.file_format='PNG'
if len(sys.argv)>7: # PATCH lon0 lon1 lat0 lat1
    l0,l1,b0,b1=map(float,sys.argv[5:9]);S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x=(l0+LON)/(2*LON);S.render.border_max_x=(l1+LON)/(2*LON);S.render.border_min_y=(b0-LO)/(HI-LO);S.render.border_max_y=(b1-LO)/(HI-LO)
elif len(sys.argv)>6:
    i,n=int(sys.argv[5]),int(sys.argv[6]);ov=24/W;S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x=max(0,i/n-ov);S.render.border_max_x=min(1,(i+1)/n+ov);S.render.border_min_y=0;S.render.border_max_y=1
S.render.filepath=out;bpy.ops.render.render(write_still=True);print('PEAK',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
