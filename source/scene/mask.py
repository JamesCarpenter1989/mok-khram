# mask.py view : full-size depth and an exact map of what is foliage
import bpy,sys,math
sys.path.insert(0,'/home/claude/hm/env');from views import VIEWS
v=sys.argv[1];W=int(sys.argv[2]);vw=VIEWS[v];bpy.ops.wm.open_mainfile(filepath='/home/claude/hm/env/'+vw['blend']);S=bpy.context.scene
LEAF=('mango','jac','fern','frond','grassc','weed','dleaf','leaf','coffee','cof','banana','papaya','greeng','cb0','cb1','cb2','cb3')
names=[]
for m in bpy.data.materials:
    n=m.node_tree;
    if not n:continue
    out=[q for q in n.nodes if q.type=='OUTPUT_MATERIAL' and q.inputs[0].links]
    if not out:continue
    fol=any(k in m.name.lower() for k in LEAF) and not any(k in m.name.lower() for k in('dleaf','straw'));names.append((m.name,fol));e=n.nodes.new('ShaderNodeEmission');c=1 if fol else 0;e.inputs[0].default_value=(c,c,c,1);o=out[0]
    # keep leaf cut-outs: find the transparent mix, swap only the solid side
    stack=[o.inputs[0].links[0]];hit=False
    while stack:
        l=stack.pop();nd=l.from_node
        if nd.type=='GROUP' and nd.inputs and nd.inputs[0].links:stack.append(nd.inputs[0].links[0]);continue
        if nd.type=='MIX_SHADER' and nd.inputs[1].links and nd.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT':
            n.links.new(e.outputs[0],nd.inputs[2]);n.links.new(nd.outputs[0],o.inputs[0]);hit=True
    if not hit:n.links.new(e.outputs[0],o.inputs[0])
print('LEAF',[a for a,b in names if b]);print('SOLID',[a for a,b in names if not b])
if len(sys.argv)>3:sys.exit()
for q in bpy.data.objects:
    if q.type=='LIGHT':q.hide_render=True
w=S.world.node_tree;bg=[n for n in w.nodes if n.type=='BACKGROUND'][0];[w.links.remove(l) for l in list(bg.inputs[0].links)];bg.inputs[1].default_value=0
cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);S.collection.objects.link(o);S.camera=o;o.location=vw['pos'];o.rotation_euler=(math.pi/2,0,-math.radians(vw['head']))
LON,LO,HI=vw['lon'],vw['lo'],vw['hi'];cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.longitude_min=math.radians(-LON);cam.longitude_max=math.radians(LON);cam.latitude_min=math.radians(LO);cam.latitude_max=math.radians(HI);cam.clip_end=900
S.render.resolution_x=W;S.render.resolution_y=round(W*(HI-LO)/(2*LON));S.render.film_transparent=True;S.cycles.use_auto_tile=True;S.cycles.tile_size=1024;S.cycles.use_denoising=False;S.cycles.max_bounces=0;S.cycles.transparent_max_bounces=16;S.cycles.pixel_filter_type='BOX';S.cycles.filter_width=.01
S.view_settings.view_transform='Raw';S.view_settings.look='None';S.view_settings.exposure=0;S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_mode='RGBA'
S.cycles.samples=1;S.view_layers[0].use_pass_z=True;t=S.compositing_node_group=bpy.data.node_groups.new('c','CompositorNodeTree');t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');r=t.nodes.new('CompositorNodeRLayers');g=t.nodes.new('NodeGroupOutput');cc=t.nodes.new('CompositorNodeCombineColor');sp=t.nodes.new('CompositorNodeSeparateColor')
t.links.new(r.outputs['Image'],sp.inputs[0]);t.links.new(r.outputs['Depth'],cc.inputs[0]);t.links.new(sp.outputs[0],cc.inputs[1]);t.links.new(r.outputs['Alpha'],cc.inputs[2]);t.links.new(cc.outputs[0],g.inputs[0]);S.render.use_compositing=True;S.render.image_settings.color_depth='32'
S.render.filepath=f'/home/claude/hm/env/L/{v}.mask.exr';bpy.ops.render.render(write_still=True)
