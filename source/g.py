class G: # mesh gatherer with uvs and materials
    def __init__(s,n):s.n=n;s.v=[];s.f=[];s.u=[];s.m=[];s.ms=[]
    def mi(s,m):
        if m not in s.ms:s.ms.append(m)
        return s.ms.index(m)
    def face(s,vs,us,m):s.f.append(vs);s.u+=us;s.m.append(s.mi(m))
    # profile: list of (r,z,mat,v); wob(angle,z)->radius offset
    def lathe(s,prof,seg=72,wob=None,mtx=None,cu=1):
        b=len(s.v);mtx=mtx or Matrix()
        for r,z,*_ in prof:
            for i in range(seg+1):
                a=i/seg*tau-pi/2+pi  # u=.5 sits at -y (the front)
                q=r+(wob(a,z) if wob and r>.004 else 0);s.v.append(mtx@Vector((q*math.cos(a),q*math.sin(a),z)))
        for k in range(len(prof)-1):
            m,v0,v1=prof[k][2],prof[k][3],prof[k+1][4] if len(prof[k+1])>4 else prof[k+1][3]
            for i in range(seg):
                a,c=b+k*(seg+1)+i,b+(k+1)*(seg+1)+i;s.face((a,a+1,c+1,c),[(i/seg*cu,v0),((i+1)/seg*cu,v0),((i+1)/seg*cu,v1),(i/seg*cu,v1)],m)
    def tube(s,pts,r,m,seg=8,closed=False,uvl=1,cap=True):
        b=len(s.v);n=len(pts);pts=[Vector(p) for p in pts];rf=r if callable(r) else(lambda t:r);t0=None
        for i,p in enumerate(pts):
            t=((pts[(i+1)%n]-pts[i-1]) if closed or 0<i<n-1 else(pts[1]-pts[0] if i==0 else pts[-1]-pts[-2])).normalized()
            if t0 is None:x=t.orthogonal().normalized()
            else:x=(t0.rotation_difference(t)@x);x=(x-t*x.dot(t)).normalized()
            t0=t;y=t.cross(x);q=rf(i/max(1,n-1));s.v+=[p+(x*math.cos(j/seg*tau)+y*math.sin(j/seg*tau))*q for j in range(seg)]
        for i in range(n if closed else n-1):
            for j in range(seg):
                a,c=b+i*seg,b+(i+1)%n*seg;k=(j+1)%seg;v0,v1=i/n*uvl,(i+1)/n*uvl;s.face((a+j,a+k,c+k,c+j),[(j/seg,v0),((j+1)/seg,v0),((j+1)/seg,v1),(j/seg,v1)],m)
        if cap and not closed:
            s.face(tuple(b+j for j in range(seg))[::-1],[(.5,.02)]*seg,m);s.face(tuple(b+(n-1)*seg+j for j in range(seg)),[(.5,.98)]*seg,m)
    def grid(s,fn,nu,nv,m,uv=None):
        b=len(s.v)
        for j in range(nv+1):
            for i in range(nu+1):s.v.append(Vector(fn(i/nu,j/nv)))
        for j in range(nv):
            for i in range(nu):
                a=b+j*(nu+1)+i;q=[(i/nu,j/nv),((i+1)/nu,j/nv),((i+1)/nu,(j+1)/nv),(i/nu,(j+1)/nv)];s.face((a,a+1,a+nu+2,a+nu+1),[uv(*x) if uv else x for x in q],m)
    def box(s,c,d,m,rot=None,bev=0):
        b=len(s.v);rot=rot or Matrix()
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):s.v.append(rot@Vector((c[0]+x*d[0]/2,c[1]+y*d[1]/2,c[2]+z*d[2]/2)))
        for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):s.face(tuple(b+i for i in f),[(0,0),(1,0),(1,1),(0,1)],m)
    def done(s,ang=40,weld=.00005,bev=0):
        me=bpy.data.meshes.new(s.n);me.from_pydata(s.v,[],s.f);me.uv_layers.new(name='UVMap').data.foreach_set('uv',[c for u in s.u for c in u])
        for m in s.ms:me.materials.append(M[m])
        me.polygons.foreach_set('material_index',s.m);me.validate();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=weld)
        if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,affect='EDGES')
        bm.faces.ensure_lookup_table();seen=set()
        for f0 in bm.faces: # every closed piece must face outwards
            if f0.index in seen:continue
            isl=[f0];seen.add(f0.index);k=0;shut=True
            while k<len(isl):
                for e in isl[k].edges:
                    if len(e.link_faces)<2:shut=False
                    for h in e.link_faces:
                        if h.index not in seen:seen.add(h.index);isl.append(h)
                k+=1
            if shut:
                c0=f0.verts[0].co.copy();vol=0
                for f in isl:
                    p=[v.co-c0 for v in f.verts]
                    for i in range(1,len(p)-1):vol+=p[0].dot(p[i].cross(p[i+1]))
                if vol<0:s.fl=getattr(s,'fl',0)+1;[f.normal_flip() for f in isl]
        bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',[1]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(ang));o=bpy.data.objects.new(s.n,me);S.collection.objects.link(o);print('flipped',s.n,getattr(s,'fl',0));return o
N3=lambda x,y,z,k=1:noise.noise(Vector((x*k,y*k,z*k)))
def dent(k,a):return lambda t,z:a*(N3(math.cos(t),math.sin(t),z*8+k,1.6)+.5*N3(math.cos(t)*2,math.sin(t)*2,z*14+k,1.7))

