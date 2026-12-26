# vlayers.py kind out ppd spp lon0 lon1 lat0 lat1 [view] : one patch of the single village panorama at ppd pixels per degree.
# kind: sky | lamp | sun:<hour> | mask | look.  Several patches in one go: vlayers.py jobs.json (list of argument lists)
import bpy,sys,os,math,json,resource,time
sys.path.insert(0,'/home/claude/hm/env');from views import VIEWS
from mathutils import Vector
a=sys.argv[1:];JOBS=json.load(open(a[0])) if a[0].endswith('.json') else [a]
def pos(h): # Nan, late December; the scene's +Y is compass 310
    la,de=math.radians(19.4),math.radians(-23.3);H=math.radians((h-12.33)*15);el=math.asin(math.sin(la)*math.sin(de)+math.cos(la)*math.cos(de)*math.cos(H))
    az=math.atan2(-math.cos(de)*math.sin(H),math.sin(de)*math.cos(la)-math.cos(de)*math.cos(H)*math.sin(la));return az-math.radians(310),el
def aim_sun(sun,h):
    a_,e=pos(h);e=max(e,math.radians(1.2));d=Vector((math.sin(a_)*math.cos(e),math.cos(a_)*math.cos(e),math.sin(e)));sun.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
def border(S,vw,l0,l1,b0,b1):LON,LO,HI=vw['lon'],vw['lo'],vw['hi'];S.render.border_min_x=(l0+LON)/(2*LON);S.render.border_max_x=(l1+LON)/(2*LON);S.render.border_min_y=(b0-LO)/(HI-LO);S.render.border_max_y=(b1-LO)/(HI-LO)
def rail(S):
    "the second washing pole, hung on two cords from the purlins under the eave"
    env=bpy.data.collections['Env']
    def cyl(p,q,rad,m,seg=10,taper=1):
        p,q=Vector(p),Vector(q);d=(q-p);L=d.length;d/=L;a=d.orthogonal().normalized();c=d.cross(a);st=[0,L];z=.12
        if seg>6:
            while z<L-.05:st+=[z-.010,z,z+.010];z+=.31
        st.sort();v=[];uv=[];f=[]
        for i,t in enumerate(st):
            nd=seg>6 and any(abs(t-(.12+.31*k))<1e-6 for k in range(20));rr=rad*(1.12 if nd else 1)*(1-(1-taper)*t/L)
            for k in range(seg):v.append(tuple(p+d*t+(a*math.cos(k*6.28319/seg)+c*math.sin(k*6.28319/seg))*rr))
        for i in range(len(st)-1):
            for k in range(seg):f.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k));uv+=[(.1+st[i]*.5,.40+k*.01),(.1+st[i]*.5,.41+k*.01),(.1+st[i+1]*.5,.41+k*.01),(.1+st[i+1]*.5,.40+k*.01)]
        f+=[tuple(range(seg))[::-1],tuple(range(len(v)-seg,len(v)))];uv+=[(.1,.4)]*(2*seg)
        me=bpy.data.meshes.new('rail2');me.from_pydata(v,[],f);u=me.uv_layers.new(name='uv')
        for i,q_ in enumerate(uv):u.data[i].uv=q_
        at=me.attributes.new('v','FLOAT','FACE');[setattr(x,'value',.55) for x in at.data];me.materials.append(bpy.data.materials[m]);me.polygons.foreach_set('use_smooth',[1]*len(f));me.update();env.objects.link(bpy.data.objects.new('rail2',me))
    cyl((-5.02,-.30,1.578),(-3.12,-.30,1.572),.016,'bambd',taper=.85)
    for x in(-4.51,-3.77):
        t=3.62+.255*x+.03
        for s in(-1,1):cyl((x+s*.012,-.30,1.56),(x,-.30,t),.0028,'wire',5)
        cyl((x-.022,-.30,1.576),(x+.022,-.30,1.576),.021,'wire',6)
