// Showers over the village: falling drops at real distances, wet ground with puddles, drips off the eaves, and the sound of it.
import * as THREE from 'three';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const HASH='float rh(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}\n';
export class Rain{
 constructor(scene,U){this.a=0;this.wet=0;this.to=0;this.U=U;U.wet={value:0};U.rain={value:0};
  // sheets of rain, each hung at its own distance; the scene's own depth hides what is behind a post or under a roof
  const g=new THREE.PlaneGeometry(1,1);this.sheets=[1.5,2.6,4.4,7.5,13].map((d,i)=>{const m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{T:{value:0},a:{value:0},d:{value:d},yaw:{value:0},w:{value:1},z:{value:1},c:{value:new THREE.Color()},s:{value:new THREE.Vector2()},seed:{value:i*17.3}},
   vertexShader:'varying vec2 q;uniform vec2 s;void main(){q=position.xy*s;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:'precision highp float;varying vec2 q;uniform float T,a,d,yaw,w,z,seed;uniform vec3 c;\n'+HASH+`float lay(vec2 p,float cw,float len,float sp,float s){p.x/=cw;float i=floor(p.x);float r=rh(vec2(i,s));float y=p.y/len+T*sp*(.85+.3*r)/len+r*37.;float j=floor(y),f=fract(y);float k=rh(vec2(i+j*7.31,j+s));if(k>a*.50)return 0.;float x=(fract(p.x)-.25-.5*rh(vec2(j,i+s)))*cw;float th=(.0008+.00036*d)*z;return exp(-x*x/(th*th))*smoothstep(0.,.25,f)*smoothstep(1.,.55,f)*(.5+.5*rh(vec2(j+3.,i)));}
void main(){vec2 p=q;p.x-=yaw*d;p.x+=p.y*.07*w;float v=lay(p,.045+.014*d,(.15+.026*d)*(.45+.55*z),7.6,seed)+lay(p+vec2(.37,1.9),.039+.013*d,(.12+.022*d)*(.45+.55*z),8.4,seed+5.);if(v<.004)discard;gl_FragColor=vec4(c,min(1.,v)*(.15+.030*min(d,5.))*mix(clamp((d-1.5)*.35,.0,.75),1.,smoothstep(.45,1.,z)));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));m.frustumCulled=false;m.renderOrder=6;m.visible=false;scene.add(m);return m});
  // water running off the roof edges: [from, to, drop height]
  this.eaves=[[-5.32,2.22,.88,-5.32,2.22,-4.6,2.45],[-11.5,1.86,7.32,-5.95,1.86,7.32,2.4],[-11.15,1.75,-.25,-7.5,1.75,-.25,2.2]].map(([x,y,z,X,Y,Z,h],i)=>{const L=Math.hypot(X-x,Z-z),b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.BufferAttribute(new Float32Array([x,y,z,X,Y,Z,x,y-h,z,X,Y-h,Z]),3));b.setAttribute('uv',new THREE.BufferAttribute(new Float32Array([0,0,L,0,0,-h,L,-h]),2));b.setIndex([0,2,1,1,2,3]);
   const m=new THREE.Mesh(b,new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,uniforms:{T:{value:0},a:{value:0},c:{value:new THREE.Color()},seed:{value:i*9.7}},vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'precision highp float;varying vec2 q;uniform float T,a,seed;uniform vec3 c;\n'+HASH+`void main(){float cw=.076,i=floor(q.x/cw),r=rh(vec2(i,seed));float per=mix(1.6,.30,a)*(.7+.9*r),t=T/per+r*50.,j=floor(t),f=fract(t)*per;float y=-4.9*f*f,ln=.012+f*.16;float on=step(rh(vec2(i+j*3.7,seed+j)),.25+.75*a);float x=(q.x/cw-i-.5-.16*(rh(vec2(j,i))-.5))*cw;float dy=(q.y-y);float v=on*exp(-x*x/(.0036*.0036))*smoothstep(ln,ln*.5,abs(dy));if(v<.01)discard;gl_FragColor=vec4(c*1.25,v*.6);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));m.frustumCulled=false;m.renderOrder=6;m.visible=false;scene.add(m);return m});this.e=new THREE.Euler(0,0,0,'YXZ')}
 // the pre-rendered ground: darker when wet, sky in the puddles, rings where drops land. Dry under the roofs
 static ground(fs){const a='vec3 c=base*(skyC*amb';if(!fs.includes(a)||!fs.includes('void main(){')){console.warn('rain: yard shader changed, the ground stays dry');return fs}
  // a taller, squeezed picture with coarser distances far away: compare points further apart, at their true angles
  const wide=fs.includes('latSpan('),nk=wide?'(D<25.?8.:24.)':'3.',de=wide?`px.y*${nk}*latSpan(uv.y)`:'px.y*3.*(ang.w-ang.z)',level=wide?'float th=D<11.?D*.002+.006:D*.010+.02;fl*=1.-smoothstep(th,th*2.2,max(abs(D2+D3-2.*D),abs(D4+D5-2.*D)));':''; // a heap of cherries is not a puddle
  return fs.replace('void main(){',`uniform float wet,rain;
float roofed(vec3 P,vec4 r,float top){vec2 a=smoothstep(r.xy-.10,r.xy+.10,P.xz)*(1.-smoothstep(r.zw-.10,r.zw+.10,P.xz));return a.x*a.y*step(P.y,top);}
float drop(vec2 p,float s){vec2 i=floor(p),f=fract(p)-.5;float r=h2(i+s),q=fract(t*(1.1+r*.7)+r*9.);vec2 o=(vec2(h2(i+floor(t*(1.1+r*.7)+r*9.)+s),h2(i+s+3.7))-.5)*.5;float l=length(f-o);return (smoothstep(.05,.0,abs(l-q*.42))*(1.-q)+smoothstep(.07,.0,l)*step(q,.16)*1.6)*step(r,.25+rain*.6);}
void main(){`).replace(a,`vec3 wr=vec3(0.);if(wet>.004&&indoor<.5&&D<90.){float fl=0.;{vec2 u2=uv+vec2(0.,px.y*${nk}),u3=uv-vec2(0.,px.y*${nk});float D2=distAt(u2),D3=distAt(u3),e0=asin(clamp(d.y,-1.,1.)),de=${de};vec2 a2=D2*vec2(cos(e0+de),sin(e0+de)),a3=D3*vec2(cos(e0-de),sin(e0-de)),v2=a2-a3;fl=smoothstep(.50,.22,abs(v2.y)/max(abs(v2.x),1e-5))*step(d.y,.0)*step(abs(v2.x),D*.40+.25)*step(abs(D2+D3-2.*D),D*.035+.02)*(1.-L);float D4=distAt(uv+vec2(px.x*4.,0.)),D5=distAt(uv-vec2(px.x*4.,0.));fl*=step(abs(D4-D),D*.05+.02)*step(abs(D5-D),D*.05+.02);${level}}float open=1.-max(roofed(P,vec4(-5.3,-5.6,5.1,.92),5.),max(roofed(P,vec4(-11.6,7.3,-5.9,12.2),2.4),roofed(P,vec4(-11.1,-4.4,-7.5,-.2),2.)));fl*=smoothstep(.55,.25,P.y);float w=wet*open;
 base*=mix(1.,mix(.88,.66,fl),w);if(D<60.&&fl>.01){float pd=smoothstep(.60,.74,n2(P.xz*.62+3.)*.75+n2(P.xz*2.3)*.25+wet*.10)*fl*w;float ci=max(-d.y,.02),F=.03+.97*pow(1.-ci,5.);float rg=0.;if(rain>.02&&D<15.)rg=(drop(P.xz*4.2,1.)+drop(P.xz*6.7+.5,7.))*fl*open*smoothstep(15.,5.,D);
  float gl=n2(P.xz*vec2(38.,38.))*.5+n2(P.xz*vec2(90.,90.))*.5;vec3 sk=mix(hor,zen,clamp(ci*1.6,0.,1.));wr=sk*(F*(w*fl*(.10+.34*gl*gl)*smoothstep(45.,12.,D)+pd*.62)+pd*.035+rg*(.022+.075*pd)*min(1.,rain*1.6));base*=1.-pd*.38;}}
 ${a}`).replace(/if\(lampC>\.001\)|if\(e\.z>\.001\)/,s=>'c+=wr;'+s)}
 snap(){this.a=this.to;this.wet=this.to>.05?1:0}
 // E: the light of the moment; called last, once the camera is in place
 step(dt,T,E,cam){const to=this.to;this.a+=cl(to-this.a,-dt/14,dt/9);this.wet=cl(this.wet+(this.a>.12?dt*this.a/26:-dt/240));const U=this.U,out=!E.inside;U.wet.value=this.wet;U.rain.value=this.a;const s=E.sk||[0,0,0],lamp=(E.lampv||0)*.035,on=out&&this.a>.01;this.e.setFromQuaternion(cam.quaternion);
  const tn=Math.tan(cam.fov*Math.PI/360),L=[s[0]*.95+lamp+.004,s[1]*.97+lamp*.75+.0045,s[2]*.98+lamp*.45+.006];
  for(const m of this.sheets){m.visible=on;if(!on)continue;const u=m.material.uniforms,d=u.d.value,h=2*d*tn*1.02;m.quaternion.copy(cam.quaternion);m.position.set(0,0,-d).applyQuaternion(cam.quaternion).add(cam.position);m.scale.set(h*cam.aspect,h,1);u.s.value.set(h*cam.aspect,h);u.T.value=T%1000;u.z.value=cl(tn/.445,.3,1);u.a.value=this.a;u.yaw.value=this.e.y;u.w.value=U.wind?.value||1;u.c.value.setRGB(...L)}
  const run=cl(this.wet*1.2-.2)*(.25+.75*this.a);for(const m of this.eaves){m.visible=out&&run>.02;if(!m.visible)continue;const u=m.material.uniforms;u.T.value=T%1000;u.a.value=run;u.c.value.setRGB(...L)}}
}
// hiss of rain outside, a drumming tin roof when you are in his room, single drips after it stops, far thunder in a heavy one
export class RainSound{
 constructor(ac,out){this.ac=ac;const n=ac.createBuffer(2,ac.sampleRate*3,ac.sampleRate);for(let c=0;c<2;c++){const d=n.getChannelData(c);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1}
  const mk=(type,f,q)=>{const s=ac.createBufferSource(),b=ac.createBiquadFilter(),g=ac.createGain();s.buffer=n;s.loop=true;b.type=type;b.frequency.value=f;b.Q.value=q;g.gain.value=0;s.connect(b).connect(g).connect(out);s.start(0,Math.random()*2);return[b,g]};[this.hf,this.hi]=mk('highpass',2400,.3);[,this.mid]=mk('bandpass',900,.45);[,this.low]=mk('lowpass',240,.4);this.out=out;
  const p=this.pt=ac.createBuffer(1,ac.sampleRate*.06|0,ac.sampleRate),e=p.getChannelData(0);for(let i=0;i<e.length;i++)e[i]=(Math.random()*2-1)*Math.exp(-i/ac.sampleRate*150);this.t=0;this.th=40}
 tick(v,f){const ac=this.ac,s=ac.createBufferSource(),b=ac.createBiquadFilter(),g=ac.createGain(),p=ac.createStereoPanner();s.buffer=this.pt;s.playbackRate.value=.6+Math.random()*.9;b.type='bandpass';b.frequency.value=f*(.7+Math.random()*.8);b.Q.value=3;g.gain.value=v;p.pan.value=Math.random()*1.4-.7;s.connect(b).connect(g).connect(p).connect(this.out);s.start()}
 thunder(v){const ac=this.ac,t=ac.currentTime,n=ac.createBuffer(1,ac.sampleRate*6,ac.sampleRate),d=n.getChannelData(0);let b=0;for(let i=0;i<d.length;i++){const x=i/ac.sampleRate;b=.995*b+.005*(Math.random()*2-1);d[i]=b*14*Math.min(1,x*1.6)*Math.exp(-x*.75)*(.6+.4*Math.sin(x*5.1+Math.sin(x*2.3)*2))}const s=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain();s.buffer=n;f.type='lowpass';f.frequency.value=130;g.gain.value=v;s.connect(f).connect(g).connect(this.out);s.start(t)}
 step(dt,R,place){if(!R||this.ac.state!=='running')return;const T=this.ac.currentTime,a=R.a,inn=place==='room';this.hi.gain.setTargetAtTime(a*(inn?.004:.022),T,.8);this.mid.gain.setTargetAtTime(a*(inn?.030:.024),T,.8);this.low.gain.setTargetAtTime(a*(inn?.09:.04),T,.8);
  this.t-=dt;if(this.t<0&&R.wet>.15){this.t=a>.1?.02+Math.random()*(inn?.05:.12):.25+Math.random()*1.4;this.tick((inn?.05:.03)*(a>.1?.4+.6*a:.7),inn?900:1500)}this.th-=dt;if(this.th<0){this.th=60+Math.random()*150;if(a>.75)this.thunder(inn?.25:.4)}}
}
