// The film finish: smooth edges, a soft lens, a gentle glow round bright things, fine grain, dust in the sunlight.
import * as THREE from 'three';
const VS='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Film{
 constructor(r,scene){this.r=r;this.k=1;const o={type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false};this.main=new THREE.WebGLRenderTarget(4,4,{type:THREE.HalfFloatType,samples:4,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter});this.a=new THREE.WebGLRenderTarget(4,4,o);this.b=new THREE.WebGLRenderTarget(4,4,o);this.c=new THREE.WebGLRenderTarget(4,4,o);this.d=new THREE.WebGLRenderTarget(4,4,o);
  this.e=new THREE.WebGLRenderTarget(4,4,o);this.f=new THREE.WebGLRenderTarget(4,4,o);
  this.cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);this.q=new THREE.Mesh(new THREE.PlaneGeometry(2,2));this.q.frustumCulled=false;this.sc=new THREE.Scene();this.sc.add(this.q);const M=(fs,U)=>new THREE.ShaderMaterial({uniforms:U,vertexShader:VS,fragmentShader:fs,depthTest:false,depthWrite:false});
  // blur, with very bright points held back so they do not flicker
  this.blur=M('precision highp float;varying vec2 u;uniform sampler2D t;uniform vec2 s;uniform float cap;vec3 g(vec2 p){vec3 c=min(texture2D(t,p).rgb,vec3(60.));return c/(1.+max(c.r,max(c.g,c.b))*cap);}void main(){vec3 c=g(u)*.2042;c+=(g(u+s*1.4)+g(u-s*1.4))*.3012;c+=(g(u+s*3.3)+g(u-s*3.3))*.0917;c+=(g(u+s*5.2)+g(u-s*5.2))*.005;gl_FragColor=vec4(c,1.);}',{t:{value:null},s:{value:new THREE.Vector2()},cap:{value:0}});
  // sun rays: the bright gaps in the leaves and under the eaves, drawn out away from the sun
  this.ray=M('precision highp float;varying vec2 u;uniform sampler2D t;uniform vec2 c;uniform float ex,asp;float g(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.y*17.17);}void main(){vec2 d=(c-u)*.62;float l=length(d*vec2(asp,1.));d*=min(1.,.42/max(l,.001))/22.;vec2 p=u+d*g(gl_FragCoord.xy);float w=1.;vec3 s=vec3(0.);for(int i=0;i<22;i++){vec2 e=step(vec2(0.),p)*step(p,vec2(1.));vec3 q=texture2D(t,p).rgb*ex;float b=dot(q,vec3(.3,.59,.11));s+=min(q,vec3(3.))*smoothstep(.55,1.5,b)*w*e.x*e.y;p+=d;w*=.955;}gl_FragColor=vec4(s/22.,1.);}',{t:{value:null},c:{value:new THREE.Vector2()},ex:{value:1},asp:{value:1}});this.rs=0;this.rc=new THREE.Color();this.sv=new THREE.Vector3();
  this.last=M(`precision highp float;varying vec2 u;uniform sampler2D t,n,w,ry;uniform vec2 px;uniform vec3 rc;uniform float k,T,ex,con,sat,bl;
float L(vec3 c){float l=dot(c,vec3(.3,.59,.11))*ex;return l/(l+.55);}
vec3 S(vec2 p){return texture2D(t,p).rgb;}
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.y*17.17);}
float gr(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){vec3 m=S(u);
 // smooth stair-steps along edges
 float a=L(S(u+px*vec2(-1.,-1.))),b=L(S(u+px*vec2(1.,-1.))),c=L(S(u+px*vec2(-1.,1.))),d=L(S(u+px)),e=L(m),lo=min(e,min(min(a,b),min(c,d))),hi=max(e,max(max(a,b),max(c,d)));vec3 o=m;
 if(hi-lo>.035){vec2 v=vec2(-((a+b)-(c+d)),(a+c)-(b+d));float q=max((a+b+c+d)*.03,.0078);v=clamp(v/(min(abs(v.x),abs(v.y))+q),-8.,8.)*px;vec3 A=.5*(S(u+v*(1./3.-.5))+S(u+v*(2./3.-.5))),B=A*.5+.25*(S(u-v*.5)+S(u+v*.5));float z=L(B);o=(z<lo||z>hi)?A:B;}
 // lens: a touch of softness everywhere, a little more where the contrast is hard
 vec3 s=(S(u+px*vec2(1.3,.4))+S(u+px*vec2(-.4,1.3))+S(u+px*vec2(-1.3,-.4))+S(u+px*vec2(.4,-1.3)))*.25;o=mix(o,s,k*.16*smoothstep(.06,.28,hi-lo));o=clamp(o+(m-s)*.24*(1.-.6*smoothstep(.10,.35,hi-lo)),min(o,s)*.75,max(o,s)*1.3);
 vec3 N=texture2D(n,u).rgb,W=texture2D(w,u).rgb;float wl=dot(W,vec3(.3,.59,.11));
 o=mix(o,N,.045*k*bl);o+=max(W-.55/ex,0.)*vec3(1.,.80,.62)*.06*k*bl;o=mix(o,W,.026*k*bl);if(rc.r>.0005)o+=texture2D(ry,u).rgb*rc/ex;
 // depth: shade falls away and sunlit things stand out, round a fixed middle
 {float y=max(dot(o,vec3(.2126,.7152,.0722)),1e-5);o=max(vec3(0.),y+(o-y)*sat)*clamp(pow(y*ex/.20,con-1.),.12,2.);}
 gl_FragColor=vec4(o,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 vec2 g=gl_FragCoord.xy;float f=floor(T*24.),l=dot(gl_FragColor.rgb,vec3(.3,.59,.11));vec2 j=vec2(h(vec2(f,1.7)),h(vec2(f,9.1)))*911.;
 float z=(gr(g/1.35+j)+.40*gr(g/2.8+j.yx)-.70)*1.5;vec3 zc=vec3(z)+(vec3(h(g+j),h(g+j+17.),h(g+j+31.))-.5)*.35;
 gl_FragColor.rgb+=zc*.040*k*(.35+.65*(1.-l))*smoothstep(-.02,.16,l);gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(.020,.020,.024)*min(1.,bl)+gl_FragColor.rgb*.978,k*.8);}`,{t:{value:null},n:{value:null},w:{value:null},ry:{value:null},rc:{value:new THREE.Vector3()},px:{value:new THREE.Vector2()},k:{value:1},con:{value:1},sat:{value:1},bl:{value:1},T:{value:0},ex:{value:1}});
  // dust and pollen drifting between you and him
  const n=70,p=new Float32Array(n*3),e=new Float32Array(n);for(let i=0;i<n;i++){p[i*3]=Math.random();p[i*3+1]=Math.random();p[i*3+2]=Math.random();e[i]=Math.random()}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('e',new THREE.BufferAttribute(e,1));this.dust=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:{T:{value:0},c:{value:new THREE.Color()},o:{value:new THREE.Vector3()},s:{value:1}},transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
   vertexShader:'attribute float e;uniform float T,s;uniform vec3 o;varying float a;void main(){vec3 p=position;p.x+=T*.010*(.6+e);p.y+=sin(T*.21+e*40.)*.025-T*.0016*(.5+e);p.z+=cos(T*.17+e*31.)*.02;p=(fract(p-o/vec3(7.,3.6,7.))-.5)*vec3(7.,3.6,7.)+o;vec4 m=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;float d=-m.z;a=smoothstep(.7,1.6,d)*(1.-smoothstep(2.8,3.6,d))*(.25+.75*pow(.5+.5*sin(T*(.5+e)+e*60.),3.));gl_PointSize=s*(1.2+2.2*e)*2.2/max(d,.6);}',
   fragmentShader:'uniform vec3 c;varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c*a*pow(max(0.,1.-r),1.6),1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'}));this.dust.frustumCulled=false;this.dust.renderOrder=5;this.dust.visible=false;scene.add(this.dust);this.v=new THREE.Vector2()}
 // where the sun stands in the picture, and how strong its rays are just now
 sunAt(d,cam,s,c){this.sv.copy(d).multiplyScalar(500).add(cam.position).project(cam);const v=cam.getWorldDirection(new THREE.Vector3()).dot(d),o=Math.max(Math.abs(this.sv.x),Math.abs(this.sv.y));this.rs=v>.15?s*Math.max(0,1-Math.max(0,o-1)/1.6):0;const m=Math.max(...c,1e-4);this.rc.setRGB(1,.35+.6*c[1]/m,.15+.6*c[2]/m)}
 pass(m,to){this.q.material=m;this.r.setRenderTarget(to);this.r.render(this.sc,this.cam)}
 render(scene,cam,T,light){const r=this.r,k=this.k;this.dust.visible=k>.01&&light>.01;if(this.dust.visible){const U=this.dust.material.uniforms;U.T.value=T;U.o.value.copy(cam.position);U.c.value.setRGB(1,.86,.66).multiplyScalar(light*.16*k);r.getDrawingBufferSize(this.v);U.s.value=this.v.y/420*(48/cam.fov)**.5}
    const s=r.getDrawingBufferSize(this.v);if(this.main.width!==s.x||this.main.height!==s.y){this.main.setSize(s.x,s.y);const f=(t,q)=>t.setSize(Math.max(2,s.x/q|0),Math.max(2,s.y/q|0));f(this.a,4);f(this.b,4);f(this.e,4);f(this.f,4);f(this.c,14);f(this.d,14)}
  const cc=r.autoClear;r.setRenderTarget(this.main);r.clear();r.render(scene,cam);const as=r.shadowMap.autoUpdate;r.shadowMap.autoUpdate=false;const B=this.blur.uniforms,go=(src,dst,x,y,cap)=>{B.t.value=src.texture;B.s.value.set(x/dst.width,y/dst.height);B.cap.value=cap;this.pass(this.blur,dst)};
  go(this.main,this.a,1,0,.02);go(this.a,this.b,0,1,0);go(this.b,this.c,1.6,0,0);go(this.c,this.d,0,1.6,0);go(this.d,this.c,2.6,0,0);go(this.c,this.d,0,2.6,0);
  const rs=this.rs*k;if(rs>.01){const R=this.ray.uniforms;R.t.value=this.a.texture;R.c.value.set(this.sv.x*.5+.5,this.sv.y*.5+.5);R.ex.value=r.toneMappingExposure;R.asp.value=s.x/s.y;this.pass(this.ray,this.e);B.cap.value=0;go(this.e,this.f,1,0,0);go(this.f,this.e,0,1,0)}
  const U=this.last.uniforms;U.ry.value=this.e.texture;U.rc.value.set(this.rc.r,this.rc.g,this.rc.b).multiplyScalar(rs>.01?rs*.85:0);U.t.value=this.main.texture;U.n.value=this.b.texture;U.w.value=this.d.texture;U.px.value.set(1/s.x,1/s.y);U.k.value=k;U.T.value=T;U.ex.value=r.toneMappingExposure;this.pass(this.last,null);r.shadowMap.autoUpdate=as;r.autoClear=cc}
}
