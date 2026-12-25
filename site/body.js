// Leng's movement: recorded motion (CMU mocap) blended with tool handling solved by IK.
// Character space: +Z is where he faces, +Y up, metres, origin on the ground between his feet.
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),Q=()=>new THREE.Quaternion();
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},lerp=(a,b,t)=>a+(b-a)*t;
const SRC={Hips:'Hips',Spine:'Spine',Spine1:'Spine1',Spine2:'Spine1',Neck:'Neck1',Head:'Head'};
for(const s of['Left','Right'])for(const j of['Shoulder','Arm','ForeArm','Hand','UpLeg','Leg','Foot','Toe'])SRC[s+j]=s+(j==='Toe'?'ToeBase':j);
const KID={LeftArm:'LeftForeArm',LeftForeArm:'LeftHand',LeftUpLeg:'LeftLeg',LeftLeg:'LeftFoot',RightArm:'RightForeArm',RightForeArm:'RightHand',RightUpLeg:'RightLeg',RightLeg:'RightFoot'};
const FIN=['Thumb','Index','Middle','Ring','Pinky'];

// keyframe tracks: [time, ...values], eased between keys (4th arg 'in' accelerates for the strike)
// smooth motion through the keys without stopping at each one; 'in' marks a strike that arrives at full speed
function track(K,t){let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[i+1],h=b[0]-a[0],u=cl((t-a[0])/h),hit=k=>k&&k[k.length-1]==='in',o=[];
 for(let k=1;k<a.length;k++){if(typeof a[k]!=='number')continue;const sl=(p,q)=>p&&q?(q[k]-p[k])/(q[0]-p[0]):0,d=sl(a,b),d0=sl(K[i-1],a),d1=sl(b,K[i+2]),lim=(x,y)=>x*y<=0?0:2*x*y/(x+y);const m0=hit(a)?d*1.2:lim(d0,d),m1=hit(b)?d*1.7:lim(d,d1),u2=u*u,u3=u2*u;o.push((2*u3-3*u2+1)*a[k]+(u3-2*u2+u)*h*m0+(3*u2-2*u3)*b[k]+(u3-u2)*h*m1)}return o}

export class Body{
 constructor(root,clips){
  this.root=root;this.b={};root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert();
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
  this.clips={};for(const n in clips.clips)this.clips[n]=this.prep(clips.clips[n],clips.joints);
  this.stride=this.prepWalk(clips.walk,clips.joints);
  this.eyeOut=.085;this.eyeGap=.0011; // outward correction so his pupils sit centred between the lids
  this.t=0;this.w={work:1};this.mode='rake';this.talk=0;this.look=0;this.lookAt=V(0,1.5,3);this.lq=Q();this.morphs=[];root.traverse(o=>{if(o.morphTargetDictionary)this.morphs.push(o)});
  this.tool={R:V(),L:V(),axis:V(0,1,0),wr:0,wl:0,pr:V(),kind:''};this.blink=2;this.mouth=0;this.gl=0;this.cur=null;this.fade=1;this.events=[];
 }
 prep(c,joints){
  const o={n:c.n,q:{},pos:c.pos.map(p=>V(...p))},z=c.zero;const hi=joints.indexOf('Hips');
  // average facing removed so every clip faces +Z
  const f=V();for(const q of c.q[hi])f.add(V(0,0,1).applyQuaternion(new THREE.Quaternion(...q)));const yaw=new THREE.Quaternion().setFromAxisAngle(V(0,1,0),-Math.atan2(f.x,f.z));
  o.pos.forEach(p=>p.applyQuaternion(yaw));
  for(const n of this.names){const s=SRC[n],i=joints.indexOf(s);let C=Q();
   if(KID[n]){const kid=SRC[KID[n]],a=V().subVectors(this.pos0[KID[n]],this.pos0[n]).normalize(),d=V(...z[kid]).sub(V(...z[s])).normalize();C.setFromUnitVectors(a,d)}
   else if(/Hand$/.test(n)){const S=n.slice(0,-4),a=V().subVectors(this.pos0[n],this.pos0[S+'ForeArm']).normalize(),d=V(...z[SRC[n]]).sub(V(...z[SRC[S+'ForeArm']])).normalize();C.setFromUnitVectors(a,d)}
   const R=C.multiply(this.rest[n]);o.q[n]=c.q[i].map(q=>yaw.clone().multiply(new THREE.Quaternion(...q)).multiply(R))}
  const m=V();o.pos.forEach(p=>m.add(p));o.mean=m.multiplyScalar(1/o.n);return o}
 prepWalk(w,joints){const c={n:w.n,pos:w.hip,zero:w.zero,q:joints.map((_,i)=>w.q[i])},hi=joints.indexOf('Hips'),o={n:w.n,q:{}};
  for(const n of this.names){const s=SRC[n],i=joints.indexOf(s),z=w.zero;let C=Q();const dir=(a,b)=>V(...z[b]).sub(V(...z[a])).normalize();if(KID[n])C.setFromUnitVectors(V().subVectors(this.pos0[KID[n]],this.pos0[n]).normalize(),dir(s,SRC[KID[n]]));else if(/Hand$/.test(n)){const S=n.slice(0,-4);C.setFromUnitVectors(V().subVectors(this.pos0[n],this.pos0[S+'ForeArm']).normalize(),dir(SRC[S+'ForeArm'],SRC[n]))}
   const R=C.multiply(this.rest[n]);o.q[n]=w.q[i].map(q=>new THREE.Quaternion(...q).multiply(R))}
  const leg=this.len.LeftUpLeg+this.len.LeftLeg,k=o.k=leg/w.leg;o.stride=w.stride*k;o.hip=w.hip.map(p=>V(...p).multiplyScalar(k));o.ank=w.ankle.map(a=>a.map(p=>V(...p).multiplyScalar(k)));o.min=o.ank.map(a=>Math.min(...a.map(p=>p.y)));o.top=Math.max(...o.hip.map(p=>p.y));return o}
 sample(c,f,n,out){f=((f%c.n)+c.n)%c.n;const i=Math.floor(f),j=Math.min(i+1,c.n-1);return out.copy(c.q[n][i]).slerp(c.q[n][j],f-i)}