def fine():
    "close pictures only: fibres in the wood and grit in the earth, finer than the photographs they are made from"
    WOOD=('wall','wall2','beam','pale','bambd','end','bark','bamboo');EARTH=('mud','road','conc','block')
    for m in bpy.data.materials:
        w=m.name in WOOD
        if not(w or m.name in EARTH) or not m.node_tree:continue
        n=m.node_tree;N=n.nodes.new;K=n.links.new;b=[q for q in n.nodes if q.type=='BSDF_PRINCIPLED']
        if not b or not b[0].inputs['Base Color'].links:continue
        b=b[0]
        if w:tc=N('ShaderNodeUVMap');co=tc.outputs[0];sets=[((22,430,1),1,.34),((45,950,1),1,.30)] # u runs with the grain
        else:tc=N('ShaderNodeNewGeometry');co=tc.outputs['Position'];sets=[((120,120,120),1,.30),((330,330,330),1,.30)]
        f=None;h=None;po=N('ShaderNodeNewGeometry').outputs['Position']
        if w:sets.append(((260,260,260),0,.24)) # sawn ends and edges, where the photograph is smeared
        for sc,ownuv,amp in sets:
            mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=sc;K(co if ownuv else po,mp.inputs[0]);t=N('ShaderNodeTexNoise');t.inputs['Scale'].default_value=1;t.inputs['Detail'].default_value=2;K(mp.outputs[0],t.inputs['Vector'])
            r=N('ShaderNodeMapRange');r.inputs[1].default_value=.36;r.inputs[2].default_value=.64;r.inputs[3].default_value=1-amp;r.inputs[4].default_value=1+amp;K(t.outputs[0],r.inputs[0])
            if f is None:f=r.outputs[0];h=t.outputs[0]
            else:q=N('ShaderNodeMath');q.operation='MULTIPLY';K(f,q.inputs[0]);K(r.outputs[0],q.inputs[1]);f=q.outputs[0]
        v=N('ShaderNodeVectorMath');v.operation='SCALE';l=b.inputs['Base Color'].links[0];K(l.from_socket,v.inputs[0]);K(f,v.inputs['Scale']);K(v.outputs[0],b.inputs['Base Color'])
        u=N('ShaderNodeBump');u.inputs['Strength'].default_value=.5;u.inputs['Distance'].default_value=.0014 if w else .003;K(h,u.inputs['Height'])
        if b.inputs['Normal'].links:K(b.inputs['Normal'].links[0].from_socket,u.inputs['Normal'])
        K(u.outputs[0],b.inputs['Normal'])
def shoproof():
    "the shop's clear plastic sheets only mirrored the sky: weathered zinc and faded blue ones instead, one kind per sheet"
    n=0
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.data.materials:continue
        me=o.data;ix=[i for i,m in enumerate(me.materials) if m and m.name=='skyl']
        if not ix or not o.name.startswith('shop'):continue
        F=[p for p in me.polygons if p.material_index in ix];par={}
        def fd(x):
            while par.setdefault(x,x)!=x:par[x]=par[par[x]];x=par[x]
            return x
        key=lambda v:tuple(round(c,4) for c in me.vertices[v].co)
        for p in F:
            v=[key(q) for q in p.vertices]
            for q in v[1:]:par[fd(q)]=fd(v[0])
        gr={}
        for p in F:gr.setdefault(fd(key(p.vertices[0])),[]).append(p)
        cen=lambda g:(o.matrix_world@(sum((p.center for p in g),Vector())/len(g)))
        G=sorted(gr.values(),key=lambda g:(round(cen(g).z,1),cen(g).y));new=[]
        for nm in('bluesheet','zinc','zincr'):
            m=bpy.data.materials[nm].copy();m.name='NEW_'+nm;me.materials.append(m);new.append(len(me.materials)-1)
        for k,g in enumerate(G):
            for p in g:p.material_index=new[(0,1,0,2)[k%4]]
        n+=len(G)
    print('SHEETS',n)
