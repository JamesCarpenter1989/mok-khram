// Leng's movement: recorded motion (CMU mocap) blended with tool handling solved by IK.
// Character space: +Z is where he faces, +Y up, metres, origin on the ground between his feet.
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),Q=()=>new THREE.Quaternion();
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t;
const SRC={Hips:'Hips',Spine:'Spine',Spine1:'Spine1',Spine2:'Spine1',Neck:'Neck1',Head:'Head'};
for(const s of['Left','Right'])for(const j of['Shoulder','Arm','ForeArm','Hand','UpLeg','Leg','Foot','Toe'])SRC[s+j]=s+(j==='Toe'?'ToeBase':j);
const KID={LeftArm:'LeftForeArm',LeftForeArm:'LeftHand',LeftUpLeg:'LeftLeg',LeftLeg:'LeftFoot',RightArm:'RightForeArm',RightForeArm:'RightHand',RightUpLeg:'RightLeg',RightLeg:'RightFoot'};
const mj=u=>{u=cl(u);return u*u*u*(10+u*(6*u-15))}; // smoothest start and stop
// where a hand can be, measured from its own shoulder: at = [out, up, forward] metres, dir = fingers, palm = way the palm faces (out = away from the body)
const HANG={at:[.066,-.464,.040],dir:[.02,-1,.20],palm:[-.92,0,-.30],curl:.75},
 HANG2={at:[.052,-.455,.085],dir:[.0,-1,.30],palm:[-.70,0,-.72],curl:.95},
 CUFF=[{at:[-.055,-.245,.285],dir:[-.80,-.02,.62],palm:[-.55,-.35,-.75],curl:.8},{at:[-.150,-.212,.318],dir:[-.78,-.42,.30],palm:[-.10,-.92,-.35],curl:1.5}],
 GEST=[ // small talking hands, elbows bent and close to the ribs
  {both:0,at:[.020,-.250,.262],dir:[-.10,.10,1],palm:[-.62,.78,0],curl:1.0},
  {both:1,at:[.030,-.272,.240],dir:[.10,.02,1],palm:[-.60,.80,.05],curl:.95},
  {both:0,at:[-.030,-.215,.262],dir:[-.42,.28,.90],palm:[-.85,.10,-.40],curl:1.35},
  {both:0,at:[.050,-.300,.225],dir:[.18,-.12,1],palm:[-.55,.83,.12],curl:.9},
  {both:1,at:[-.020,-.255,.250],dir:[-.45,.15,.90],palm:[-.80,.35,-.40],curl:1.2},
  {both:0,at:[.035,-.195,.255],dir:[.02,.45,.95],palm:[-.96,-.05,.10],curl:1.5}];
const FIN=['Thumb','Index','Middle','Ring','Pinky'];

// keyframe tracks: [time, ...values], eased between keys (4th arg 'in' accelerates for the strike)
// smooth motion through the keys without stopping at each one; 'in' marks a strike that arrives at full speed
function track(K,t){let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[i+1],h=b[0]-a[0],u=cl((t-a[0])/h),hit=k=>k&&k[k.length-1]==='in',o=[];
 for(let k=1;k<a.length;k++){if(typeof a[k]!=='number')continue;const sl=(p,q)=>p&&q?(q[k]-p[k])/(q[0]-p[0]):0,d=sl(a,b),d0=sl(K[i-1],a),d1=sl(b,K[i+2]),lim=(x,y)=>x*y<=0?0:2*x*y/(x+y);const m0=hit(a)?d*1.2:lim(d0,d),m1=hit(b)?d*1.7:lim(d,d1),u2=u*u,u3=u2*u;o.push((2*u3-3*u2+1)*a[k]+(u3-2*u2+u)*h*m0+(3*u2-2*u3)*b[k]+(u3-u2)*h*m1)}return o}

