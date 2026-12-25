// Village animals: two stray dogs and a few chickens, moved by simple leg solvers so their feet stay planted.
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t,rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],ang=(y,z)=>Math.atan2(z,y),wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
// things on the ground to walk round (x, z, radius)
const BLOCK=[[-1.45,1.0,.35],[-5.2,.35,.4],[-1.15,.62,.3],[-.75,1.05,.3],[-1.75,1.55,.45],[1.35,1.95,.45],[4.7,.6,.35]];
const ROAM={village:{hen:[[-1.2,2.0],[-.4,1.7],[.3,2.3],[-1.9,2.55],[-4.6,3.0],[2.2,1.5],[.1,.55],[-.1,2.75],[-5.6,1.5],[-.6,.35],[2.9,2.2]],dog:[[-1.0,2.7],[.4,2.8],[-5.3,2.4],[-3.0,3.2],[-6.0,4.6],[2.5,2.6],[-7.2,6.2],[-1.9,.62]]},farm:{dog:[[1.95,-.75],[1.6,-.15],[2.1,-1.5]]}};
// the coffee mat: nobody walks on it
const onMat=(x,z)=>x>-4.95&&x<-2.05&&z>1.38&&z<2.72;
const clear=(x,z,x1,z1,m)=>{for(let i=1;i<=10;i++)if(onMat(x+(x1-x)*i/10,z+(z1-z)*i/10))return false;return(m?[...BLOCK,[m.x,m.z,m.r||.5]]:BLOCK).every(([a,b,r])=>{const dx=x1-x,dz=z1-z,l=dx*dx+dz*dz||1e-6,t=cl(((a-x)*dx+(b-z)*dz)/l);return Math.hypot(x+dx*t-a,z+dz*t-b)>r})};

