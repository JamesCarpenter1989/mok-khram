// Baan Mok Khram, live. Each place is a path-traced panorama split into layers (skylight, 16 sun positions, lamps, depth),
// so the sun, clouds, moon, mist and lamps change in real time while live 3D people, animals and cloth stand inside it.
import * as THREE from 'three';
import {Body} from './body.js';
import {Garment,Washing} from './cloth.js';
import {Animals} from './animals.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),R=Math.PI/180,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t,B=(x,y,z)=>V(x,z,-y);
// what he does, where he stands (x, z on the ground), which view shows it, what he wears
export const PLACE={rake:{p:[-3.35,1.02],yaw:0,coat:'camo',area:'village',view:'house'},chop:{p:[1.055,1.14],yaw:.35,coat:'camo',area:'village',view:'house'},sit:{p:[-2.5,.115],yaw:.12,coat:'hmong',area:'village',view:'house'},
 shop:{p:[-8.551,8.85],yaw:-.186,coat:'hmong',area:'village',view:'street'},farm:{p:[1.02,-1.42],yaw:-1.15,coat:'camo',area:'farm',view:'farm'},sleep:{p:[2.0,-2.62],yaw:0,coat:'hmong',area:'room',view:'room'}};
export const VIEWS={house:{area:'village'},street:{area:'village'},farm:{area:'farm'},room:{area:'room'}};
export const plan=h=>h<5.4||h>=22.2?'sleep':h<6.6?'sit':h<9.6?'farm':h<12?'rake':h<13.4?'sit':h<15.4?'rake':h<17?'chop':h<18.2?'shop':'sit';
const YARD=[[-2.7,.62],[-1.55,.36],[-.35,.36],[.45,.75]],TOSHOP=[[-4.75,1.25],[-5.93,3.34],[-7.1,5.43],[-8.25,7.45],[-8.42,8.1]];
// sun over Nan in late December; the village faces compass 310
const sunAt=h=>{const la=19.4*R,de=-23.3*R,H=(h-12.33)*15*R,el=Math.asin(Math.sin(la)*Math.sin(de)+Math.cos(la)*Math.cos(de)*Math.cos(H)),az=Math.atan2(-Math.cos(de)*Math.sin(H),Math.sin(de)*Math.cos(la)-Math.cos(de)*Math.cos(H)*Math.sin(la))-310*R;return{el,d:V(Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el))}};
const NOISE=`float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.;a*=.5;}return s;}
float cloudAt(vec2 xz){vec2 p=xz*.0016+wind*t*.00016*vec2(1.,.35);float c=fb(p)+.35*fb(p*3.1+3.)-.17;return smoothstep(1.02-cover,1.24-cover,c*1.22);}`;