export class Body{
 constructor(root,clips){
  this.root=root;this.b={};this.dt=.03;root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert();
  root.traverse(o=>{if(o.isBone)this.b[o.name]=o});const b=this.b;
  this.names=Object.keys(SRC).filter(n=>b[n]);this.rest={};this.pos0={};
  const rq=new THREE.Quaternion().setFromRotationMatrix(inv);
  for(const n in b){this.rest[n]=rq.clone().multiply(b[n].getWorldQuaternion(Q()));this.pos0[n]=b[n].getWorldPosition(V()).applyMatrix4(inv);b[n].userData.q0=b[n].quaternion.clone();b[n].userData.p0=b[n].position.clone()}
  this.hipH=this.pos0.Hips.y;this.len={};for(const n in KID)this.len[n]=this.pos0[n].distanceTo(this.pos0[KID[n]]);
  this.ankle=this.pos0.LeftFoot.y;this.hipTop=0;
  this.hand={};for(const s of['Left','Right']){const w=this.pos0[s+'Hand'],iq=this.rest[s+'Hand'].clone().invert(),p=n=>(this.pos0[s+'Hand'+n+'1']||w).clone();
   const dir=p('Middle').sub(w).normalize(),across=p('Index').sub(p('Pinky')).normalize();if(!isFinite(across.x)||across.lengthSq()<.1)across.set(0,0,1);across.addScaledVector(dir,-across.dot(dir)).normalize();
   const palm=V().crossVectors(dir,across).multiplyScalar(s==='Left'?1:-1).normalize(); // out of the palm
   this.hand[s]={dir:dir.applyQuaternion(iq),across:across.applyQuaternion(iq),palm:palm.applyQuaternion(iq),L:p('Middle').distanceTo(w)||.09}}
  this.clips={};for(const n in clips.clips)this.clips[n]=this.prep(clips.clips[n],clips.joints,n==='idle');
  this.stride=this.prepWalk(clips.walk,clips.joints);
  {const w=this.stride,N=w.n;w.con=w.ank.map((a,s)=>a.map((p,i)=>{const q=a[(i+1)%N],r=a[(i+N-1)%N],v=(q.z-r.z)*N/2/w.stride;return p.y-w.min[s]<.022&&v<-.55&&v>-1.5?1:0}));
   // the moment each foot stands right under him: where a walk begins
   w.under=w.ank.map((a,s)=>{let b=0,m=9;a.forEach((p,i)=>{if(w.con[s][i]&&Math.abs(p.z)<m){m=Math.abs(p.z);b=i}});return b/N})}
  this.eyeOut=.085;this.eyeGap=.0011; // outward correction so his pupils sit centred between the lids
  this.t=0;this.w={work:1};this.mode='rake';this.talk=0;this.look=0;this.lookAt=V(0,1.5,3);this.lq=Q();this.morphs=[];root.traverse(o=>{if(o.morphTargetDictionary)this.morphs.push(o)});
  this.hands={Left:this.newHand(HANG),Right:this.newHand(HANG)};this.plant=[null,null];this.lean={from:.6,to:.6,t:9,next:5};this.gest={next:.4,on:0};this.lapv={at:.596,x:.010,y:.131,in:.18,dn:-.11,roll:.13,f:[[-.03,.04,.04],[-.02,.20,.10],[-.11,.11,.10],[-.19,.04,.10],[-.24,0,.08]]};
  this.tool={R:V(),L:V(),axis:V(0,1,0),wr:0,wl:0,pr:V(),kind:''};this.blink=2;this.mouth=0;this.gl=0;this.cur=null;this.fade=1;this.events=[];this.ct=2; // the chop clock must exist even if he starts chopping while listening
 }
 prep(c,joints,calm){
  const o={n:c.n,q:{},pos:c.pos.map(p=>V(...p))},z=c.zero;const hi=joints.indexOf('Hips');
  // average facing removed so every clip faces +Z
  const f=V();for(const q of c.q[hi])f.add(V(0,0,1).applyQuaternion(new THREE.Quaternion(...q)));const yaw=new THREE.Quaternion().setFromAxisAngle(V(0,1,0),-Math.atan2(f.x,f.z));
  o.pos.forEach(p=>p.applyQuaternion(yaw));
  for(const n of this.names){const s=SRC[n],i=joints.indexOf(s);let C=Q();
   if(KID[n]){const kid=SRC[KID[n]],a=V().subVectors(this.pos0[KID[n]],this.pos0[n]).normalize(),d=V(...z[kid]).sub(V(...z[s])).normalize();C.setFromUnitVectors(a,d)}
   else if(/Hand$/.test(n)){const S=n.slice(0,-4),a=V().subVectors(this.pos0[n],this.pos0[S+'ForeArm']).normalize(),d=V(...z[SRC[n]]).sub(V(...z[SRC[S+'ForeArm']])).normalize();C.setFromUnitVectors(a,d)}
   const R=C.multiply(this.rest[n]);o.q[n]=c.q[i].map(q=>yaw.clone().multiply(new THREE.Quaternion(...q)).multiply(R))}
  // standing about is slow: the recording's fine tremble is averaged out of it, or his clothes would shiver
  if(calm){const S=5,W=12,g=[];for(let d=-W;d<=W;d++)g.push(Math.exp(-d*d/(2*S*S)));const at=(i,d)=>{let k=i+d;if(k<0)k=-k;if(k>o.n-1)k=2*(o.n-1)-k;return k};
   for(const n of this.names){const A=o.q[n];o.q[n]=A.map((q,i)=>{let x=0,y=0,z=0,w=0;for(let d=-W;d<=W;d++){const r=A[at(i,d)],k=g[d+W]*(r.dot(q)<0?-1:1);x+=r.x*k;y+=r.y*k;z+=r.z*k;w+=r.w*k}return new THREE.Quaternion(x,y,z,w).normalize()})}
   const A=o.pos;o.pos=A.map((q,i)=>{const v=V();let t=0;for(let d=-W;d<=W;d++){v.addScaledVector(A[at(i,d)],g[d+W]);t+=g[d+W]}return v.divideScalar(t)})}
  const m=V();o.pos.forEach(p=>m.add(p));o.mean=m.multiplyScalar(1/o.n);return o}
 prepWalk(w,joints){const c={n:w.n,pos:w.hip,zero:w.zero,q:joints.map((_,i)=>w.q[i])},hi=joints.indexOf('Hips'),o={n:w.n,q:{}};
  for(const n of this.names){const s=SRC[n],i=joints.indexOf(s),z=w.zero;let C=Q();const dir=(a,b)=>V(...z[b]).sub(V(...z[a])).normalize();if(KID[n])C.setFromUnitVectors(V().subVectors(this.pos0[KID[n]],this.pos0[n]).normalize(),dir(s,SRC[KID[n]]));else if(/Hand$/.test(n)){const S=n.slice(0,-4);C.setFromUnitVectors(V().subVectors(this.pos0[n],this.pos0[S+'ForeArm']).normalize(),dir(SRC[S+'ForeArm'],SRC[n]))}
   const R=C.multiply(this.rest[n]);o.q[n]=w.q[i].map(q=>new THREE.Quaternion(...q).multiply(R))}
  const leg=this.len.LeftUpLeg+this.len.LeftLeg,k=o.k=leg/w.leg;o.stride=w.stride*k;o.hip=w.hip.map(p=>V(...p).multiplyScalar(k));o.ank=w.ankle.map(a=>a.map(p=>V(...p).multiplyScalar(k)));o.min=o.ank.map(a=>Math.min(...a.map(p=>p.y)));o.top=Math.max(...o.hip.map(p=>p.y));return o}
 sample(c,f,n,out){f=((f%c.n)+c.n)%c.n;const i=Math.floor(f),j=Math.min(i+1,c.n-1);return out.copy(c.q[n][i]).slerp(c.q[n][j],f-i)}

