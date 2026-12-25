// The village view: a path-traced panorama with depth, so a live 3D character can stand inside it.
import * as THREE from 'three';
import {Body,standIn} from './body.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),R=Math.PI/180;
const LON=66*R,LO=-34*R,HI=32*R,EYE=V(-1,1.75,7.9),SUN=(()=>{const a=232*R,e=27*R;return V(Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e))})();
const PLACE={rake:{p:[-3.35,1.02],yaw:0,coat:'camo'},chop:{p:[1.055,1.14],yaw:.35,coat:'camo'},sit:{p:[-2.5,.115],yaw:.12,coat:'hmong'}};
const PATH=[[-2.7,.62],[-1.55,.36],[-.35,.36],[.45,.75]];

export async function start(canvas,onLoad){
 const r=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});r.setPixelRatio(Math.min(devicePixelRatio||1,2.5));r.toneMapping=THREE.AgXToneMapping;r.toneMappingExposure=1.25;r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;
 const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(44,1,.3,500);cam.position.copy(EYE);cam.rotation.order='YXZ';
 const tl=new THREE.TextureLoader(),big=r.capabilities.maxTextureSize;let done=0;const tick=()=>onLoad(++done/8);
 const tex=async(u,srgb,near)=>{const t=await tl.loadAsync('assets/'+u);t.colorSpace=THREE.NoColorSpace;t.generateMipmaps=false;t.minFilter=t.magFilter=near?THREE.NearestFilter:THREE.LinearFilter;tick();return t};
 const js=async u=>{const j=await(await fetch('assets/'+u)).json();tick();return j};
 const[plate,ratio,depth,clips,gr]=await Promise.all([tex('plate.webp'),tex('ratio.webp'),tex('depth.png',0,1),js('clips.json'),js('ground.json')]);
 const H=(x,z)=>{const u=Math.min(59.99,Math.max(0,(x+9)/.25)),v=Math.min(15.99,Math.max(0,(-z+3.4)/.25)),i=u|0,j=v|0,a=u-i,b=v-j,h=gr.h;return(h[j][i]*(1-a)+h[j][i+1]*a)*(1-b)+(h[j+1][i]*(1-a)+h[j+1][i+1]*a)*b};

 // his own shadow, looked up by the panorama
 const sCam=new THREE.OrthographicCamera(-1.6,1.6,1.6,-1.6,.1,14),sRT=new THREE.WebGLRenderTarget(1536,1536,{minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter}),dMat=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});
 const U={plate:{value:plate},ratio:{value:ratio},dep:{value:depth},iv:{value:new THREE.Matrix4()},pj:{value:new THREE.Vector2()},fw:{value:V()},eye:{value:EYE},sm:{value:sRT.texture},sv:{value:new THREE.Matrix4()},t:{value:0},px:{value:new THREE.Vector2(1/plate.image.width,1/plate.image.height)}};
 const bg=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:U,depthFunc:THREE.AlwaysDepth,toneMapped:false,
  vertexShader:'uniform mat4 iv;varying vec3 vr;void main(){vec4 a=iv*vec4(position.xy,1.,1.);vr=a.xyz/a.w-cameraPosition;gl_Position=vec4(position.xy,1.,1.);}',
  fragmentShader:`#include <packing>
uniform sampler2D plate,ratio,dep,sm;uniform vec2 pj,px;uniform vec3 fw,eye;uniform mat4 sv;uniform float t;varying vec3 vr;
float sh(vec3 w){vec4 q=sv*vec4(w,1.);vec3 p=q.xyz/q.w*.5+.5;if(any(lessThan(p.xy,vec2(.01)))||any(greaterThan(p.xy,vec2(.99))))return 0.;float s=0.;for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){float d=unpackRGBAToDepth(texture2D(sm,p.xy+vec2(float(i),float(j))*.0011));s+=step(d,p.z-.004);}return s/25.;}
void main(){vec3 d=normalize(vr);float lon=atan(d.x,-d.z),lat=asin(d.y);vec2 uv=vec2((lon+${LON.toFixed(6)})/${(2*LON).toFixed(6)},(lat-(${LO.toFixed(6)}))/${(HI-LO).toFixed(6)});uv=clamp(uv,.0005,.9995);
vec4 z=texture2D(dep,uv);float q=(floor(z.r*255.+.5)*256.+floor(z.g*255.+.5))/65535.;float D=.5*exp(q*6.684612);
vec3 c0=texture2D(plate,uv).rgb;float leaf=smoothstep(.015,.07,c0.g-max(c0.r*.96,c0.b))*smoothstep(6.,8.,D);
float cl=step(uv.x,.40)*step(.17,uv.x)*step(.36,uv.y)*step(uv.y,.515)*step(5.5,D)*step(D,9.2)*smoothstep(.515,.40,uv.y);
vec2 w=vec2(sin(t*1.3+uv.x*70.+uv.y*31.)+.6*sin(t*2.9+uv.x*190.),cos(t*1.1+uv.x*90.)*.6)*(.55+.45*sin(t*.37+uv.x*9.));
vec2 o=w*px*3.2*leaf*(px.x<.0003?1.:.4)+vec2(sin(t*1.1+uv.x*60.)*.0011,0.)*cl;vec3 c=texture2D(plate,uv+o).rgb;
vec3 P=eye+d*D;float s=D<14.?sh(P):0.;c*=mix(vec3(1.),texture2D(ratio,uv).rgb,s*.96);
gl_FragColor=vec4(c,1.);float vz=(D+(D<14.?.035:0.))*dot(d,fw);gl_FragDepth=clamp(.5*(pj.x+pj.y/-vz)/-1.+.5,0.,1.);}`}));
 bg.frustumCulled=false;bg.renderOrder=-10;scene.add(bg);

 // light that matches the panorama: one low sun plus the sky and red ground around him
 const sun=new THREE.DirectionalLight('#ffd2a1',4.4);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-1.5,right:1.5,top:1.7,bottom:-1.5,near:.1,far:16});sun.shadow.bias=-.0006;sun.shadow.normalBias=.012;sun.shadow.radius=3;scene.add(sun,sun.target);
 {const c=document.createElement('canvas');c.width=512;c.height=256;const g=c.getContext('2d');let q=g.createLinearGradient(0,0,0,256);q.addColorStop(0,'#7f9cbc');q.addColorStop(.42,'#d9cfc2');q.addColorStop(.5,'#c89a74');q.addColorStop(1,'#9a6038');g.fillStyle=q;g.fillRect(0,0,512,256);const y0=(90-32)/180*256,hh=66/180*256;g.drawImage(plate.image,512*(180-66+90)/360%512,y0,512*132/360,hh);
  const t=new THREE.CanvasTexture(c);t.mapping=THREE.EquirectangularReflectionMapping;t.colorSpace=THREE.SRGBColorSpace;const pm=new THREE.PMREMGenerator(r);scene.environment=pm.fromEquirectangular(t).texture;scene.environmentIntensity=.85}

 // the character
 const root=new THREE.Group(),man=new THREE.Group();man.add(root);scene.add(man);let fig=null,body=null;const coats={camo:[],hmong:[]};
 const setFig=f=>{if(fig)root.remove(fig);fig=f;root.add(f);man.position.set(0,0,0);man.rotation.set(0,0,0);body=new Body(root,clips);coats.camo=[];coats.hmong=[];f.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;o.frustumCulled=false;const n=(o.name+' '+(o.parent?.name||''));if(/camo/i.test(n))coats.camo.push(o);if(/hmong/i.test(n))coats.hmong.push(o)}});body.mode=st.mode;wear(coat);f.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material)){if(m.done)continue;m.done=1;for(const k of['map','normalMap'])if(m[k])m[k].anisotropy=8;if(/^hair/i.test(m.name)){m.alphaToCoverage=true;m.color.multiplyScalar(.55);m.roughness=.5;m.alphaTest=.02;m.side=THREE.DoubleSide;m.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>\n{vec2 tx=vMapUv*vec2(textureSize(map,0));float lod=max(0.,.5*log2(max(dot(dFdx(tx),dFdx(tx)),dot(dFdy(tx),dFdy(tx)))));float a=diffuseColor.a*(1.+lod*.55);float w=max(fwidth(a),.02);diffuseColor.a=clamp((a-.32)/w+.5,0.,1.);}`)}}if(/^skin/i.test(m.name)){m.envMapIntensity=.9}if(/^eye$/i.test(m.name)){m.envMapIntensity=1.5;m.color.set('#d9cfc8')}}})};
 let coat='';const wear=c=>{coat=c;coats.camo.forEach(o=>o.visible=c==='camo');coats.hmong.forEach(o=>o.visible=c==='hmong')};
 const jt=u=>{const t=tl.load('assets/'+u);t.colorSpace=/n\.jpg/.test(u)?THREE.NoColorSpace:THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;return t};
 const bark=new THREE.MeshStandardMaterial({map:jt('bark.jpg'),normalMap:jt('barkn.jpg'),roughness:.95}),wood=new THREE.MeshStandardMaterial({map:jt('wood.jpg'),color:'#ffd9a8',roughness:.8}),steel=new THREE.MeshStandardMaterial({color:'#8b8f92',metalness:.85,roughness:.42});tick();
 const props={axe:new THREE.Group(),rake:new THREE.Group()};
 {const h=new THREE.Mesh(new THREE.CylinderGeometry(.0145,.017,.80,12),wood);h.position.y=.40;const s=new THREE.Shape();s.moveTo(-.035,-.028);s.lineTo(.05,-.030);s.quadraticCurveTo(.10,-.055,.125,-.068);s.quadraticCurveTo(.142,0,.125,.062);s.quadraticCurveTo(.09,.034,.05,.028);s.lineTo(-.035,.026);const b=new THREE.Mesh(new THREE.ExtrudeGeometry(s,{depth:.022,bevelSize:.006,bevelThickness:.004,bevelSegments:2}),steel);b.rotation.y=-Math.PI/2;b.position.set(.011,.765,0);props.axe.add(h,b);
  const p=new THREE.Mesh(new THREE.CylinderGeometry(.0135,.0155,1.75,12),wood);p.position.y=-.80;const bar=new THREE.Mesh(new THREE.BoxGeometry(.46,.05,.032),wood);bar.position.y=-1.66;props.rake.add(p,bar);for(let i=0;i<9;i++){const k=new THREE.Mesh(new THREE.CylinderGeometry(.006,.004,.08,6),wood);k.position.set(-.2+i*.05,-1.71,.012);props.rake.add(k)}}
 for(const k in props){props[k].traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;o.frustumCulled=false}});props[k].visible=false;root.add(props[k])}
 const mk=(a,b)=>{const g=new THREE.CylinderGeometry(.073,.078,.35,22,1,false,a,b),m=new THREE.Mesh(g,[bark,wood,wood]);const o=new THREE.Group();o.add(m);if(b<6){const f=new THREE.Mesh(new THREE.PlaneGeometry(.150,.35),wood);f.material=wood.clone();f.material.side=THREE.DoubleSide;f.rotation.y=a+Math.PI/2+Math.PI/2;f.position.set(0,0,0);o.add(f)}o.traverse(q=>{if(q.isMesh){q.castShadow=q.receiveShadow=true}});scene.add(o);o.visible=false;return o};
 const logM=mk(0,Math.PI*2),halves=[];

 const st={mode:'rake',attend:0,talk:0,voice:false,nod:0,smile:.25,seat:{y:.42,z:0},speed:1.1,ground:null};
 const world={say:{on:false},events:[],onEvent:()=>{},task:'rake',user:0,yaw:0,pitch:0,zoom:0};
 const place=k=>{const q=PLACE[k];man.position.set(q.p[0],H(...q.p),q.p[1]);man.rotation.y=q.yaw};
 let route=null,heading=0;
 const cut=k=>{route=null;st.mode=k;wear(PLACE[k].coat);place(k)};
 setFig(standIn());cut('rake');
 st.ground=(x,z)=>{const c=Math.cos(man.rotation.y),s=Math.sin(man.rotation.y);return H(man.position.x+x*c+z*s,man.position.z-x*s+z*c)-man.position.y};
 world.go=k=>{if(k===world.task)return;const a=PLACE[world.task],b=PLACE[k];world.task=k;const from=[man.position.x,man.position.z],pts=PATH.filter(p=>b.p[0]>from[0]?p[0]>from[0]+.25&&p[0]<b.p[0]-.25:p[0]<from[0]-.25&&p[0]>b.p[0]+.25);if(b.p[0]<from[0])pts.reverse();route=[from,...pts,b.p];heading=man.rotation.y;st.mode='walk';st.to=k;world.onEvent('walk')};
 world.cut=k=>{world.task=k;world.snap=1;cut(k)};
 world.attend=v=>st.attend=v;world.speaking=v=>{st.voice=v;st.talk=v?1:0};world.listen=v=>st.nod=v?1:0;world.setFigure=setFig;world.place=PLACE;world.st=st;

 // look around by dragging
 let drag=null;canvas.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY,world.yaw,world.pitch];canvas.setPointerCapture(e.pointerId)});canvas.addEventListener('pointermove',e=>{if(!drag)return;const k=cam.fov*R/innerHeight;world.yaw=drag[2]+(e.clientX-drag[0])*k;world.pitch=drag[3]+(e.clientY-drag[1])*k;world.user=8});for(const n of['pointerup','pointercancel'])canvas.addEventListener(n,()=>drag=null);
 let cy=-.0,cp=-.06,cf=46,vw=0,vh=0;
 const bakes=()=>{const o=man.position,c=V(o.x,o.y+.85,o.z);sCam.position.copy(c).addScaledVector(SUN,6);sCam.lookAt(c);sCam.updateMatrixWorld();U.sv.value.multiplyMatrices(sCam.projectionMatrix,sCam.matrixWorldInverse.copy(sCam.matrixWorld).invert());sun.position.copy(c).addScaledVector(SUN,7);sun.target.position.copy(c);
  bg.visible=false;scene.overrideMaterial=dMat;const tm=r.toneMapping,as=r.shadowMap.autoUpdate;r.shadowMap.autoUpdate=false;r.toneMapping=THREE.NoToneMapping;r.setRenderTarget(sRT);r.setClearColor(0xffffff,1);const env=scene.environment;scene.environment=null;r.clear();r.render(scene,sCam);r.setRenderTarget(null);scene.environment=env;r.toneMapping=tm;scene.overrideMaterial=null;bg.visible=true;r.shadowMap.autoUpdate=as};
 world.frame=dt=>{
  dt=Math.min(dt,.06);U.t.value+=dt;
  if(canvas.clientWidth!==vw||canvas.clientHeight!==vh){vw=canvas.clientWidth;vh=canvas.clientHeight;r.setSize(vw,vh,false);cam.aspect=vw/vh}
  if(route){let left=dt*st.speed;while(left>0&&route.length>1){const a=route[1],dx=a[0]-man.position.x,dz=a[1]-man.position.z,d=Math.hypot(dx,dz);if(d<=left){man.position.x=a[0];man.position.z=a[1];left-=d;route.splice(1,1)}else{man.position.x+=dx/d*left;man.position.z+=dz/d*left;left=0;const y=Math.atan2(dx,dz);let e=y-heading;e=Math.atan2(Math.sin(e),Math.cos(e));heading+=e*(1-Math.exp(-dt*6))}}
   man.rotation.y=heading;man.position.y+=(H(man.position.x,man.position.z)-man.position.y)*(1-Math.exp(-dt*10));if(route.length<2){route=null;st.mode=st.to;world.turn=1;wear(PLACE[st.to].coat);world.onEvent('arrive')}}
  else{const q=PLACE[world.task];let e=q.yaw-man.rotation.y;e=Math.atan2(Math.sin(e),Math.cos(e));man.rotation.y+=e*(1-Math.exp(-dt*4));man.position.y+=(H(...q.p)-man.position.y)*(1-Math.exp(-dt*8))}
  if(st.mode==='sit')st.seat.y=.392-man.position.y;
  root.updateWorldMatrix(true,true);const L=man.worldToLocal(EYE.clone());body.lookAt.copy(world.dbg?V(...world.dbg[0]):L);body.update(dt,st);
  for(const e of body.events.splice(0)){world.onEvent(e);if(e==='chop')split();if(e==='newlog')halves.forEach(h=>h.age=Math.max(h.age,0))}
  const T=body.last.tool;for(const k in props){const g=props[k];g.visible=T.kind===k&&T.wr>.35;if(!g.visible)continue;const Y=T.axis,X0=V(1,0,0);let Z=V().crossVectors(X0,Y).normalize();const X=V().crossVectors(Y,Z).normalize();g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X,Y,Z));g.position.copy(k==='axe'?T.butt||T.R:T.R)}
  const lg=body.last.log;logM.visible=!!(st.mode==='chop'&&lg&&lg.show);if(logM.visible){logM.position.copy(root.localToWorld(lg.pos.clone()));logM.rotation.set(lg.held?.12:0,man.rotation.y,lg.held?-.10:0)}
  for(let i=halves.length-1;i>=0;i--){const h=halves[i];h.age+=dt;if(!h.rest){h.v.y-=9.8*dt;h.o.position.addScaledVector(h.v,dt);h.o.rotateOnWorldAxis(h.ax,h.w*dt);const g=H(h.o.position.x,h.o.position.z)+.055;if(h.o.position.y<g){h.o.position.y=g;h.v.y*=-.25;h.v.x*=.5;h.v.z*=.5;h.w*=.35;h.hit=(h.hit||0)+1;if(h.hit>2){h.rest=1}}}if(h.rest){const u=V(0,1,0).applyQuaternion(h.o.quaternion),f=V(u.x,0,u.z);if(f.lengthSq()>.01)h.o.quaternion.premultiply(new THREE.Quaternion().slerp(new THREE.Quaternion().setFromUnitVectors(u,f.normalize()),1-Math.exp(-dt*9)))}if(h.age>21){scene.remove(h.o);halves.splice(i,1)}}
  // camera follows him gently and moves in a little while you talk
  world.user=Math.max(0,world.user-dt);const port=cam.aspect<1,c=V(man.position.x,man.position.y+(port?.62:.95),man.position.z).sub(EYE),ty=Math.atan2(-c.x,-c.z)+(port?0:-.10*Math.sign(man.position.x+1)*0),e=world.zoom,fov=port?48-13*e:36-9*e,tp=Math.atan2(c.y,Math.hypot(c.x,c.z))-(port?fov*R*(vh<720?.21:.15):0);
  if(!world.user&&!drag){const k=world.snap?1:1-Math.exp(-dt*1.1);if(world.snap)cf=fov;world.snap=0;world.yaw+=(ty-world.yaw)*k;world.pitch+=(tp-world.pitch)*k}
  cf+=(fov-cf)*(1-Math.exp(-dt*1.5));cam.fov=cf;const hv=cf*R/2,hh=Math.atan(Math.tan(hv)*cam.aspect);world.yaw=THREE.MathUtils.clamp(world.yaw,-(LON-hh*1.03),LON-hh*1.03);world.pitch=THREE.MathUtils.clamp(world.pitch,LO+hv*1.02,HI-hv*1.02);
  cam.rotation.set(world.pitch+Math.sin(U.t.value*.31)*.0016,world.yaw+Math.sin(U.t.value*.23)*.0022,0);cam.updateProjectionMatrix();cam.updateMatrixWorld();
  U.iv.value.copy(cam.projectionMatrixInverse).premultiply(cam.matrixWorld);const m=cam.projectionMatrix.elements;U.pj.value.set(m[10],m[14]);cam.getWorldDirection(U.fw.value);
  if(world.dbg){const[q,l,f]=world.dbg;cam.position.copy(man.localToWorld(V(...q)));cam.up.set(0,1,0);cam.lookAt(man.localToWorld(V(...l)));cam.fov=f;cam.updateProjectionMatrix();cam.updateMatrixWorld();bg.visible=false}
  bakes();r.render(scene,cam)};
 const split=()=>{const p=root.localToWorld(V(0,.42,.86)),y=man.rotation.y;for(const s of[0,1]){const o=mk(s*Math.PI,Math.PI);o.visible=true;o.position.copy(p);o.rotation.y=y;const d=V(s?-1:1,0,.12).applyAxisAngle(V(0,1,0),y);halves.push({o,v:d.clone().multiplyScalar(1.15+Math.random()*.5).add(V(0,1.3+Math.random()*.5,0)),ax:V(0,1,0).cross(d).normalize(),w:5+Math.random()*3,age:0})}};
 world.r=r;world.cam=cam;world.body=()=>body;
 world.loadLeng=async()=>{const{GLTFLoader}=await import('./lib/GLTFLoader.js');const g=await new GLTFLoader().loadAsync('assets/leng.glb');const m=st.mode;setFig(g.scene);if(m!=='walk'){place(world.task)}return g};
 return world}
