# ---------- light
w=bpy.data.worlds.new('W');S.world=w;w.use_nodes=True;n=w.node_tree;st=n.nodes.new('ShaderNodeTexSky');bg=n.nodes['Background']
print([e.identifier for e in st.bl_rna.properties['sky_type'].enum_items])
st.sky_type='MULTIPLE_SCATTERING';st.sun_elevation=math.radians(1.6);st.sun_rotation=math.radians(232);st.sun_disc=False;st.air_density=1.2;st.aerosol_density=2.6;st.altitude=1100
n.links.new(st.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.26
sun=bpy.data.lights.new('Sun','SUN');sun.energy=7.6;sun.angle=math.radians(1.6);sun.color=(1,.80,.58);so=bpy.data.objects.new('Sun',sun);S.collection.objects.link(so)
az=math.radians(232);so.rotation_euler=(-Vector((math.sin(az)*math.cos(math.radians(1.6)),math.cos(az)*math.cos(math.radians(27)),math.sin(math.radians(27))))).to_track_quat('-Z','Y').to_euler()

hz=bpy.data.node_groups.new('Haze','ShaderNodeTree');hz.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader');hz.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
N=hz.nodes;L=hz.links;gi_=N.new('NodeGroupInput');go=N.new('NodeGroupOutput');cd=N.new('ShaderNodeCameraData');e1=N.new('ShaderNodeMath');e1.operation='MULTIPLY';e1.inputs[1].default_value=-1/430;e2=N.new('ShaderNodeMath');e2.operation='EXPONENT';e3=N.new('ShaderNodeMath');e3.operation='SUBTRACT';e3.inputs[0].default_value=1;lp=N.new('ShaderNodeLightPath');e4=N.new('ShaderNodeMath');e4.operation='MULTIPLY';em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(1,.90,.80,1);em.inputs[1].default_value=1.05;ms=N.new('ShaderNodeMixShader')
L.new(cd.outputs['View Distance'],e1.inputs[0]);L.new(e1.outputs[0],e2.inputs[0]);L.new(e2.outputs[0],e3.inputs[1]);L.new(e3.outputs[0],e4.inputs[0]);L.new(lp.outputs['Is Camera Ray'],e4.inputs[1]);L.new(e4.outputs[0],ms.inputs[0]);L.new(gi_.outputs[0],ms.inputs[1]);L.new(em.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],go.inputs[0])
for m in bpy.data.materials:
    n=m.node_tree;o=[q for q in n.nodes if q.type=='OUTPUT_MATERIAL'][0];src=o.inputs[0].links[0].from_socket
    alpha=None
    if src.node.type=='MIX_SHADER' and src.node.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT':
        l=src.node.inputs[2].links[0];x=l.from_socket;g_=n.nodes.new('ShaderNodeGroup');g_.node_tree=hz;n.links.new(x,g_.inputs[0]);n.links.new(g_.outputs[0],src.node.inputs[2])
    else:g_=n.nodes.new('ShaderNodeGroup');g_.node_tree=hz;n.links.new(src,g_.inputs[0]);n.links.new(g_.outputs[0],o.inputs[0])
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.samples=64;c.adaptive_threshold=.03;c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=2;c.transparent_max_bounces=16;c.transmission_bounces=3;c.sample_clamp_indirect=6;c.caustics_reflective=c.caustics_refractive=False
S.view_layers[0].use_pass_mist=True;w.mist_settings.start=14;w.mist_settings.depth=260;w.mist_settings.falloff='LINEAR';S.render.use_persistent_data=False;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
bpy.context.preferences.filepaths.save_version=0