// a little more contrast and colour than the plain film curve
THREE.ShaderChunk.tonemapping_pars_fragment=THREE.ShaderChunk.tonemapping_pars_fragment.replace('color = agxDefaultContrastApprox( color );','color = agxDefaultContrastApprox( color ); color = pow( max( color, vec3( 0. ) ), vec3( 1.22 ) ); { float ly = dot( color, vec3( .2126, .7152, .0722 ) ); color = max( vec3( 0. ), ly + 1.22 * ( color - ly ) ); }');
THREE.ShaderChunk.fog_fragment=`#ifdef USE_FOG
 gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor,1.-exp(-vFogDepth*fogDensity));
#endif`;
export async function start(canvas,onLoad){
 const r=new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});r.setPixelRatio(Math.min(devicePixelRatio||1,2.5));r.toneMapping=THREE.AgXToneMapping;r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;
 const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(44,1,.2,900);cam.rotation.order='YXZ';const tl=new THREE.TextureLoader();
 scene.fog=new THREE.FogExp2('#fff',0);
 let done=0,total=1;const note=()=>onLoad(++done/total);
 const js=async u=>{const j=await(await fetch('assets/'+u)).json();note();return j},tex=async(u,near)=>{const q=await tl.loadAsync('assets/'+u);q.colorSpace=THREE.NoColorSpace;q.generateMipmaps=false;q.minFilter=q.magFilter=near?THREE.NearestFilter:THREE.LinearFilter;note();return q};
 const grid=g=>(x,z)=>{const u=cl((x-g.x0)/g.d,0,g.h[0].length-1.01),v=cl((-z-g.y0)/g.d,0,g.h.length-1.01),i=u|0,j=v|0,a=u-i,b=v-j,h=g.h;return(h[j][i]*(1-a)+h[j][i+1]*a)*(1-b)+(h[j+1][i]*(1-a)+h[j+1][i+1]*a)*b};
 const views={};
 async function loadView(n){if(views[n])return views[n];const m=await js(n+'/view.json');total+=m.packs.length+3;const[sky,depth,lamp,...suns]=await Promise.all([tex(n+'/sky.webp'),tex(n+'/depth.png',1),m.lmax?tex(n+'/lamp.webp'):null,...m.packs.map(p=>tex(n+'/'+p))]);
  const o={...m,n,sky,depth,lamp,suns,eye:B(...m.pos),head0:m.head*R,lonr:m.lon*R,lor:m.lo*R,hir:m.hi*R};
  // small copies so the live figures know whether they stand in sun or shade
  o.probe=suns.map(s=>{const c=document.createElement('canvas');c.width=360;c.height=Math.round(360*s.image.height/s.image.width);const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(s.image,0,0,c.width,c.height);return g.getImageData(0,0,c.width,c.height)});return views[n]=o}

 const sRT=new THREE.WebGLRenderTarget(2048,2048,{minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter}),sCam=new THREE.OrthographicCamera(-1,1,1,-1,.1,40),blank=new THREE.DataTexture(new Uint8Array([0,0,0,255]),1,1);blank.needsUpdate=true;
 const U={expoK:{value:1},sky:{value:blank},dep:{value:blank},lamp:{value:blank},s0:{value:blank},s1:{value:blank},m0:{value:V()},m1:{value:V()},iv:{value:new THREE.Matrix4()},pj:{value:new THREE.Vector2()},fw:{value:V()},eye:{value:V()},sm:{value:sRT.texture},sv:{value:new THREE.Matrix4()},t:{value:0},px:{value:new THREE.Vector2()},ang:{value:new THREE.Vector4()},k:{value:V()},sunD:{value:V()},moonD:{value:V()},sunC:{value:V()},skyC:{value:V()},keyD:{value:V()},lampC:{value:0},zen:{value:V()},hor:{value:V()},glow:{value:V()},fog:{value:new THREE.Vector4()},night:{value:0},cover:{value:.4},wind:{value:1},indoor:{value:0},sha:{value:1},fade:{value:1}};
 const bg=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:U,depthFunc:THREE.AlwaysDepth,
  vertexShader:'uniform mat4 iv;varying vec3 vr;void main(){vec4 a=iv*vec4(position.xy,1.,1.);vr=a.xyz/a.w-cameraPosition;gl_Position=vec4(position.xy,1.,1.);}',
  fragmentShader:`#include <packing>
precision highp float;uniform sampler2D sky,dep,lamp,s0,s1,sm;uniform vec4 ang,fog;uniform vec3 m0,m1,k,fw,eye,sunD,moonD,sunC,skyC,keyD,zen,hor,glow;uniform vec2 pj,px;uniform mat4 sv;uniform float expoK,t,lampC,night,cover,wind,indoor,sha,fade;varying vec3 vr;
${NOISE}
float sh(vec3 w){vec4 q=sv*vec4(w,1.);vec3 p=q.xyz/q.w*.5+.5;if(any(lessThan(p.xy,vec2(.01)))||any(greaterThan(p.xy,vec2(.99))))return 0.;float s=0.;for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){float d=unpackRGBAToDepth(texture2D(sm,p.xy+vec2(float(i),float(j))*.0007));s+=step(d,p.z-.0022);}return s/25.;}
vec3 heaven(vec3 d){float e=max(d.y,0.);vec3 c=mix(hor,zen,pow(smoothstep(0.,.75,e),.55));float a=max(dot(d,sunD),0.);c+=glow*(pow(a,6.)*.35+pow(a,48.)*.9+smoothstep(.9994,.9998,a)*30.);
 if(night>.01){vec2 g=vec2(atan(d.x,-d.z)*95.,d.y*120.);vec2 id=floor(g);float s=h2(id);float tw=.6+.4*sin(t*(1.+s*3.)+s*60.);c+=night*step(.972,s)*smoothstep(.42,.0,length(fract(g)-.5-(vec2(h2(id+3.),h2(id+9.))-.5)*.5))*tw*(s-.96)*3.2*vec3(.8,.9,1.)*.05*smoothstep(0.,.2,d.y);float m=dot(d,moonD);c+=night*vec3(.75,.85,1.)*(smoothstep(.99988,.99992,m)*.55+pow(max(m,0.),900.)*.05+pow(max(m,0.),40.)*.008);}
 if(d.y>.015){vec2 q=eye.xz+d.xz/d.y*420.;float w=cloudAt(q)*smoothstep(.015,.14,d.y);float w2=cloudAt(q+keyD.xz*55.);vec3 lit=skyC*.85+hor*.35+sunC*(.55*(1.-w2*.75)+.12)+glow*pow(a,5.)*.6;c=mix(c,lit,w*.93);}return c;}
float leafy(vec3 c,float D){return smoothstep(.004,.03,c.g-max(c.r*.93,c.b*1.05))*smoothstep(3.2,4.6,D);}
vec2 atl(vec3 d){float lon=atan(d.x,-d.z)-ang.x;lon=mod(lon+3.14159265,6.2831853)-3.14159265;return vec2((lon+ang.y)/(2.*ang.y),(asin(d.y)-ang.z)/(ang.w-ang.z));}
float distAt(vec2 uv){vec4 z=texture2D(dep,uv);return .3*exp((floor(z.r*255.+.5)*256.+floor(z.g*255.+.5))/65535.*7.195437);}
void main(){vec3 d=normalize(vr);vec2 uv=clamp(atl(d),.0006,.9994);float D=distAt(uv);
 // wind: leaves swing with gusts that travel across the scene
 vec4 b=texture2D(sky,uv);float L=0.;vec2 o=vec2(0.);if(indoor<.5){vec3 c0=b.rgb*b.rgb;L=max(leafy(c0,D),leafy(pow(texture2D(sky,uv+px*7.).rgb,vec3(2.)),D)*step(.3,b.a));
  float a2=1.-b.a;L=max(L,a2*.8*step(.02,uv.y-.5));vec2 w=(eye+d*min(D,60.)).xz;float gust=(.35+1.1*smoothstep(.35,.75,n2(w*.10-vec2(t*.55,t*.18)*wind)))*wind;
  float ph=n2(uv*vec2(260.,170.))*6.28;o=(vec2(sin(t*2.1+ph+w.x*.8)+.55*sin(t*4.7+ph*2.),.55*cos(t*1.7+ph)+.3*sin(t*5.3+ph*1.7))*.0016+vec2(sin(t*.8+w.x*.35)*.0022,0.))*gust*L/clamp(D*.12,.7,3.);
  b=texture2D(sky,uv+o);D=mix(D,distAt(uv+o),step(.2,L));}
 vec3 base=b.rgb*b.rgb*k.x;vec3 A=pow(texture2D(s0,uv+o).rgb,vec3(2.)),C=pow(texture2D(s1,uv+o).rgb,vec3(2.));float sr=(dot(A,m0)+dot(C,m1))*k.y;
 vec3 P=eye+d*D;float shade=indoor>.5?1.:1.-.74*cloudAt(P.xz+keyD.xz/max(keyD.y,.12)*420.);float own=D<26.?sh(P)*sha:0.;sr*=shade*(1.-own*.97);
 float flick=1.+.10*L*sin(t*3.1+n2(uv*300.)*9.);vec3 c=base*(skyC*(1.-own*.22)+sunC*sr*flick);
 if(lampC>.001)c+=pow(texture2D(lamp,uv).rgb,vec3(2.))*k.z*lampC*(1.-own*.25);
 if(indoor<.5){float f=1.-exp(-D*fog.w*(1.+3.5*exp(-max(P.y+1.2,0.)*.55)*fog.w*22.));f*=.82+.30*n2(P.xz*.05+vec2(t*.03,0.));c=mix(c,fog.rgb,clamp(f,0.,1.));}
 vec3 h=indoor>.5?skyC*.9:heaven(d);if(indoor<.5)h=mix(h,fog.rgb,clamp(exp(-max(d.y,0.)*(9.-fog.w*90.))*min(1.,fog.w*26.+.12),0.,1.));c=mix(h,c,smoothstep(.0,1.,b.a));
 c*=fade;gl_FragColor=vec4(c,1.);
 if(indoor>.5){float L=dot(gl_FragColor.rgb,vec3(.3,.6,.1))*expoK;gl_FragColor.rgb*=min(9.,pow(max(L,.0004)/.30,-.42));}
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 float vz=(D+(D<20.?.03:0.))*dot(d,fw);gl_FragDepth=clamp(.5*(pj.x+pj.y/-vz)/-1.+.5,0.,1.);}`}));
 bg.frustumCulled=false;bg.renderOrder=-10;scene.add(bg);

 const key=new THREE.DirectionalLight('#fff',1);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-1.5,right:1.5,top:1.7,bottom:-1.5,near:.1,far:20});key.shadow.bias=-.0006;key.shadow.normalBias=.012;key.shadow.radius=3;const dome=new THREE.HemisphereLight('#fff','#765',1),fill=new THREE.DirectionalLight('#fff',0);scene.add(key,key.target,dome,fill,fill.target);
 const lamps=[0,1,2].map(()=>{const l=new THREE.PointLight('#ffb066',0,14,2);scene.add(l);return l});
 {const c=document.createElement('canvas');c.width=256;c.height=128;const g=c.getContext('2d'),q=g.createLinearGradient(0,0,0,128);q.addColorStop(0,'#aebfd4');q.addColorStop(.46,'#fff');q.addColorStop(.5,'#c9a88a');q.addColorStop(1,'#6b4a34');g.fillStyle=q;g.fillRect(0,0,256,128);g.fillStyle='#fff';g.fillRect(40,20,26,20);const t=new THREE.CanvasTexture(c);t.mapping=THREE.EquirectangularReflectionMapping;t.colorSpace=THREE.SRGBColorSpace;scene.environment=new THREE.PMREMGenerator(r).fromEquirectangular(t).texture}

 total+=6;const V0=await js('ground.json'),F0=await js('ground_farm.json'),clips=await js('clips.json');const Hv=grid(V0.x0!==undefined?V0:{x0:-9,y0:-3.4,d:.25,h:V0.h}),Hf=grid(F0),H=(x,z)=>world.area==='farm'?Hf(x,z):world.area==='room'?0:Hv(x,z);
 const world={task:'rake',view:'house',area:'village',user:0,yaw:0,pitch:0,zoom:0,events:[],onEvent:()=>{},hour:null,place:PLACE,views};
 const gust=(x,y,z,t,o)=>{const g=(.45+.9*sm(.1,.8,.5+.5*Math.sin(x*.32-t*.62+Math.sin(z*.4+t*.21)*1.3))*(.6+.4*Math.sin(t*.37)))*U.wind.value*(world.area==='room'?.05:1);o[0]=(1.5+.5*Math.sin(t*2.1+x*2.4+z))*g;o[1]=.25*Math.sin(t*1.7+x*3)*g;o[2]=(.75*Math.sin(t*1.13+x*1.1)+.35*Math.sin(t*3.3+z*2+y*3))*g};

 // ---- Leng
 const root=new THREE.Group(),man=new THREE.Group();man.add(root);scene.add(man);let body=null,coat='',garments=[],mats=[];
 const st={mode:'rake',attend:0,talk:0,voice:false,nod:0,smile:.25,seat:{y:.42,z:0},speed:0,ground:null,level:-1};
 const jt=u=>{const t=tl.load('assets/'+u);t.colorSpace=/n\.jpg/.test(u)?THREE.NoColorSpace:THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;return t};
 const bark=new THREE.MeshStandardMaterial({map:jt('bark.jpg'),normalMap:jt('barkn.jpg'),roughness:.95}),wood=new THREE.MeshStandardMaterial({map:jt('wood.jpg'),color:'#ffd9a8',roughness:.8}),steel=new THREE.MeshStandardMaterial({color:'#8b8f92',metalness:.85,roughness:.42});
 const props={axe:new THREE.Group(),rake:new THREE.Group(),creel:new THREE.Group()};
 {const h=new THREE.Mesh(new THREE.CylinderGeometry(.0145,.017,.80,12),wood);h.position.y=.40;const s=new THREE.Shape();s.moveTo(-.035,-.028);s.lineTo(.05,-.030);s.quadraticCurveTo(.10,-.055,.125,-.068);s.quadraticCurveTo(.142,0,.125,.062);s.quadraticCurveTo(.09,.034,.05,.028);s.lineTo(-.035,.026);const b=new THREE.Mesh(new THREE.ExtrudeGeometry(s,{depth:.022,bevelSize:.006,bevelThickness:.004,bevelSegments:2}),steel);b.rotation.y=-Math.PI/2;b.position.set(.011,.765,0);props.axe.add(h,b);
  const p=new THREE.Mesh(new THREE.CylinderGeometry(.0135,.0155,1.75,12),wood);p.position.y=-.80;const bar=new THREE.Mesh(new THREE.BoxGeometry(.46,.05,.032),wood);bar.position.y=-1.66;props.rake.add(p,bar);for(let i=0;i<9;i++){const k=new THREE.Mesh(new THREE.CylinderGeometry(.006,.004,.08,6),wood);k.position.set(-.2+i*.05,-1.71,.012);props.rake.add(k)}
  const wv=wood.clone();wv.color.set('#c99a5c');const bk=new THREE.Mesh(new THREE.LatheGeometry([[.075,0],[.10,.03],[.125,.10],[.115,.17],[.128,.20],[.118,.20],[.10,.10],[.07,.02]].map(q=>new THREE.Vector2(...q)),28),wv);wv.side=THREE.DoubleSide;const ch=new THREE.InstancedMesh(new THREE.SphereGeometry(.0085,8,6),new THREE.MeshStandardMaterial({color:'#8d1410',roughness:.3}),260),m=new THREE.Matrix4();for(let i=0;i<260;i++){const a=i*2.4,q=.10*Math.sqrt((i%130)/130);m.setPosition(q*Math.cos(a),.135+.012*(i%3)+.02*(1-q*10),q*Math.sin(a));ch.setMatrixAt(i,m)}props.creel.add(bk,ch)}
 for(const k in props){props[k].traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;o.frustumCulled=false}});props[k].visible=false;root.add(props[k])}
 const mk=(a,b)=>{const g=new THREE.CylinderGeometry(.073,.078,.35,22,1,false,a,b),m=new THREE.Mesh(g,[bark,wood,wood]),o=new THREE.Group();o.add(m);if(b<6){const f=new THREE.Mesh(new THREE.PlaneGeometry(.150,.35),wood.clone());f.material.side=THREE.DoubleSide;f.rotation.y=a+Math.PI;o.add(f)}o.traverse(q=>{if(q.isMesh)q.castShadow=q.receiveShadow=true});scene.add(o);o.visible=false;return o};
 const logM=mk(0,Math.PI*2),halves=[];
 const sleeve={value:0},shoes=[];const wear=c=>{coat=c;for(const m of shoes)m.visible=st.mode!=='sleep';sleeve.value=st.mode==='sleep'?0:c==='camo'?.80:1.62;for(const g of garments)if(/jacket/.test(g.name)){const on=g.name==='jacket_'+c;g.on=on;g.meshes.forEach(m=>m.visible=on&&st.mode!=='sleep');if(on)g.first=true}else g.on=true};
 world.loadLeng=async()=>{const{GLTFLoader}=await import('./lib/GLTFLoader.js');const L=new GLTFLoader();const[g,cj,cb]=await Promise.all([L.loadAsync('assets/leng.glb'),js('cloth.json'),fetch('assets/cloth.bin').then(q=>q.arrayBuffer())]);note();const f=g.scene;root.add(f);
  f.traverse(o=>{if(!o.isMesh)return;if(/shoes/.test(o.name))shoes.push(o);o.castShadow=o.receiveShadow=true;o.frustumCulled=false;for(const m of[].concat(o.material)){if(m.done)continue;m.done=1;m.envMapIntensity=.35;for(const k of['map','normalMap'])if(m[k])m[k].anisotropy=8;if(/^hair/i.test(m.name)){m.alphaToCoverage=true;m.alphaTest=.02;m.side=THREE.DoubleSide;m.color.multiplyScalar(.55);m.roughness=.5;m.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>\n{vec2 tx=vMapUv*vec2(textureSize(map,0));float lod=max(0.,.5*log2(max(dot(dFdx(tx),dFdx(tx)),dot(dFdy(tx),dFdy(tx)))));float a=diffuseColor.a*(1.+lod*.55);float w=max(fwidth(a),.02);diffuseColor.a=clamp((a-.32)/w+.5,0.,1.);}`)}}if(/^eye$/i.test(m.name)){m.envMapIntensity=1.1;m.color.set('#d9cfc8')}mats.push(m)}});
  // skin hidden inside the sleeves is not drawn, so elbows never poke through
  f.updateMatrixWorld(true);f.traverse(o=>{if(!o.isSkinnedMesh)return;const mt=[].concat(o.material)[0];if(!/skin|body|arm|hand/i.test(mt.name+o.name)||/face|head|jacket|jean|shirt|hair|eye/i.test(o.name))return;const bi=n=>o.skeleton.bones.findIndex(b=>b.name===n),P=o.geometry.attributes.position,I=o.geometry.attributes.skinIndex,Wt=o.geometry.attributes.skinWeight,a=new Float32Array(P.count).fill(9),jp=n=>{const i=bi(n);return i<0?null:V().setFromMatrixPosition(o.skeleton.boneInverses[i].clone().invert())};
   for(const S of['Left','Right']){const s=jp(S+'Arm'),e=jp(S+'ForeArm'),h=jp(S+'Hand');if(!s||!e||!h){console.warn('arm joints');continue}const ids=[bi(S+'Arm'),bi(S+'ForeArm'),bi(S+'Shoulder')],p=V(),se=e.clone().sub(s),eh=h.clone().sub(e);for(let i=0;i<P.count;i++){let w=0;for(let k=0;k<4;k++)if(ids.includes(I.getComponent(i,k)))w+=Wt.getComponent(i,k);if(w<.5)continue;p.fromBufferAttribute(P,i);const u=p.clone().sub(s).dot(se)/se.lengthSq(),v=p.clone().sub(e).dot(eh)/eh.lengthSq();a[i]=v>0?1+v:Math.min(1,u)}}
   o.geometry.setAttribute('arm',new THREE.BufferAttribute(a,1));for(const m of[].concat(o.material)){const pr=m.onBeforeCompile;m.onBeforeCompile=(q,r)=>{pr?.call(m,q,r);q.uniforms.sleeve=sleeve;q.vertexShader='attribute float arm;varying float vArm;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvArm=arm;');q.fragmentShader='varying float vArm;uniform float sleeve;\n'+q.fragmentShader.replace('#include <map_fragment>','if(vArm<sleeve)discard;\n#include <map_fragment>')}}});
  // the back of the T-shirt is never seen under a jacket
  f.traverse(o=>{if(!o.isMesh||!/tshirt/.test(o.name)&&!/tshirt/.test(o.parent?.name||''))return;const g=o.geometry,P=g.attributes.position,I=g.index.array,k=[];for(let i=0;i<I.length;i+=3){const q=[I[i],I[i+1],I[i+2]];if(q.every(v=>P.getZ(v)<.05&&P.getY(v)<1.36))continue;k.push(...q)}g.setIndex(k)});
  body=new Body(root,clips);root.updateMatrixWorld(true);
  for(const n in cj){const ms=[];let sk=null;f.traverse(o=>{if(o.isSkinnedMesh&&(o.name===n||o.parent?.name===n)){ms.push(o);sk=o.skeleton}});if(ms.length)garments.push(new Garment(n,cj[n],cb,ms,sk.bones,sk.boneInverses))}
  wear(PLACE[world.task].coat);cut(world.task);return g};

 // ---- blanket for the night, small lights, washing, animals
 const linen=(c,u)=>new THREE.MeshStandardMaterial({color:c,normalMap:jt('linenn.jpg'),roughness:.95,side:THREE.DoubleSide,envMapIntensity:.2}),checks=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle='#232c5e';g.fillRect(0,0,256,256);const l=(x,w,s)=>{g.fillStyle=s;g.globalAlpha=.62;g.fillRect(x,0,w,256);g.fillRect(0,x,256,w)};l(20,44,'#8f1f35');l(92,10,'#e3c98f');l(150,60,'#141a3a');l(222,8,'#c8405a');g.globalAlpha=1;for(let i=0;i<9000;i++){g.fillStyle=Math.random()<.5?'#0002':'#fff1';g.fillRect(Math.random()*256,Math.random()*256,1,2)}const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(2.6,2);return t})();
 const BN=[72,44],bl=new THREE.Mesh(new THREE.PlaneGeometry(1.62,1.28,...BN),linen('#fff'));bl.material.map=checks;bl.material.onBeforeCompile=q=>{q.vertexShader=q.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n{vec4 q=projectionMatrix*vec4(mvPosition.xy,mvPosition.z+.07,1.);gl_Position.z=q.z/q.w*gl_Position.w;}')};bl.castShadow=bl.receiveShadow=true;bl.visible=false;bl.frustumCulled=false;scene.add(bl);
 const blanket=t=>{const p=bl.geometry.attributes.position,b=1+.055*Math.sin(t*1.35);for(let j=0,k=0;j<=BN[1];j++)for(let i=0;i<=BN[0];i++,k++){const u=i/BN[0],v=(j/BN[1]-.5)*1.28,x=.60+1.735*u; // x along the bed, from his chin to the foot end
   const hump=(c,w,h)=>h*Math.exp(-Math.pow(Math.abs(v-c)/w,3)),tor=Math.max(hump(0,mix(.30,.25,sm(.2,.5,u)),.225*b),hump(0,.17,.262*b)*sm(.10,.22,u)*(1-sm(.30,.42,u)))*(1-sm(.40,.62,u))*(.80+.20*sm(-.02,.10,u)),leg=Math.max(hump(.12,.13,.165),hump(-.12,.13,.165+.10*Math.exp(-Math.pow((u-.545)/.12,2))))*sm(.28,.46,u)*(1-sm(.72,.92,u)),foot=(hump(.14,.10,.20)+hump(-.12,.10,.19))*Math.exp(-Math.pow((u-.775)/.055,2));
   const top=Math.max(tor,leg,foot);let y=.428+top+.035*sm(.02,.10,top);const f=.010*Math.sin(v*17+u*9+Math.sin(u*14)*1.6)+.008*Math.sin(u*31+v*12)+.006*Math.sin(v*41-u*13);y+=f*(.5+2.2*top)+.006*top*4;if(u<.03)y-=.02*(1-u/.03);if(Math.abs(v)>.50)y=mix(y,.30-.12*(Math.abs(v)-.50)*6,sm(.50,.56,Math.abs(v)));p.setXYZ(k,x,y,-(2.62+v))}p.needsUpdate=true;bl.geometry.computeVertexNormals()};
 const bulbs=new THREE.Group();scene.add(bulbs);const glowT=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),q=g.createRadialGradient(32,32,1,32,32,32);q.addColorStop(0,'#fff');q.addColorStop(.18,'#fff9');q.addColorStop(1,'#fff0');g.fillStyle=q;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
 const bulb=(p,c,s)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(s,12,8),new THREE.MeshBasicMaterial({color:c})),h=new THREE.Sprite(new THREE.SpriteMaterial({map:glowT,color:c,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,opacity:.5}));m.position.copy(p);h.position.copy(p);h.scale.setScalar(s*16);bulbs.add(m,h);return[m,h]};
 const strings=[];for(let i=0;i<22;i++){const t=(i+.5)/22,c=['#ff8f6a','#ffc27a','#ff7aa0','#ffe0a0'][i%4];strings.push(bulb(B(.10+2.2*t,3.52,1.885-.16*Math.sin(t*Math.PI*3)**2),c,.0075))}
 const outs=[];const pane=new THREE.Mesh(new THREE.PlaneGeometry(.47,.80),new THREE.MeshBasicMaterial({color:'#ffb566'}));pane.position.copy(B(1.18,.20,3.12));scene.add(pane);
 const wash=[];const animals=new Animals(scene);
 world.loadExtras=async()=>{const j=await js('extras.json').catch(()=>null);if(j){const cs={0:linen('#b9b3a8'),1:linen('#24396a'),2:linen('#86383f'),3:linen('#20222b'),4:linen('#a08040')};for(const w of j.washing)wash.push(new Washing(scene,w,cs[w.c],Hv));for(const l of j.bulbs||[])outs.push(bulb(B(...l.p),l.c,.035));{const q=j.bulbs?.[0]?.p;if(q){const c=new THREE.Mesh(new THREE.CylinderGeometry(.005,.005,.5,6),new THREE.MeshStandardMaterial({color:'#15120f'}));c.position.copy(B(q[0],q[1],q[2]+.28));bulbs.add(c)}}for(const k in j.place||{})Object.assign(PLACE[k],j.place[k])}await animals.load().catch(e=>console.warn('animals',e));if(E.h!==undefined)animals.settle(E)};

 // ---- moving about
 const place=k=>{const q=PLACE[k];if(k==='sleep'){man.position.set(q.p[0],.478,q.p[1]);const m=new THREE.Matrix4().makeBasis(V(0,0,-1),V(-1,0,0),V(0,1,0));man.quaternion.setFromRotationMatrix(m);return}man.rotation.set(0,q.yaw,0);man.position.set(q.p[0],H(...q.p),q.p[1])};
 let route=null,heading=0,vel=0;
 const cut=k=>{route=null;vel=0;world.area=PLACE[k].area;st.mode=k;wear(PLACE[k].coat);place(k);if(body)body.last=body.from=null;garments.forEach(g=>g.first=true)};
 st.ground=(x,z)=>{if(st.mode==='sleep')return 0;const c=Math.cos(man.rotation.y),s=Math.sin(man.rotation.y);return H(man.position.x+x*c+z*s,man.position.z-x*s+z*c)-man.position.y};
 world.go=k=>{const a=PLACE[world.task],b=PLACE[k];if(k===world.task)return true;if(a.area!==b.area||b.area!=='village')return false;world.task=k;const f=[man.position.x,man.position.z];let pts=[];const inY=x=>x>-4.2;
  const yard=(x0,x1)=>{const q=YARD.filter(p=>x1>x0?p[0]>x0+.25&&p[0]<x1-.25:p[0]<x0-.25&&p[0]>x1+.25);return x1<x0?q.slice().reverse():q};
  if(k==='shop')pts=[...yard(f[0],-3.0),...TOSHOP.filter(p=>p[0]<f[0]-.3)];else if(!inY(f[0]))pts=[...TOSHOP.filter(p=>p[0]>f[0]+.3).reverse(),...yard(-3.6,b.p[0])];else pts=yard(f[0],b.p[0]);
  // round the corners so he walks in curves
  const raw=[f,...pts,b.p].map(p=>V(p[0],0,p[1])),c=new THREE.CatmullRomCurve3(raw,false,'centripetal'),L=c.getLength();route={c,L,s:0};heading=man.rotation.y;st.to=k;st.mode='walk';world.onEvent('walk');return true};
 world.cut=k=>{world.task=k;world.snap=1;cut(k)};
 world.setView=async(n,then)=>{const v=await loadView(n);then?.();world.view=n;world.snap=1;world.user=0;v.sky&&apply(v);return v};
 world.attend=v=>st.attend=v;world.speaking=v=>{st.voice=v;st.talk=v?1:0};world.listen=v=>st.nod=v?1:0;world.st=st;world.wake=0;
 let cur=null;const apply=v=>{cur=v;U.sky.value=v.sky;U.dep.value=v.depth;U.lamp.value=v.lamp||blank;U.eye.value.copy(v.eye);U.ang.value.set(v.head0,v.lonr,v.lor,v.hir);U.px.value.set(1/v.w,1/v.h);U.k.value.set(v.smax,v.rmax,v.lmax||1);cam.position.copy(v.eye);world.yaw=-v.head0;U.indoor.value=v.n==='room'?1:0};

 // ---- the sky's clock
 // the village runs on UK time, so his day matches yours
 const UK=new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/London',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'});
 const now=()=>{if(world.hour!=null)return world.hour;const[h,m,q]=UK.format(new Date()).split(':').map(Number);return h%24+m/60+q/3600};world.now=now;
 const expo=v=>U.expoK.value=r.toneMappingExposure+=(v-r.toneMappingExposure)*(world.snapL?1:.04);let E={};
 const light=()=>{const h=now(),s=sunAt(h),el=s.el/R,day=sm(-7,6,el),low=1-sm(4,26,el),up=sm(-1.2,3,el),nt=1-sm(-11,-3,el);const T=U.t.value;
  const cover=cl(.33+.16*Math.sin(T*.011+h*1.7)+.10*Math.sin(h*2.9+1)+(world.cover||0),.12,.80);U.cover.value=cover;U.wind.value=mix(.85,1.25,.5+.5*Math.sin(T*.05));
  const sunI=up*mix(5.0,2.6,low),sc=[sunI,sunI*mix(.90,.56,low),sunI*mix(.76,.24,low)],sk=[mix(.012,.46,day)*mix(1,1.12,low*day),mix(.018,.56,day)*mix(1,.92,low*day),mix(.042,.74,day)*mix(1,.92,low*day)].map(x=>x*mix(1,.9,cover*.5));
  // moonlight borrows the shadows of a matching sun position
  const mh=((h+24-18.4)%24)/11*9+8,moon=sunAt(cl(mh,8,17)),useMoon=el<-2.5,k=useMoon?moon:s;if(useMoon){const q=nt*.085;sc[0]=.50*q;sc[1]=.66*q;sc[2]=1.0*q}
  U.sunC.value.set(...sc);U.skyC.value.set(...sk);U.sunD.value.copy(s.d);U.moonD.value.copy(moon.d);U.keyD.value.copy(k.d);U.night.value=nt;
  const dusk=Math.exp(-Math.pow((el+1)/6.5,2));U.zen.value.set(mix(.0022,.17,day),mix(.0040,.33,day),mix(.0125,.66,day));U.hor.value.set(mix(.006,.62,day)+dusk*.42,mix(.009,.72,day)+dusk*.10,mix(.022,.86,day)-dusk*.18*day);U.glow.value.set(1.5,.80,.36).multiplyScalar(mix(.35,1,low)*sm(-9,1,el));
  const mist=Math.exp(-Math.pow((h-6.7)/1.35,2))*.95+.10*nt;U.fog.value.set(mix(.004,.40,day)+dusk*.05,mix(.006,.44,day)+dusk*.025,mix(.013,.52,day)+dusk*.015,mix(.0022,.0105,mist));{const w=U.fog.value.w,q=VIEWS[world.view].area==='room'?0:w*(1+w*42);scene.fog.density=q;scene.fog.color.setRGB(U.fog.value.x,U.fog.value.y,U.fog.value.z)}
  const v=cur||{},hr=useMoon?cl(mh,8,17):h,hs=v.hours||[7],n=hs.length;let i=0;while(i<n-2&&hr>=hs[i+1])i++;const f=cl((hr-hs[i])/((hs[i+1]||hs[i]+1)-hs[i])),wgt=[[i,1-f],[Math.min(i+1,n-1),f]];const pa=Math.floor(i/3),pb=Math.floor(Math.min(i+1,n-1)/3);const m0=[0,0,0],m1=[0,0,0];for(const[q,w]of wgt)(Math.floor(q/3)===pa?m0:m1)[q%3]+=w;if(v.suns){U.s0.value=v.suns[pa];U.s1.value=v.suns[pb]}U.m0.value.set(...m0);U.m1.value.set(...m1);
  const inside=world.view==='room',on=sm(-1,-5,el)+0,lamp=world.view==='street'&&el>-5?Math.max(.7,1-sm(-5,-.5,el)):(inside?(st.mode==='sleep'&&world.area==='room'?(world.wake>0?1:.45):1):(h>22.6||h<4.8?.6:1))*Math.max(0,1-sm(inside?-5:-3,inside?-.5:4.5,el));U.lampC.value+=((inside?Math.max(lamp,0):lamp)-U.lampC.value)*(world.snapL?1:.05);
  expo(inside?mix(24,8.5,sm(-4,14,el)):mix(6.2,1.22,Math.pow(day,.6))*(1+.25*low*day)*(world.view==='house'?1+.85*sm(12.3,15.2,h)*sm(-9,0,el):world.view==='street'?1.32:1));
  E={h,el,day,nt,sc,sk,k,hr,wgt,lampv:U.lampC.value,inside}};
 // sunlight reaching a point on the ground, read from the same layers the scene uses
 const litAt=p=>{const v=cur;if(!v||!v.probe.length)return 1;const d=p.clone().sub(v.eye),D=d.length();d.divideScalar(D);let lon=Math.atan2(d.x,-d.z)-v.head0;lon=Math.atan2(Math.sin(lon),Math.cos(lon));const u=(lon+v.lonr)/(2*v.lonr),w=1-(Math.asin(d.y)-v.lor)/(v.hir-v.lor);if(u<0||u>1||w<0||w>1)return .7;let s=0;for(const[q,g]of E.wgt){const c=v.probe[Math.floor(q/3)];if(!c)continue;const x=Math.min(c.width-1,u*c.width|0),y=Math.min(c.height-1,w*c.height|0);let a=0,n=0;for(let i=-2;i<=2;i++)for(let j=-1;j<=1;j++){const X=cl(x+i,0,c.width-1),Y=cl(y+j,0,c.height-1);const t=c.data[(Y*c.width+X)*4+q%3]/255;a+=t*t;n++}s+=g*a/n*v.rmax}return cl(s/Math.max(.25,Math.sin(Math.max(E.k.el,.06))*1.05))};world.litAt=litAt;
 let lit=1;const n2=(x,y)=>{const h=(a,b)=>{let u=(a*123.34)%1,v=(b*456.21)%1;u<0&&u++;v<0&&v++;const d=u*(u+45.32)+v*(v+45.32);u+=d;v+=d;return(u*v)%1},i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,a=f*f*(3-2*f),b=g*g*(3-2*g);return mix(mix(h(i,j),h(i+1,j),a),mix(h(i,j+1),h(i+1,j+1),a),b)},fb=(x,y)=>{let s=0,a=.5;for(let i=0;i<5;i++){s+=a*n2(x,y);[x,y]=[1.6*x-1.2*y+7,1.2*x+1.6*y+7];a*=.5}return s},cloud=(x,z)=>{const w=U.wind.value*U.t.value*.00016,p=x*.0016+w,q=z*.0016+w*.35;return sm(1.02-U.cover.value,1.24-U.cover.value,(fb(p,q)+.35*fb(p*3.1+3,q*3.1+3)-.17)*1.22)};

 let drag=null;canvas.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY,world.yaw,world.pitch];canvas.setPointerCapture(e.pointerId)});canvas.addEventListener('pointermove',e=>{if(!drag)return;const k=cam.fov*R/innerHeight;world.yaw=drag[2]+(e.clientX-drag[0])*k;world.pitch=drag[3]+(e.clientY-drag[1])*k;world.user=10});for(const n of['pointerup','pointercancel'])canvas.addEventListener(n,()=>drag=null);
 let cf=46,vw=0,vh=0;const focus=V();
 const shadows=()=>{const wide=world.view==='street'?9:world.area==='room'?2.2:6.2,c=world.area==='room'?V(1.6,.4,-2.4):world.view==='street'?V(-4,0,4.5):world.area==='farm'?V(.8,.5,-.8):V(-2.2,0,1.4);const L=U.keyD.value;sCam.left=sCam.bottom=-wide;sCam.right=sCam.top=wide;sCam.updateProjectionMatrix();sCam.position.copy(c).addScaledVector(L,16);sCam.lookAt(c);sCam.updateMatrixWorld();sCam.matrixWorldInverse.copy(sCam.matrixWorld).invert();U.sv.value.multiplyMatrices(sCam.projectionMatrix,sCam.matrixWorldInverse);
  const o=st.mode==='sleep'?V(1.2,.5,-2.62):V(man.position.x,man.position.y+.85,man.position.z);key.position.copy(o).addScaledVector(L,8);key.target.position.copy(o);
  const hide=[bg,bulbs,pane];const vis=hide.map(q=>q.visible);hide.forEach(q=>q.visible=false);const swap=[];scene.traverseVisible(m=>{if(m.isMesh){swap.push([m,m.material]);m.material=m.customDepthMaterial||(m.material.alphaTest&&m.material.map?(m.userData.dm||(m.userData.dm=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide,map:m.material.map,alphaTest:.3}))):dMat)}});
  const as=r.shadowMap.autoUpdate,tm=r.toneMapping,env=scene.environment;r.shadowMap.autoUpdate=false;r.toneMapping=THREE.NoToneMapping;scene.environment=null;r.setRenderTarget(sRT);r.setClearColor(0xffffff,1);r.clear();r.render(scene,sCam);r.setRenderTarget(null);scene.environment=env;r.toneMapping=tm;r.shadowMap.autoUpdate=as;for(const[m,q]of swap)m.material=q;hide.forEach((q,i)=>q.visible=vis[i])};
 const dMat=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});

 world.frame=dt=>{
  dt=Math.min(dt,.06);const T=U.t.value+=dt;if(canvas.clientWidth!==vw||canvas.clientHeight!==vh){vw=canvas.clientWidth;vh=canvas.clientHeight;r.setSize(vw,vh,false);cam.aspect=vw/vh}
  if(!cur)return;light();const here=world.area===VIEWS[world.view].area;man.visible=here;
  if(route){const left=route.L-route.s,want=Math.min(1.12,Math.sqrt(Math.max(.02,left)*1.5)+.12);vel+=(want-vel)*(1-Math.exp(-dt*3.2));
   const p0=route.c.getPointAt(cl(route.s/route.L)),d=route.c.getTangentAt(cl((route.s+.12)/route.L)),y=Math.atan2(d.x,d.z);let e=y-heading;e=Math.atan2(Math.sin(e),Math.cos(e));heading+=cl(e,-3.2*dt,3.2*dt)*Math.min(1,Math.abs(e)*3+.15);
   const go=vel*cl(1.15-Math.abs(e)*.9);route.s+=go*dt;st.speed=go;const p=route.c.getPointAt(cl(route.s/route.L));man.position.x=p.x;man.position.z=p.z;man.rotation.set(0,heading,0);man.position.y+=(H(p.x,p.z)-man.position.y)*(1-Math.exp(-dt*10));
   if(route.L-route.s<.03){route=null;st.mode=st.to;wear(PLACE[st.to].coat);world.onEvent('arrive')}}
  else if(st.mode!=='sleep'){const q=PLACE[world.task];let e=(world.task==='shop'&&st.attend>.5?Math.atan2(cur.eye.x-man.position.x,cur.eye.z-man.position.z)-.35:q.yaw)-man.rotation.y;e=Math.atan2(Math.sin(e),Math.cos(e));man.rotation.y+=e*(1-Math.exp(-dt*4));man.position.y+=(H(...q.p)-man.position.y)*(1-Math.exp(-dt*8))}
  if(st.mode==='sit')st.seat.y=.392-man.position.y;world.wake=Math.max(0,world.wake-dt);st.wake=world.wake>0?1:0;
  root.updateWorldMatrix(true,true);
  if(body&&here){const L=man.worldToLocal(world.dbg?man.localToWorld(V(...world.dbg[0])):cur.eye.clone());body.lookAt.copy(L);body.update(dt,st);
   for(const e of body.events.splice(0)){world.onEvent(e);if(e==='chop')split()}
   const Tl=body.last.tool;for(const k of['axe','rake']){const g=props[k];g.visible=Tl.kind===k&&Tl.wr>.35;if(!g.visible)continue;const Y=Tl.axis;let Z=V().crossVectors(V(1,0,0),Y).normalize();const X=V().crossVectors(Y,Z).normalize();g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X,Y,Z));g.position.copy(k==='axe'?Tl.butt||Tl.R:Tl.R)}
   const cr=props.creel;cr.visible=st.mode==='farm';if(cr.visible){const hp=body.wp.Hips;cr.position.set(hp.x-.02,hp.y-.04,hp.z+.20);cr.rotation.set(.10,0,0)}
   const lg=body.last.log;logM.visible=!!(st.mode==='chop'&&lg&&lg.show);if(logM.visible){logM.position.copy(root.localToWorld(lg.pos.clone()));logM.rotation.set(lg.held?.12:0,man.rotation.y,lg.held?-.10:0)}
   root.updateMatrixWorld(true);if(st.mode!=='sleep')for(const g of garments)if(g.on)g.step(Math.max(dt,.004),root,gust,T)}
  else{logM.visible=false}
  bl.visible=here&&st.mode==='sleep';if(bl.visible)blanket(T);
  for(let i=halves.length-1;i>=0;i--){const h=halves[i];h.age+=dt;h.o.visible=VIEWS[world.view].area==='village';if(!h.rest){h.v.y-=9.8*dt;h.o.position.addScaledVector(h.v,dt);h.o.rotateOnWorldAxis(h.ax,h.w*dt);const g=Hv(h.o.position.x,h.o.position.z)+.055;if(h.o.position.y<g){h.o.position.y=g;h.v.y*=-.25;h.v.x*=.5;h.v.z*=.5;h.w*=.35;h.hit=(h.hit||0)+1;if(h.hit>2)h.rest=1}}if(h.rest){const u=V(0,1,0).applyQuaternion(h.o.quaternion),f=V(u.x,0,u.z);if(f.lengthSq()>.01)h.o.quaternion.premultiply(new THREE.Quaternion().slerp(new THREE.Quaternion().setFromUnitVectors(u,f.normalize()),1-Math.exp(-dt*9)))}if(h.age>21){scene.remove(h.o);halves.splice(i,1)}}
  const vill=VIEWS[world.view].area==='village';for(const w of wash){w.mesh.visible=vill;if(vill)w.step(dt,gust,T)}st.area=world.area;animals.step(dt,T,E,man,st,VIEWS[world.view].area,1,VIEWS[world.view].area==='farm'?Hf:Hv);
  // small lights
  const lv=E.lampv;pane.visible=vill;pane.material.color.setRGB(.75*lv,.36*lv,.13*lv).addScalar(.004*E.day);for(const q of outs){q[0].visible=q[1].visible=vill;q[0].material.color.set('#ffd9a0').multiplyScalar(.10+lv*3);q[1].material.opacity=.55*lv}for(const q of strings){q[0].visible=q[1].visible=E.inside;q[0].material.color.set(q[1].material.color).multiplyScalar(.15+lv*1.1);q[1].material.opacity=.22*lv}
  // light on the live figures matches the scene around them
  focus.copy(st.mode==='sleep'?V(1.1,.45,-2.62):man.position);const cs=E.inside?0:cloud(focus.x+E.k.d.x/Math.max(E.k.d.y,.12)*420,focus.z+E.k.d.z/Math.max(E.k.d.y,.12)*420);const want=here?litAt(V(focus.x,focus.y+.03,focus.z))*.6+.4*litAt(V(focus.x,focus.y+1.1,focus.z)):1;lit+=(want-lit)*(world.snapL?1:1-Math.exp(-dt*3));
  const kc=lit*(1-.74*cs)*(E.inside?.35:1);key.color.setRGB(E.sc[0],E.sc[1],E.sc[2]);key.intensity=Math.PI*.95*kc;const dm=E.inside?.07:world.area==='farm'?.62:.70,g0=.30+.35*Math.min(1,E.sc[0]*.4);dome.color.setRGB(E.sk[0],E.sk[1],E.sk[2]);dome.groundColor.setRGB((E.sk[0]*.8+E.sc[0]*lit*.30)*.62,(E.sk[1]*.8+E.sc[1]*lit*.30)*.42,(E.sk[2]*.8+E.sc[2]*lit*.30)*.28);dome.intensity=Math.PI*.92*dm;if(!E.inside&&lv>.02&&world.area==='village'){const q=.030*lv;dome.color.r+=q*1.5;dome.color.g+=q;dome.color.b+=q*.6;dome.groundColor.r+=q*1.3;dome.groundColor.g+=q*.8;dome.groundColor.b+=q*.45}if(E.inside){const q=.010*lv+.0035*E.nt+.02*E.day;dome.color.setRGB(q*1.5,q,q*.62);dome.groundColor.setRGB(q*.7,q*.42,q*.25);dome.intensity=Math.PI}scene.environmentIntensity=(E.sk[1]*.9+.004)*dm;
  const near=(cur.lamps||[]).map(q=>({p:B(...q[0]),e:q[1],c:q[2]})).sort((a,b)=>a.p.distanceTo(focus)-b.p.distanceTo(focus));lamps.forEach((l,i)=>{const q=near[i];l.intensity=q?q.e/(4*Math.PI*Math.PI)*lv*1.25:0;if(q){l.position.copy(q.p);l.color.setRGB(...q.c)}});
  // camera
  world.user=Math.max(0,world.user-dt);const port=cam.aspect<1,ey=cur.eye,sl=st.mode==='sleep',e=world.zoom;let ty,tp,fov;
  if(world.view==='room'){const c=V(.98,.50,-2.62).sub(ey);ty=Math.atan2(-c.x,-c.z);fov=port?64-22*e:46-10*e;if(e>.5&&sl&&here){const f=V(.52,.55,-2.62).sub(ey);ty=Math.atan2(-f.x,-f.z);c.copy(f)}tp=Math.atan2(c.y,Math.hypot(c.x,c.z))-(port?fov*R*.15:0)}
  else{const vis=here&&(world.view!=='street'||man.position.x<-3),c=(vis?V(man.position.x,man.position.y+(port?.62+(world.view==='farm'?.42*e:0):.95),man.position.z):world.view==='street'?V(-9.5,.35,7.6):world.view==='farm'?V(.6,1,-3):V(-1.8,.4,1.2)).sub(ey),D=c.length();ty=Math.atan2(-c.x,-c.z);fov=port?(world.view==='street'?cl(330/D,24,52):48)-(world.view==='farm'?5:13)*e:36-9*e;tp=Math.atan2(c.y,Math.hypot(c.x,c.z))-(port?fov*R*(vh<720?.21:.15):0)}
  const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),mid=-cur.head0;if(!world.user&&!drag){const k=world.snap?1:1-Math.exp(-dt*1.1);if(world.snap)cf=fov;world.yaw+=wrap(ty-world.yaw)*k;world.pitch+=(tp-world.pitch)*k}world.snap=0;
  cf+=(fov-cf)*(1-Math.exp(-dt*1.5));cam.fov=cf;const hv=cf*R/2,hh=Math.atan(Math.tan(hv)*cam.aspect),lim=Math.max(0,cur.lonr-hh*1.06);world.yaw=mid+cl(wrap(world.yaw-mid),-lim,lim);world.pitch=cl(world.pitch,cur.lor+hv*1.03,cur.hir-hv*1.03);
  cam.rotation.set(world.pitch+Math.sin(T*.31)*.0014,world.yaw+Math.sin(T*.23)*.0018,0);cam.position.copy(ey);cam.updateProjectionMatrix();cam.updateMatrixWorld();
  if(world.dbg){const[q,l,f]=world.dbg;cam.position.copy(man.localToWorld(V(...q)));cam.up.set(0,1,0);cam.lookAt(man.localToWorld(V(...l)));cam.fov=f;cam.updateProjectionMatrix();cam.updateMatrixWorld()}
  U.iv.value.copy(cam.projectionMatrixInverse).premultiply(cam.matrixWorld);const m=cam.projectionMatrix.elements;U.pj.value.set(m[10],m[14]);cam.getWorldDirection(U.fw.value);
  shadows();if(world.dbg)bg.visible=false;r.render(scene,cam);world.snapL=0};
 const split=()=>{const p=root.localToWorld(V(0,.42,.86)),y=man.rotation.y;for(const s of[0,1]){const o=mk(s*Math.PI,Math.PI);o.visible=true;o.position.copy(p);o.rotation.y=y;const d=V(s?-1:1,0,.12).applyAxisAngle(V(0,1,0),y);halves.push({o,v:d.clone().multiplyScalar(1.15+Math.random()*.5).add(V(0,1.3+Math.random()*.5,0)),ax:V(0,1,0).cross(d).normalize(),w:5+Math.random()*3,age:0})}};
 world.r=r;world.cam=cam;world.body=()=>body;world.garments=()=>garments;world.U=U;world.E=()=>E;world.animals=animals;world.man=man;world.snapL=1;
 return world}