 // ---- poses: each returns {q:{bone:worldQuat}, hips:V, tool:{...}, feet:[L,R], ik}
 base(clip,f,k=1){const q={},c=this.clips[clip];for(const n of this.names)q[n]=this.sample(c,f,n,Q());if(k<1)for(const n of this.names)q[n].slerp(this.rest[n],1-k);
  const i=Math.floor(((f%c.n)+c.n)%c.n);return{q,hips:V((c.pos[i].x-c.mean.x),(c.pos[i].y-c.mean.y),(c.pos[i].z-c.mean.z))}}
 ping(n,sp){const c=this.clips[n],L=c.n-2,x=(this.t*30*sp)%(2*L);return x<L?x:2*L-x} // back and forth: no jump
 calm(){const p=this.base('talk2',this.ping('talk2',.55),.55);p.hips.multiplyScalar(.25);return p}
 bend(p,ang,axis,list){const a=axis,step=ang/list.length;let acc=0;const order=['Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand'];
  let r=0;for(const n of order){const at=list.indexOf(n);if(at>=0)r=(at+1)*step;else if(!['Hips','Spine','Spine1','Spine2'].includes(n))r=ang;const w=n==='Head'||n==='Neck'?r*.55:r;if(p.q[n])p.q[n].premultiply(new THREE.Quaternion().setFromAxisAngle(a,w))}}
 rakePose(att){
  const T=3.3,c=this.t/T,u=c%1,n=Math.floor(c),pull=sm(.36,.92,u),reach=u<.36?sm(0,.34,u):1-pull; // 0 near, 1 far
  const sway=(k)=>Math.sin(k*1.7)*.34+Math.sin(k*.73+1)*.16,x=lerp(sway(n-1),sway(n),sm(0,.34,u));
  const lift=Math.sin(cl(u/.34)*Math.PI)*.10,p=this.calm();const R=reach*(1-att)+.55*att;
  p.hips.x+=x*.16;p.hips.z+=lerp(-.05,.07,R);p.hips.y+=-.035-.03*R;
  this.bend(p,lerp(.16,.42,R)*(1-att*.8),V(1,0,0),['Hips','Spine','Spine1','Spine2']);this.bend(p,(x*-.25-.1)*(1-att),V(0,1,0),['Spine','Spine1','Spine2']);
  const head=V(x-.05,-.03+lift*(1-att),lerp(.66,1.32,R)),top=V(-.20+x*.10,1.17-.05*R,lerp(.12,.34,R)),ax=V().subVectors(top,head).normalize();
  p.tool={kind:'rake',axis:ax,R:top.clone().addScaledVector(ax,-.05),L:top.clone().addScaledVector(ax,-.62),wr:1,wl:1-att,tip:head};
  if(u>.36&&this.lu<=.36&&att<.3)this.events.push('rake');this.lu=u;p.feet=[V(.15,0,.12),V(-.14,0,-.16)];p.toe=[.25,-.45];p.watch=V(x*.8,.1,.95);return p}
 chopPose(att,dt){ // set the log, both hands on the handle, lift, let the axe fall, settle
  const T=9.2,HIT=4.42;if(!(this.ct>=0))this.ct=2;if(att<.5||(this.ct>2.3&&this.ct<5.2))this.ct=((this.ct??2)+dt)%T;const t=this.ct;
  const hold=t<2.1||t>6.6;att=hold?att:0;
  const p=this.base('talk2',this.ping('talk2',.3),.22);p.hips.multiplyScalar(.08);const br=Math.sin(this.t*1.7)*.008;
  const A=track([[0,.10,.93,.20,-.10,-.72,.68],[1.8,.10,.93,.20,-.10,-.72,.68],[2.4,.03,.93,.23,-.03,-.50,.86],[2.8,.02,.95,.25,-.03,-.42,.91],[3.3,.0,1.16,.36,-.16,.40,.62],[3.8,.01,1.52,.27,-.05,.80,-.42],[4.08,.01,1.60,.26,-.02,.86,-.40],[4.24,.0,1.46,.36,0,.72,.62],[HIT,.0,.88,.31,0,-.32,.95,'in'],[4.50,.0,.865,.31,0,-.335,.945],[5.3,.0,.87,.30,0,-.34,.94],[6.1,.05,.90,.24,-.05,-.60,.78],[6.9,.10,.93,.20,-.10,-.72,.68],[T,.10,.93,.20,-.10,-.72,.68]],t);
  const B=V(A[0],A[1],A[2]),d=V(A[3],A[4],A[5]).normalize();
  const g=track([[0,.58],[2.0,.58],[2.7,.52],[3.3,.46],[3.9,.30],[HIT,.17,'in'],[5.3,.17],[6.1,.42],[6.9,.58],[T,.58]],t)[0];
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
  const p=this.base('talk2',this.ping('talk2',.6),.5),g=this.base('talk',this.ping('talk',.9),.85);p.hips.set(0,0,0);
  for(const n of['LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','Spine1','Spine2','Neck','Head'])p.q[n].slerp(g.q[n],talk*.8);
  const br=Math.sin(this.t*1.5)*.012;p.sit=1;p.hips.set(0,seat.y+.10-this.hipH,seat.z-.16);this.bend(p,.30+br,V(1,0,0),['Hips','Spine','Spine1','Spine2']);
  p.feet=[V(.19,0,seat.z+.34),V(-.16,0,seat.z+.22)];p.toe=[.3,-.25];p.tool={kind:'',axis:V(0,1,0),R:V(-.11,seat.y+.22,seat.z+.20),L:V(.13,seat.y+.22,seat.z+.24),wr:0,wl:0,rest:1-talk};p.watch=V(.4,.9,3);return p}
 walkPose(sp){const w=this.stride,N=w.n;this.ph=((this.ph??0)+this.dt*Math.max(sp,.02)/(w.stride*this.gait(sp)))%1;const f=this.ph*N,i=Math.floor(f)%N,j=(i+1)%N,u=f-Math.floor(f),g=this.gait(sp),q={},L=(a)=>V().lerpVectors(a[i],a[j],u);
  for(const n of this.names)q[n]=Q().copy(w.q[n][i]).slerp(w.q[n][j],u);
  // hands loose, shoulders a touch lazy
  const p={q,tool:{kind:'',axis:V(0,1,0),R:V(),L:V(),wr:0,wl:0},watch:V(Math.sin(this.t*.4)*1.2,1.38,5)};const h=L(w.hip);const drop=.018;
  p.hips=V(h.x,h.y-w.top+this.hipTop-drop,h.z*g);p.feet=[];p.sole=[];w.ank.forEach((a,s)=>{const k=L(a);p.feet.push(V(k.x,Math.max(0,k.y-w.min[s]-.004)*Math.min(1,.4+sp*.75),k.z*g))});p.step=1;return p}
 gait(sp){return Math.min(1.05,Math.max(.42,.35+sp*.62))} // shorter steps when slowing down or setting off
 standPose(talk){const p=this.base('talk2',this.ping('talk2',.6),.8),g=this.base('talk',this.ping('talk',.9),.95);for(const n in p.q)if(!/Leg|Foot|Toe|Hips/.test(n))p.q[n].slerp(g.q[n],talk*.85);p.hips.multiplyScalar(.5);p.tool={kind:'',axis:V(0,1,0),R:V(),L:V(),wr:0,wl:0};p.feet=[V(.12,0,.03),V(-.12,0,-.03)];p.toe=[.2,-.2];p.watch=V(0,1.5,4);return p}