 // ---- poses: each returns {q:{bone:worldQuat}, hips:V, tool:{...}, feet:[L,R], ik}
 base(clip,f,k=1){const q={},c=this.clips[clip];for(const n of this.names)q[n]=this.sample(c,f,n,Q());if(k<1)for(const n of this.names)q[n].slerp(this.rest[n],1-k);
  const g=((f%c.n)+c.n)%c.n,i=Math.floor(g);return{q,hips:V().lerpVectors(c.pos[i],c.pos[Math.min(i+1,c.n-1)],g-i).sub(c.mean)}}
 ping(n,sp){const c=this.clips[n],L=c.n-2,x=(this.t*30*sp)%(2*L);return x<L?x:2*L-x} // back and forth: no jump
 calm(){const p=this.base('idle',this.ping('idle',.8),.55);p.hips.multiplyScalar(.35);return p}
 newHand(g){const f=a=>V(...a);return{a:f(g.at),d:f(g.dir),n:f(g.palm),c:g.curl,a0:f(g.at),d0:f(g.dir),n0:f(g.palm),c0:g.curl,a1:f(g.at),d1:f(g.dir),n1:f(g.palm),c1:g.curl,t:1,T:1}}
 moveHand(s,g,T,j=0){const h=this.hands[s],r=()=>(Math.random()-.5)*j;h.a0.copy(h.a);h.d0.copy(h.d);h.n0.copy(h.n);h.c0=h.c;h.a1.set(g.at[0]+r()*.05,g.at[1]+r()*.05,g.at[2]+r()*.04);h.d1.set(g.dir[0]+r()*.2,g.dir[1]+r()*.2,g.dir[2]);h.n1.set(...g.palm);h.c1=g.curl;h.t=0;h.T=T;h.g=g}
 // decides what his free hands do: hang, rest together in front, or talk. Runs every frame in every pose.
 gestures(dt,mode){const G=this.gest,talk=this.tk>.45,free=mode==='stand'||mode==='sit'||mode==='shop',only=mode==='rake'||mode==='chop'?['Left']:['Left','Right'];
  this.lv=lerp(this.lv||0,talk?(this.vt?this.vt[0]:0):0,1-Math.exp(-dt*7));G.next-=dt;
  if(mode==='walk'||mode==='farm'&&this.att<.6){if(G.on){for(const s of['Left','Right'])this.moveHand(s,HANG,.8);G.on=0}G.idle=HANG}
  else if(talk){if(G.idle===CUFF){G.idle=HANG;G.next=0}if(!G.was)G.next=Math.min(G.next,.15+Math.random()*.4);if(G.next<0){if(G.on&&Math.random()<.42){for(const s of only)this.moveHand(s,HANG,.95+Math.random()*.2,.4);G.on=0;G.next=1.3+Math.random()*1.6}
    else{let g;do g=GEST[Math.random()*GEST.length|0];while(g===G.last);G.last=g;const both=g.both&&only.length>1,s=only.length>1&&Math.random()<.62?'Right':'Left';for(const q of only){if(both||q===s)this.moveHand(q,g,.62+Math.random()*.22,q===s?.6:1);else if(this.hands[q].g!==HANG&&Math.random()<.7)this.moveHand(q,HANG,1.0,.4)}G.on=1;G.next=1.35+Math.random()*1.7}}}
  else{if(G.on||(G.idle===CUFF&&this.att>.5)){for(const s of['Left','Right'])this.moveHand(s,HANG,1.05);G.on=0;G.next=5+Math.random()*4;G.idle=HANG}
   if(G.next<0){G.next=8+Math.random()*7;if(G.idle===CUFF){for(const s of['Left','Right'])this.moveHand(s,HANG,1.15);G.idle=HANG}else if(mode==='stand'&&this.att<.3&&Math.random()<.4){this.moveHand('Left',CUFF[0],.95);this.moveHand('Right',CUFF[1],1.15);G.idle=CUFF;G.next=2.6+Math.random()}else{const s=Math.random()<.5?'Left':'Right';this.moveHand(s,this.hands[s].g===HANG2?HANG:HANG2,1.3,.4);G.idle=HANG}}}
  G.was=talk;
  for(const s of['Left','Right']){const h=this.hands[s];h.t=Math.min(1,h.t+dt/h.T);const e=mj(h.t);h.a.lerpVectors(h.a0,h.a1,e);h.a.z+=Math.sin(e*Math.PI)*.035*Math.min(1,h.a0.distanceTo(h.a1)*4);h.d.lerpVectors(h.d0,h.d1,e);h.n.lerpVectors(h.n0,h.n1,e);h.c=lerp(h.c0,h.c1,e)}}
 // weight on one leg, changing over now and then
 weight(p,dt,k=1){const L=this.lean;L.next-=dt;if(L.next<0){L.from=lerp(L.from,L.to,mj(L.t));L.to=(L.to>0?-1:1)*(.65+Math.random()*.35);L.t=0;L.next=9+Math.random()*9}L.t=Math.min(1,L.t+dt/1.5);const s=lerp(L.from,L.to,mj(L.t))*k,X=V(0,0,1),Y=V(0,1,0);
  // s>0: standing on his left leg (+x)
  p.hips.x+=.040*s;p.hips.y-=.010+.004*Math.abs(s);const rot=(n,a,ax)=>{if(p.q[n])p.q[n].premultiply(new THREE.Quaternion().setFromAxisAngle(ax,a))},up=['Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand'];
  rot('Hips',.036*s,X);rot('Hips',-.055*s,Y);const at={Spine:.45,Spine1:-.15,Spine2:-.62};up.forEach(n=>rot(n,(at[n]??(n==='Neck'?-.35:n==='Head'?0:-.62))*.036*s,X));
  const a=Math.max(0,s),b=Math.max(0,-s);p.feet=[V(.092+.040*b,0,-.012+.075*b),V(-.092-.040*a,0,-.012+.075*a)];p.toe=[.16+.24*b,-.16-.24*a];return s}
 bend(p,ang,axis,list){const a=axis,step=ang/list.length;let acc=0;const order=['Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand'];
  let r=0;for(const n of order){const at=list.indexOf(n);if(at>=0)r=(at+1)*step;else if(!['Hips','Spine','Spine1','Spine2'].includes(n))r=ang;const w=n==='Head'||n==='Neck'?r*.55:r;if(p.q[n])p.q[n].premultiply(new THREE.Quaternion().setFromAxisAngle(a,w))}}
 rakePose(att){
  const T=3.3,c=(this.rt=(this.rt||0)+this.dt*(1-att*.9))/T,u=c%1,n=Math.floor(c),pull=sm(.36,.92,u),reach=u<.36?sm(0,.34,u):1-pull; // 0 near, 1 far
  const sway=(k)=>Math.sin(k*1.7)*.34+Math.sin(k*.73+1)*.16,x=lerp(sway(n-1),sway(n),sm(0,.34,u));
  const lift=Math.sin(cl(u/.34)*Math.PI)*.10,p=this.calm();const R=reach*(1-att)+.55*att;
  p.hips.x+=x*.16;p.hips.z+=lerp(-.05,.07,R);p.hips.y+=-.035-.03*R;
  this.bend(p,lerp(.16,.42,R)*(1-att*.8),V(1,0,0),['Hips','Spine','Spine1','Spine2']);this.bend(p,(x*-.25-.1)*(1-att),V(0,1,0),['Spine','Spine1','Spine2']);
  const head=V(x-.05,-.03+lift*(1-att),lerp(.66,1.32,R)),top=V(-.13+x*.10,1.15-.05*R,lerp(.13,.33,R)),ax=V().subVectors(top,head).normalize();
  p.tool={kind:'rake',axis:ax,R:top.clone().addScaledVector(ax,-.05),L:top.clone().addScaledVector(ax,-.50),wr:1,wl:1-att,tip:head};
  if(u>.36&&this.lu<=.36&&att<.3)this.events.push('rake');this.lu=u;p.feet=[V(.15,0,.12),V(-.14,0,-.16)];p.toe=[.25,-.45];p.watch=V(x*.8,.1,.95);return p}
 chopPose(att,dt){ // set the log, both hands on the handle, lift, let the axe fall, settle
  const T=9.2,HIT=4.42;if(att<.5||(this.ct>2.3&&this.ct<5.2))this.ct=((this.ct??2)+dt)%T;const t=this.ct;
  const hold=t<2.1||t>6.6;att=hold?att:0;
  const p=this.base('idle',this.ping('idle',.6),.35);p.hips.multiplyScalar(.12);const br=Math.sin(this.t*1.7)*.008;
  const Z=[-.03,.965,.215,.075,-.72,.66];
  const A=track([[0,...Z],[1.8,...Z],[2.4,.0,.985,.235,.0,-.60,.78],[2.8,.0,1.0,.25,-.03,-.42,.90],[3.3,.0,1.18,.35,-.12,.40,.66],[3.8,.01,1.50,.27,-.05,.80,-.36],[4.08,.01,1.57,.25,-.02,.86,-.38],[4.24,.0,1.44,.36,0,.72,.62],[HIT,.0,.90,.31,0,-.32,.95,'in'],[4.50,.0,.885,.31,0,-.335,.945],[5.3,.0,.90,.29,0,-.36,.93],[6.1,-.01,.945,.235,.03,-.60,.78],[6.9,...Z],[T,...Z]],t);
  const B=V(A[0],A[1],A[2]),d=V(A[3],A[4],A[5]).normalize();
  const g=track([[0,.07],[2.0,.07],[2.45,.18],[2.9,.24],[3.4,.36],[3.9,.28],[HIT,.17,'in'],[5.3,.17],[6.1,.17],[6.9,.07],[T,.07]],t)[0];
  const L=track([[0,.10,-.015,0],[.45,.30,-.04,-.02],[.95,.74,-.20,.02],[1.25,.76,-.21,.02],[1.65,.30,-.04,.02],[2.0,.20,-.02,.0],[2.6,.13,-.02,0],[3.3,.05,-.01,.02],[3.9,-.06,.01,.0],[4.08,-.07,.015,.0],[4.24,.08,-.02,-.05],[HIT,.36,-.09,-.11,'in'],[4.6,.40,-.105,-.12],[5.3,.34,-.08,-.09],[6.2,.14,-.02,0],[T,.10,-.015,0]],t);
  this.bend(p,(L[0]+br)*(1-att*.8),V(1,0,0),['Hips','Spine','Spine1','Spine2']);p.hips.y+=L[1];p.hips.z+=L[2];
  const pick=sm(.4,.95,t)*(1-sm(1.55,2.0,t)); // left hand fetches the next log
  if(pick>0)this.bend(p,.28*sm(.35,.95,t)*(1-sm(1.2,1.65,t)),V(0,1,0),['Spine','Spine1','Spine2']);
  p.tool={kind:'axe',axis:d,R:B.clone().addScaledVector(d,g),L:B.clone().addScaledVector(d,.05),wr:1,wl:(1-att)*(1-pick)*sm(1.9,2.5,t)*(1-sm(6.0,6.7,t)),butt:B};
  const lg=track([[0,.52,.10,.30],[.95,.52,.13,.34],[1.2,.52,.14,.36],[1.6,.10,.50,.74],[1.85,.0,.42,.86],[T,0,.42,.86]],t);
  p.log={pos:V(lg[0],lg[1],lg[2]),show:t<HIT,held:t>.9&&t<1.85};if(pick>0){p.tool.pickL=V(lg[0]+.055,lg[1]+.05,lg[2]-.02);p.tool.wp=pick}
  p.feet=[V(.19,0,.06),V(-.19,0,-.05)];p.toe=[.22,-.25];p.watch=t<1.4?V(.5,.1,.4):V(0,.4,.86);
  if(this.pt<HIT&&t>=HIT)this.events.push('chop');if(this.pt<1.84&&t>=1.84&&t<2.2)this.events.push('set');if(this.pt>t)this.events.push('newlog');this.pt=t;return p}
 sitPose(talk,seat){
  const p=this.base('idle',this.ping('idle',.7),.5);p.sit=1;const br=Math.sin(this.t*1.5)*.007;p.hips.set(0,seat.y+.10-this.hipH,seat.z-.16);this.bend(p,.27+br-.07*talk+.012*Math.sin(this.t*.37),V(1,0,0),['Hips','Spine','Spine1','Spine2']);this.bend(p,.05*Math.sin(this.t*.23+1),V(0,1,0),['Spine','Spine1','Spine2']);
  p.feet=[V(.19,0,seat.z+.34),V(-.16,0,seat.z+.22)];p.toe=[.3,-.25];p.tool={kind:'',axis:V(0,1,0),R:V(),L:V(),wr:0,wl:0};p.lap=1;p.arms=1;p.watch=V(.4,.9,3);return p}
 walkPose(sp){const w=this.stride,N=w.n;this.ph=((this.ph??0)+this.dt*Math.max(sp,.02)/(w.stride*this.gait(sp)))%1;const f=this.ph*N,i=Math.floor(f)%N,j=(i+1)%N,u=f-Math.floor(f),g=this.gait(sp),q={},L=(a)=>V().lerpVectors(a[i],a[j],u);
  for(const n of this.names)q[n]=Q().copy(w.q[n][i]).slerp(w.q[n][j],u);
  // hands loose, shoulders a touch lazy
  for(const[n,a]of[['LeftArm',.055],['LeftForeArm',.055],['LeftHand',.055],['RightArm',-.10],['RightForeArm',-.10],['RightHand',-.10]])q[n].premultiply(new THREE.Quaternion().setFromAxisAngle(V(0,0,1),a));
  const p={q,arms:0,tool:{kind:'',axis:V(0,1,0),R:V(),L:V(),wr:0,wl:0},watch:V(Math.sin(this.t*.4)*1.2,1.38,5)};p.con=w.con.map(c=>c[i]);const h=L(w.hip);const drop=.018;
  p.hips=V(h.x,h.y-w.top+this.hipTop-drop,h.z*g);p.feet=[];p.sole=[];w.ank.forEach((a,s)=>{const k=L(a);p.feet.push(V(k.x,Math.max(0,k.y-w.min[s]-.004)*Math.min(1,.4+sp*.75),k.z*g))});p.step=1;return p}
 gait(sp){return Math.min(1.05,Math.max(.42,.35+sp*.62))} // shorter steps when slowing down or setting off
 standPose(talk){const p=this.base('idle',this.ping('idle',.8),.75);p.hips.multiplyScalar(.30);const s=this.weight(p,this.dt);const br=Math.sin(this.t*1.45);this.bend(p,.010*br*.6+.012*talk*Math.sin(this.t*1.1),V(1,0,0),['Spine1','Spine2']);this.bend(p,.045*Math.sin(this.t*.31)+.05*talk*Math.sin(this.t*.83),V(0,1,0),['Spine','Spine1','Spine2']);
  p.tool={kind:'',axis:V(0,1,0),R:V(),L:V(),wr:0,wl:0};p.arms=1;p.watch=V(.5*Math.sin(this.t*.21),1.45,4);return p}