const ID=new THREE.Quaternion();
class Beast{
 constructor(kind,g,scale=1){this.kind=kind;this.o=new THREE.Group();this.g=g;g.scale.setScalar(scale);this.s=scale;this.o.add(g);this.b={};this.rest={};g.traverse(o=>{if(o.isBone){this.b[o.name]=o}if(o.isMesh){o.castShadow=o.receiveShadow=true;o.frustumCulled=false;const m=o.material;m.envMapIntensity=.35;if(m.map)m.map.anisotropy=8;if(m.transparent||m.alphaTest){m.transparent=false;m.alphaTest=.35;m.alphaToCoverage=true;m.side=THREE.DoubleSide}}});
  g.updateMatrixWorld(true);const inv=g.matrixWorld.clone().invert();for(const n in this.b){this.rest[n]=this.b[n].position.clone();this.b[n].w0=V().setFromMatrixPosition(this.b[n].matrixWorld).applyMatrix4(inv)}
  this.x=0;this.z=0;this.y=0;this.yaw=rnd(-3,3);this.v=0;this.ph=Math.random();this.mode='look';this.t=rnd(1,4);this.k=Math.random()*50;this.low=0;this.amt=0;this.look=0;this.lookT=0;this.peck=0}
 put(x,z){this.x=x;this.z=z}
 // turn towards and walk to the target; true when there
 walk(dt,max){const dx=this.tx-this.x,dz=this.tz-this.z,d=Math.hypot(dx,dz);if(d<.06){this.v*=Math.exp(-dt*8);return true}const e=wrap(Math.atan2(dx,dz)-this.yaw);this.yaw+=cl(e,-3*dt,3*dt)*Math.min(1,Math.abs(e)*2+.2);const want=Math.min(max,d*2.2+.04)*cl(1.2-Math.abs(e));this.v+=(want-this.v)*(1-Math.exp(-dt*5));this.x+=Math.sin(this.yaw)*this.v*dt;this.z+=Math.cos(this.yaw)*this.v*dt;return false}
 // two bones in the side plane, ankle to a target (y,z in the animal's own space)
 leg(U,L,E,pitch,ty,tz,sgn,ty2){const b=this.b,p=b[U],inv=this.gi||(this.gi=new THREE.Matrix4());p.parent.updateWorldMatrix(true,false);const u=p.position.clone().applyMatrix4(p.parent.matrixWorld).applyMatrix4(inv);const a=this.rest[L],c=this.rest[E],l1=Math.hypot(a.y,a.z),l2=Math.hypot(c.y,c.z);let y=ty-u.y,z=tz-u.z,d=Math.hypot(y,z);const m=(l1+l2)*.995;if(d>m){y*=m/d;z*=m/d;d=m}d=Math.max(d,Math.abs(l1-l2)+.004);const A=ang(y,z),q=Math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1)),w1=A+sgn*q,ky=l1*Math.cos(w1),kz=l1*Math.sin(w1),w2=ang(y-ky,z-kz),t1=w1-ang(a.y,a.z),t2=w2-ang(c.y,c.z);p.rotation.x=t1-pitch;b[L].rotation.x=wrap(t2-t1);b[E].rotation.x=ty2-t2}
}
const CURL={"Hips":[0.3,-3.1,-94.8],"Spine":[40.0,-5.7,5.9],"Chest":[40.0,-2.3,5.7],"Neck":[44.0,9.0,1.7],"Head":[24.0,9.0,3.3],"BL_Upper":[-77.8,10.0,-4.1],"BL_Lower":[45.0,-4.6,-0.0],"BL_Hock":[-55.1,-2.7,-1.5],"BL_Paw":[15.0,-0.3,-0.3],"BR_Upper":[-44.8,-3.5,5.8],"BR_Lower":[75.4,-5.9,-1.0],"BR_Hock":[-54.8,2.8,1.5],"BR_Paw":[15.0,0.4,0.5],"FL_Upper":[46.0,-4.3,-4.6],"FL_Lower":[-101.4,-6.4,1.8],"FL_Paw":[44.7,1.2,-5.5],"FR_Upper":[38.2,1.3,4.9],"FR_Lower":[-94.7,5.1,-0.1],"FR_Paw":[45.1,-0.3,1.3],"Tail1":[-79.9,-0.7,0.8],"Tail2":[-24.9,-0.6,-0.5],"Tail3":[-25.0,-0.2,-0.5],"Tail4":[-20.0,0.1,-0.2],"Tail5":[-5.0,0.1,-0.0]},CQ={};for(const n in CURL)CQ[n]=new THREE.Quaternion().setFromEuler(new THREE.Euler(...CURL[n].map(a=>a*Math.PI/180),'ZYX'));
class Dog extends Beast{
 think(dt,c){this.t-=dt;const R=ROAM[c.area].dog,near=Math.hypot(c.man.x-this.x,c.man.z-this.z);
  if(c.night){if(this.mode!=='sleep'){this.mode='sleep';if(!this.bed)this.bed=this.i?[-4.35,.75]:[-1.75,.28];this.tx=this.bed[0];this.tz=this.bed[1]}return}
  if(this.mode==='sleep'&&this.t<0&&!c.night){this.mode='look';this.t=3}
  if(this.t>0)return;this.man=c.man;const r=Math.random();
  if(this.mode==='go'){this.mode=r<.5?'lie':'look';this.t=this.mode==='lie'?rnd(18,45):rnd(3,8);return}
  if(r<.3&&near>1.6&&near<9){const a=c.man.r>1?c.man.yaw+pick([-1.5,1.5]):rnd(-.9,.9)+c.man.yaw;this.man=c.man;this.goto(c.man.x+Math.sin(a)*(c.man.r>1?1.7:1),c.man.z+Math.cos(a)*(c.man.r>1?1.7:1));this.after='greet'}else if(r<.75){const q=pick(R);this.goto(q[0]+rnd(-.3,.3),q[1]+rnd(-.3,.3))}else{this.mode=pick(['look','lie']);this.t=rnd(5,20)}}
 goto(x,z){if(this.area!=='farm'&&!clear(this.x,this.z,x,z,this.man)){this.t=.6;return}this.tx=x;this.tz=z;this.mode='go';this.t=25}
 step(dt,c){this.think(dt,c);const T=c.T+this.k;let there=true;
  if(this.mode==='go'){there=this.walk(dt,.85);if(there){this.mode='look';this.t=rnd(4,9);if(this.after==='greet'){this.happy=7;this.after=0}}}
  else if(this.mode==='sleep'){there=Math.hypot(this.tx-this.x,this.tz-this.z)<.08||this.walk(dt,.8)}else this.v*=Math.exp(-dt*7);
  this.happy=Math.max(0,(this.happy||0)-dt);const near=Math.hypot(c.man.x-this.x,c.man.z-this.z),down=(this.mode==='lie'||this.mode==='sleep')&&there?1:0;this.low+=(down-this.low)*(1-Math.exp(-dt*2.2));this.amt+=((this.v>.05?1:0)-this.amt)*(1-Math.exp(-dt*7));const LL=this.low*this.low*(3-2*this.low),L=0,A=this.amt;
  const Tc=mix(.92,.62,cl(this.v/.9)),S=this.v*Tc;this.ph=(this.ph+dt/Tc)%1;const b=this.b,P=this.ph*6.283;
  this.y+=(c.H(this.x,this.z)-this.y)*(1-Math.exp(-dt*9));this.o.position.set(this.x,this.y,this.z);this.o.rotation.y=this.yaw;
  const br=Math.sin(T*(this.mode==='sleep'?1.7:3.2))*.004;
  b.Hips.position.copy(this.rest.Hips);b.Hips.position.y+=br+Math.sin(P*2)*.006*A-L*.265;b.Hips.rotation.set(-.02+L*.03,0,Math.sin(P)*.035*A+L*.10);b.Spine.rotation.set(L*.02,Math.sin(P)*.05*A,0);b.Chest.rotation.set(0,-Math.sin(P)*.05*A,0);const pit=b.Hips.rotation.x+b.Spine.rotation.x;
  this.o.updateMatrixWorld(true);this.gi=(this.gi||new THREE.Matrix4()).copy(this.g.matrixWorld).invert();
  const foot=(n,off,front)=>{const f=b[front?n+'_Paw':n+'_Hock'].w0,u=(this.ph+off)%1,D=.64;let z,y=0;if(u<D)z=S*(.5*D-u);else{const q=(u-D)/(1-D),e=q*q*(3-2*q);z=S*(-.5*D+D*e);y=Math.sin(q*3.1416)*.055}z*=A/this.s;y*=A;
   if(front){const lie=[.030,f.z+.165];this.leg(n+'_Upper',n+'_Lower',n+'_Paw',pit,mix(f.y+y,lie[0]+.012,L),mix(f.z+z,lie[1],L),-1,mix(y*7,-1.15,L)*1);b[n+'_Toe'].rotation.x=mix(-y*3,0,L)}
   else{this.leg(n+'_Upper',n+'_Lower',n+'_Hock',b.Hips.rotation.x,mix(f.y+y*1.1,.055,L),mix(f.z+z,f.z+.10,L),1,mix(y*6,-1.0,L));b[n+'_Paw'].rotation.x=mix(-y*3,1.0,L)}};
  foot('BL',0);foot('FL',.25,1);foot('BR',.5);foot('FR',.75,1);
  // head: looks at him, sniffs, or rests on the paws
  this.lookT-=dt;if(this.lookT<0){this.lookT=rnd(1.5,5);this.lk=rnd(-.7,.7);this.sniff=Math.random()<.35&&!down?1:0}let ty=this.lk||0;if(near<3.4&&!c.night){const e=wrap(Math.atan2(c.man.x-this.x,c.man.z-this.z)-this.yaw);if(Math.abs(e)<1.9)ty=cl(e,-1.1,1.1)}this.look+=(ty*(1-.8*A)-this.look)*(1-Math.exp(-dt*3.5));this.sn=(this.sn||0)+((this.sniff&&A<.5&&!this.happy?1:0)-(this.sn||0))*(1-Math.exp(-dt*2.5));this.sl=(this.sl||0)+((this.mode==='sleep'&&down?1:0)-(this.sl||0))*(1-Math.exp(-dt*1.2));
  const up=near<2.2&&!down?-.18:0;b.Neck.rotation.set(up+.10*A+.95*this.sn+L*.05+.62*this.sl+Math.sin(P*2)*.03*A,this.look*.5,0);b.Head.rotation.set(-up*.3-.15*this.sn-.42*this.sl+Math.sin(T*1.1)*.03,this.look*.5,Math.sin(T*.37)*.06);b.Jaw.rotation.x=c.hot&&!this.sl?.16+.05*Math.sin(T*15):.02;b.EarL.rotation.z=-.08*Math.max(0,Math.sin(T*.9))**8*3;b.EarR.rotation.z=.08*Math.max(0,Math.sin(T*.8+2))**8*3;
  const w=(this.happy?.55:.10+.12*A)*(1-this.sl);for(let i=1;i<6;i++){const q=b['Tail'+i];q.rotation.y=Math.sin(T*(this.happy?13:4.2)-i*.55)*w*.55;q.rotation.x=0}
  // curls up on the ground; awake he keeps his head up
  if(LL>.001){b.Hips.position.y+=LL*(this.i?-.2762:-.2979);for(const n in CQ){const k=/Neck|Head/.test(n)?LL*mix(.45,1,this.sl):LL;b[n].quaternion.slerp(CQ[n],k)}for(const n in b)if(/_Toe/.test(n))b[n].quaternion.slerp(ID,LL)}}
}
class Bird extends Beast{
 think(dt,c){this.t-=dt;if(this.mum){const d=Math.hypot(this.mum.x-this.x,this.mum.z-this.z);if(this.mode!=='go'&&(d>.42||this.t<0)){const a=rnd(0,6.28);this.tx=this.mum.x+Math.sin(a)*.26;this.tz=this.mum.z+Math.cos(a)*.26;this.mode='go';this.t=rnd(1,3)}else if(this.mode==='go'&&this.t<-3)this.mode='look';return}
  // step out of the way of people and dogs
  for(const q of c.big){const dx=this.x-q.x,dz=this.z-q.z,d=Math.hypot(dx,dz);if(d<(q.r>1?1.3:.85)&&(q.v>.1||d<.45)&&this.mode!=='flee'){const k=1.5/(d||.1);this.tx=this.x+dx*k;this.tz=this.z+dz*k;this.mode='flee';this.t=1.6;return}}
  if(this.t>0)return;const r=Math.random();if(r<.52){this.mode='peck';this.t=rnd(3,8);return}if(r<.66){this.mode='look';this.t=rnd(1.5,4);return}for(let i=0;i<6;i++){const q=Math.random()<.55?[this.x+rnd(-.8,.8),this.z+rnd(-.6,.6)]:pick(ROAM.village.hen);const x=q[0]+rnd(-.25,.25),z=q[1]+rnd(-.25,.25);if(z<.25||z>3||x<-6.4||x>4)continue;if(clear(this.x,this.z,x,z)){this.tx=x;this.tz=z;this.mode='go';this.t=22;return}}this.t=1}
 step(dt,c){this.think(dt,c);const ch=!!this.mum,s=this.s;if(this.mode==='go'||this.mode==='flee'){if(this.walk(dt,this.mode==='flee'?1.1:ch?.42:.26)){this.mode=Math.random()<.7?'peck':'look';this.t=rnd(2,6)}}else this.v*=Math.exp(-dt*10);
  const T=c.T+this.k,b=this.b,h=b.Hips.w0.y;this.amt+=((this.v>.03?1:0)-this.amt)*(1-Math.exp(-dt*10));const A=this.amt,Tc=ch?.26:mix(.62,.30,cl(this.v/1.0)),S=this.v*Tc;this.ph=(this.ph+dt/Tc)%1;const P=this.ph*6.283;
  this.y+=(c.H(this.x,this.z)-this.y)*(1-Math.exp(-dt*12));this.o.position.set(this.x,this.y,this.z);this.o.rotation.y=this.yaw;
  // pecking comes in quick bursts
  if(this.mode==='peck'){const q=T*1.0%2.4;this.pk=q<1.5?Math.max(0,Math.sin(q/1.5*6.283*2))**.6:0}else this.pk=0;this.peck+=(this.pk-this.peck)*(1-Math.exp(-dt*16));const K=this.peck,D0=this.mode==='peck'?.45:0;this.dn=(this.dn||0)+(D0-(this.dn||0))*(1-Math.exp(-dt*5));const d=Math.max(this.dn,K);
  b.Hips.position.copy(this.rest.Hips);b.Hips.position.y+=h*(-.10*d+.02*Math.sin(P*2)*A);b.Hips.rotation.set(.52*d+.02,0,Math.sin(P)*.07*A);
  this.o.updateMatrixWorld(true);this.gi=(this.gi||new THREE.Matrix4()).copy(this.g.matrixWorld).invert();
  for(const[n,o]of[['L',0],['R',.5]]){const f=b[n+'_Foot'].w0,u=(this.ph+o)%1,D=.62;let z,y=0;if(u<D)z=S*(.5*D-u);else{const q=(u-D)/(1-D),e=q*q*(3-2*q);z=S*(-.5*D+D*e);y=Math.sin(q*3.1416)*h*.20}this.leg(n+'_Upper',n+'_Lower',n+'_Foot',b.Hips.rotation.x,f.y+y*A,f.z+z*A/s,1,y*A/h*2.6)}
  // the head holds still, then snaps forward with each step
  const u=(this.ph*2)%1,bob=(u<.25?u/.25*2-1:1-(u-.25)/.75*2)*.20*A;this.lookT-=dt;if(this.lookT<0){this.lookT=rnd(.4,2);this.lk=rnd(-.9,.9);this.tl=rnd(-.25,.25)}this.look+=((K>.05?0:this.lk)-this.look)*(1-Math.exp(-dt*18));this.ti=(this.ti||0)+((this.tl||0)-(this.ti||0))*(1-Math.exp(-dt*16));
  b.Neck1.rotation.set(bob+.95*d,0,0);b.Neck2.rotation.set(-bob*.4+.42*d,this.look*.35*(1-d),0);b.Neck3.rotation.set(-bob*.4+.20*K,this.look*.35*(1-d),0);b.Head.rotation.set(-bob*.2-.62*d+.10*K-b.Hips.rotation.x*.3,this.look*.5*(1-d),this.ti*(1-d));
  const fl=this.mode==='flee'?1:0;this.fl=(this.fl||0)+(fl-(this.fl||0))*(1-Math.exp(-dt*9));b.WingL.rotation.z=this.fl*(.7+.5*Math.sin(T*42));b.WingR.rotation.z=-b.WingL.rotation.z;b.Tail.rotation.x=.06*Math.sin(T*2.1)-.12*d}
}
export class Animals{
 constructor(scene){this.scene=scene;this.all=[];this.dogs=[];this.birds=[]}
 async load(own){const[{GLTFLoader},SK]=await Promise.all([import('./lib/GLTFLoader.js'),import('./lib/SkeletonUtils.js')]);const L=new GLTFLoader(),q=n=>L.loadAsync('assets/'+n+'.glb').then(g=>g.scene).catch(()=>null);const[tan,black,hen,cock,chick]=await Promise.all(['dog_tan','dog_black','hen','rooster','chick'].map(q));
  const add=(K,g,x,z,s,o={})=>{if(!g)return null;const c=SK.clone(g),lt={value:new THREE.Vector2(1,1)};c.traverse(q=>{if(q.isMesh)q.material=q.material.clone()});const a=Object.assign(new K('',c,s),o);a.light=lt;a.r=K===Dog?.24:o.mum?.05:.13;c.traverse(q=>{if(q.isMesh)own?.(q.material,lt)});a.put(x,z);a.tx=x;a.tz=z;this.scene.add(a.o);this.all.push(a);(K===Dog?this.dogs:this.birds).push(a);return a};
  add(Dog,tan,-1.0,2.6,1,{i:0});add(Dog,black,-5.2,2.7,1,{i:1});const h=add(Bird,hen,-.3,1.9,1);add(Bird,hen,2.3,1.7,.95);add(Bird,hen,-5.4,2.0,1.04);add(Bird,cock,.6,2.5,1);for(let i=0;i<4;i++)add(Bird,chick,-.3+rnd(-.3,.3),1.9+rnd(-.2,.2),rnd(.95,1.1),{mum:h})}
 step(dt,T,E,man,st,area,shown,H){const night=E.h>=20.5||E.h<5.6,m={x:man.position.x,z:man.position.z,v:st.speed||(st.mode==='chop'?.2:0),r:st.mode==='chop'?1.25:.5,yaw:man.rotation.y},people=st.mode!=='sleep'&&st.area!=='farm';
  // the tan dog goes up to the farm with him
  const tan=this.dogs[0],where=st.area==='farm'?'farm':'village';if(tan&&tan.area!==where){tan.area=where;const p=where==='farm'?[1.95,-.75]:[-1,2.6];tan.put(...p);tan.tx=p[0];tan.tz=p[1];tan.mode='look';tan.bed=null;tan.t=3}
  const far={x:99,z:99,v:0,yaw:0},big=[people?m:far,...this.dogs.filter(d=>d.area!=='farm')];
  for(const a of this.all){const my=a.area||'village',on=area===my&&!(night&&a instanceof Bird);a.o.visible=on;if(!on)continue;const me=(my==='farm')===(st.area==='farm')&&st.mode!=='sleep'?m:far;a.step(Math.min(dt,.05),{T,H,area:my,night:night&&my==='village',man:me,big,hot:E.h>10.5&&E.h<16})}}
 // jump straight to where they would be at this hour
 settle(E){const n=E.h>=20.5||E.h<5.6;for(const d of this.dogs)if(n&&d.area!=='farm'){d.bed=d.i?[-4.35,.75]:[-1.75,.28];d.mode='sleep';d.put(...d.bed);[d.tx,d.tz]=d.bed;d.low=1;d.sl=1}else if(!n&&d.mode==='sleep'){d.mode='look';d.t=2;d.low=0;d.sl=0}}
}