 pickPose(att){ // coffee picking: hands take turns, reach into the bush, strip a few cherries, drop them in the creel at his waist
  const T=2.5,c=this.t/T,n=Math.floor(c),u=c-n,p=this.calm(),L=n%2===0,pt=k=>V(Math.sin(k*2.1)*.24+(k%2===0?.14:-.14),1.02+Math.sin(k*1.31+1)*.26,.56+Math.sin(k*.77)*.05),bag=V(L?.05:-.05,1.0,.23);
  const go=sm(.04,.34,u)*(1-sm(.62,.86,u)),work=sm(.34,.40,u)*(1-sm(.56,.62,u)),tug=Math.sin(u*46)*.012*work,a=pt(n),b=pt(n+1),hold=V(b.x*.5,b.y-.08,.44),R=1-att;
  const me=V().lerpVectors(bag,a,go).add(V(0,Math.sin(go*Math.PI)*.05-tug,tug)),ot=V().lerpVectors(hold,pt(n+1),sm(.75,1,u)*.5);
  p.tool={kind:'pick',axis:V(0,1,0),R:L?ot:me,L:L?me:ot,wr:0,wl:0,rest:.98*R};this.bend(p,(.16+.10*go+(1.02-a.y)*.35)*R,V(1,0,0),['Spine','Spine1','Spine2']);this.bend(p,a.x*-.5*go*R,V(0,1,0),['Spine','Spine1','Spine2']);
  p.pick=[L?work:0,L?0:work];p.feet=[V(.14,0,.05),V(-.14,0,-.10)];p.toe=[.2,-.3];p.hips.y-=.012;p.watch=V().lerpVectors(pt(n),pt(n+1),sm(.7,1,u));return p}
 sleepPose(wake){ // on his back, head turned to the room, one hand on his belly under the blanket
  const q={};for(const n of this.names)q[n]=this.rest[n].clone();const p={q,hips:V(0,0,0),tool:{kind:'',axis:V(0,1,0),R:V(-.02,1.02,.14),L:V(.25,.82,.0),wr:0,wl:0,rest:1},feet:[V(.15,0,-.01),V(-.11,.018,0)],toe:[.5,-.5],flat:1,watch:wake?null:V(-1.5,1.55,1.4)};
  const br=Math.sin(this.t*1.35)*.010;this.bend(p,br,V(1,0,0),['Spine1','Spine2']);return p}

