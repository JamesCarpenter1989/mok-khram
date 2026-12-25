# probe.py blend : what the light really is at each spot he uses. Spherical harmonics (3 bands) of sky light, 16 suns (bounce only) and lamps.
import bpy,sys,math,json,numpy as np,os
sys.path.insert(0,'/home/claude/hm/env');from views import VIEWS
which=sys.argv[1]
P={'env2':{'rake':(-3.35,-1.02,.95),'chop':(1.055,-1.14,1.0),'sit':(-2.5,-.115,.75),'shop':(-8.551,-8.85,.65),'road':(-6.4,-4.2,.6),'yard':(-.6,-.45,.95),'wash':(-5.0,-.85,1.25),'roadside':(-1.2,-2.6,.35),'pen':(2.4,-1.6,.3)},
 'farm':{'farm':(1.02,1.42,1.1),'dogf':(1.95,.75,.35)},'room':{'sleep':(.75,2.62,.75)}}[which]
view={'env2':'house','farm':'farm','room':'room'}[which];lampsets={'env2':VIEWS['house']['lamps']+VIEWS['street']['lamps'][2:],'farm':[],'room':VIEWS['room']['lamps']}[which]
bpy.ops.wm.open_mainfile(filepath=f'/home/claude/hm/env/{which}.blend');S=bpy.context.scene
for n in bpy.data.node_groups['Haze'].nodes:
    if n.type=='EMISSION':n.inputs[1].default_value=0
sun=[q for q in bpy.data.objects if q.type=='LIGHT'][0];w=S.world.node_tree;bg=[n for n in w.nodes if n.type=='BACKGROUND'][0]
for l in list(bg.inputs[0].links):w.links.remove(l)
bg.inputs[0].default_value=(1,1,1,1)
cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);S.collection.objects.link(o);S.camera=o;o.rotation_euler=(math.pi/2,0,0);cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.clip_start=.05;cam.clip_end=900
W,Hh=64,32;S.render.resolution_x=W;S.render.resolution_y=Hh;S.render.film_transparent=False;S.cycles.use_denoising=False;S.render.use_persistent_data=True;S.render.use_simplify=True;S.cycles.texture_limit_render='1024';S.cycles.use_adaptive_sampling=False
S.view_settings.view_transform='Raw';S.view_settings.look='None';S.view_settings.exposure=0;S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='32'
def pos(h):
    la,de=math.radians(19.4),math.radians(-23.3);H=math.radians((h-12.33)*15);el=math.asin(math.sin(la)*math.sin(de)+math.cos(la)*math.cos(de)*math.cos(H));az=math.atan2(-math.cos(de)*math.sin(H),math.sin(de)*math.cos(la)-math.cos(de)*math.cos(H)*math.sin(la));return az-math.radians(310),el
import OpenEXR;from mathutils import Vector
v,u=np.mgrid[0:Hh,0:W];lon=(u+.5)/W*2*math.pi-math.pi;lat=math.pi/2-(v+.5)/Hh*math.pi
X=np.sin(lon)*np.cos(lat);Y=np.cos(lon)*np.cos(lat);Z=np.sin(lat);dw=np.cos(lat)*(2*math.pi/W)*(math.pi/Hh)
x,y,z=X,Z,-Y # three.js axes
B=[.282095*np.ones_like(x),.488603*y,.488603*z,.488603*x,1.092548*x*y,1.092548*y*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-y*y)]
def shot(spp):
    S.cycles.samples=spp;f='/tmp/probe_%s.exr'%which;S.render.filepath=f;bpy.ops.render.render(write_still=True);e=OpenEXR.File(f).channels();a=(e['RGB'] if 'RGB' in e else e['RGBA']).pixels[...,:3];return [[round(float((a[...,c]*b*dw).sum()),5) for c in range(3)] for b in B]
HR=sorted(float(h) for h in "12.6 9.1 15.4 7.0 10.5 14.0 16.8 17.5 7.7 8.4 9.8 11.2 11.9 13.3 14.7 16.1".split())
lo=[]
for p,e,c,r in lampsets:
    l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r;q=bpy.data.objects.new('l',l);q.location=p;S.collection.objects.link(q);q.hide_render=True;lo.append(q)
out={'hours':HR,'p':{}}
for k,p in P.items():
    o.location=p;R={'at':[p[0],p[2],-p[1]]};bg.inputs[1].default_value=1;sun.hide_render=True;R['sky']=shot(96);bg.inputs[1].default_value=0;sun.hide_render=False;R['sun']=[]
    sun.data.energy=math.pi;sun.data.color=(1,1,1);sun.data.angle=math.radians(1.2)
    for h in HR:
        a,e=pos(h);e=max(e,math.radians(1.2));d=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));sun.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();R['sun'].append(shot(48))
    sun.hide_render=True
    if lo:
        for q in lo:q.hide_render=False
        R['lamp']=shot(128)
        for q in lo:q.hide_render=True
    out['p'][k]=R;print('PROBE',k,R['sky'][0],R['sun'][8][0],R.get('lamp',[0])[0],flush=True)
json.dump(out,open(f'/home/claude/hm/env/L/probe_{which}.json','w'))
