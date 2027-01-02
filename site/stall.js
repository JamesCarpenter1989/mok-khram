// The coffee stall he builds under the tree. It follows the project of kind "stall" in his story: marked out, frame and counter, roof and shelf, open.
// Each stage is one file with its shape and the light measured at every point of it, in the same layers as the village picture (sky, sun by the hour,
// lamps), so sun, cloud and evening fall on it exactly as on the ground beside it. Made by source/work_stall/prep.py and bake.py.
import*as THREE from'three';
import{BLOCK}from'./animals.js?v=1798914865';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),HRS=[7,7.7,8.4,9.1,9.8,10.5,11.2,11.9,12.6,13.3,14,14.7,15.4,16.1,16.8,17.5],IND=[0,2,4,6,8,10,12,15];
// nothing before the work has begun; a story that drops the plan leaves the ground as it was
export const stageOf=s=>{const P=(s?.projects||[]).filter(q=>q.kind==='stall');if(P.some(q=>q.stage==='done'))return 4;const n=Math.max(0,...P.filter(q=>q.stage==='doing').map(q=>+q.progress||0));return n>=60?3:n>=30?2:n>=5?1:0};
// where the dogs may not walk (x, z, radius)
const SOLID=[[[3.2,.1,.5],[3.4,.45,.6],[3.6,.9,.5]],[[4.3,.9,.75],[5.1,1.35,.8],[5.9,1.85,.75]]],SEATS=[[3.18,1.78,.45],[2.27,1.98,.45],[2.77,2.43,.42],[5.38,3.32,.35]];
const PICS={wood:['wood.webp','wood_n.webp'],wood2:['wood2.webp','wood2_n.webp'],band:['band.webp'],sign_cream:['sign_cream.webp'],menu2:['menu2.webp'],p_slow:['p_slow.webp'],bag:['bag.webp']};
export class Stall{
 constructor(scene,o){Object.assign(this,o);this.scene=scene;this.g=new THREE.Group();this.g.visible=false;scene.add(this.g);this.stage=0;this.shS=new THREE.Scene();this.shC=new THREE.OrthographicCamera(-1,1,1,-1,.1,20);this.rt=null;this.last=V(9,9,9);this.solid=[];
  const v4=()=>({value:new THREE.Vector4()});this.u={w0:v4(),w1:v4(),w2:v4(),w3:v4(),b0:v4(),b1:v4(),cloud:{value:1},on:{value:0},lampK:{value:0}}}
 // when it may change: never while you are looking at it
 want(){const t=globalThis.STALL??stageOf(globalThis.T?.life?.s);if(t===this.stage||this.busy||performance.now()<(this.again||0))return;if(!t){if(!this.seen()){this.g.visible=false;this.stage=0;this.U.stOn.value=0;this.block(0)}return}
  this.busy=1;this.load(t).then(q=>{this.next=q},e=>{console.warn('stall',e);this.busy=0;this.again=performance.now()+3e4})}
 seen(){return this.stage>0&&this.looking}
 tex(n,data){return this.pics[n]??=(async()=>{const t=await new THREE.TextureLoader().loadAsync('assets/stall/'+n);t.colorSpace=data?THREE.NoColorSpace:THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.flipY=true;t.anisotropy=8;return t})().catch(e=>{delete this.pics[n];throw e})}
 pics={};
 async load(t){const{GLTFLoader}=await import('./lib/GLTFLoader.js');const[bare,gl,gi,gt]=await Promise.all([this.bare(),new GLTFLoader().loadAsync(`assets/stall/s${t}.glb`),fetch('assets/stall/ground.json').then(q=>{if(!q.ok)throw Error('ground');return q.json()}),new THREE.TextureLoader().loadAsync(`assets/stall/ground${t}.png`)]);
  gt.flipY=false;gt.colorSpace=THREE.NoColorSpace;gt.generateMipmaps=false;gt.minFilter=THREE.LinearFilter;const g=new THREE.Group(),sh=new THREE.Group(),O=gi.org;
  for(const m of gl.scene.children.slice()){const p=PICS[m.name],[a,b]=p?await Promise.all(p.map((n,i)=>this.tex(n,i))):[];m.material=this.mat(m.name,a,b);m.frustumCulled=true;m.castShadow=m.receiveShadow=false;if(m.name==='glass')m.renderOrder=5;g.add(m);if(m.name!=='glass'){const c=new THREE.Mesh(m.geometry,this.dMat);c.scale.copy(m.scale);c.frustumCulled=false;sh.add(c)}}
  for(const q of[g,sh]){q.position.set(O[0],O[2],-O[1]);q.updateMatrixWorld(true)}const ball=new THREE.Box3().setFromObject(g).getBoundingSphere(new THREE.Sphere());return{t,g,sh,gt,gi,ball,bare}}
 swap({t,g,sh,gt,gi,ball,bare}){const U=this.U;this.bareNow=bare;this.layAll(this.village());for(const q of[this.now,this.nowS])q&&(q.traverse(o=>{if(o.isMesh){o.geometry.dispose();if(o.material!==this.dMat)o.material.dispose()}}),q.removeFromParent());this.now=g;this.nowS=sh;this.g.add(g);this.shS.add(sh);U.gB.value.dispose?.();U.gB.value=gt;U.gBr.value.set(gi.x0-gi.d/2,gi.y0-gi.d/2,1/(gi.nx*gi.d),1/(gi.ny*gi.d));U.gBh.value.set(gi.h0,gi.h1);this.ball=ball;this.stage=t;this.last.set(9,9,9);this.rt??=new THREE.WebGLRenderTarget(2048,2048,{minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});U.sB.value=this.rt.texture;this.block(t);this.busy=0}
 block(t){for(const q of this.solid){const i=BLOCK.indexOf(q);if(i>=0)BLOCK.splice(i,1)}this.solid=(t===0?[]:t===1?SOLID[0]:t<4?SOLID[1]:[...SOLID[1],...SEATS]).map(q=>[...q]);BLOCK.push(...this.solid);for(const b of this.beasts?.()||[])for(const[x,z,r]of this.solid){const d=Math.hypot(b.x-x,b.z-z);if(d<r+.2){const k=(r+.25)/(d||1),dx=d?b.x-x:1;b.x=x+dx*k;b.z=z+(b.z-z)*k;b.mode='look';b.t=1}}} // whoever stood there steps aside
 mat(kind,map,nrm){const U=this.U,pic=!!map,glass=kind==='glass';return new THREE.ShaderMaterial({name:kind,side:THREE.DoubleSide,transparent:glass,depthWrite:!glass,defines:{...(pic?{PIC:''}:{}),...(nrm?{NRM:''}:{}),...(glass?{GLASS:''}:{})},
  uniforms:{...this.u,map:{value:map||null},nrm:{value:nrm||null},skyC:U.skyC,sunC:U.sunC,keyD:U.keyD,fog:U.fog,fade:U.fade,sB:U.sB,svB:U.svB,stL:U.stL},
  vertexShader:`attribute vec4 _tint,_l0,_l1,_l2,_l3,_l4,_l5,_l6,_l7;uniform vec4 w0,w1,w2,w3,b0,b1;varying vec3 vT,vS,vP,vN,vM;varying vec4 vL;varying vec2 vU;varying float vG;
void main(){vT=_tint.rgb*_tint.rgb*2.5;vS=_l0.rgb*_l0.rgb*1.5;vL=vec4(_l0.a*_l0.a*.5,_l7.x*_l7.x*2.,(dot(_l1*_l1,w0)+dot(_l2*_l2,w1)+dot(_l3*_l3,w2)+dot(_l4*_l4,w3))*1.5,dot(_l5*_l5,b0)+dot(_l6*_l6,b1));vM=vec3(_l7.y,_l7.z,0.);vG=_l7.w;
#ifdef PIC
vU=uv;
#else
vU=vec2(0.);
#endif
vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`#include <packing>
uniform sampler2D map,nrm,sB;uniform mat4 svB;uniform vec3 skyC,sunC,keyD,stL;uniform vec4 fog;uniform float fade,cloud,on,lampK;varying vec3 vT,vS,vP,vN,vM;varying vec4 vL;varying vec2 vU;varying float vG;
float shB(vec3 w){vec3 p=(svB*vec4(w,1.)).xyz*.5+.5;if(any(lessThan(p.xy,vec2(.005)))||any(greaterThan(p.xy,vec2(.995))))return 1.;float s=0.;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)s+=step(p.z-.0010,unpackRGBAToDepth(texture2D(sB,p.xy+vec2(float(i),float(j))*.0006)));return s/9.;}
void main(){vec3 e=normalize(cameraPosition-vP),g=normalize(vN)*(gl_FrontFacing?1.:-1.),n=g,al=vT;
#ifdef PIC
 al*=texture2D(map,vU).rgb;
#endif
#ifdef NRM
 {vec3 q=texture2D(nrm,vU).xyz*2.-1.,a=dFdx(vP),b=dFdy(vP),c1=cross(b,g),c2=cross(g,a);vec2 s=dFdx(vU),t=dFdy(vU);vec3 T=c1*s.x+c2*t.x,B=c1*s.y+c2*t.y;float k=max(dot(T,T),dot(B,B));if(k>0.)n=normalize(g*q.z+(T*q.x+B*q.y)*inversesqrt(k)*.8);}
#endif
 float rough=max(vM.x,.06),metal=vM.y,sh=shB(vP+g*.016),rel=clamp(dot(n,keyD)/max(dot(g,keyD),.2),0.,1.6),open=clamp(dot(vS,vec3(.33))*1.25,0.,1.);
 vec3 sun=sunC*cloud,dir=sun*vL.z*sh,lit=skyC*vS*(.82+.18*clamp(1.+dot(n-g,vec3(0.,1.4,0.)),0.,1.6))+dir*rel+sun*vL.w+vec3(1.,.86,.68)*lampK*vL.x+stL*vL.y,c=al*(1.-metal)*lit;
 // what shiny things mirror: sky above, sunlit earth below, both only as far as the place is open
 vec3 r=reflect(-e,n),f0=mix(vec3(.04),al,metal),F=f0+(max(vec3(1.-rough),f0)-f0)*pow(1.-max(dot(n,e),0.),5.);vec3 env=mix(vec3(.34,.20,.12)*(skyC*.6+sun*.25),skyC,smoothstep(-.25,.45,r.y))*mix(open,1.,.10)+stL*vL.y*.3+vec3(1.,.86,.68)*lampK*vL.x;
 c+=F*env*mix(1.,.45,rough);{vec3 h=normalize(e+keyD);float a=rough*rough+.004,d=max(dot(n,h),0.),q=d*d*(a*a-1.)+1.;c+=F*dir*min(a*a/(3.14159*q*q)*.25,6.);}
 float glow=vG;c+=vT*glow*mix(.55,3.2,on)*(glow>.5?1.:on);
 float D=length(cameraPosition-vP);c=mix(c,fog.rgb,1.-exp(-D*fog.w*(1.+fog.w*42.)));gl_FragColor=vec4(c*fade,1.);
#ifdef GLASS
 float f=pow(1.-abs(dot(n,e)),3.);gl_FragColor=vec4((env*.9+dir*.15)*fade,.10+.55*f);
#endif
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`})}
 // the loose logs that lay there are cleared away: small pictures of the bare ground laid over the village picture and its layers, once
 async bare(){return this.cl??=(async()=>{const D='assets/stall/clear/',at=await(await fetch(D+'at.json')).json(),pic=async(n,x)=>{const q=await fetch(D+n+x);if(!q.ok)throw Error(n);return createImageBitmap(await q.blob(),{imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'})},I={};await Promise.all(Object.keys(at).map(async n=>{I[n]=await pic(n,/^(depth|neard)$/.test(n)?'.png':'.webp')}));return{at,I}})().catch(e=>{this.cl=null;throw e})}
 lay(n,t,full){const c=this.bareNow;if(!c||!t||!c.I[n]||t.laid)return;t.laid=1;const[x,y,w,h]=c.at[n],W=t.image.width,H=t.image.height,k=full/W,w1=Math.round(w/k),h1=Math.round(h/k),X=Math.round(x/k),Y=H-Math.round(y/k)-h1;let q;
  if(t.isRenderTargetTexture||t.rg){const v=document.createElement('canvas');v.width=w1;v.height=h1;const g=v.getContext('2d',{willReadFrequently:true});g.imageSmoothingEnabled=false;g.drawImage(c.I[n],0,0,w1,h1);const d=g.getImageData(0,0,w1,h1).data,o=new Uint8Array(w1*h1*2);for(let i=0;i<w1*h1;i++){o[i*2]=d[i*4];o[i*2+1]=(d[i*4+1]&254)|(d[i*4+2]>200?1:0)}q=new THREE.DataTexture(o,w1,h1,THREE.RGFormat);t.unpackAlignment=1}
  else{let i=c.I[n];if(k!==1){const v=document.createElement('canvas');v.width=w1;v.height=h1;v.getContext('2d').drawImage(i,0,0,w1,h1);i=v}q=new THREE.Texture(i)}
  this.r.copyTextureToTexture(q,t,null,new THREE.Vector2(X,Y));q.dispose()}
 layAll(v){if(!v||!this.bareNow)return;const b=v.tiles[1];this.lay('sky',b.sky,v.full.sky);this.lay('depth',b.depth,v.full.sky);this.lay('lamp',v.lamp,v.full.lamp);v.suns.forEach((t,i)=>this.lay('sun'+i,t,v.full.sun))}
 // k: which hours the sun layers stand at now, from world.js
 step(dt,E,vill,cloud,cam,snap){this.t0=(this.t0||0)-dt;if(cam){const d=this.ball&&this.ball.center.clone().sub(cam.position).normalize(),f=cam.getWorldDirection(V());this.looking=vill&&!document.hidden&&(d?d.dot(f)>Math.cos((cam.fov*.5*Math.max(1,cam.aspect)+18)*Math.PI/180):false)}
  if(this.t0<0||snap){this.t0=.5;this.want()}if(this.next&&(!this.seen()||snap)){const q=this.next;this.next=null;this.swap(q)}
  const on=this.stage>0&&vill,U=this.U;this.g.visible=on;U.stOn.value=on?1:0;if(!on)return;const u=this.u,W=[u.w0,u.w1,u.w2,u.w3],A=new Array(16).fill(0);for(const[q,w]of E.wgt)A[q]+=w;W.forEach((q,i)=>q.value.set(...A.slice(i*4,i*4+4)));
  const h=cl(E.hr,7,17.5);let i=0;while(i<6&&h>=HRS[IND[i+1]])i++;const a=HRS[IND[i]],f=cl((h-a)/(HRS[IND[i+1]]-a)),B=new Array(8).fill(0);B[i]=1-f;B[i+1]=f;u.b0.value.set(...B.slice(0,4));u.b1.value.set(...B.slice(4));
  u.cloud.value=cloud;u.lampK.value=E.lampv;const n=this.stage===4?1-cl((E.day-.02)/.75):0,late=E.h>22.6||E.h<4.8?.0:1,to=n*late;this.k=snap||this.k===undefined?to:this.k+(to-this.k)*Math.min(1,dt*.8);u.on.value=this.k;U.stL.value.set(1,.62,.30).multiplyScalar(this.stage===4?.35*E.day+this.glow*this.k:0)}
 glow=.30;
 shadow(r){if(!this.g.visible)return;const L=this.U.keyD.value;if(L.distanceTo(this.last)<.003)return;this.last.copy(L);const c=this.shC,b=this.ball,w=b.radius;c.left=c.bottom=-w;c.right=c.top=w;c.near=.1;c.far=2*w+.4;c.position.copy(b.center).addScaledVector(L,w+.2);c.up.set(0,1,0);c.lookAt(b.center);c.updateProjectionMatrix();c.updateMatrixWorld();c.matrixWorldInverse.copy(c.matrixWorld).invert();this.U.svB.value.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse);
  const as=r.shadowMap.autoUpdate,tm=r.toneMapping;r.shadowMap.autoUpdate=false;r.toneMapping=THREE.NoToneMapping;r.setRenderTarget(this.rt);r.setClearColor(0xffffff,1);r.clear();r.render(this.shS,c);r.setRenderTarget(null);r.toneMapping=tm;r.shadowMap.autoUpdate=as}
}
