import bpy,math,sys,random
from mathutils import noise,Vector
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
PR=float(sys.argv[1])
def make(seed,r0,H,fill,out):
    n,m=84,84;v=[];f=[];zt=H*.76
    for j in range(m+1):
        t=j/m;z=H*t
        for i in range(n):a=i/n*6.28318;q=1+.02*noise.noise((math.cos(a)*2,math.sin(a)*2,z*4+seed));v.append((r0*q*math.cos(a),r0*.80*q*math.sin(a),z+.03))
    for j in range(m):
        for i in range(n):k=(i+1)%n;f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    c=len(v);v.append((0,0,.03));rings=10
    base=[list(range(n))]
    for q in range(1,rings):
        s=1-q/rings;R=[]
        for i in range(n):v.append((v[i][0]*s,v[i][1]*s,.03));R.append(len(v)-1)
        for i in range(n):k=(i+1)%n;f.append((base[-1][k],base[-1][i],R[i],R[k]))
        base.append(R)
    for i in range(n):f.append((base[-1][(i+1)%n],base[-1][i],c))
    me=bpy.data.meshes.new('s');me.from_pydata(v,[],f);uv=me.uv_layers.new(name='uv')
    for p in me.polygons:
        ids=[me.loops[l].vertex_index for l in p.loop_indices];cols=[(i%n)/n if i<(m+1)*n else None for i in ids];wrap=any(q is not None and q>.9 for q in cols)
        for l,i,q in zip(p.loop_indices,ids,cols):
            if q is None:uv.data[l].uv=(v[i][0]*1.9,v[i][1]*1.9)
            else:uv.data[l].uv=((q+(1 if wrap and q<.1 else 0))*r0*6.0*1.9*.9,v[i][2]*1.9)
    o=bpy.data.objects.new('s',me);S.collection.objects.link(o);jt=[j for j in range(m+1) if abs(j/m-.76)<.013]
    o.shape_key_add(name='b');k=o.shape_key_add(name='tie');rnd=random.Random(seed)
    for j in jt:
        for i in range(n):a=i/n*6.28318;rr=.030+.012*math.cos(i*math.pi/2.5);k.data[j*n+i].co=(rr*math.cos(a)+.02,rr*math.sin(a),zt*fill)
    k.value=0;k.keyframe_insert('value',frame=1);k.value=1;k.keyframe_insert('value',frame=35)
    g=o.vertex_groups.new(name='pin');g.add([j*n+i for j in jt for i in range(n)],1,'REPLACE')
    cl=o.modifiers.new('c','CLOTH');s=cl.settings;s.quality=5;s.mass=.35;s.tension_stiffness=60;s.compression_stiffness=40;s.shear_stiffness=8;s.bending_stiffness=.35;s.air_damping=1.5;s.vertex_group_mass='pin';s.use_pressure=True;s.uniform_pressure_force=PR;s.use_pressure_volume=False
    pv=o.vertex_groups.new(name='pr')
    for i,p in enumerate(v):pv.add([i],max(0,min(1,(zt-.02-p[2])/(zt*.30))),'REPLACE')
    s.vertex_group_pressure='pr';cl.collision_settings.use_self_collision=False;cl.collision_settings.self_distance_min=.003;cl.collision_settings.distance_min=.003;cl.point_cache.frame_end=95
    return o,out
bpy.ops.mesh.primitive_plane_add(size=6);bpy.context.object.modifiers.new('k','COLLISION')
O=[]
for a in((1,.235,.92,.74,'sackA'),(5,.220,.84,.72,'sackB')):
    o,out=make(*a);o.location.x=a[0]*.4;O.append((o,out))
for fr in range(1,72):S.frame_set(fr)
dg=bpy.context.evaluated_depsgraph_get()
for o,out in O:
    e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e);q=bpy.data.objects.new(out,me);S.collection.objects.link(q);bpy.data.objects.remove(o);print(out,[round(x,2) for x in q.dimensions],min(p.co.z for p in me.vertices))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/hm/sack/sacks.blend')
