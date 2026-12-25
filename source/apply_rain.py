# apply_rain.py <site dir> : adds the rain hooks to world.js and animals.js (works for the live and the one-view world)
import sys
D=sys.argv[1].rstrip('/')+'/'
def ed(f,L):
    s=open(D+f).read()
    if 'rain.js' in s or 'c.wet' in s:print(f,'already has rain');return
    n=0
    for a,b in L:
        if s.count(a)!=1:print('!!',f,s.count(a),a[:80]);continue
        s=s.replace(a,b.replace('@@',a));n+=1
    open(D+f,'w').write(s);print(f,n,'of',len(L))
ed('world.js',[
("import {Film} from './film.js';","@@\nimport {Rain} from './rain.js';"),
("scene.add(bg);bg.material.fragmentShader=Cook.light(bg.material.fragmentShader);","@@const rain=new Rain(scene,U);bg.material.fragmentShader=Rain.ground(bg.material.fragmentShader);"),
("const cover=cl(.33+","const rn=rain.a;const cover=cl(.33+"),
("(world.cover||0),.12,.80)","(world.cover||0)+rn*.8,.12,.80+rn*.6)"),
("U.wind.value=mix(.85,1.25,.5+.5*Math.sin(T*.05));","U.wind.value=mix(.85,1.25,.5+.5*Math.sin(T*.05))*(1+.45*rn);"),
("const sunI=up*mix(5.0,2.6,low),","const sunI=up*mix(5.0,2.6,low)*(1-.94*rn),"),
(".map(x=>x*mix(1,.9,cover*.5));",".map((x,i)=>x*mix(1,.9,Math.min(1,cover)*.5)*(1+rn*[.10,.10,.04][i]));"),
("const q=nt*.085;","const q=nt*.085*(1-.85*rn);"),
(".multiplyScalar(mix(.35,1,low)*sm(-9,1,el));","@@if(rn>.001){const g=mix(.0026,.40,day);U.zen.value.lerp(V(g*.86,g*.94,g*1.06),rn*.92);U.hor.value.lerp(V(g*1.22,g*1.28,g*1.36),rn*.92);U.glow.value.multiplyScalar(1-rn)}"),
("*.95+.10*nt;U.fog","*.95+.10*nt+rn*.20;U.fog"),
("E={h,el,day,nt,","E={h,el,day,nt,rain:rn,"),
("shadows();if(world.dbg)bg.visible=false;","rain.step(dt,T,E,cam);@@"),
("world.cook=cook;","@@world.rain=rain;"),
(" world.setView=async(n,then)=>{"," world.preload=n=>loadView(n);@@"),
])
ed('animals.js',[
("step(dt,T,E,man,st,area,shown,H){const night=E.h>=20.5||E.h<5.6,","step(dt,T,E,man,st,area,shown,H){/* c.wet */const wet=E.rain>.25,night=E.h>=20.5||E.h<5.6,"),
("night:night&&my==='village'","night:(night||wet)&&my==='village'"),
])
