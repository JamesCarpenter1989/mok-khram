// Village animals: two stray dogs and a few chickens, moved by simple leg solvers so their feet stay planted.
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t,rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],ang=(y,z)=>Math.atan2(z,y),wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
// things on the ground to walk round (x, z, radius)
export const BLOCK=[[-1.45,1.0,.35],[-5.2,.35,.4],[-1.15,.62,.3],[-.75,1.05,.3],[-1.75,1.55,.45],[1.35,1.95,.45],[4.7,.6,.35]];
const ROAM={village:{hen:[[-1.2,2.0],[-.4,1.7],[.3,2.3],[-1.9,2.55],[-4.6,3.0],[2.2,1.5],[.1,.55],[-.1,2.75],[-5.6,1.5],[-.6,.35],[2.9,2.2]],dog:[[-1.0,2.7],[.4,2.8],[-5.3,2.4],[-3.0,3.2],[-6.0,4.6],[2.5,2.6],[-7.2,6.2],[-1.9,.62]]},farm:{dog:[[1.95,-.75],[1.6,-.15],[2.1,-1.5]]}};
// the coffee mat: nobody walks on it
const onMat=(x,z)=>x>-4.95&&x<-2.05&&z>1.38&&z<2.72;
// every solid thing in the yard on a 5 cm grid, measured from the model (env/walkmap.py): F holds the distance to the nearest one, less than nothing inside
export const MAP={F:null,set(j){const w=j.w,h=j.h,b=atob(j.b),S=new Uint8Array(w*h);for(let i=0;i<w*h;i++)S[i]=b.charCodeAt(i>>3)>>(7-(i&7))&1;
  // rings (the rims of baskets and buckets) are solid right through: whatever cannot be reached from the open yard is filled
  const O=new Uint8Array(w*h),q=[w*(h-2)+w/2|0];O[q[0]]=1;while(q.length){const i=q.pop(),x=i%w,y=i/w|0;for(const[a,c]of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+a,Y=y+c,k=Y*w+X;if(X>=0&&Y>=0&&X<w&&Y<h&&!O[k]&&!S[k]){O[k]=1;q.push(k)}}}for(let i=0;i<w*h;i++)if(!O[i])S[i]=1;
  const go=v=>{const D=new Float32Array(w*h);for(let i=0;i<w*h;i++)D[i]=S[i]===v?0:99;const t=(i,x,y,a,b,c)=>{x+=a;y+=b;if(x>=0&&y>=0&&x<w&&y<h)D[i]=Math.min(D[i],D[y*w+x]+c)},R=Math.SQRT2;for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;t(i,x,y,-1,0,1);t(i,x,y,0,-1,1);t(i,x,y,-1,-1,R);t(i,x,y,1,-1,R)}for(let y=h-1;y>=0;y--)for(let x=w-1;x>=0;x--){const i=y*w+x;t(i,x,y,1,0,1);t(i,x,y,0,1,1);t(i,x,y,1,1,R);t(i,x,y,-1,1,R)}return D};
  const a=go(1),c=go(0),F=new Float32Array(w*h);for(let i=0;i<w*h;i++)F[i]=(a[i]-c[i])*j.d;Object.assign(this,{F,w,h,x0:j.x0,z0:j.z0,d:j.d})},
 at(x,z){if(!this.F)return 9;const u=(x-this.x0)/this.d-.5,v=(z-this.z0)/this.d-.5;if(u<0||v<0||u>this.w-1.01||v>this.h-1.01)return 9;const i=u|0,j=v|0,a=u-i,b=v-j,F=this.F,k=j*this.w+i;return(F[k]*(1-a)+F[k+1]*a)*(1-b)+(F[k+this.w]*(1-a)+F[k+this.w+1]*a)*b},
 // how far, and which way, something of radius r has to move to be clear
 off(x,z,r){const g=r-this.at(x,z);if(g<=0)return null;const e=.06,X=this.at(x+e,z)-this.at(x-e,z),Z=this.at(x,z+e)-this.at(x,z-e),l=Math.hypot(X,Z);return l<1e-5?[0,g]:[X/l*g,Z/l*g]}};
const clear=(x,z,x1,z1,m,w=.17)=>{const n=Math.max(4,Math.ceil(Math.hypot(x1-x,z1-z)/.06)),g0=MAP.at(x,z);for(let i=1;i<=n;i++){const X=x+(x1-x)*i/n,Z=z+(z1-z)*i/n;if(onMat(X,Z)||MAP.at(X,Z)<(i*4<n?Math.min(w,g0-.01):w))return false}return(m?[...BLOCK,[m.x,m.z,m.r||.5]]:BLOCK).every(([a,b,r])=>{const dx=x1-x,dz=z1-z,l=dx*dx+dz*dz||1e-6,t=cl(((a-x)*dx+(b-z)*dz)/l);return Math.hypot(x+dx*t-a,z+dz*t-b)>r})};