 pickPose(att){ // coffee picking: his left hand holds a branch still, his right strips the cherries beside it and drops them in the basket
  const T=3.3,c=(this.kt=(this.kt||0)+this.dt*(1-att))/T,n=Math.floor(c),u=c-n,p=this.calm(),R=1-att,N=4,B=k=>V(.15+Math.sin(k*2.1)*.045,1.185+Math.sin(k*1.31+1)*.06,.455+Math.sin(k*.77)*.025);
  // every fourth handful he moves on to the next branch
  const g=Math.floor(n/N),mv=n%N===N-1?sm(.52,.98,u):0,branch=V().lerpVectors(B(g),B(g+1),mv);branch.y+=Math.sin(mv*Math.PI)*.045;branch.z-=Math.sin(mv*Math.PI)*.05;
  const at=k=>V(-.085+Math.sin(k*2.3)*.035,1.165+Math.sin(k*1.7+.6)*.055,.475+Math.sin(k*1.1)*.025),bag=V(-.080,1.125,.305),a=at(n),z=at(n+1);
  const out=mj((u-.02)/.27),back=mj((u-.60)/.24),go=u<.5?out:1-back,work=sm(.27,.34,u)*(1-sm(.56,.64,u)),drop=sm(.80,.87,u)*(1-sm(.94,1,u)),pull=work*(.5-.5*Math.cos((u-.29)*2*Math.PI/.105)); // three small pulls
  const me=V().lerpVectors(bag,u<.9?a:z,go);me.y+=Math.sin(go*Math.PI)*.055-pull*.016-drop*.018;me.z-=pull*.014;
  branch.y-=pull*.005;
  const D=V().lerpVectors(V(.30,-.80,.52),V(.20,-.05,1),go),PN=V().lerpVectors(V(.25,-.45,-.80),V(.62,-.74,.06),go);
  p.tool={kind:'pick',axis:V(0,1,0),R:me,L:branch,wr:0,wl:0,rest:R,dR:D,nR:PN,dL:V(-.34,.10,.94),nL:V(-.70,-.70,.10)};
  this.bend(p,(.13+.045*go)*R,V(1,0,0),['Spine','Spine1','Spine2']);this.bend(p,(.05-.05*go)*R,V(0,1,0),['Spine','Spine1','Spine2']);
  p.arms=att;p.pick=[R*(.80-.45*Math.sin(mv*Math.PI)),R*Math.max(.30,.52*work+.36*pull,(go>.02&&u>.56?.85:0)*(1-drop))*(1-.7*drop)];p.feet=[V(.13,0,.07),V(-.13,0,-.08)];p.toe=[.2,-.3];p.hips.y-=.012;
  p.watch=V().lerpVectors(V().lerpVectors(a,branch,.35),V(-.03,1.03,.30),sm(.70,.80,u)*(1-sm(.90,1,u))*.7);return p}
 sleepPose(wake){ // on his back, head turned to the room, one hand on his belly under the blanket
  const q={};for(const n of this.names)q[n]=this.rest[n].clone();const p={q,hips:V(0,0,0),tool:{kind:'',axis:V(0,1,0),R:V(-.02,1.02,.14),L:V(.25,.82,.0),wr:0,wl:0,rest:1},feet:[V(.15,0,-.01),V(-.11,.018,0)],toe:[.5,-.5],flat:1,watch:wake?null:V(-1.5,1.55,1.4)};
  const br=Math.sin(this.t*1.35)*.010;this.bend(p,br,V(1,0,0),['Spine1','Spine2']);return p}