LAST=[None]
def run(j,first):
    kind,out,ppd,spp=j[0],j[1],float(j[2]),int(j[3]);l0,l1,b0,b1=map(float,j[4:8]);vw=VIEWS[j[8] if len(j)>8 else 'village'];t0=time.time()
    k=(kind[:3],ppd,spp,j[8] if len(j)>8 else 'village')
    if LAST[0]==k: # same scene, another strip or another sun: no reloading
        S=bpy.context.scene;border(S,vw,l0,l1,b0,b1)
        if kind.startswith('sun'):aim_sun([q for q in bpy.data.objects if q.type=='LIGHT'][0],float(kind[4:]))
        S.render.filepath=out;bpy.ops.render.render(write_still=True);print('DONE',kind,out,round(time.time()-t0),'s PEAK',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,flush=True);return
    LAST[0]=k
    bpy.ops.wm.open_mainfile(filepath='/home/claude/hm/env/'+vw['blend']);S=bpy.context.scene;S.render.use_persistent_data=True
    if 'env2' in vw['blend']:rail(S)
    if 'env2' in vw['blend']:shoproof()
    if ppd>=80 and kind=='sky' and not os.environ.get('PLAIN'):fine()
    for n in bpy.data.node_groups['Haze'].nodes:
        if n.type=='EMISSION':n.inputs[1].default_value=0
        if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value+1/430)<1e-4:n.inputs[1].default_value=0
    LON,LO,HI=vw['lon'],vw['lo'],vw['hi'];cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);S.collection.objects.link(o);S.camera=o;o.location=vw['pos'];o.rotation_euler=(math.pi/2,0,-math.radians(vw['head']))
    cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.longitude_min=math.radians(-LON);cam.longitude_max=math.radians(LON);cam.latitude_min=math.radians(LO);cam.latitude_max=math.radians(HI);cam.clip_end=900
    W=round(ppd*2*LON);H=round(ppd*(HI-LO));S.render.resolution_x=W;S.render.resolution_y=H;S.cycles.samples=spp;S.cycles.use_auto_tile=True;S.cycles.tile_size=1024;S.render.film_transparent=True;S.render.use_simplify=True;S.cycles.texture_limit_render='2048'
    if ppd>=80 and kind=='sky':S.cycles.texture_limit_render='OFF';print('DN',S.cycles.use_denoising,S.cycles.denoiser,S.cycles.denoising_input_passes,S.cycles.denoising_prefilter);S.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL';S.cycles.denoising_prefilter='ACCURATE'
    S.render.use_border=S.render.use_crop_to_border=True;S.render.border_min_x=(l0+LON)/(2*LON);S.render.border_max_x=(l1+LON)/(2*LON);S.render.border_min_y=(b0-LO)/(HI-LO);S.render.border_max_y=(b1-LO)/(HI-LO)
    sun=[q for q in bpy.data.objects if q.type=='LIGHT'][0];w=S.world.node_tree;bg=[n for n in w.nodes if n.type=='BACKGROUND'][0]
    for l in list(bg.inputs[0].links):w.links.remove(l)
    bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1 if kind=='sky' else 0;sun.hide_render=not kind.startswith('sun')
    S.view_settings.view_transform='Raw';S.view_settings.look='None';S.view_settings.exposure=0;S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_mode='RGBA';S.render.image_settings.color_depth='16'
    if kind.startswith('sun'):
        a_,e=pos(float(kind[4:]));e=max(e,math.radians(1.2));d=Vector((math.sin(a_)*math.cos(e),math.cos(a_)*math.cos(e),math.sin(e)));sun.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sun.data.energy=math.pi;sun.data.color=(1,1,1);sun.data.angle=math.radians(1.2);S.cycles.max_bounces=3;S.cycles.diffuse_bounces=2
        if vw['blend']=='room.blend':S.cycles.max_bounces=9;S.cycles.diffuse_bounces=8;S.cycles.sample_clamp_indirect=6 # one small window: the walls live on light that has bounced many times
    if kind=='sky' and vw['blend']=='room.blend':S.cycles.max_bounces=12;S.cycles.diffuse_bounces=10
    if kind=='lamp':
        for p,e,c,r in vw['lamps']:l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r;q=bpy.data.objects.new('l',l);q.location=p;S.collection.objects.link(q)
        S.cycles.sample_clamp_indirect=3
    if kind=='look':
        sun.hide_render=False;a_,e=pos(15);d=Vector((math.sin(a_)*math.cos(e),math.cos(a_)*math.cos(e),math.sin(e)));sun.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sun.data.energy=6;sun.data.color=(1,.8,.58);bg.inputs[0].default_value=(.62,.78,1,1);bg.inputs[1].default_value=.8;S.view_settings.view_transform='AgX';S.view_settings.exposure=.6;S.render.image_settings.file_format='PNG'
    if kind=='fill': # plain colour of every surface, darker in the corners: used as bounced light indoors
        S.cycles.use_denoising=False;S.cycles.max_bounces=1;vl=S.view_layers[0];vl.use_pass_diffuse_color=True;vl.use_pass_ambient_occlusion=True;S.world.light_settings.distance=1.6
        t=S.compositing_node_group=bpy.data.node_groups.new('c','CompositorNodeTree');t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');r=t.nodes.new('CompositorNodeRLayers');g=t.nodes.new('NodeGroupOutput');mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
        print([o.name for o in r.outputs]);c=[i for i in mx.inputs if i.type=='RGBA'];t.links.new(r.outputs['Diffuse Color'],c[0]);t.links.new(r.outputs['Ambient Occlusion'],c[1]);t.links.new([o for o in mx.outputs if o.type=='RGBA'][0],g.inputs[0]);S.render.use_compositing=True
    if kind=='rmask': # white where the new roof sheets are, black elsewhere
        S.cycles.use_denoising=False;S.cycles.max_bounces=0
        for m in bpy.data.materials:
            if not m.node_tree:continue
            for u in[q for q in m.node_tree.nodes if q.type=='OUTPUT_MATERIAL']:
                e=m.node_tree.nodes.new('ShaderNodeEmission');c=1 if m.name.startswith('NEW_') else 0;e.inputs[0].default_value=(c,c,c,1)
                for l in list(u.inputs[0].links):m.node_tree.links.remove(l)
                m.node_tree.links.new(e.outputs[0],u.inputs[0])
    if kind=='mask':
        LEAF=('mango','jac','fern','frond','grassc','weed','leaf','coffee','cof','banana','papaya','greeng','cb0','cb1','cb2','cb3')
        for m in bpy.data.materials:
            n=m.node_tree;ou=[q for q in n.nodes if q.type=='OUTPUT_MATERIAL' and q.inputs[0].links] if n else []
            if not ou:continue
            nm=m.name.lower();c=1 if any(k in nm for k in LEAF) and not any(k in nm for k in('dleaf','straw')) else 0;e=n.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(c,c,c,1);u=ou[0];st=[u.inputs[0].links[0]];hit=False
            while st:
                l=st.pop();nd=l.from_node
                if nd.type=='GROUP' and nd.inputs and nd.inputs[0].links:st.append(nd.inputs[0].links[0]);continue
                if nd.type=='MIX_SHADER' and nd.inputs[1].links and nd.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT' and nd.inputs[0].links and nd.inputs[0].links[0].from_node.type=='TEX_IMAGE':n.links.new(e.outputs[0],nd.inputs[2]);n.links.new(nd.outputs[0],u.inputs[0]);hit=True
            if not hit:n.links.new(e.outputs[0],u.inputs[0])
        S.cycles.use_denoising=False;S.cycles.max_bounces=0;S.cycles.transparent_max_bounces=16;S.cycles.pixel_filter_type='BOX';S.cycles.filter_width=.01;S.cycles.samples=1;S.view_layers[0].use_pass_z=True
        t=S.compositing_node_group=bpy.data.node_groups.new('c','CompositorNodeTree');t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');r=t.nodes.new('CompositorNodeRLayers');g=t.nodes.new('NodeGroupOutput');cc=t.nodes.new('CompositorNodeCombineColor');sp=t.nodes.new('CompositorNodeSeparateColor')
        t.links.new(r.outputs['Image'],sp.inputs[0]);t.links.new(r.outputs['Depth'],cc.inputs[0]);t.links.new(sp.outputs[0],cc.inputs[1]);t.links.new(r.outputs['Alpha'],cc.inputs[2]);t.links.new(cc.outputs[0],g.inputs[0]);S.render.use_compositing=True;S.render.image_settings.color_depth='32'
    S.render.filepath=out;bpy.ops.render.render(write_still=True);print('DONE',kind,out,round(time.time()-t0),'s PEAK',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,flush=True)
for i,j in enumerate(JOBS):run(j,i==0)