 update(dt,st){ // st:{mode,attend,talk,seat,speed,ground(x,z)}
  this.dt=dt;this.t+=dt;this.asleep=st.mode==='sleep';const k=1-Math.exp(-dt*3.2);this.att=lerp(this.att||0,st.attend,k);this.tk=lerp(this.tk||0,st.talk,1-Math.exp(-dt*5));
  const make=m=>m==='rake'?this.rakePose(this.att):m==='chop'?this.chopPose(this.att,dt):m==='sit'?this.sitPose(this.tk,st.seat):m==='walk'?this.walkPose(st.speed):m==='farm'?this.pickPose(this.att):m==='sleep'?this.sleepPose(st.wake):this.standPose(this.tk);
  if(st.mode!==this.mode){this.from=this.asleep||this.mode==='sleep'?null:this.last;if(st.mode==='walk')this.ph=.02;this.fade=0;this.mode=st.mode}
  let p=make(this.mode);
  if(p.tool.kind&&p.tool.kind!=='pick'&&this.att>.02){ // free hand and chest talk while he holds the tool
   const g=this.base('talk',this.ping('talk',.9),.9),a=this.att*(this.mode==='chop'&&this.ct>2&&this.ct<6.6?0:1);for(const n of['LeftShoulder','LeftArm','LeftForeArm','LeftHand'])p.q[n].slerp(g.q[n],a*(.25+.75*this.tk))}
  this.fade=Math.min(1,this.fade+dt/.55);
  if(this.from&&this.fade<1){const e=sm(0,1,this.fade),f=this.from;for(const n in p.q)p.q[n].copy(f.q[n].clone().slerp(p.q[n],e));p.hips.lerpVectors(f.hips,p.hips,e);
   for(const w of['wr','wl'])p.tool[w]=lerp(f.tool[w]*(f.tool.kind===p.tool.kind?1:0),p.tool[w],e);if(!p.tool.kind&&f.tool.kind){p.tool.wr=p.tool.wl=0}
   p.fk=p.feet?(f.feet?1:e):0;if(p.feet&&f.feet)p.feet.forEach((v,i)=>v.lerpVectors(f.feet[i],v.clone(),e));if(f.sit&&!p.sit)p.sit=0}else p.fk=p.feet?1:0;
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
  if(this.hipTop===0){this.hipTop=.001}fwd();const to=V().copy(p.watch||this.lookAt).lerp(this.lookAt,p.flat?(st.wake?1:0):cl(st.attend*1.15)*(p.step?.8:1));this.lk=this.lk?this.lk.lerp(to,1-Math.exp(-dt*5)):to.clone();
  const hd=wp.Head.clone(),cur=V(0,0,1).applyQuaternion(wq.Head.clone().multiply(this.rest.Head.clone().invert())),want=V().subVectors(this.lk,hd.add(V(0,.08,0))).normalize();
  const nod=Math.sin(this.t*5.2)*.035*(st.nod||0)+Math.sin(this.t*2.3)*.02*this.tk;
  const ang=Math.min(1.05,cur.angleTo(want)),ax=V().crossVectors(cur,want);if(ax.lengthSq()>1e-6){ax.normalize();const f=.82;for(const[n,w]of[['Spine2',.12],['Neck',.45],['Head',1]]){const r=new THREE.Quaternion().setFromAxisAngle(ax,ang*f*w);p.q[n]=r.multiply(p.q[n].clone())}}
  p.q.Head=new THREE.Quaternion().setFromAxisAngle(V(1,0,0),nod).multiply(p.q.Head);
  // keep the head level rather than rolled
  {const up=V(0,1,0).applyQuaternion(p.q.Head.clone().multiply(this.rest.Head.clone().invert())),fw=V(0,0,1).applyQuaternion(p.q.Head.clone().multiply(this.rest.Head.clone().invert())),rt=V().crossVectors(up,fw),roll=Math.asin(cl(rt.y,-1,1));p.q.Head.premultiply(new THREE.Quaternion().setFromAxisAngle(fw,-roll*.6))}
  fwd();
  const legs=[['Left',0],['Right',1]];
  if(p.feet&&p.fk>0)for(const[s,i]of legs){const F=p.feet[i],tgt=V(F.x,(p.flat?F.y:g(F.x,F.z)+(p.step?F.y:0))+this.ankle,F.z),yaw=p.toe?p.toe[i]:0;this.ik(p,wp,wq,s+'UpLeg',s+'Leg',s+'Foot',tgt,V(Math.sin(yaw)*.8,.1,1),p.fk,1);if(p.step)continue;
    const fq=new THREE.Quaternion().setFromAxisAngle(V(0,1,0),yaw).multiply(this.rest[s+'Foot']);p.q[s+'Foot'].slerp(fq,p.fk);if(p.q[s+'Toe'])p.q[s+'Toe'].slerp(new THREE.Quaternion().setFromAxisAngle(V(0,1,0),yaw).multiply(this.rest[s+'Toe']),p.fk)}
  // hands
  const T=p.tool;this.T=T;
  const grip=(s,pt,axis,w,flip)=>{if(w<=.01)return;const h=this.hand[s],e=wp[s+'ForeArm'],sh=wp[s+'Arm'];
    let hd=V().subVectors(pt,e);hd.addScaledVector(axis,-hd.dot(axis));if(hd.lengthSq()<1e-4)hd.set(0,0,1);hd.normalize();const ac=axis.clone().multiplyScalar(flip),pn=V().crossVectors(hd,ac).multiplyScalar(s==='Left'?1:-1).normalize();
    const m0=new THREE.Matrix4().makeBasis(h.dir,h.across,V().crossVectors(h.dir,h.across)),m1=new THREE.Matrix4().makeBasis(hd,ac,V().crossVectors(hd,ac)),R=new THREE.Quaternion().setFromRotationMatrix(m1.multiply(m0.transpose()));
    const wrist=pt.clone().addScaledVector(hd,-h.L*.92).addScaledVector(pn,-.028);const out=V((s==='Left'?1:-1)*.75,-.75,-.35);
    this.ik(p,wp,wq,s+'Arm',s+'ForeArm',s+'Hand',wrist,out,w,0);p.q[s+'Hand']=p.q[s+'Hand'].clone().slerp(R,w)};
  if(T.kind&&T.kind!=='pick'){grip('Right',T.R,T.axis,T.wr,T.kind==='axe'?1:1);if(T.wp>0)grip('Left',T.pickL,V(0,1,0),T.wp,1);else grip('Left',T.L,T.axis,T.wl,1)}
  if(T.kind==='pick'){for(const[s,pt,i]of[['Left',T.L,0],['Right',T.R,1]]){const k=s==='Left'?1:-1;this.ik(p,wp,wq,s+'Arm',s+'ForeArm',s+'Hand',pt,V(k*.8,-.7,-.2),T.rest,0)}}
  else if(T.rest>0){for(const[s,pt]of[['Left',T.L],['Right',T.R]])this.ik(p,wp,wq,s+'Arm',s+'ForeArm',s+'Hand',pt,V(s==='Left'?.9:-.9,-.2,-.3),T.rest*.9,0)}
  // write local rotations
  fwd();const inv=Q();for(const n in p.q){const o=b[n];if(!o)continue;const par=o.parent,pq=wq[par.name]||par.getWorldQuaternion(Q()).premultiply(this.root.getWorldQuaternion(Q()).invert());o.quaternion.copy(inv.copy(pq).invert().multiply(p.q[n]))}
  const hp=b.Hips,par=hp.parent;hp.position.copy(par.worldToLocal(this.root.localToWorld(V(p.hips.x,this.hipH+p.hips.y,p.hips.z))));
  this.fingers(T,p);this.face(dt,st,wq,wp)}

