// Some afternoons he mends his motorbike instead of splitting wood: an old step-through on its stand, leg guard off, tools about.
// Uses the same seat, hands and glances as the cooking (cook.js). world.js calls go, step, shade and frame.
import * as THREE from 'three';
import {Body} from './body.js?v=1798880900';
import {Cook} from './cook.js?v=1798880900';
import * as Beasts from './animals.js?v=1798880900';
import {day,today} from './day.js?v=1798880900';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),Qn=()=>new THREE.Quaternion(),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mix=(a,b,t)=>a+(b-a)*t,rnd=(a,b)=>a+Math.random()*(b-a),mj=u=>{u=cl(u);return u*u*u*(10+u*(6*u-15))},sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},basis=(x,y,z)=>new THREE.Matrix4().makeBasis(x,y,z);
const L=self.FIXL||{}; // only ever set by the test page
export const FIX={p:L.p||[-8.7,1.5],yaw:L.yaw??-.25,coat:'camo',area:'village',view:'house'};
// the bike stands across in front of him, its left side towards him, a touch forward so the handlebar is clear of his face
const D=.56,SEAT=-.24,BIKE=L.bike||[.08,D];
const LOOSE={guard:[1.24,.70,.5],toolbox:[.76,-.20,1.75],tin:[.40,-.12,0],pan:[.16,D-.02,0],ragc:[1.04,.10,.5],ratchet:[1.04,.18,.3],sp0:[.92,.04,1.35],sp1:[.96,.05,1.4],sp2:[1.0,.06,1.3],sp3:[1.035,.07,1.5]};
const grip=(p,hd,pn,s,c=1,o=[.92,.026],pinch=0)=>{hd=hd.normalize();pn=pn.addScaledVector(hd,-pn.dot(hd)).normalize();return{p,ac:s==='Left'?V().crossVectors(pn,hd):V().crossVectors(hd,pn),pn,c,o,pinch}};
// the open ground left of the washing line. He walks in behind the bike, between it and the washing
export const way=(path,join,at,to)=>{const n=path.length,P=path,IN=[[-6.05,1.60],[-7.2,1.26],[-8.0,1.08]];
 if(at!=='fix'&&to!=='fix')return[P,join];const o=at==='fix'?to:at,i=P.findIndex(p=>p[0]===-5.05);
 if(o==='shop')return[[...IN.slice().reverse(),[-5.45,2.35],...P.slice(i+2)],{fix:-.5,shop:n-i+.5}];return[[...P.slice(0,i+1),...IN],{...join,fix:i+3.5}]};
{const P=Body.prototype,st=P.standPose,ge=P.gestures;P.standPose=function(t){return this.mode==='fix'&&this.fix?.ready?this.fix.pose(this,t):st.call(this,t)};P.gestures=function(dt,m){return ge.call(this,dt,m==='fix'?'rake':m)}} // talking, only the left hand moves
const REST={spanner:[-.205,.742,-.055],driver:[-.300,.747,-.050]}; // his tools lie on the saddle between jobs
export class Fix{
 constructor(scene,o){Object.assign(this,o);this.scene=scene;this.g=new THREE.Group();this.g.visible=false;scene.add(this.g);this.t=0;this.look=V(0,.35,.5);this.gaze=V(0,.35,.5);this.post={lean:.5,twist:0,side:0};this.h={Left:{w:0},Right:{w:0}};this.held={};this.items={};this.pt={};this.tool='spanner';this.has=null;this.snd=[];this.sw=0;this.toW=new THREE.Matrix4().makeRotationY(FIX.yaw).setPosition(FIX.p[0],o.H(...FIX.p),FIX.p[1])}
 at(l,y=0){const p=V(l[0],0,l[1]).applyMatrix4(this.toW);return V(p.x,this.H(p.x,p.z)+y,p.z)}
 async load(stool){const{GLTFLoader}=await import('./lib/GLTFLoader.js');const gl=(await new GLTFLoader().loadAsync('assets/bike.glb')).scene,O={};for(const o of gl.children.slice())O[o.name]=o;const mats=new Set();
  gl.traverse(o=>{if(!o.isMesh)return;o.castShadow=o.receiveShadow=true;const a=o.geometry.attributes._aov;if(a){const u=new Uint8Array(a.count);for(let i=0;i<a.count;i++)u[i]=Math.round(cl(a.getX(i))*255);o.geometry.setAttribute('aoV',new THREE.BufferAttribute(u,1,true));o.geometry.deleteAttribute('_aov')}mats.add(o.material)});
  for(const m of mats){m.defines={...m.defines,VAO:''};m.envMapIntensity=m.metalness>.5?1:.55;this.dusty(m)}
  const wrap=n=>{const q=this.items[n]=new THREE.Group();q.add(O[n]);this.g.add(q);return q};const bk=wrap('bike');bk.add(this.plate(mats));for(const n of[...Object.keys(LOOSE),'spanner','driver'])wrap(n);
  this.ownOf([...mats],this.light);if(stool){this.items.stool=stool.clone();this.items.stool.visible=true;this.g.add(this.items.stool)}
  this.home();this.g.traverse(o=>o.frustumCulled=false);this.ready=true}
 // a made-up number, from Nan
 plate(mats){const c=document.createElement('canvas');c.width=400;c.height=316;const x=c.getContext('2d');x.fillStyle='#d9d5c8';x.fillRect(0,0,400,316);x.strokeStyle='#22201d';x.lineWidth=7;x.strokeRect(11,11,378,294);x.fillStyle='#1c1a18';x.textAlign='center';for(const[s,t,y]of[[86,'ขลง',104],[46,'น่าน',168],[118,'482',284]]){x.font=`bold ${s}px sans-serif`;x.fillText(t,200,y)}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;const m=new THREE.MeshStandardMaterial({map:t,roughness:.6,name:'plate'});this.dusty(m);mats.add(m);const q=new THREE.Mesh(new THREE.PlaneGeometry(.194,.153),m);q.position.set(-.9265,.5203,0);q.rotation.order='ZYX';q.rotation.set(0,-Math.PI/2,-.30);q.receiveShadow=true;return q}
 // village dirt: thick low down and on anything facing up, thin and patchy elsewhere. Placed in metres on the bike itself
 dusty(m){const k={rubber:[.75,.30],grip:[.2,.1],glass:[.05,.05],lens:[.1,.1],oil:[0,0],rag:[.1,.1],paint:[.40,.11]}[m.name]||[.62,.16];m.onBeforeCompile=q=>{q.vertexShader='varying vec3 vD,vDn;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n{mat3 mr=mat3(modelMatrix);vec3 o=modelMatrix[3].xyz;vD=(modelMatrix*vec4(position,1.)).xyz;vDn=normalize(mr*normal);}');
   q.fragmentShader=`varying vec3 vD,vDn;
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float nz(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float dst(){vec3 p=vD+vec3(40.);float n=.5*nz(p*9.)+.3*nz(p*31.)+.2*nz(p*90.);float lo=smoothstep(.62,.02,vD.y-GY+.25*(n-.5));return clamp(${k[0].toFixed(2)}*lo*smoothstep(.22,.66,n+lo*.35)+${k[1].toFixed(2)}*(.4+.9*max(vDn.y,0.))*smoothstep(.3,.75,n),0.,.92);}\n`.replace('GY',`(${this.H(...FIX.p).toFixed(3)})`)+q.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nfloat du=dst();diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.225,.135,.072),du);').replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(min(1.,roughnessFactor*(.85+.5*nz(vD*23.+900.))),.95,du);').replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nmetalnessFactor*=1.-du;')};m.customProgramCacheKey=()=>'dust'+k}
 home(){const I=this.items,yaw=FIX.yaw,b=I.bike,F=this.at([BIKE[0]+.63,D]),R=this.at([BIKE[0]-.60,D]);b.position.copy(this.at(BIKE));b.position.y=(F.y+R.y)/2-.008;b.rotation.set(0,yaw,Math.atan2(F.y-R.y,1.23),'YXZ');
  for(const n in LOOSE){const[x,z,r]=LOOSE[n],o=I[n];o.position.copy(this.at([x,z],/^sp|ratchet/.test(n)?.016:.002));o.rotation.y=yaw+r}
  I.guard.rotation.set(0,yaw+LOOSE.guard[2],Math.PI/2-.06,'YXZ');I.guard.position.y+=.14;
  this.seatY=this.at([0,SEAT]).y;if(I.stool){I.stool.position.copy(this.at([0,SEAT]));I.stool.rotation.y=yaw+.05}
  b.updateMatrixWorld(true);this.S=b.localToWorld(V(.02,.05,-.05));this.R={};const at=p=>b.localToWorld(V(...p));
  this.R.spanner={p:at(REST.spanner),q:b.quaternion.clone().multiply(Qn().setFromAxisAngle(V(0,1,0),.35))};this.R.driver={p:at(REST.driver),q:b.quaternion.clone().multiply(Qn().setFromEuler(new THREE.Euler(Math.PI/2,0,-1.25,'YXZ')))};for(const n in this.R)this.set(n,this.R[n])}
 set(n,s){this.items[n].position.copy(s.p);this.items[n].quaternion.copy(s.q)}
 bk(x,y,z){return V(x,y,z).applyMatrix4(this.items.bike.matrixWorld).applyMatrix4(this.inv)}
 bd(x,y,z){return V(x,y,z).applyQuaternion(this.items.bike.quaternion).applyQuaternion(this.invq)}
 loc(){return{p:this.bk(-.25,.70,0),q:Qn()}}
 // ---- hands on things
 holds(){const w=this.sw,lay=(n,k)=>{const s=this.R[n],up=V(0,1,0),ax=this.ax(this.invq.clone().multiply(s.q),...(n==='spanner'?[-1,0,0]:[0,1,0])),p=s.p.clone().applyMatrix4(this.inv).addScaledVector(ax,n==='spanner'?-.118:.05).addScaledVector(up,k);if(ax.x>0&&n==='driver')ax.negate();const pn=V(0,-1,0);return{p,ac:ax,pn,c:k>.01?.5:.95,o:[.88,.020],pinch:0}};return{
  // spanner on a cover bolt; the hand swings round it
  turn:()=>{const B=[.026-.079*Math.cos(.95),.272+.079*Math.sin(.95),-.128],a=2.35+w,d=this.bd(Math.cos(a),Math.sin(a),-.10).normalize(),hd=V(.38,-.28,.88),ac=d.clone().negate();hd.addScaledVector(ac,-hd.dot(ac)).normalize();return{p:this.bk(...B).addScaledVector(d,.118),ac,pn:V().crossVectors(ac,hd).normalize(),c:1.15,o:[.88,.020],pinch:0}},
  // screwdriver on a screw further up; the forearm rolls
  drive:()=>{const d=this.bd(-.30,.42,-.86).normalize(),ac=d.clone().negate(),hd=V(.72,-.42,.45);hd.addScaledVector(ac,-hd.dot(ac)).normalize().applyAxisAngle(ac,w*1.5);return{p:this.bk(-.002,.335,-.105).addScaledVector(d,.186),ac,pn:V().crossVectors(ac,hd).normalize(),c:1.1,o:[.88,.020],pinch:0}},
  spanner0:()=>lay('spanner',0),spanner1:()=>lay('spanner',.07),driver0:()=>lay('driver',0),driver1:()=>lay('driver',.07),
  steady:()=>grip(this.bk(.150-BIKE[0]*.6,.500+.02*BIKE[0],-.004),V(-.16,-.10,1),V(.05,-1,-.05),'Left',.82,[.80,.038]),
  tin:()=>grip(this.at([LOOSE.tin[0],LOOSE.tin[1]],.085).applyMatrix4(this.inv),V(-.10,-.95,.12),V(-.75,-.1,.6),'Left',.62,[1.02,.020],1),
  bolt:()=>grip(this.bk(.11+.004*Math.sin(this.t*7),.300,-.135),V(-.28,-.10,.95),V(-.35,-.90,0),'Left',.70+.06*Math.sin(this.t*7),[1.04,.016],1)}}
 ax(q,x,y,z){return V(x,y,z).applyQuaternion(q)}
 // ---- what he does. R, L: hand keys [time, hold]; b: body [time, lean, twist, side]; look: what he watches; e: events
 A={
  work:()=>{const T=rnd(6,10),d=this.tool==='driver',k=d?'drive':'turn';return{T,R:[[0,k],[T,k]],L:[[0,'steady'],[T,'steady']],b:[[0,.60,.02,.07],[T*.5,.65,.04,.06],[T,.60,.02,.07]],w:[[0,'fire']],run:t=>{const f=1.9+(d?1.4:0),e=sm(0,.6,t)*(1-sm(T-.8,T-.2,t)),p=Math.sin(t*f);this.sw=.30*p*(.65+.35*Math.sin(t*.7))*e;const q=Math.cos(t*f)>0;if(q!==this.dir&&e>.6)this.snd.push([d?'scrape':'tick',.5+.5*Math.random()]);this.dir=q}}},
  // sits back a little and studies it
  think:()=>{const T=rnd(3.2,5),k=this.tool==='driver'?'drive':'turn';return{T,R:[[0,k],[T,k]],L:[[0,'steady'],[T,'steady']],b:[[0,.60,.02,.07],[1.3,.38,.12,.16],[T-1.2,.40,.12,.18],[T,.60,.02,.07]],w:[[0,'fire']],look:t=>t<1?null:t<T*.55?this.bk(.30,.45,0):t<T-1.1?this.bk(-.10,.35,0):null,run:()=>{this.sw*=.92}}},
  chat:()=>{const T=3.2,k=this.tool==='driver'?'drive':'turn';return{T,R:[[0,k],[T,k]],L:[[0,'steady'],[T,'steady']],b:[[0,.40,.20,.24],[T,.40,.20,.24]],w:[[0,'fire']],run:()=>{this.sw*=.94}}},
  // a bolt out of the tin, started by hand
  tin:()=>{const T=7.4,k=this.tool==='driver'?'drive':'turn';return{T,R:[[0,k],[T,k]],L:[[0,'steady'],[1.5,'tin'],[2.5,'tin'],[3.7,'bolt'],[6.2,'bolt'],[T,'steady']],b:[[0,.60,.02,.07],[1.4,.60,.22,.26],[2.5,.60,.22,.26],[3.8,.66,.02,0],[T,.60,.02,.07]],w:[[0,'fire']],look:t=>t>.4&&t<2.6?this.at([LOOSE.tin[0],LOOSE.tin[1]],.05).applyMatrix4(this.inv):null,e:[[1.7,()=>this.snd.push(['rattle',.8])],[2.2,()=>this.snd.push(['rattle',.5])]],run:()=>{this.sw*=.92}}},
  // the other tool: this one down on the saddle, that one up
  swap:()=>{const a=this.tool,c=a==='spanner'?'driver':'spanner',k=n=>n==='driver'?'drive':'turn',T=4.6;return{T,R:[[0,k(a)],[1.05,a+'1'],[1.4,a+'0'],[1.7,a+'1'],[2.35,c+'1'],[2.7,c+'0'],[3.05,c+'1'],[T,k(c)]],L:[[0,'steady'],[T,'steady']],b:[[0,.60,.02,.07],[1.3,.42,-.10,.10],[2.8,.42,-.12,.10],[T,.60,.02,.07]],w:[[0,'fire']],look:t=>t>.4&&t<3.1?this.bk(-.25,.74,0):null,e:[[1.42,()=>{this.put(a);this.snd.push(['down',.7])}],[2.72,()=>{this.take(c);this.tool=c;this.snd.push(['tick',.4])}]],run:()=>{this.sw*=.90}}},
  // just sat down
  pick:()=>{const a=this.tool;return{T:2.6,R:[[0,null],[1.0,a+'1'],[1.3,a+'0'],[1.6,a+'1'],[2.6,a==='driver'?'drive':'turn']],L:[[0,null],[1.6,'steady'],[2.6,'steady']],b:[[0,.36,-.10,-.04],[1.3,.42,-.10,.10],[2.6,.60,.02,.07]],w:[[0,'fire']],look:t=>t<1.7?this.bk(-.25,.74,0):null,e:[[1.32,()=>this.take(a)]]}}};
 take(n){this.has=n;this.mv=null;this.k=0;this.from={p:this.items[n].position.clone(),q:this.items[n].quaternion.clone()}}
 put(n){if(this.has===n)this.has=null;this.back={n,t:0,p:this.items[n].position.clone(),q:this.items[n].quaternion.clone()}}
 next(){if(!this.has)return'pick';if(this.st.attend>.5)return'chat';const l=this.last;if(l!=='work')return'work';const r=Math.random();return r<.34?'swap':r<.62?'tin':r<.82?'think':'work'}
 start(n){Cook.prototype.start.call(this,n==='rest'?this.next():n)}
 pose(b,t){if(b.cook!==this){this.main??=b.cook;b.cook=this}if(this.st.attend>.5&&this.act&&/work|think/.test(this.name)&&this.at_<this.act.T-.6&&this.at_>.3){this.start('chat')}
  const p=Cook.prototype.pose.call(this,b,t),q=this.act.look?.(this.at_)||V(.03,.30,D-.10);p.watch=this.gaze.lerp(q,1-Math.exp(-b.dt*3.4)).clone();return p}
 // ---- every frame, after his body has been posed
 step(dt,h,man,st,vill,body,view,snap){this.man=man;this.st=st;const on=st.mode==='fix',due=on||st.to==='fix'&&st.mode==='walk';if(body){body.fix=this;this.main??=body.cook!==this?body.cook:null;if(!on&&body.cook===this&&this.main){body.cook=this.main;this.act=null}}
  // out from the time he starts until the day is over; it is only ever put away while you are not looking at it
  {const s=day(today()).find(q=>q[1]==='fix')?.[0],want=due||s!=null&&h>=s;if(want)this.out=1;else if(this.out&&(view!=='house'||snap||!vill||h<12))this.out=0}
  const vis=!!(vill&&this.ready&&this.out);this.g.visible=vis;if(!this.ready)return;
  if(vis!==!!this.bl){if(vis){const a=(x,z,r)=>{const q=this.at([x,z]);return[q.x,q.z,r]};Beasts.BLOCK.push(...this.bl=[a(BIKE[0]+.62,D,.36),a(BIKE[0]+.2,D,.40),a(BIKE[0]-.2,D,.40),a(BIKE[0]-.65,D,.36),a(...LOOSE.toolbox.slice(0,2),.38),a(...LOOSE.guard.slice(0,2),.34),a(...LOOSE.ragc.slice(0,2),.26),a(0,SEAT,.28)])}else{for(const b of this.bl)Beasts.BLOCK.splice(Beasts.BLOCK.indexOf(b),1);this.bl=null}}
  if(!vis)return;if(on&&!this.on){this.on=1;this.has=null;if(this.wm!=='walk')this.take(this.tool),this.k=1;for(const n in this.R)if(n!==this.has)this.set(n,this.R[n])}if(!on&&this.on){this.on=0;if(this.has)this.put(this.has)}this.wm=st.mode;
  if(this.back){const b=this.back,u=mj(b.t=Math.min(1,b.t+dt/.28)),o=this.items[b.n],R=this.R[b.n];o.position.lerpVectors(b.p,R.p,u);o.quaternion.slerpQuaternions(b.q,R.q,u);if(b.t>=1)this.back=null}
  if(this.has&&body){man.updateMatrixWorld(true);const hm=body.b.RightHand.matrixWorld,Rq=Qn().setFromRotationMatrix(new THREE.Matrix4().extractRotation(hm)),P=V().setFromMatrixPosition(hm),H=body.hand.Right,hd=H.dir,ac=H.across,pn=V().crossVectors(ac,hd),sp=this.has==='spanner',p=hd.clone().multiplyScalar(H.L*.88).addScaledVector(pn,.020).addScaledVector(ac,sp?.118:-.05),X=sp?ac.clone().negate():hd.clone(),Y=sp?hd.clone():ac.clone(),q=Rq.clone().multiply(Qn().setFromRotationMatrix(basis(X,Y,V().crossVectors(X,Y))));p.applyQuaternion(Rq).add(P);
   this.k=Math.min(1,(this.k||0)+dt/.3);if(this.k<1&&this.from){const u=mj(this.k);p.lerpVectors(this.from.p,p,u);q.copy(this.from.q.clone().slerp(q,u))}const o=this.items[this.has];o.position.copy(p);o.quaternion.copy(q)}}
 shade(put){if(!this.g.visible)return;for(const[x,r]of[[.63,.13],[-.60,.13],[.05,-.30],[-.28,-.30]]){const q=this.items.bike.localToWorld(V(x,0,0));put(q.x,q.y,q.z,r)}for(const[n,r,y]of[['toolbox',.17,0],['stool',-.24,0],['guard',-.24,.14]]){const q=this.items[n]?.position;if(q)put(q.x,q.y-y,q.z,r)}}
 // ---- camera: him, the bike and the tools
 frame(aspect,e,ey){const port=aspect<1,c=this.at(L.look||[.16,.26],L.ly??.50).sub(ey),D=c.length(),need=2*Math.atan((L.wide||1.45)/2/D/aspect)*57.3,fov=port?mix(cl(need,30,50),cl(need*.84,25,42),e):mix(27,20,e);return{ty:Math.atan2(-c.x,-c.z),fov,tp:Math.atan2(c.y,Math.hypot(c.x,c.z))-(port?fov*Math.PI/180*(L.drop??.05):0)}}
}
for(const k of['arms','fingers','along','key','hold','lo'])Fix.prototype[k]=Cook.prototype[k];
// ------------------------------------------------------------------ sound: small bits of metal
export class FixSound{
 constructor(ac,out){this.ac=ac;this.out=out;const n=this.n=ac.createBuffer(1,ac.sampleRate*.4|0,ac.sampleRate),d=n.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1}
 ping(f,v,T,t=0,q=0){const ac=this.ac,o=ac.createOscillator(),g=ac.createGain(),at=ac.currentTime+t;o.frequency.value=f;g.gain.setValueAtTime(0,at);g.gain.linearRampToValueAtTime(v,at+.002);g.gain.exponentialRampToValueAtTime(.0001,at+T);o.connect(g).connect(this.out);o.start(at);o.stop(at+T+.02)}
 hiss(f,v,T,t=0,type='bandpass'){const ac=this.ac,s=ac.createBufferSource(),b=ac.createBiquadFilter(),g=ac.createGain(),at=ac.currentTime+t;s.buffer=this.n;b.type=type;b.frequency.value=f;b.Q.value=1.2;g.gain.setValueAtTime(v,at);g.gain.exponentialRampToValueAtTime(.0001,at+T);s.connect(b).connect(g).connect(this.out);s.start(at,Math.random()*.1);s.stop(at+T+.02)}
 step(k){if(!k)return;const q=k.snd.splice(0);if(this.ac.state!=='running'||!k.g.visible)return;for(const[n,v]of q){const r=()=>rnd(.94,1.06);
   if(n==='tick'){this.ping(2350*r(),.020*v,.07);this.ping(3900*r(),.012*v,.05);this.hiss(3200,.05*v,.03)}
   else if(n==='scrape')this.hiss(rnd(1500,2300),.030*v,.12);
   else if(n==='down'){this.hiss(320,.16*v,.09,0,'lowpass');this.ping(1750*r(),.014*v,.12,.015)}
   else if(n==='rattle')for(let i=0;i<6;i++){const t=i*.045+Math.random()*.03;this.ping(rnd(2600,5200),.016*v*Math.random(),.09,t);this.hiss(rnd(2500,5000),.04*v*Math.random(),.03,t)}}}
}