 update(dt,st){ // st:{mode,attend,talk,seat,speed,ground(x,z)}
  this.dt=dt;this.t+=dt;this.asleep=st.mode==='sleep';const k=1-Math.exp(-dt*5.5);this.at1=lerp(this.at1??st.attend,st.attend,k);this.att=lerp(this.att||0,this.at1,k);this.tk=lerp(this.tk||0,st.talk,1-Math.exp(-dt*5));
  const make=m=>m==='rake'?this.rakePose(this.att):m==='chop'?this.chopPose(this.att,dt):m==='sit'?this.sitPose(this.tk,st.seat):m==='walk'?this.walkPose(st.speed):m==='farm'?this.pickPose(this.att):m==='sleep'?this.sleepPose(st.wake):this.standPose(this.tk);
  if(st.mode!==this.mode){this.from=this.asleep||this.mode==='sleep'?null:this.last;if(st.mode==='walk'){const s=(this.lean.to>0?0:1);this.ph=this.stride.under[s]}this.fade=0;this.mode=st.mode}
  let p=make(this.mode);
  this.gestures(dt,this.mode==='sit'?'sit':this.mode==='shop'?'stand':this.mode);if(p.tool.kind&&p.tool.kind!=='pick')p.arms=1;
  this.fade=Math.min(1,this.fade+dt/(this.mode==='walk'?.5:.75));
  if(this.from&&this.fade<1){const e=sm(0,1,this.fade),f=this.from;for(const n in p.q)p.q[n].copy(f.q[n].clone().slerp(p.q[n],e));p.hips.lerpVectors(f.hips,p.hips,e);
   for(const w of['wr','wl'])p.tool[w]=lerp(f.tool[w]*(f.tool.kind===p.tool.kind?1:0),p.tool[w],e);if(!p.tool.kind&&f.tool.kind){p.tool.wr=p.tool.wl=0}
   p.fk=p.feet?(f.feet?1:e):0;p.armk=(p.arms||0)*e;if(f.sit&&!p.sit)p.sit=0}else{p.fk=p.feet?1:0;p.armk=p.arms||0}
  this.last=p;this.solve(p,st,dt)}

 world(n){return this.wq[n]}
 solve(p,st,dt){
  const b=this.b,wq=this.wq={},wp=this.wp={};
  const g=st.ground||(()=>0);
  // forward pass in character space
  const fwd=()=>{const go=(o,pq,pp)=>{if(!o.isBone){o.children.forEach(c=>go(c,pq,pp));return}const n=o.name;let P;
     if(n==='Hips')P=V(p.hips.x,this.hipH+p.hips.y,p.hips.z);else P=o.userData.p0.clone().applyQuaternion(pq).add(pp);
     const q=p.q[n]?p.q[n]:pq.clone().multiply(o.userData.q0);wq[n]=q;wp[n]=P;for(const c of o.children)if(c.isBone)go(c,q,P)};
   const h=b.Hips;go(h,h.parent.getWorldQuaternion(Q()).premultiply(this.root.getWorldQuaternion(Q()).invert()),V())};
  // head and eyes toward whatever he is attending to
  if(this.hipTop===0){this.hipTop=.001}fwd();const to=V().copy(p.watch||this.lookAt).lerp(this.lookAt,p.flat?(st.wake?1:0):cl(st.attend*1.15)*(p.step?.8:1));{ // his gaze travels at a natural pace: it starts gently, whatever the distance to what he looked at before
   const o=V(0,1.52,.04),d1=V().subVectors(to,o);if(!this.lk)this.lk=to.clone();const d0=V().subVectors(this.lk,o),l0=Math.max(.05,d0.length()),l1=Math.max(.05,d1.length());d0.divideScalar(l0);d1.divideScalar(l1);const an=d0.angleTo(d1);
   this.gs=(this.gs||0)+(Math.min(an*5,3.4)-(this.gs||0))*(1-Math.exp(-dt*8));if(an>1e-4){const x=V().crossVectors(d0,d1);if(x.lengthSq()<1e-9)x.set(0,1,0);d0.applyAxisAngle(x.normalize(),Math.min(an,this.gs*dt))}
   this.lk.copy(o).addScaledVector(d0,l0+(l1-l0)*(1-Math.exp(-dt*5)))}
  this.gz=(this.gz??4)-dt;if(this.gz<0){this.gl=this.gl?0:1;this.gz=this.gl?.7+Math.random()*.9:3.5+Math.random()*4.5;this.gd=V((Math.random()<.5?-1:1)*(.5+Math.random()*.5),-.15-Math.random()*.35,0)}this.go=(this.go||V()).lerp(this.gl&&!p.flat?this.gd:V(),1-Math.exp(-dt*6));
  const hd=wp.Head.clone(),cur=V(0,0,1).applyQuaternion(wq.Head.clone().multiply(this.rest.Head.clone().invert())),want=V().subVectors(this.lk,hd.add(V(0,.08,0))).normalize();want.addScaledVector(this.go,.22*cl(this.att+(p.step?0:.6))).normalize();
  const nod=Math.sin(this.t*5.2)*.035*(st.nod||0)+Math.sin(this.t*2.3)*.02*this.tk;
  const ang=Math.min(this.mode==='farm'?lerp(.74,1.15,this.att):1.15,cur.angleTo(want)),ax=V().crossVectors(cur,want);if(ax.lengthSq()>1e-6){ax.normalize();const f=.90;for(const[n,w]of(this.mode==='farm'&&this.att<.98?[['Spine1',.10*(1-this.att)],['Spine2',lerp(.30,.12,this.att)],['Neck',lerp(.66,.45,this.att)],['Head',1]]:[['Spine2',.12],['Neck',.45],['Head',1]])){const r=new THREE.Quaternion().setFromAxisAngle(ax,ang*f*w);p.q[n]=r.multiply(p.q[n].clone())}}
  p.q.Head=new THREE.Quaternion().setFromAxisAngle(V(1,0,0),nod).multiply(p.q.Head);
  // keep the head level rather than rolled
  {const up=V(0,1,0).applyQuaternion(p.q.Head.clone().multiply(this.rest.Head.clone().invert())),fw=V(0,0,1).applyQuaternion(p.q.Head.clone().multiply(this.rest.Head.clone().invert())),rt=V().crossVectors(up,fw),roll=Math.asin(cl(rt.y,-1,1));p.q.Head.premultiply(new THREE.Quaternion().setFromAxisAngle(fw,-roll*.88))}
  // the neck stands up out of the shoulders: it may bend forward, hardly ever sideways
  if(!p.flat){const N0=V().subVectors(this.pos0.Head,this.pos0.Neck).normalize(),d=N0.clone().applyQuaternion(p.q.Neck.clone().multiply(this.rest.Neck.clone().invert())),ch=p.q.Spine2.clone().multiply(this.rest.Spine2.clone().invert()),side=V(1,0,0).applyQuaternion(ch);side.y*=.35;side.normalize();const e=d.clone().addScaledVector(side,-.88*d.dot(side)).normalize();p.q.Neck=new THREE.Quaternion().setFromUnitVectors(d,e).multiply(p.q.Neck)}
  fwd();
  const legs=[['Left',0],['Right',1]],T0=p.tool;
  if(p.feet&&p.fk>0&&!p.flat)this.footing(p,dt);else this.plant=[null,null];
  if(p.feet&&p.fk>0)for(const[s,i]of legs){const F=p.feet[i],tgt=V(F.x,(p.flat?F.y:g(F.x,F.z)+(F.y||0))+this.ankle,F.z),yaw=p.toe?p.toe[i]:0;this.ik(p,wp,wq,s+'UpLeg',s+'Leg',s+'Foot',tgt,V(Math.sin(yaw)*.8,.1,1),p.fk,1);if(p.step)continue;
    const fq=new THREE.Quaternion().setFromAxisAngle(V(0,1,0),yaw).multiply(this.rest[s+'Foot']);const fl=p.fk*(p.flat?1:this.plant[i].flat);p.q[s+'Foot'].slerp(fq,fl);if(p.q[s+'Toe'])p.q[s+'Toe'].slerp(new THREE.Quaternion().setFromAxisAngle(V(0,1,0),yaw).multiply(this.rest[s+'Toe']),fl)}
  if(p.armk>0||T0.kind){fwd();this.freeArms(p,wp,wq,p.armk)}
  // hands
  const T=p.tool;this.T=T;
  const grip=(s,pt,axis,w,flip)=>{if(w<=.01)return;const h=this.hand[s],e=wp[s+'ForeArm'],sh=wp[s+'Arm'];
    if(T.kind==='axe'||T.kind==='rake'){const r=this.len[s+'Arm']+this.len[s+'ForeArm']+.035,q=V().subVectors(pt,sh),b=q.dot(axis),c=q.lengthSq()-r*r;if(c>0){const D=b*b-c;pt=pt.clone().addScaledVector(axis,D>0?(b>0?-b+Math.sqrt(D):-b-Math.sqrt(D)):-b)}}
    let hd=V().subVectors(pt,e);hd.addScaledVector(axis,-hd.dot(axis));if(hd.lengthSq()<1e-4)hd.set(0,0,1);hd.normalize();const ac=axis.clone().multiplyScalar(flip),pn=V().crossVectors(hd,ac).multiplyScalar(s==='Left'?1:-1).normalize();
    const m0=new THREE.Matrix4().makeBasis(h.dir,h.across,V().crossVectors(h.dir,h.across)),m1=new THREE.Matrix4().makeBasis(hd,ac,V().crossVectors(hd,ac)),R=new THREE.Quaternion().setFromRotationMatrix(m1.multiply(m0.transpose()));
    const wrist=pt.clone().addScaledVector(hd,-h.L*.92).addScaledVector(pn,-.028);const out=V((s==='Left'?1:-1)*.75,-.75,-.35);
    this.ik(p,wp,wq,s+'Arm',s+'ForeArm',s+'Hand',wrist,out,w,0);p.q[s+'Hand']=p.q[s+'Hand'].clone().slerp(R,w)};
  if(T.kind&&T.kind!=='pick'){grip('Right',T.R,T.axis,T.wr,T.kind==='axe'?1:1);if(T.wp>0)grip('Left',T.pickL,V(0,1,0),T.wp,1);else grip('Left',T.L,T.axis,T.wl,1)}
  if(T.kind==='pick'){for(const[s,pt,i]of[['Left',T.L,0],['Right',T.R,1]]){const k=s==='Left'?1:-1;const pn=V().copy(s==='Left'?T.nL:T.nR),dr=V().copy(s==='Left'?T.dL:T.dR).normalize();if(T.rest>.002){this.ik(p,wp,wq,s+'Arm',s+'ForeArm',s+'Hand',pt.clone().addScaledVector(dr,-this.hand[s].L*.95),V(k*.42,-1,-.30),T.rest,0);pn.addScaledVector(dr,-pn.dot(dr)).normalize();this.orient(p,s,dr,pn,T.rest)}}}
  else if(T.rest>0&&p.flat){for(const[s,pt]of[['Left',T.L],['Right',T.R]])this.ik(p,wp,wq,s+'Arm',s+'ForeArm',s+'Hand',pt,V(s==='Left'?.9:-.9,-.2,-.3),T.rest*.9,0)}
  // write local rotations
  fwd();const inv=Q();for(const n in p.q){const o=b[n];if(!o)continue;const par=o.parent,pq=wq[par.name]||par.getWorldQuaternion(Q()).premultiply(this.root.getWorldQuaternion(Q()).invert());o.quaternion.copy(inv.copy(pq).invert().multiply(p.q[n]))}
  const hp=b.Hips,par=hp.parent;hp.position.copy(par.worldToLocal(this.root.localToWorld(V(p.hips.x,this.hipH+p.hips.y,p.hips.z))));
  this.fingers(T,p);this.face(dt,st,wq,wp)}