 ik(p,wp,wq,a,m,e,tgt,pole,w,leg){const A=wp[a],la=this.len[a],lb=this.len[m],d=V().subVectors(tgt,A);let D=cl(d.length(),.12,(la+lb)*.999);d.normalize();
  const c=cl((la*la+D*D-lb*lb)/(2*la*D),-1,1),pl=pole.clone().addScaledVector(d,-pole.dot(d)).normalize(),M=A.clone().addScaledVector(d,la*c).addScaledVector(pl,la*Math.sqrt(1-c*c)),E=A.clone().addScaledVector(d,D);
  const set=(n,k,dir)=>{const r0=V().subVectors(this.pos0[k],this.pos0[n]).normalize(),now=r0.clone().applyQuaternion(p.q[n].clone().multiply(this.rest[n].clone().invert())),R=new THREE.Quaternion().setFromUnitVectors(now,dir).multiply(p.q[n]);
    // twist so the joint hinge matches the bend plane
    const h0=leg?V(1,0,0):null;if(h0){const hn=h0.applyQuaternion(R.clone().multiply(this.rest[n].clone().invert())),hw=V().crossVectors(pl,d).multiplyScalar(-1).normalize();hn.addScaledVector(dir,-hn.dot(dir)).normalize();hw.addScaledVector(dir,-hw.dot(dir)).normalize();if(hw.dot(hn)<0)hw.negate();R.premultiply(new THREE.Quaternion().setFromUnitVectors(hn,hw))}
    p.q[n]=p.q[n].clone().slerp(R,w)};
  set(a,m,V().subVectors(M,A).normalize());set(m,e,V().subVectors(E,M).normalize())}