const ID=new THREE.Quaternion(),LAG=.20;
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
const CURL={"Hips":[2.2,-4.6,-82.3],"Spine":[40.0,-6.0,6.0],"Chest":[40.0,-0.0,-6.0],"Neck":[46.0,-9.0,8.9],"Head":[34.0,9.0,8.7],"BL_Upper":[-39.4,7.7,-7.8],"BL_Lower":[22.0,1.6,0.6],"BL_Hock":[-51.9,-0.4,-0.2],"BL_Paw":[15.0,-0.1,-0.1],"BR_Upper":[-26.4,-6.4,4.6],"BR_Lower":[53.5,-5.1,1.8],"BR_Hock":[-51.8,2.5,1.3],"BR_Paw":[15.1,0.4,0.4],"FL_Upper":[39.6,2.2,-5.8],"FL_Lower":[-97.6,-6.5,-4.3],"FL_Paw":[45.0,-3.6,1.3],"FR_Upper":[37.4,1.0,4.3],"FR_Lower":[-95.3,4.5,-0.1],"FR_Paw":[44.9,-0.3,1.1],"Tail1":[-62.1,0.0,1.6],"Tail2":[-38.1,-1.1,0.6],"Tail3":[-48.0,-0.8,0.0],"Tail4":[-50.0,-0.3,-0.2],"Tail5":[-30.0,0.0,-0.1]},CQ={};for(const n in CURL)CQ[n]=new THREE.Quaternion().setFromEuler(new THREE.Euler(...CURL[n].map(a=>a*Math.PI/180),'ZYX'));
const M1=new THREE.Matrix4(),M2=new THREE.Matrix4(),VA=V(),VB=V(),Q1=new THREE.Quaternion(),Q2=new THREE.Quaternion();
// how much room a dog takes up: nose, chest and hips (distance along the back, radius)
const HULL=[[.44,.07],[.20,.15],[-.14,.15]];
class Dog extends Beast{
 constructor(...a){super(...a);const b=this.b;this.hy=b.Hips.w0.y;this.k0=this.hy/.3945;this.yr=0;this.li=this.si=this.sl=0;this.g=this.g;
  // feet: where the toes stand at rest, the short segment above them, and the point on the ground each foot is planted on
  this.F=[['BL',0,0],['FL',.25,1],['BR',.5,0],['FR',.75,1]].map(([n,off,fr])=>{const t=n+(fr?'_Toe':'_Paw'),a=n+(fr?'_Paw':'_Hock'),h=b[t].w0,k=b[a].w0;b[n+'_Upper'].rotation.order='ZYX';return{n,off,fr,t,a,U:b[n+'_Upper'],L:b[n+'_Lower'],K:b[a],E:b[t],h,ky:k.y-h.y,kz:k.z-h.z,la:this.rest[n+'_Lower'],lc:this.rest[a],x:0,z:0,y:0,sw:0,jx:0,jz:0}})}
 put(x,z){super.put(x,z);this.gy=null;this.stepping=0;if(this.F)for(const f of this.F)this.plant(f)}
 plant(f){const s=Math.sin(this.yaw),c=Math.cos(this.yaw),hx=f.h.x*this.s,hz=f.h.z*this.s;f.x=this.x+hx*c+hz*s;f.z=this.z-hx*s+hz*c;f.y=null;f.sw=0}
 // circles to stay out of: him, the other dog, the birds, things on the ground
 round(c){const q=[];const m=c.man;if(m.x<50)q.push([m.x,m.z,.24,1]);for(const d of c.dogs||[])if(d!==this&&d.o.visible)for(const[l,r]of HULL)q.push([d.x+Math.sin(d.yaw)*l,d.z+Math.cos(d.yaw)*l,r,1]);for(const p of c.birds||[])if(p.o.visible&&!p.mum)q.push([p.x,p.z,p.r,0]);if(c.area!=='farm')for(const p of BLOCK)q.push([p[0],p[1],p[2]*.8,1]);return q}
 free(x,z,c,m=.55){const n=c.man;if(Math.hypot(n.x-x,n.z-z)<Math.max(m,n.r>1?n.r+.35:.8))return false;for(const d of c.dogs||[])if(d!==this&&(Math.hypot(d.x-x,d.z-z)<.95||(d.mode==='go'&&Math.hypot(d.tx-x,d.tz-z)<.95)))return false;return c.area==='farm'||(!onMat(x,z)&&MAP.at(x,z)>.24&&BLOCK.every(([a,b,r])=>Math.hypot(a-x,b-z)>r+.3))}
 // he or the other dog has come too close: get up and move aside
 aside(c){const m=c.man;let q=null,D=9;const lim=m.r>1?m.r+.1:m.v>.1?.85:.42;for(const[l,r]of HULL){const x=this.x+Math.sin(this.yaw)*l,z=this.z+Math.cos(this.yaw)*l,d=Math.hypot(m.x-x,m.z-z)-r;if(d<lim-.1&&d<D){D=d;q=m}}if(!q)return false;
  const a0=Math.atan2(this.x-q.x,this.z-q.z);for(const k of[0,.5,-.5,1,-1,1.5,-1.5,2.2,-2.2])for(const l of[1.1,1.6]){const a=a0+k,x=q.x+Math.sin(a)*(l+(m.r>1?.6:0)),z=q.z+Math.cos(a)*(l+(m.r>1?.6:0));if((c.area==='farm'?x>1:x>-7.5&&x<4.5&&z>.2&&z<6.5)&&this.free(x,z,c)&&(c.area==='farm'||clear(this.x,this.z,x,z))){this.tx=x;this.tz=z;this.mode='go';this.after=0;this.t=9;this.hurry=q.v>.5?1:0;return true}}return false}
 think(dt,c){this.t-=dt;const R=ROAM[c.area].dog,m=c.man,near=Math.hypot(m.x-this.x,m.z-this.z);
  if(c.night){if(this.mode!=='sleep'){this.mode='sleep';if(!this.bed)this.bed=this.i?[-4.35,.75]:[-1.75,.28];this.tx=this.bed[0];this.tz=this.bed[1]}return}
  this.dg=(this.dg||0)-dt;if(this.dg<0&&this.mode!=='go'){this.dg=.4;if(this.aside(c))return}
  if(this.mode==='sleep'&&this.t<0){this.mode='look';this.t=3}
  if(this.t>0)return;const r=Math.random();
  if(this.mode==='go'){this.mode='look';this.t=rnd(2,5);return}
  if(r<.28&&near>1.7&&near<9&&m.r<=1){for(const k of[.4,-.4,.9,-.9,1.4,-1.4]){const a=m.yaw+k+rnd(-.15,.15),x=m.x+Math.sin(a)*1.15,z=m.z+Math.cos(a)*1.15;if(this.goto(x,z,c)){this.after='greet';return}}}
  if(r<.66){for(let i=0;i<6;i++){const q=pick(R);if(this.goto(q[0]+rnd(-.35,.35),q[1]+rnd(-.35,.35),c))return}}
  this.mode=pick(['look','sit','sit','lie','lie']);this.t=this.mode==='lie'?rnd(16,40):this.mode==='sit'?rnd(8,18):rnd(4,9)}
 goto(x,z,c){if(Math.hypot(x-this.x,z-this.z)<.5||!this.free(x,z,c)||(c.area!=='farm'&&!clear(this.x,this.z,x,z)))return false;this.tx=x;this.tz=z;this.mode='go';this.after=0;this.hurry=Math.random()<.3?1:0;this.t=20;return true}
 // steer to the target, bending round whatever is in the way
 move(dt,c,Q,go){let want=0,wy=0,there=!go;if(go){let dx=this.tx-this.x,dz=this.tz-this.z;const d=Math.hypot(dx,dz);there=d<.10;if(!there){dx/=d;dz/=d;for(const[x,z,r,w]of Q){const ox=this.x-x,oz=this.z-z,l=Math.hypot(ox,oz)||.01,g=l-r-.17;if(g>.55||(ox*dx+oz*dz)/l>.35||l>d+.1)continue;const k=sm(.55,.05,g)*(w?1.25:.7),sd=Math.sign(ox*dz-oz*dx)||1;dx+=(ox/l*.45+oz/l*-sd*-.9)*k;dz+=(oz/l*.45+-ox/l*-sd*.9)*k}
    const e=wrap(Math.atan2(dx,dz)-this.yaw),ae=Math.abs(e);const mw=mix(1.45,2.2,cl(this.v/.5));wy=cl(e*2.6,-mw,mw);const top=(this.hurry&&d>1.1?1.55:mix(.62,.78,(this.i||0)));want=Math.min(top,d*1.5+.10)*cl(1.35-ae*1.05,.0,1)}}
  const up=1-Math.max(this.li,this.si);if(up<.9){want=0;wy=0;if(go)there=false}this.v+=cl(want-this.v,-2.2*dt,1.3*dt);if(this.v<.004)this.v=0;this.yr+=(wy-this.yr)*(1-Math.exp(-dt*6));this.yaw+=this.yr*dt;this.x+=Math.sin(this.yaw)*this.v*dt;this.z+=Math.cos(this.yaw)*this.v*dt;return there}
 // never inside anyone or anything
 apart(Q,k){let mx=0,mz=0;for(const[x,z,r]of Q)for(const[l,q]of HULL){const ox=this.x+Math.sin(this.yaw)*l-x,oz=this.z+Math.cos(this.yaw)*l-z,d=Math.hypot(ox,oz)||.01,p=r+q-d;if(p>0){mx+=ox/d*p;mz+=oz/d*p}}if(this.area!=='farm'&&!(this.sl>.1))for(const[l,q]of HULL){const o=MAP.off(this.x+Math.sin(this.yaw)*l,this.z+Math.cos(this.yaw)*l,q);if(o){mx+=o[0];mz+=o[1]}}if(this.area!=='farm')for(const[l]of HULL.slice(1)){const x=this.x+Math.sin(this.yaw)*l,z=this.z+Math.cos(this.yaw)*l;if(onMat(x,z)){const q=[x+4.95,-2.05-x,z-1.38,2.72-z],i=q.indexOf(Math.min(...q));if(i<2)mx+=(i?1:-1)*q[i];else mz+=(i>2?1:-1)*q[i]}}const n=Math.hypot(mx,mz);if(n>1e-4){const s=Math.min(1,.2/n)*k;this.x+=mx*s;this.z+=mz*s}return n}
 // hip or shoulder to toes: leg plane first, then stifle forward / elbow back, then the pastern
 limb(f,tx,ty,tz,lean,toe,pitch,sw=0){const p=f.U,par=p.parent,la=f.la,lc=f.lc;M2.copy(par.matrixWorld).premultiply(this.gi).invert();const l1=Math.hypot(la.y,la.z),l2=Math.hypot(lc.y,lc.z),m=(l1+l2)*.985,X=la.x+lc.x;let y,z,g,d;
  for(let i=0;i<14;i++){const s=Math.sin(lean),c=Math.cos(lean);VA.set(tx,ty+f.ky*c-f.kz*s,tz+f.ky*s+f.kz*c).applyMatrix4(M2).sub(p.position);const r=Math.hypot(VA.x,VA.y)||1e-4;g=Math.atan2(VA.y,VA.x)+Math.acos(cl(X/r,-1,1));y=-VA.x*Math.sin(g)+VA.y*Math.cos(g);z=VA.z;d=Math.hypot(y,z);if(d<=m)break;lean+=(z>.02?-1:1)*.09;if(Math.abs(lean)>1)break}
  if(d>m){y*=m/d;z*=m/d;d=m}d=Math.max(d,Math.abs(l1-l2)+.006);const A=ang(y,z),q=Math.acos(cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1)),w1=A+(f.fr?q:-q),w2=ang(y-l1*Math.cos(w1),z-l1*Math.sin(w1)),t1=wrap(w1-ang(la.y,la.z)),t2=wrap(w2-ang(lc.y,lc.z));
  p.rotation.set(t1,0,g);f.L.rotation.set(wrap(t2-t1),0,0);f.K.rotation.set(wrap(lean-pitch-t2),0,-g*.9);f.E.rotation.set(toe-lean,0,0);
  // let the knee fall outwards round the line from hip to hock
  if(sw){Q1.setFromAxisAngle(VA.normalize(),-sw*Math.sign(f.h.x));Q2.copy(p.quaternion).multiply(f.L.quaternion);p.quaternion.premultiply(Q1);f.K.quaternion.premultiply(Q2).premultiply(Q1.invert()).premultiply(Q2.invert())}}
 step(dt,c){this.think(dt,c);const T=c.T+this.k,b=this.b,Q=this.round(c),go=this.mode==='go'||(this.mode==='sleep'&&Math.hypot(this.tx-this.x,this.tz-this.z)>.12&&this.sl<.05);
  const there=this.move(dt,c,Q,go);if(this.mode==='go'&&there){this.mode='look';this.t=rnd(3,7);if(this.after==='greet'){this.happy=6;this.after=0;if(Math.random()<.5){this.next='sit'}}else if(Math.random()<.4)this.sniffT=rnd(2,5)}
  if(this.next&&this.t<1.2&&this.mode==='look'){this.mode=this.next;this.next=0;this.t=rnd(7,15)}
  const hit=this.apart(Q,1-Math.exp(-dt*14));if(hit>.05&&this.mode==='go'){this.st=(this.st||0)+dt;if(this.st>1.5){this.st=0;this.mode='look';this.t=rnd(1,3)}}else this.st=0;
  this.happy=Math.max(0,(this.happy||0)-dt);const m=c.man,near=Math.hypot(m.x-this.x,m.z-this.z),still=!go&&this.v<.03&&!this.stepping;
  const ap=(k,on,s)=>{this[k]=cl(this[k]+cl((on?1:0)-this[k],-dt/s,dt/s))};ap('li',(this.mode==='lie'||this.mode==='sleep')&&still,1.3);ap('si',this.mode==='sit'&&still,1.0);ap('sl',this.mode==='sleep'&&still&&this.li>.95,1.8);
  const li=sm(0,1,this.li),si=sm(0,1,this.si),sl=sm(0,1,this.sl),up=1-Math.max(li,si),v=this.v;
  // ---- gait: walk is hind, then the fore on the same side about a fifth of a stride later, then the other side; trot is diagonal pairs
  const tr=sm(.95,1.3,v);this.tr=(this.tr||0)+(tr-(this.tr||0))*(1-Math.exp(-dt*5));const G=this.tr,moving=v>.05;
  const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw),S=this.s;let far=0;for(const f of this.F){const hx=(f.h.x+f.jx)*S,hz=(f.h.z+f.jz)*S;f.ex=this.x+hx*cy+hz*sy-f.x;f.ez=this.z-hx*sy+hz*cy-f.z;f.er=Math.hypot(f.ex,f.ez);far=Math.max(far,f.er)}
  if(!moving&&up>.98){if(far>.045)this.stepping=1;else if(far<.02&&!this.F.some(f=>f.sw))this.stepping=0}else if(!moving)this.stepping=0;
  // now and then a foot is shifted while standing
  this.sh=(this.sh||4)-dt;if(this.sh<0){this.sh=rnd(4,11);const f=pick(this.F);f.jx=rnd(-.012,.016)*Math.sign(f.h.x);f.jz=rnd(-.055,.05)}
  const Lw=mix(.38,.60,cl(v/.85)),Lt=.40+.30*v,Tc=moving?cl(mix(Lw,Lt,G)*this.k0/Math.max(v,.05),.46,1.05):mix(.95,.62,cl(Math.abs(this.yr)/1.2)),D=moving?mix(mix(.72,.63,cl(v/.7)),.47,G):mix(.76,.66,cl(Math.abs(this.yr)/1.2));
  if(moving||this.stepping||this.F.some(f=>f.sw))this.ph=(this.ph+dt/Tc)%1;
  let g0=0,gf=0,gr=0;for(const f of this.F){const off=f.fr?(f.n==='FL'?mix(1-LAG,.5,G):mix(.5-LAG,0,G)):f.off,u=(this.ph+off)%1;if(f.y==null)f.y=c.H(f.x,f.z);
   const beh=f.ex*sy+f.ez*cy,half=v*D*Tc*.5,mate=this.F.some(o=>o!==f&&o.sw&&o.fr===f.fr),lag=(beh>half+.055||f.er>half+.13)&&!mate&&up>.5;if(!f.sw&&((u>=D&&u<D+.35*(1-D)&&(moving?beh>-half*.4:this.stepping&&f.er>.016)&&!(mate&&G<.1&&v>.05))||lag)){f.sw=1;f.lx=f.x;f.lz=f.z;f.ly=f.y;f.q=0}
   if(f.sw){f.q=Math.min(1,f.q+dt/((1-D)*Tc));const q=f.q;const left=(1-f.q)*(1-D)*Tc,yw=this.yaw+this.yr*left*.9+this.yr*D*Tc*.3*(moving?1:0),s2=Math.sin(yw),c2=Math.cos(yw),hx=(f.h.x+f.jx*(moving?0:1))*S*(1-.22*G),hz=(f.h.z+f.jz*(moving?0:1))*S+v*D*Tc*.5,ax=this.x+sy*v*left,az=this.z+cy*v*left;const x1=ax+hx*c2+hz*s2,z1=az-hx*s2+hz*c2,e=f.q*f.q*(3-2*f.q);f.x=f.lx+(x1-f.lx)*e;f.z=f.lz+(z1-f.lz)*e;const y1=c.H(x1,z1);f.y=f.ly+(y1-f.ly)*e;if(q>=1){f.sw=0;f.q=0}}
   else if(f.er>.42){this.plant(f);f.y=c.H(f.x,f.z)}
   g0+=f.y/4;if(f.fr)gf+=f.y/2;else gr+=f.y/2}
  this.gy=this.gy==null?g0:this.gy+(g0-this.gy)*(1-Math.exp(-dt*9));this.y=this.gy;const sg=cl((gf-gr)/.47,-.4,.4);this.slope=(this.slope||0)+(sg-(this.slope||0))*(1-Math.exp(-dt*6));
  this.o.position.set(this.x,this.y,this.z);this.o.rotation.y=this.yaw;
  // ---- body
  const P=this.ph*6.283,A=cl(v/.5),W=A*(1-G),k=this.k0,br=Math.sin(T*(sl>.5?1.5:2.6));this.idl=Math.sin(T*.31)+.5*Math.sin(T*.73);
  // He vaults over each planted leg: the hips are highest when a hind foot is under him, the chest a fifth of a stride later over the forefoot.
  const pm=(at,n=1)=>Math.cos((this.ph-at)*6.283*n),hm=D*.5,fm=LAG+D*.5,hb=W*.0070*pm(hm,2)*k,cb=W*.0085*pm(fm,2)*k,bob=hb+G*.013*Math.cos(P*2+.5),pit=-this.slope*up+mix(0,-.70,si)+mix(0,-.13,li)-(cb-hb)/(.36*k)-.01;
  const hy=mix(mix(this.hy-.008-.014*A,.118*k,si),.116*k,li)+bob*up+br*.0012,hz=this.rest.Hips.z+.085*k*si;
  b.Hips.position.set((.007*this.idl*(1-A)+.0085*W*pm(hm+.05))*up,hy,hz);const hyw=-(.060*W+.02*G)*pm(.02),hrl=(.055*W+.015*G)*pm(hm-.04);b.Hips.rotation.set(pit,hyw,hrl+.018*this.idl*up*(1-A));
  const bend=cl(this.yr*.16,-.24,.24)*up;b.Spine.rotation.set(-.02*si+G*.02*Math.sin(P*2),bend*1-(hyw+.038*W*pm(LAG))*.45,-hrl*.45);const sn=this.sn||0;b.Chest.rotation.set(.24*sn+br*.004+.10*si,bend-(hyw+.038*W*pm(LAG))*.55,-hrl*.55+.040*W*pm(fm-.04));const pc=pit+b.Spine.rotation.x+b.Chest.rotation.x;
  // ---- legs: toes stay where they were planted, everything above follows
  this.o.updateMatrixWorld(true);this.gi=(this.gi||new THREE.Matrix4()).copy(this.g.matrixWorld).invert();
  for(const f of this.F){const lf=f.sw?Math.sin(Math.PI*Math.pow(f.q,.85)):0,q=f.q||0,sp=moving?1:.55;VB.set(f.x,f.y,f.z).applyMatrix4(this.gi);let tx=VB.x,ty=VB.y+f.h.y,tz=VB.z,th=cl((tz-f.h.z)/(.36*k),-.75,.75),lean,toe;
   if(f.fr){f.U.position.copy(this.rest[f.n+'_Upper']);f.U.position.z+=cl(.42*(tz-f.h.z),-.07,.07)*up;{const st=f.sw?0:Math.sin(Math.PI*cl(((this.ph+(f.n==='FL'?mix(1-LAG,.5,G):mix(.5-LAG,0,G)))%1)/D));f.ld=(f.ld||0)+(st-(f.ld||0))*(1-Math.exp(-dt*12));f.U.position.y+=(.013*f.ld*W+.004*(f.sw?1:0))*k*up}ty+=lf*(.045+.02*G)*sp*k;lean=-.45*th+lf*(1.3+.3*G)*sp*(1-.92*sm(.3,.85,q));toe=f.sw?lf*1.5*sp*(1-.95*sm(.3,.85,q))-.12*sm(.6,1,q)*sp*lf:0;
    if(li>0){ty=mix(ty,f.h.y*.85,li);tx=mix(tx,f.h.x*1.15,li);tz=mix(tz,b.Chest.w0.z+(f.h.z-b.Chest.w0.z)*1+.155*k,li);lean=mix(lean,-1.32,li);toe=mix(toe,0,li)}
    this.limb(f,tx,ty,tz,lean,toe,pc)}
   else{f.U.position.copy(this.rest[f.n+'_Upper']);f.U.position.y-=.026*li*k;f.U.position.z-=.036*li*k;ty+=lf*(.034+.022*G)*sp*k;lean=-.80*th+.25*sm(-.25,-.6,th)+lf*(.85+.25*G)*sp*(1-q);toe=f.sw?lf*1.15*sp*(1-q*.95):0;const w=Math.max(si,li);if(w>0){tx=mix(tx,f.h.x*mix(1.35,1.05,li),w);tz=mix(tz,hz+mix(.140,.275,li)*k,w);ty=mix(ty,f.h.y*.92,w);lean=mix(lean,-1.42,w);toe=mix(toe,0,w)}
    this.limb(f,tx,ty,tz,lean,toe,pit,(.34*li)+.22*si*(1-li))}}
  // ---- head: looks at him, sniffs about, or rests
  this.lookT-=dt;if(this.lookT<0){this.lookT=rnd(1.8,5.5);this.lk=rnd(-.75,.75);this.lp=rnd(-.10,.16);if(this.mode==='look'&&Math.random()<.35)this.sniffT=rnd(2,4)}this.sniffT=Math.max(0,(this.sniffT||0)-dt);
  let ty=(this.lk||0)*(1-.75*A),tp=this.lp||0;if(near<3.6&&!c.night&&m.x<50&&this.sniffT<=0){const e=wrap(Math.atan2(m.x-this.x,m.z-this.z)-this.yaw);if(Math.abs(e)<2){ty=cl(e,-1.15,1.15)*(1-.5*A);tp=-.42*sm(3.4,1,near)}}if(A>.4)ty+=cl(this.yr*.35,-.5,.5);
  const ez=1-Math.exp(-dt*3.2);this.look+=(ty-this.look)*ez;this.pk=(this.pk||0)+(tp-(this.pk||0))*ez;this.sn=sn+((this.sniffT>0&&up>.9&&G<.2&&!this.happy?1:0)-sn)*(1-Math.exp(-dt*2.2));const u=this.sn,a=1-u*.6;
  b.Neck.rotation.set(-pit*.75*(1-sl)-pit*.0+.10*A*(1-u)-.038*W*pm(fm+.03,2)*(1-u)+1.22*u+.05*li+this.pk*.45*(1-u),this.look*.55*a+.040*W*pm(LAG),-.030*W*pm(fm-.04));b.Head.rotation.set(-pc*.2+this.pk*.55*(1-u)-.05*A+.028*W*pm(fm+.06,2)*(1-u)-.18*u+.07*u*Math.sin(T*5.3)+.02*Math.sin(T*.9),this.look*.5*a+.16*u*Math.sin(T*1.3),this.look*.10+.05*Math.sin(T*.37));
  b.Jaw.rotation.x=c.hot&&sl<.3&&u<.3?.13+.045*Math.sin(T*16):-.05;const tw=(q,h)=>Math.max(0,Math.sin(T*q+h))**24;b.EarL.rotation.set(-.10*A-.18*li,0,-.25*tw(.9,0));b.EarR.rotation.set(-.10*A-.18*li,0,.25*tw(.8,2));
  // ---- tail: loose, swings with the walk, wags when pleased
  const hp=sm(0,1.2,this.happy),wg=(hp*.42+.05*(1-hp)+.07*A),fr=mix(1.7,9.5,hp>.5?1:0);this.wp=(this.wp||0)+dt*(A>.3&&hp<.5?6.283/Tc:fr);const hu=Math.max(hp,A*.45),dn=Math.max(li,si);let r0=pit;
  for(let i=1;i<6;i++){const R0=this.i?[-37,-15,2,22,42]:[-14,23,53,88,122],st=this.i?[-44,-26,-6,16,36]:[-26,6,42,80,112],e=mix(st[i-1]+hu*[26,24,18,10,4][i-1]+2.5*Math.sin(T*.6+i),[-44,-50,-22,-2,6][i-1]+(si>li?[8,2,2,2,0][i-1]:0),dn),w=(e-R0[i-1])/57.3+.05*W*Math.sin(P*2-i*.5);b['Tail'+i].rotation.set(w-r0,Math.sin(this.wp-i*.6)*wg*(i===1?.9:.55),0);r0=w}
  // ---- curled up asleep
  if(sl>.001){const e=sl;VA.copy(this.rest.Hips);VA.y+=this.i?-.2681:-.2899;b.Hips.position.lerp(VA,e);for(const n in CQ)b[n].quaternion.slerp(CQ[n],e);for(const f of this.F)if(f.fr)f.E.quaternion.slerp(ID,e);b.Chest.rotateX(br*.012*e)}}
}
// the room a hen takes up: beak, body, tail (along the back, radius); a chick is one small circle
const HEN=[[.15,.05],[0,.115],[-.14,.06]],CHICK=[[0,.05]],INB=(x,z)=>x>-6.4&&x<4&&z>.2&&z<3.4;
class Bird extends Beast{
 ok(x,z){return INB(x,z)&&clear(this.x,this.z,x,z,0,this.mum?.07:.17)}
 // run where there is room: straight away from the danger if possible, otherwise bend round until a way is open
 flee(q,d){const a0=Math.atan2(this.x-q.x,this.z-q.z);for(const l of[1.5,.9,.5])for(const k of[0,.35,-.35,.7,-.7,1.1,-1.1,1.6,-1.6]){const a=a0+k,x=this.x+Math.sin(a)*l,z=this.z+Math.cos(a)*l;if(this.ok(x,z)){this.tx=x;this.tz=z;return true}}return false}
 // last word every frame: no part of the bird inside a solid thing, on the drying mat, or inside a movable thing
 solid(dt){let mx=0,mz=0;for(const[l,r]of this.mum?CHICK:HEN){const x=this.x+Math.sin(this.yaw)*l*this.s,z=this.z+Math.cos(this.yaw)*l*this.s,o=MAP.off(x,z,r);if(o){mx+=o[0];mz+=o[1]}for(const[a,b,R]of BLOCK){const ox=x-a,oz=z-b,d=Math.hypot(ox,oz)||.01,p=R*.85+r-d;if(p>0){mx+=ox/d*p;mz+=oz/d*p}}if(onMat(x,z)){const q=[x+4.95,-2.05-x,z-1.38,2.72-z],i=q.indexOf(Math.min(...q));if(i<2)mx+=(i?1:-1)*q[i];else mz+=(i>2?1:-1)*q[i]}}
  const n=Math.hypot(mx,mz);if(n<1e-4){this.jam=0;return}const k=Math.min(1,1.3*dt/n);this.x+=mx*k;this.z+=mz*k;if((this.mode==='go'||this.mode==='flee')&&n>.004){this.jam=(this.jam||0)+dt;if(this.jam>.35){this.jam=0;this.mode='look';this.t=rnd(.4,1.4);this.tx=this.x;this.tz=this.z}}}
 think(dt,c){this.t-=dt;if(this.mum){const d=Math.hypot(this.mum.x-this.x,this.mum.z-this.z);if(this.mode!=='go'&&(d>.42||this.t<0)){let x,z;for(let i=0;i<8;i++){const a=rnd(0,6.28),l=i<5?.26:.16;x=this.mum.x+Math.sin(a)*l;z=this.mum.z+Math.cos(a)*l;if(this.ok(x,z))break;if(i>6){x=this.mum.x;z=this.mum.z}}this.tx=x;this.tz=z;this.mode='go';this.t=rnd(1,3)}else if(this.mode==='go'&&this.t<-3)this.mode='look';return}
  // step out of the way of people and dogs
  for(const q of c.big){const dx=this.x-q.x,dz=this.z-q.z,d=Math.hypot(dx,dz);if(d<(q.r>1?1.3:.85)&&(q.v>.1||d<.45)&&this.mode!=='flee'){if(this.flee(q,d)){this.mode='flee';this.t=1.6;return}}}
  if(this.t>0)return;const r=Math.random();if(r<.52){this.mode='peck';this.t=rnd(3,8);return}if(r<.66){this.mode='look';this.t=rnd(1.5,4);return}for(let i=0;i<6;i++){const q=Math.random()<.55?[this.x+rnd(-.8,.8),this.z+rnd(-.6,.6)]:pick(ROAM.village.hen);const x=q[0]+rnd(-.25,.25),z=q[1]+rnd(-.25,.25);if(this.ok(x,z)){this.tx=x;this.tz=z;this.mode='go';this.t=22;return}}this.t=1}
 clearOf(dt,c){let mx=0,mz=0;const q=(x,z,r)=>{const ox=this.x-x,oz=this.z-z,d=Math.hypot(ox,oz)||.01,p=r+this.r-d;if(p>0){mx+=ox/d*p;mz+=oz/d*p}};for(const d of c.dogs)if(d.o.visible)for(const[l,r]of HULL)q(d.x+Math.sin(d.yaw)*l,d.z+Math.cos(d.yaw)*l,r);if(c.man.x<50)q(c.man.x,c.man.z,.2);for(const a of c.birds)if(a!==this&&a.o.visible)q(a.x,a.z,a.r*.8);const n=Math.hypot(mx,mz);if(n>1e-4){const k=(1-Math.exp(-dt*8))*Math.min(1,.1/n);this.x+=mx*k;this.z+=mz*k;return n}return 0}
 step(dt,c){this.think(dt,c);this.clearOf(dt,c);this.solid(dt);const ch=!!this.mum,s=this.s;if(this.mode==='go'||this.mode==='flee'){if(this.walk(dt,this.mode==='flee'?1.1:ch?.42:.26)){this.mode=Math.random()<.7?'peck':'look';this.t=rnd(2,6)}}else this.v*=Math.exp(-dt*10);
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
 async load(own){const[{GLTFLoader},SK]=await Promise.all([import('./lib/GLTFLoader.js'),import('./lib/SkeletonUtils.js')]);fetch('assets/walk.json').then(r=>r.json()).then(j=>MAP.set(j)).catch(()=>{});const L=new GLTFLoader(),q=n=>L.loadAsync('assets/'+n+'.glb').then(g=>g.scene).catch(()=>null);const[tan,black,hen,cock,chick]=await Promise.all(['dog_tan','dog_black','hen','rooster','chick'].map(q));
  const add=(K,g,x,z,s,o={})=>{if(!g)return null;const c=SK.clone(g),lt={value:new THREE.Vector3(1,1,1)};c.traverse(q=>{if(q.isMesh)q.material=q.material.clone()});const a=Object.assign(new K('',c,s),o);a.light=lt;a.r=K===Dog?.24:o.mum?.05:.13;c.traverse(q=>{if(q.isMesh)own?.(q.material,lt)});a.put(x,z);a.tx=x;a.tz=z;this.scene.add(a.o);this.all.push(a);(K===Dog?this.dogs:this.birds).push(a);return a};
  add(Dog,tan,-1.0,2.6,1,{i:0});add(Dog,black,-5.2,2.7,1,{i:1});const h=add(Bird,hen,-.3,1.9,1);add(Bird,hen,2.3,1.7,.95);add(Bird,hen,-5.4,2.0,1.04);add(Bird,cock,.6,2.5,1);for(let i=0;i<4;i++)add(Bird,chick,-.3+rnd(-.3,.3),1.9+rnd(-.2,.2),rnd(.95,1.1),{mum:h})}
 step(dt,T,E,man,st,area,shown,H){const night=E.h>=20.5||E.h<5.6,m={x:man.position.x,z:man.position.z,v:st.speed||(st.mode==='chop'?.2:0),r:st.mode==='chop'?1.25:.5,yaw:man.rotation.y},people=st.mode!=='sleep'&&st.area!=='farm';
  // the tan dog goes up to the farm with him
  const tan=this.dogs[0],where=st.area==='farm'?'farm':'village';if(tan&&tan.area!==where){tan.area=where;const p=where==='farm'?[1.95,-.75]:[-1,2.6];tan.put(...p);tan.tx=p[0];tan.tz=p[1];tan.mode='look';tan.bed=null;tan.t=3}
  const far={x:99,z:99,v:0,yaw:0},big=[people?m:far,...this.dogs.filter(d=>d.area!=='farm')];
  for(const a of this.all){const my=a.area||'village',on=area===my&&!((night||E.h>18.8)&&a instanceof Bird);a.o.visible=on;if(!on)continue;const me=(my==='farm')===(st.area==='farm')&&st.mode!=='sleep'?m:far;a.step(Math.min(dt,.05),{T,H,area:my,night:night&&my==='village',man:me,big,dogs:this.dogs.filter(d=>(d.area||'village')===my),birds:my==='village'&&!night?this.birds:[],hot:E.h>10.5&&E.h<16})}}
 // jump straight to where they would be at this hour
 settle(E){const n=E.h>=20.5||E.h<5.6;for(const d of this.dogs)if(n&&d.area!=='farm'){d.bed=d.i?[-4.35,.75]:[-1.75,.28];d.mode='sleep';d.put(...d.bed);[d.tx,d.tz]=d.bed;d.li=1;d.sl=1;d.si=0;d.v=0}else if(!n&&d.mode==='sleep'){d.mode='look';d.t=2;d.li=0;d.sl=0}}
}
export {Dog,Bird};
