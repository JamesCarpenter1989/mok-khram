// The night sky over Nan: the real stars where they stand at this hour, the Milky Way, and the moon with its real face and phase.
// Each is its own small drawing laid over the sky part of the picture, so the big picture shader gains no textures (phones allow it only 16).
import * as THREE from 'three';
const R=Math.PI/180,LAT=19.1,LON=100.8,FAR=397;
const jd=(date,h)=>{const[y,m,d]=date;return Date.UTC(y,m-1,d)/864e5+2440587.5+(h-LON/15)/24}; // village clock read as local sun time there
const moonAt=j=>{const T=j-2451545,s=x=>Math.sin(x*R),L=218.316+13.176396*T,M=134.963+13.064993*T,F=93.272+13.22935*T,D=297.85+12.190749*T,Ms=357.529+.98560028*T;return{lon:L+6.289*s(M)+1.274*s(2*D-M)+.658*s(2*D)-.186*s(Ms),lat:5.128*s(F),sun:280.459+.98564736*T+1.915*s(Ms)+.02*s(2*Ms)}};
export const phaseAt=j=>{const m=moonAt(j),e=((m.lon-m.sun)%360+360)%360;return{e,lit:(1-Math.cos(e*R))/2}}; // e: 0 new, 90 first quarter, 180 full, 270 last quarter
export const nightSky=async(scene,U,NOISE,rangesTop)=>{
 const at=f=>'assets/night/'+f,tex=u=>new Promise((ok,no)=>new THREE.TextureLoader().load(at(u),t=>{t.colorSpace=THREE.NoColorSpace;t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;ok(t)},0,no));
 const[buf,mw,mn]=await Promise.all([fetch(at('stars.bin')).then(q=>{if(!q.ok)throw Error('stars');return q.arrayBuffer()}),tex('milky.webp'),tex('moon.webp')]);mw.wrapS=THREE.RepeatWrapping;
 const own={eq:{value:new THREE.Matrix3()},pr:{value:1},moonK:{value:1},lit:{value:new THREE.Vector3(0,0,1)},up:{value:0},far:{value:FAR},exq:{value:.22}},u={...own};for(const k of['night','t','eye','moonD','sunD','keyD','cover','wt','rise','air','expoK'])u[k]=U[k];
 const HEAD=`uniform float night,t,cover,wt,rise,air,pr,moonK,far,expoK,exq;uniform vec3 eye,moonD,keyD;uniform mat3 eq;${NOISE}${rangesTop}
float clear_(vec3 d){if(d.y<.015)return 0.;float w=cloudAt(eye.xz+d.xz/d.y*420.)*smoothstep(.07,.25,d.y);float top=air<.01?-1.:topAt(d);return(1.-w*.985)*smoothstep(top-.001,top+.012,d.y)*smoothstep(.0,.20,d.y);}`;
 const o={uniforms:u,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,toneMapped:true};
 // stars
 const q=new Uint16Array(buf),n=q.length/4,P=new Float32Array(n*3),I=new Float32Array(n),C=new Float32Array(n*3);
 for(let i=0;i<n;i++){const a=q[i*4]/65535*360*R,d=(q[i*4+1]/65535*180-90)*R,m=q[i*4+2]/65535*10-2,bv=q[i*4+3]/65535*3-.5;P.set([Math.cos(d)*Math.cos(a),Math.cos(d)*Math.sin(a),Math.sin(d)],i*3);I[i]=m;
  const k=Math.max(0,Math.min(1,(bv+.3)/1.9)),c=k<.4?[.70+.75*k,.80+.50*k,1]:[1,1-.40*(k-.4),1-.85*(k-.4)];C.set(c,i*3)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('mag',new THREE.BufferAttribute(I,1));g.setAttribute('col',new THREE.BufferAttribute(C,3));
 const stars=new THREE.Points(g,new THREE.ShaderMaterial({...o,vertexShader:HEAD+`attribute float mag;attribute vec3 col;varying vec3 vc;varying float vr;
void main(){vec3 d=eq*position;float k=night*(d.y>0.?1.:0.);if(k>.01)k*=clear_(d);if(k<.004){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=0.;return;}
 float fl=pow(10.,-.4*(mag-1.)*.80);                         // how bright, a little gentler than the truth so faint ones show
 float air_=1./max(d.y+.05,.08);float h=h2(position.xy*9173.+position.z*311.);float sc=clamp(.018*air_,.012,.20);  // the air makes low stars shimmer, high ones stand still
 float tw=1.+sc*(sin(t*(5.+h*6.)+h*90.)*.6+sin(t*(11.+h*9.)+h*33.)*.4);
 vec3 red=mix(vec3(1.),vec3(1.,.80,.58),clamp((air_-3.)*.09,0.,.8));
 float gl=max(0.,dot(d,moonD));k*=1.-moonK*(.35+.60*smoothstep(.80,1.,gl));
 float s=clamp(1.15+1.15*sqrt(fl),1.15,4.2);vr=s;vc=col*red*k*tw*min(fl,3.2)*exq/(s*s)*3.6;
 gl_Position=projectionMatrix*viewMatrix*vec4(eye+d*far,1.);gl_PointSize=s*pr*1.5;}`,
 fragmentShader:`varying vec3 vc;varying float vr;void main(){float r=length(gl_PointCoord-.5)*2.;float a=exp(-r*r*5.5)*(1.-smoothstep(.8,1.,r));if(a<.004)discard;gl_FragColor=vec4(vc*a*2.2,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));
 // the Milky Way, and the faint light of all the stars too small to see
 const dome=new THREE.Mesh(new THREE.SphereGeometry(1,96,64,0,Math.PI*2,0,Math.PI*.5),new THREE.ShaderMaterial({...o,uniforms:{...u,mw:{value:mw}},side:THREE.DoubleSide,vertexShader:HEAD+`varying vec3 vd;varying float vk;void main(){vec3 d=normalize(position);float w=d.y<.015?1.:cloudAt(eye.xz+d.xz/max(d.y,.05)*420.)*smoothstep(.07,.25,d.y);float gl=max(0.,dot(d,moonD));vk=night*(1.-w)*smoothstep(.06,.55,d.y)*(1.-moonK*(.72+.28*smoothstep(.6,1.,gl)));vd=d;gl_Position=projectionMatrix*viewMatrix*vec4(eye+d*far,1.);}`,
 fragmentShader:`precision highp float;uniform sampler2D mw;uniform mat3 eq;uniform float exq;varying vec3 vd;varying float vk;void main(){if(vk<.004)discard;vec3 q=normalize(vd)*eq;float a=atan(q.y,q.x)/6.2831853;vec2 v=vec2(a<0.?a+1.:a,asin(clamp(q.z,-1.,1.))/3.1415927+.5);vec3 c=textureGrad(mw,v,vec2(.0006,0.),vec2(0.,.0012)).rgb;vec2 w=v*vec2(4096.,2048.);vec2 i=floor(w*.55),f=fract(w*.55);float gr=fract(sin(dot(i,vec2(12.99,78.23)))*43758.5);gr=smoothstep(.55,1.,gr)*smoothstep(.75,.1,length(f-.5)*1.6);gl_FragColor=vec4(pow(c,vec3(2.5))*(.62+1.5*gr)*vk*exq*.34,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));
 // the moon: its real face, lit from the side the sun is on
 const moon=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({...o,uniforms:{...u,mn:{value:mn}},vertexShader:HEAD+`uniform vec3 lit;varying vec2 v;varying vec3 tint,dd;void main(){v=uv*2.-1.;vec3 x=normalize(cross(vec3(0.,1.,0.),moonD)),y=cross(moonD,x);tint=mix(vec3(1.,.72,.44),vec3(1.,.97,.91),smoothstep(.10,.50,moonD.y));dd=moonD+(-x*v.x+y*v.y)*.0112;gl_Position=projectionMatrix*viewMatrix*vec4(eye+dd*far,1.);}`,
 fragmentShader:HEAD+`uniform sampler2D mn;uniform vec3 lit;uniform float up;varying vec2 v;varying vec3 tint,dd;void main(){float r=length(v);if(r>1.)discard;float k=night*clear_(normalize(dd));if(k<.004)discard;vec3 n=vec3(v,sqrt(max(0.,1.-r*r)));float c=cos(up),s=sin(up);vec2 q=mat2(c,-s,s,c)*v;float a=texture2D(mn,q*.497+.5).r;a=pow(a,3.1);float l=dot(n,lit);float d=smoothstep(-.02,.16,l)*pow(max(l,.0)+.02,.35);vec3 o=tint*a*(d*1.35)+vec3(.55,.70,1.)*a*.022;gl_FragColor=vec4(o*k*exq*.27*(1.-smoothstep(1.-fwidth(r)*1.5,1.,r)),1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));
 const all=[dome,stars,moon];all.forEach((m,i)=>{m.frustumCulled=false;m.renderOrder=2+i;m.userData.sky=1;scene.add(m)});
 const A=new THREE.Vector3(),B=new THREE.Vector3(),Z=new THREE.Vector3();let last=-1;
 return{all,lit:()=>own.moonK.value,step(date,h,pr,show){const on=show&&U.night.value>.01;for(const m of all)m.visible=on;if(!on)return;own.pr.value=pr;const j=jd(date,h);
  if(Math.abs(j-last)>2e-5){last=j;const st=(280.46062+360.98564737*(j-2451545)+LON)*R,l=LAT*R; // star time overhead; then east, north and up of Nan turned to the way the picture faces
   const E=[-Math.sin(st),Math.cos(st),0],N=[-Math.sin(l)*Math.cos(st),-Math.sin(l)*Math.sin(st),Math.cos(l)],P=[Math.cos(l)*Math.cos(st),Math.cos(l)*Math.sin(st),Math.sin(l)],a=310*R; // picture's +Y looks to compass 310
   const X=[0,1,2].map(i=>E[i]*Math.cos(a)-N[i]*Math.sin(a)),F=[0,1,2].map(i=>E[i]*Math.sin(a)+N[i]*Math.cos(a));own.eq.value.set(X[0],X[1],X[2],P[0],P[1],P[2],-F[0],-F[1],-F[2]);
   const f=phaseAt(j);own.moonK.value=f.lit;own.ph=f.e}
  const m=U.moonD.value;if(m.y<.02){moon.visible=false}// which way the sun lies, seen on the moon's face
  A.set(0,1,0).cross(m).normalize();B.copy(m).cross(A);const s=U.sunD.value;let x=-s.dot(A),y=s.dot(B);const q=Math.hypot(x,y)||1;x/=q;y/=q;if(own.ph<180===x>0&&0)x=-x;const e=own.ph*R;own.lit.value.set(x*Math.abs(Math.sin(e)),y*Math.abs(Math.sin(e)),-Math.cos(e)).normalize();own.up.value=.35}}};
