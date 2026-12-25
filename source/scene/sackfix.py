import bpy,math,random,sys
from mathutils import noise,Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/hm/env/farm.blend');S=bpy.context.scene
old=[o for o in bpy.data.objects if o.name.split('.')[0]=='sack' or (o.type=='MESH' and any(m and m.name=='sack' for m in o.data.materials))]
info=[(o.name,[round(x,2) for x in o.location],[round(x,2) for x in o.dimensions],[round(sum((o.matrix_world@v.co)[k] for v in o.data.vertices)/len(o.data.vertices),2) for k in range(3)],round(min((o.matrix_world@v.co).z for v in o.data.vertices),3)) for o in old];print('OLD',info)
for o in old:bpy.data.objects.remove(o)
with bpy.data.libraries.load('/home/claude/hm/sack/sacks.blend') as (a,b):b.objects=['sackA','sackB']
m=bpy.data.materials.new('burlap');m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];im=bpy.data.images.load('/home/claude/hm/tex/burlap_c.png');t=n.nodes.new('ShaderNodeTexImage');t.image=im;h=n.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=1.12;h.inputs['Saturation'].default_value=1.05;n.links.new(t.outputs[0],h.inputs['Color'])
ns=n.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=5;ns.inputs['Detail'].default_value=5;rm=n.nodes.new('ShaderNodeMapRange');rm.inputs[1].default_value=.35;rm.inputs[2].default_value=.75;rm.inputs[3].default_value=1.05;rm.inputs[4].default_value=.70;n.links.new(ns.outputs[0],rm.inputs[0]);mx=n.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;n.links.new(h.outputs[0],mx.inputs[6]);n.links.new(rm.outputs[0],mx.inputs[7]);n.links.new(mx.outputs[2],b.inputs['Base Color'])
u=n.nodes.new('ShaderNodeTexImage');u.image=bpy.data.images.load('/home/claude/hm/tex/burlap_n.png');u.image.colorspace_settings.name='Non-Color';k=n.nodes.new('ShaderNodeNormalMap');k.inputs[0].default_value=1.2;n.links.new(u.outputs[0],k.inputs[1]);n.links.new(k.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=.95
st=bpy.data.materials.new('twine');st.use_nodes=True;st.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.30,.16,1);st.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.95
g=bpy.data.objects['ground'] if 'ground' in bpy.data.objects else None;dg=bpy.context.evaluated_depsgraph_get()
def H(x,y):
    ok,l,_,_,_,_=S.ray_cast(dg,Vector((x,y,2)),Vector((0,0,-1)));return l.z
for name,x,y,rot,sc,sd in(('sackA',2.35,.35,.4,1.16,3),('sackB',2.92,.66,2.1,1.16,8)):
    o=bpy.data.objects[name];S.collection.objects.link(o);me=o.data;top=max(v.co.z for v in me.vertices);tv=[v.co for v in me.vertices if v.co.z>top-.05];cx=sum(v.x for v in tv)/len(tv);cy=sum(v.y for v in tv)/len(tv);z0=min(v.co.z for v in me.vertices)
    for v in me.vertices:
        t_=(v.co.z-z0)/(top-z0);q=1+.05*math.sin(t_*3.1)*(1-t_)+.085*noise.noise((v.co.x*5+sd,v.co.y*5,v.co.z*5))+.012*noise.noise((v.co.x*22+sd,v.co.y*22,v.co.z*22));v.co.x*=q;v.co.y*=q;v.co.x+=.10*t_*t_*(top-z0)*(1 if sd==3 else -1)
    cx+=.10*(top-z0)*(1 if sd==3 else -1)
    # gathered mouth above the tie
    nn=96;V=[];F=[];r_=random.Random(sd)
    for j in range(13):
        q=j/12
        for i in range(nn):a=i/nn*6.28318;f=1+(.10+.42*q)*math.sin(a*9+sd+1.5*math.sin(a*2))+.12*q*math.sin(a*17+sd);r=(.034+.070*q**.8)*f;V.append((cx+r*math.cos(a)+.05*q*q,cy+r*math.sin(a),top-.022+.125*q*(1+.16*math.sin(a*3+sd))-.03*q*q*(1+math.cos(a))))
    for j in range(12):
        for i in range(nn):k_=(i+1)%nn;F.append((j*nn+i,j*nn+k_,(j+1)*nn+k_,(j+1)*nn+i))
    m2=bpy.data.meshes.new('mouth');m2.from_pydata(V,[],F);uv=m2.uv_layers.new(name='uv')
    for p in m2.polygons:
        for l in p.loop_indices:i=m2.loops[l].vertex_index;uv.data[l].uv=((i%nn)/nn*1.6+(1.6 if (i%nn)==0 and p.index%nn==nn-1 else 0),i//nn*.022)
    mo=bpy.data.objects.new('mouth',m2);S.collection.objects.link(mo);so=mo.modifiers.new('t','SOLIDIFY');so.thickness=.002
    for q in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=.040,minor_radius=.0036,location=(cx,cy,top-.020+q*.0062),rotation=(.05*q,.06,0));to=bpy.context.object;to.data.materials.append(st);to.parent=o
    mo.parent=o
    for w in(o,mo):
        w.data.materials.clear();w.data.materials.append(m);w.data.polygons.foreach_set('use_smooth',[True]*len(w.data.polygons));s=w.modifiers.new('s','SUBSURF');s.levels=1;s.render_levels=2
    o.scale=(sc,)*3;o.rotation_euler=(.07,-.02,rot);o.location=(x,y,H(x,y)-.085)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath='/home/claude/hm/env/farm.blend',compress=False);print('ok')