 // feet are planted in the world. Standing, they stay put until he has turned or moved enough, then one foot steps at a time.
 footing(p,dt){const M=this.root.matrixWorld,yaw0=Math.atan2(M.elements[8],M.elements[10]),W=(x,z)=>V(x,0,z).applyMatrix4(M),IM=M.clone().invert(),wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),want=p.feet.map((f,i)=>{const w=W(f.x,f.z);return{x:w.x,z:w.z,y:yaw0+(p.toe?p.toe[i]:0)}}),P=this.plant;
  for(let i=0;i<2;i++){const w=want[i];if(!P[i]||Math.hypot(P[i].x-w.x,P[i].z-w.z)>1.1)P[i]={x:w.x,z:w.z,yaw:w.y,ox:0,oz:0,u:1,flat:p.step?0:1,h:0,lock:0}}
  if(p.step){for(let i=0;i<2;i++){const k=P[i],w=want[i];if(!k.walk){k.ox=k.x-w.x;k.oz=k.z-w.z;k.walk=1;k.lock=0}
     if(p.con[i]){if(!k.lock){k.lock=1;k.x=w.x+k.ox;k.z=w.z+k.oz}k.ox=k.x-w.x;k.oz=k.z-w.z;const d=Math.hypot(k.ox,k.oz),m=.22;if(d>m){const q=Math.max(m/d,Math.exp(-dt*3.5));k.ox*=q;k.oz*=q}}else{k.lock=0;const e=Math.exp(-dt*8);k.ox*=e;k.oz*=e}
     k.x=w.x+k.ox;k.z=w.z+k.oz;k.yaw=w.y;k.flat*=Math.exp(-dt*9);k.h=p.feet[i].y+(k.h0||0);k.h0=(k.h0||0)*Math.exp(-dt*10);k.u=1;const l=V(k.x,0,k.z).applyMatrix4(IM);p.feet[i].x=l.x;p.feet[i].z=l.z;p.feet[i].y=k.h}return}
  const err=want.map((w,i)=>P[i].u<1?-1:Math.hypot(P[i].x-w.x,P[i].z-w.z)/.055+Math.abs(wrap(w.y-P[i].yaw))/.30+(P[i].h>.012?1:0)),busy=P.some(k=>k.u<.72);if(!busy){const i=err[0]>=err[1]?0:1;if(err[i]>1){const k=P[i],w=want[i];Object.assign(k,{u:0,x0:k.x,z0:k.z,y0:k.yaw,hh:k.h||0});k.T=.34+.20*Math.min(1,Math.hypot(k.x-w.x,k.z-w.z)*2)}}
  for(let i=0;i<2;i++){const k=P[i],w=want[i];k.walk=0;k.lock=0;k.flat+=(1-k.flat)*(1-Math.exp(-dt*11));if(k.u<1){k.u=Math.min(1,k.u+dt/k.T);const e=mj(k.u),d=Math.hypot(w.x-k.x0,w.z-k.z0);k.x=lerp(k.x0,w.x,e);k.z=lerp(k.z0,w.z,e);k.yaw=k.y0+wrap(w.y-k.y0)*e;k.h=k.hh*(1-sm(0,.6,k.u))+Math.sin(Math.PI*e)*(.022+.05*Math.min(1,d*2.2))}else k.h*=Math.exp(-dt*12);
   const l=V(k.x,0,k.z).applyMatrix4(IM);p.feet[i].set(l.x,k.h,l.z);p.toe=p.toe||[0,0];p.toe[i]=wrap(k.yaw-yaw0)}}
 // free arms: each hand has a place relative to its shoulder; the elbow follows, the forearm shares the turn of the wrist
 freeArms(p,wp,wq,w){const ch=new THREE.Quaternion().slerp(p.q.Spine2.clone().multiply(this.rest.Spine2.clone().invert()),.75),R=1-this.tk;
  for(const s of['Left','Right']){const k=s==='Left'?1:-1,h=this.hands[s],S=wp[s+'Arm'],i0=k>0?0:2.1,m=a=>V(a.x*k,a.y,a.z),a=m(h.a),d=m(h.d),n=m(h.n);let pole=V(k*.30,-.55,-.75);
   // life: slow drift, and the hand marks the words
   const act=cl((h.a.y+.44)/.15);a.x+=.006*Math.sin(this.t*.53+i0);a.z+=.010*Math.sin(this.t*.41+i0*2)+.012*act*Math.sin(this.t*2.3+i0);a.y+=act*(.045*(this.lv||0)+.008*Math.sin(this.t*3.1+i0));d.y+=act*.25*(this.lv||0);
   let tgt=S.clone().add(a.applyQuaternion(ch));d.applyQuaternion(ch);n.applyQuaternion(ch);
   if(p.lap){const e=1-act;(this.lapk=this.lapk||{})[s]=e;const u=wp[s+'UpLeg'],l=wp[s+'Leg'],c=this.lapv,q=V().lerpVectors(u,l,c.at+(k>0?0:.05)).add(V(-k*c.x,c.y,0)),f=V().subVectors(l,u).normalize();tgt.lerp(q,e);d.lerp(f.clone().add(V(-k*c.in,c.dn,0)),e);n.lerp(V(k*c.roll,-1,0),e);pole.lerp(p.cook?V(k*.95,-.62,-.34):V(k*.75,-.25,-.55),e)}
   d.normalize();n.addScaledVector(d,-n.dot(d)).normalize();
   this.ik(p,wp,wq,s+'Arm',s+'ForeArm',s+'Hand',tgt,pole,w,0);
   this.orient(p,s,d,n,w)}}
 orient(p,s,d,n,w){const k=s==='Left'?1:-1;
   const H=this.hand[s],ac=k>0?V().crossVectors(n,d):V().crossVectors(d,n),B=(x,y)=>new THREE.Matrix4().makeBasis(x,y,V().crossVectors(x,y)),Q1=new THREE.Quaternion().setFromRotationMatrix(B(d,ac).multiply(B(H.dir,H.across).transpose()));
   const fa=p.q[s+'ForeArm'],rel=this.rest[s+'ForeArm'].clone().invert().multiply(this.rest[s+'Hand']),D=Q1.clone().multiply(fa.clone().multiply(rel).invert()),ax=V().subVectors(this.pos0[s+'Hand'],this.pos0[s+'ForeArm']).normalize().applyQuaternion(fa.clone().multiply(this.rest[s+'ForeArm'].clone().invert())),pr=D.x*ax.x+D.y*ax.y+D.z*ax.z;let tw=2*Math.atan2(pr,D.w);tw=Math.atan2(Math.sin(tw),Math.cos(tw));
   fa.premultiply(new THREE.Quaternion().setFromAxisAngle(ax,tw*.5*w));p.q[s+'Hand']=p.q[s+'Hand'].clone().slerp(Q1,w)}

 ik(p,wp,wq,a,m,e,tgt,pole,w,leg){const A=wp[a],la=this.len[a],lb=this.len[m],d=V().subVectors(tgt,A);const far=(la+lb)*.9995,so=leg?.014:.006;let D=Math.max(.12,d.length());if(D>far-so)D=far-so*Math.exp(-(D-far+so)/so);/* eases into a straight limb, so the knee cannot flick */d.normalize();
  const c=cl((la*la+D*D-lb*lb)/(2*la*D),-1,1),pl=pole.clone().addScaledVector(d,-pole.dot(d)).normalize(),M=A.clone().addScaledVector(d,la*c).addScaledVector(pl,la*Math.sqrt(1-c*c)),E=A.clone().addScaledVector(d,D);
  const set=(n,k,dir)=>{const r0=V().subVectors(this.pos0[k],this.pos0[n]).normalize(),now=r0.clone().applyQuaternion(p.q[n].clone().multiply(this.rest[n].clone().invert())),R=new THREE.Quaternion().setFromUnitVectors(now,dir).multiply(p.q[n]);
    // twist so the joint hinge matches the bend plane
    const h0=leg?V(1,0,0):null;if(h0){const hn=h0.applyQuaternion(R.clone().multiply(this.rest[n].clone().invert())),hw=V().crossVectors(pl,d).multiplyScalar(-1).normalize();hn.addScaledVector(dir,-hn.dot(dir)).normalize();hw.addScaledVector(dir,-hw.dot(dir)).normalize();if(hw.dot(hn)<0)hw.negate();R.premultiply(new THREE.Quaternion().setFromUnitVectors(hn,hw))}
    p.q[n]=p.q[n].clone().slerp(R,w)};
  set(a,m,V().subVectors(M,A).normalize());set(m,e,V().subVectors(E,M).normalize())}

 fingers(T,p){for(const s of['Left','Right']){const h=this.hand[s],w0=p.pick?p.pick[s==='Left'?0:1]*.72:s==='Right'?T.wr:Math.max(T.wl||0,T.wp||0),w=(this.fw=this.fw||{})[s]=lerp(this.fw[s]??w0,w0,1-Math.exp(-this.dt*14)),k=s==='Left'?1:-1;const ax=h.across;
   for(const f of FIN)for(let i=1;i<4;i++){const o=this.b[s+'Hand'+f+i];if(!o)continue;const thumb=f==='Thumb',i0=FIN.indexOf(f);let relax=((.14+.05*i0)*(i===1?1:1.25)+.03*Math.sin(this.t*.7+i0))*lerp(1,this.hands[s].c,p.armk||0),grip=T.wp>0&&s==='Left'?[.45,.5,.35][i-1]:[1.05,1.15,.75][i-1];if(p.lap){const e=(this.lapk?.[s]||0)*(p.armk||0);relax=lerp(relax,(this.lapv.f?.[i0]?.[i-1]??.1)+.02*Math.sin(this.t*.6+i0),e)}let a=lerp(relax,grip,w||0);if(thumb)a=lerp(.08,[.25,.45,.5][i-1],w||0);
     // rotate about the knuckle line, expressed in the finger's own rest frame
     const l=ax.clone().applyQuaternion(this.rest[s+'Hand']).applyQuaternion(this.rest[o.name].clone().invert());const q=new THREE.Quaternion().setFromAxisAngle(l.normalize(),-a*k*(thumb?.6:1));if(thumb&&i===1){const c=V().crossVectors(h.across,h.dir).applyQuaternion(this.rest[s+'Hand']).applyQuaternion(this.rest[o.name].clone().invert()).normalize();q.premultiply(new THREE.Quaternion().setFromAxisAngle(c,.36*(1-(w||0))))}o.quaternion.copy(o.userData.q0).multiply(q)}}}

 face(dt,st,wq,wp){ // blink, eye aim, lip movement, small expressions
  this.blink-=dt;if(this.blink<-.16)this.blink=1.6+Math.random()*3.6;this.lid=lerp(this.lid||0,this.asleep?(st.wake?.42:1):0,1-Math.exp(-dt*(this.asleep?2.2:8)));const bl=Math.max(this.lid,this.asleep?0:.13+.03*Math.sin(this.t*.19),this.blink<0?Math.sin(cl(-this.blink/.16)*Math.PI):0);
  const sp=st.voice?1:0;this.syl=(this.syl||0)-dt;if(this.syl<0){this.syl=.09+Math.random()*.11;const lv=st.level>=0?st.level:-1;this.vt=sp?[lv>=0?lv*.75:Math.random()<.16?.03:.18+Math.random()*.42,Math.random(),Math.random()]:[0,0,0]}if(sp&&st.level>=0)this.vt[0]=st.level*.75;
  this.v=this.v||[0,0,0];for(let i=0;i<3;i++)this.v[i]=lerp(this.v[i],this.vt[i]*sp,1-Math.exp(-dt*19));const[j,ro,wi]=this.v;const smile=lerp(this.sm||0,Math.max(st.smile||0,this.asleep?0:.20+.10*Math.sin(this.t*.23)),1-Math.exp(-dt*3));this.sm=smile;
  const effort=this.mode==='chop'&&this.ct>3.5&&this.ct<4.7?sm(3.6,4.1,this.ct)*(1-sm(4.42,4.7,this.ct))*.7:0;
  const m={jawOpen:j*.62+effort*.06,mouthFunnel:ro*j*.55,mouthPucker:ro*(1-wi)*j*.4,mouthLowerDown_L:j*.35,mouthLowerDown_R:j*.35,mouthUpperUp_L:j*.16,mouthUpperUp_R:j*.16,mouthStretch_L:wi*j*.25,mouthStretch_R:wi*j*.25,mouthSmile_L:smile*.42*(1-j*.4),mouthSmile_R:smile*.40*(1-j*.4),cheekSquint_L:smile*.35,cheekSquint_R:smile*.35,eyeSquint_L:.16+smile*.30+effort*.5,eyeSquint_R:.16+smile*.30+effort*.5,browInnerUp:Math.max(0,Math.sin(this.t*.8+j*2))*.18*this.tk,browOuterUp_L:.12*this.tk*wi,browOuterUp_R:.12*this.tk*wi,browDown_L:.10+effort*.5,browDown_R:.10+effort*.5,mouthPress_L:effort*.5,mouthPress_R:effort*.5,eyeBlink_L:bl,eyeBlink_R:bl};
  for(const o of this.morphs)for(const k in m){let i=o.morphTargetDictionary[k];if(i===undefined)i=o.morphTargetDictionary[k.replace('_L','Left').replace('_R','Right')];if(i!==undefined)o.morphTargetInfluences[i]=m[k]}
  const H=wq.Head.clone().multiply(this.rest.Head.clone().invert());for(const n of['EyeL','EyeR']){const o=this.b[n];if(!o)continue;const d=V().subVectors(this.lk,wp[n]).normalize().applyQuaternion(H.clone().invert());const y=cl(Math.atan2(d.x,d.z),-.34,.34)+Math.sin(this.t*.63)*Math.sin(this.t*1.9)*.02,x=cl(-Math.asin(cl(d.y,-1,1)),-.35,.35);const sd=n==='EyeL'?1:-1,r=new THREE.Quaternion().setFromEuler(new THREE.Euler(x,y+sd*this.eyeOut,0,'YXZ'));o.position.copy(o.userData.p0);o.position.x+=sd*this.eyeGap;
    const e=this.rest[n],pr=this.rest[o.parent.name];o.quaternion.copy(pr.clone().invert().multiply(r).multiply(e))}}
}