 fingers(T,p){for(const s of['Left','Right']){const h=this.hand[s],w=p.pick?p.pick[s==='Left'?0:1]*.8:s==='Right'?T.wr:Math.max(T.wl||0,T.wp||0),k=s==='Left'?1:-1;const ax=h.across;
   for(const f of FIN)for(let i=1;i<4;i++){const o=this.b[s+'Hand'+f+i];if(!o)continue;const thumb=f==='Thumb',i0=FIN.indexOf(f),relax=(.14+.05*i0)*(i===1?1:1.25)+.05*Math.sin(this.t*.9+i0),grip=T.wp>0&&s==='Left'?[.45,.5,.35][i-1]:[1.05,1.15,.75][i-1];let a=lerp(relax,grip,w||0);if(thumb)a=lerp(.08,[.25,.45,.5][i-1],w||0);
     // rotate about the knuckle line, expressed in the finger's own rest frame
     const l=ax.clone().applyQuaternion(this.rest[s+'Hand']).applyQuaternion(this.rest[o.name].clone().invert());const q=new THREE.Quaternion().setFromAxisAngle(l.normalize(),-a*k*(thumb?.6:1));o.quaternion.copy(o.userData.q0).multiply(q)}}}

 face(dt,st,wq,wp){ // blink, eye aim, lip movement, small expressions
  this.blink-=dt;if(this.blink<-.16)this.blink=1.6+Math.random()*3.6;this.lid=lerp(this.lid||0,this.asleep?(st.wake?.42:1):0,1-Math.exp(-dt*(this.asleep?2.2:8)));const bl=Math.max(this.lid,this.blink<0?Math.sin(cl(-this.blink/.16)*Math.PI):0);
  const sp=st.voice?1:0;this.syl=(this.syl||0)-dt;if(this.syl<0){this.syl=.09+Math.random()*.11;const lv=st.level>=0?st.level:-1;this.vt=sp?[lv>=0?lv*.75:Math.random()<.16?.03:.18+Math.random()*.42,Math.random(),Math.random()]:[0,0,0]}if(sp&&st.level>=0)this.vt[0]=st.level*.75;
  this.v=this.v||[0,0,0];for(let i=0;i<3;i++)this.v[i]=lerp(this.v[i],this.vt[i]*sp,1-Math.exp(-dt*19));const[j,ro,wi]=this.v;const smile=lerp(this.sm||0,st.smile||0,1-Math.exp(-dt*3));this.sm=smile;
  const effort=this.mode==='chop'&&this.ct>3.5&&this.ct<4.7?sm(3.6,4.1,this.ct)*(1-sm(4.42,4.7,this.ct))*.7:0;
  const m={jawOpen:j*.62+effort*.06,mouthFunnel:ro*j*.55,mouthPucker:ro*(1-wi)*j*.4,mouthLowerDown_L:j*.35,mouthLowerDown_R:j*.35,mouthUpperUp_L:j*.16,mouthUpperUp_R:j*.16,mouthStretch_L:wi*j*.25,mouthStretch_R:wi*j*.25,mouthSmile_L:smile*.42*(1-j*.4),mouthSmile_R:smile*.40*(1-j*.4),cheekSquint_L:smile*.35,cheekSquint_R:smile*.35,eyeSquint_L:smile*.22+effort*.6,eyeSquint_R:smile*.22+effort*.6,browInnerUp:Math.max(0,Math.sin(this.t*.8+j*2))*.18*this.tk,browOuterUp_L:.12*this.tk*wi,browOuterUp_R:.12*this.tk*wi,browDown_L:effort*.5,browDown_R:effort*.5,mouthPress_L:effort*.5,mouthPress_R:effort*.5,eyeBlink_L:bl,eyeBlink_R:bl};
  for(const o of this.morphs)for(const k in m){let i=o.morphTargetDictionary[k];if(i===undefined)i=o.morphTargetDictionary[k.replace('_L','Left').replace('_R','Right')];if(i!==undefined)o.morphTargetInfluences[i]=m[k]}
  const H=wq.Head.clone().multiply(this.rest.Head.clone().invert());for(const n of['EyeL','EyeR']){const o=this.b[n];if(!o)continue;const d=V().subVectors(this.lk,wp[n]).normalize().applyQuaternion(H.clone().invert());const y=cl(Math.atan2(d.x,d.z),-.5,.5)+Math.sin(this.t*.63)*Math.sin(this.t*1.9)*.02,x=cl(-Math.asin(cl(d.y,-1,1)),-.35,.35);const sd=n==='EyeL'?1:-1,r=new THREE.Quaternion().setFromEuler(new THREE.Euler(x,y+sd*this.eyeOut,0,'YXZ'));o.position.copy(o.userData.p0);o.position.x+=sd*this.eyeGap;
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
