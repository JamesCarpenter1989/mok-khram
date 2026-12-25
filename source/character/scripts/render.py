import bpy,math,sys
from mathutils import Vector
def light(sc,sun=3.2,az=-55,el=38):
    w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
    # simple warm-horizon sky gradient + ground bounce
    tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); 
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; nt.links.new(sp.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],r.inputs[0])
    e=r.color_ramp.elements; e[0].position=.40; e[0].color=(.10,.085,.06,1); e[1].position=.52; e[1].color=(.75,.72,.68,1); x=e.new(.8); x.color=(.32,.45,.72,1)
    nt.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.75
    l=bpy.data.lights.new('sun','SUN'); l.energy=sun; l.angle=math.radians(1.2); l.color=(1,.84,.66); o=bpy.data.objects.new('sun',l); sc.collection.objects.link(o)
    a,b=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
def shot(sc,cam,tgt,path,w,h,spp,lens=85):
    c=sc.camera
    if not c: c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera=c
    c.location=cam; c.data.lens=lens; c.data.sensor_width=36; c.data.sensor_fit='AUTO'; c.data.clip_start=.02
    c.rotation_euler=(Vector(tgt)-Vector(cam)).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=spp; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
    cy.max_bounces=8; cy.transparent_max_bounces=16; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=3
    sc.render.threads_mode='FIXED'; sc.render.threads=2
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100; sc.render.filepath=path; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=getattr(sys.modules[__name__],"EXPO",.55)
    bpy.ops.render.render(write_still=True)