// simple jointed figure with the same skeleton, used until the real model has loaded and in tests
export function standIn(){
 const P={Hips:[0,.93,0],Spine:[0,1.03,0],Spine1:[0,1.15,-.01],Spine2:[0,1.28,-.01],Neck:[0,1.45,-.01],Head:[0,1.53,.01],EyeL:[.031,1.60,.09],EyeR:[-.031,1.60,.09]};
 for(const[s,k]of[['Left',1],['Right',-1]]){Object.assign(P,{[s+'Shoulder']:[.03*k,1.41,0],[s+'Arm']:[.175*k,1.41,-.01],[s+'ForeArm']:[.33*k,1.19,-.01],[s+'Hand']:[.47*k,.99,.02],[s+'UpLeg']:[.09*k,.90,0],[s+'Leg']:[.10*k,.49,.01],[s+'Foot']:[.105*k,.075,-.02],[s+'Toe']:[.115*k,.02,.10]});
  const d=[.14*k,-.20,.03],l=Math.hypot(...d),u=d.map(x=>x/l);['Index','Middle','Ring','Pinky'].forEach((f,i)=>{for(let j=1;j<4;j++){const r=.085+(j-1)*.028;P[s+'Hand'+f+j]=[.47*k+u[0]*r,.99+u[1]*r,.02+u[2]*r+(.03-.02*i)]}});for(let j=1;j<4;j++)P[s+'HandThumb'+j]=[.47*k+u[0]*(.02+.028*j),.99+u[1]*(.02+.028*j),.02+.03+.012*j]}
 const par={Spine:'Hips',Spine1:'Spine',Spine2:'Spine1',Neck:'Spine2',Head:'Neck',EyeL:'Head',EyeR:'Head'};for(const s of['Left','Right']){Object.assign(par,{[s+'Shoulder']:'Spine2',[s+'Arm']:s+'Shoulder',[s+'ForeArm']:s+'Arm',[s+'Hand']:s+'ForeArm',[s+'UpLeg']:'Hips',[s+'Leg']:s+'UpLeg',[s+'Foot']:s+'Leg',[s+'Toe']:s+'Foot'});for(const f of FIN)for(let j=1;j<4;j++)par[s+'Hand'+f+j]=j===1?s+'Hand':s+'Hand'+f+(j-1)}
 const g=new THREE.Group(),B={};for(const n in P){B[n]=new THREE.Bone();B[n].name=n}for(const n in P){const q=par[n],o=q?P[q]:[0,0,0];B[n].position.set(P[n][0]-o[0],P[n][1]-o[1],P[n][2]-o[2]);(q?B[q]:g).add(B[n])}
 const mt=c=>new THREE.MeshStandardMaterial({color:c,roughness:.8});const skin=mt('#a0693f'),coat=mt('#4a5238'),jean=mt('#35506e'),dk=mt('#111');
 for(const n in P){const q=par[n];if(!q||/Eye/.test(n))continue;const a=new THREE.Vector3(...P[n]).sub(new THREE.Vector3(...P[q])),l=a.length();const r=/Finger|Index|Middle|Ring|Pinky|Thumb/.test(n)?.008:/Leg|Foot/.test(n)?.06:/Spine/.test(n)?.13:.042;const m=new THREE.Mesh(new THREE.CapsuleGeometry(r,l,4,10),/Hand/.test(n)&&r<.01?skin:/Leg|Foot|Toe/.test(n)?jean:coat);m.position.copy(a).multiplyScalar(.5);m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),a.clone().normalize());m.castShadow=m.receiveShadow=true;B[q].add(m)}
 const h=new THREE.Mesh(new THREE.SphereGeometry(.1,24,18),skin);h.scale.set(.85,1.15,1);h.position.set(0,.09,.01);h.castShadow=true;B.Head.add(h);const hr=new THREE.Mesh(new THREE.SphereGeometry(.104,24,12,0,7,0,1.4),dk);hr.position.set(0,.11,0);B.Head.add(hr);const no=new THREE.Mesh(new THREE.ConeGeometry(.012,.03,8),skin);no.rotation.x=1.6;no.position.set(0,.07,.115);B.Head.add(no);
 return g}
