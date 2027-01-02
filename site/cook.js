// Evening cooking: a tao ang lo (bucket charcoal stove), black sticky rice in a cone steamer, then banana-leaf parcels on a wire grill.
// Self-contained: adds its props, his movements, the glow of the coals, steam, sparks and sound. world.js only calls the few hooks listed at the end of this file.
import * as THREE from 'three';
import {Body} from './body.js?v=1798920371';
import * as Beasts from './animals.js?v=1798920371';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),Qn=()=>new THREE.Quaternion(),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mix=(a,b,t)=>a+(b-a)*t,rnd=(a,b)=>a+Math.random()*(b-a),mj=u=>{u=cl(u);return u*u*u*(10+u*(6*u-15))};
// where he sits (his feet), and when. Rice steams first; from TOAST the parcels are on the coals.
export const COOK={p:[-2.58,.64],yaw:.96,coat:'hmong',area:'village',view:'house'},FROM=18.3,TOAST=19.4,TO=20.6,OUT=22.2;
// things standing about, measured from his feet: x to his left, z ahead, r turn
const SEAT=-.24,AT={stove:[0,.42],log:[-.50,-.05],bag:[-.62,-.46],potRest:[.345,.375]},WORLD={gpot:[-2.02,.40,.5],mortar:[-2.72,1.17,2.9],ricebox:[-3.14,1.09,.6],tray:[-2.43,1.16,.35]};
const PARCEL=[[-.036,.036,.05],[.034,.040,-.08],[-.034,-.038,-.04],[.037,-.034,.09]].map(([a,b,r])=>{const x=a*1.75,w=-1.13,c=Math.cos(w),n=Math.sin(w);return[x*c+b*n,-x*n+b*c,r+w]}); // long sides lie the way the tongs come in
const basis=(x,y,z)=>new THREE.Matrix4().makeBasis(x,y,z);

// ------------------------------------------------------------------ his body
// a grip: p = the point held, ac = the way the thumb side points, pn = the way the palm faces, c = how closed the hand is, o = where in the hand it is held
const grip=(p,ac,pn,c=1,o=[.92,.028],pinch=0)=>({p,ac:ac.normalize(),pn:pn.addScaledVector(ac,-pn.dot(ac)).normalize(),c,o,pinch});
const turn=(s,h)=>{const hd=s==='Left'?V().crossVectors(h.ac,h.pn):V().crossVectors(h.pn,h.ac);return{hd,m:basis(hd,h.ac.clone(),V().crossVectors(hd,h.ac))}};
function place(b,p,wp,wq,s,P,ori,pn,hd,o,w,pole){ // reach with the arm, turn the wrist, share the twist with the forearm
 const H=b.hand[s],wrist=P.clone().addScaledVector(hd,-H.L*o[0]).addScaledVector(pn,-o[1]);b.ik(p,wp,wq,s+'Arm',s+'ForeArm',s+'Hand',wrist,pole,w,0);
 const Q1=ori.clone().multiply(Qn().setFromRotationMatrix(basis(H.dir,H.across,V().crossVectors(H.dir,H.across))).invert()),fa=p.q[s+'ForeArm'],rel=b.rest[s+'ForeArm'].clone().invert().multiply(b.rest[s+'Hand']),D=Q1.clone().multiply(fa.clone().multiply(rel).invert()),ax=V().subVectors(b.pos0[s+'Hand'],b.pos0[s+'ForeArm']).normalize().applyQuaternion(fa.clone().multiply(b.rest[s+'ForeArm'].clone().invert())),pr=D.x*ax.x+D.y*ax.y+D.z*ax.z;let tw=2*Math.atan2(pr,D.w);tw=Math.atan2(Math.sin(tw),Math.cos(tw));
 fa.premultiply(Qn().setFromAxisAngle(ax,tw*.62*w));p.q[s+'Hand']=p.q[s+'Hand'].clone().slerp(Q1,w)}
{const P=Body.prototype,stand=P.standPose,walk=P.walkPose,gest=P.gestures,free=P.freeArms,fing=P.fingers;
 P.standPose=function(t){return this.mode==='cook'&&this.cook?this.cook.pose(this,t):stand.call(this,t)};
 // getting up from a low seat takes a moment longer than setting off from standing
 P.walkPose=function(sp){if(this.from?.low&&this.fade<1)this.fade=Math.max(0,this.fade-this.dt*(1/.5-1/1.05));return walk.call(this,sp)};
 P.gestures=function(dt,m){return gest.call(this,dt,m==='cook'?'rake':m)}; // only the left hand talks, the right keeps the fan
 P.freeArms=function(p,wp,wq,w){const h=p.cook&&this.hands.Left,a=h&&h.a.clone(),k=h?sm(-.42,-.30,a.y):0;if(h){h.a.x-=.075*k;h.a.y+=.135*k;h.a.z+=.02*k}free.call(this,p,wp,wq,w);if(h)h.a.copy(a);if(p.cook)this.cook.arms(this,p,wp,wq)};
 P.fingers=function(T,p){fing.call(this,T,p);if(p.cook)this.cook.fingers(this,p)}}

const KNEE={p:[0,.08,.02],h:[.20,-.45,.85],Y:[.90,.10,.15]};
const FAN={p:[-.35,.228,.30],h:[.35,-.75,.60],Y:[.90,-.05,.10],a:.30};
export class Cook{
 // o: {ownOf, light, H, U, cam, r} from world.js
 constructor(scene,o){Object.assign(this,o);this.scene=scene;this.g=new THREE.Group();scene.add(this.g);this.g.visible=false;this.ready=false;this.t=0;this.heat=.8;this.air=0;this.puff=0;this.phase='steam';this.look=V(0,.35,.45);this.post={lean:.32,twist:0,side:0};this.h={Left:{w:0},Right:{w:0}};this.held={};this.act=null;this.fl=1;this.items={};this.log_=[];
  this.toW=new THREE.Matrix4().makeRotationY(COOK.yaw).setPosition(COOK.p[0],o.H(...COOK.p),COOK.p[1]);this.toL=this.toW.clone().invert();
  // the glow of the coals: one lamp just over the rim, one at the mouth. Always present so nothing has to be rebuilt when he lights it
  this.top=new THREE.PointLight('#ff8242',0,5,2);this.mouth=new THREE.PointLight('#ff6a28',0,3,2);scene.add(this.top,this.mouth);
  const U=this.U;U.emb={value:new THREE.Vector4(0,-99,0,0)};U.emm={value:new THREE.Vector4(0,0,1,0)};U.occ={value:Array.from({length:12},()=>new THREE.Vector4(0,-99,0,.01))};U.occN={value:0};U.occL={value:V(-2.7,2.62,-.55)};
  this.heatU={value:0};this.onU={value:1};this.tU={value:0};this.cam?.layers.enable(1);this.veil()}
 // adds the glow (and the bulb's shadows) to the pre-rendered yard, using the yard's own colours
 static light(fs){const a=/\n if\((lampC|e\.z)>\.001\)c\+=(pow|lampTx)\(/;if(!a.test(fs)){console.warn('cook: yard shader changed, no ember glow on the ground');return fs}
  return fs.replace('void main(){',`uniform vec4 emb,emm,occ[12];uniform vec3 occL;uniform float occN;
float occAt(vec3 P,vec3 L,float s0){vec3 v=L-P;float l=length(v);v/=l;float s=1.;for(int i=0;i<12;i++){if(float(i)>=occN)break;vec3 q=occ[i].xyz-P;float a=dot(q,v);if(a<.02||a>l)continue;float r=abs(occ[i].w),w=r*.25+a*s0;s*=smoothstep(r-w,r+w,length(q-v*a));}return s;}
vec3 emberAt(vec3 P){vec3 v=emb.xyz-P;float h=v.y,r2=dot(v,v),r=length(v.xz);if(r2>16.)return vec3(0.);
 // over the rim: the bucket keeps the ground right beside it dark; walls and posts catch it full on
 float up=smoothstep(.17,.50,r)*max(h,.05)/sqrt(r2),wall=smoothstep(-.02,.35,-h)*.55;float a=3.4*emb.w*max(up,wall)/(r2+.02)*(.45+.55*occAt(P,emb.xyz+vec3(0.,.10,0.),.10));
 // out of the mouth: a low fan of light across the dirt
 vec2 m=P.xz-emm.xy;float c=length(m)+1e-4,f=dot(m/c,emm.zw);float b=emb.w*7.5*smoothstep(.45,.98,f)*smoothstep(.0,.05,c)*exp(-c*5.2)*smoothstep(.40,.15,abs(P.y-(emb.y-.29)))/(c+.10);
 return vec3(1.,.30,.075)*(a+b)*.318;}
void main(){`).replace(/\n if\((lampC|e\.z)>\.001\)c\+=(pow|lampTx)\([^\n]*/,s=>'\n vec3 Pk=eye+d*D;'+s.trimStart().replace(/c\+=(pow|lampTx)\(/,'c+=(D<14.&&occN>.5?mix(1.,occAt(Pk,occL,.012),.80):1.)*$1(').replace(/^/,'\n ')+'\n if(emb.w>.0001&&D<14.)c+=base*emberAt(Pk);')}
 async load(){const{GLTFLoader}=await import('./lib/GLTFLoader.js');const gl=(await new GLTFLoader().loadAsync('assets/cook.glb')).scene,O=this.O={};gl.updateMatrixWorld(true);for(const o of gl.children.slice())O[o.name]=o;const self=this;
  const mats=new Set();gl.traverse(o=>{if(!o.isMesh)return;o.castShadow=o.receiveShadow=true;const a=o.geometry.attributes._aov;if(a){const u=new Uint8Array(a.count);for(let i=0;i<a.count;i++)u[i]=Math.round(cl(a.getX(i))*255);o.geometry.setAttribute('aoV',new THREE.BufferAttribute(u,1,true));o.geometry.deleteAttribute('_aov')}mats.add(o.material)});
  for(const m of mats){m.defines={...m.defines,VAO:''};m.envMapIntensity=m.metalness>.5||m.metalnessMap?.8:.35;for(const k of['map','normalMap'])if(m[k])m[k].anisotropy=8;if(m.name==='cement'||m.name==='clay'||m.name==='char'||m.name==='ash')this.glowing(m);else if(/^(alu|alu2|cone|cloth)$/.test(m.name))this.shielded(m)}
  // the coals in the sack are cold
  O.bagcoal?.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.onBeforeCompile=()=>{};o.material.customProgramCacheKey=()=>'cold';mats.add(o.material)}});O.bag?.traverse(o=>{if(o.isMesh&&o.material.name==='char')o.material=O.bagcoal.isMesh?O.bagcoal.material:O.bagcoal.children[0].material});O.coalbits?.traverse(o=>{if(o.isMesh)o.material=O.bagcoal.isMesh?O.bagcoal.material:O.bagcoal.children[0].material});O.lid?.traverse(o=>{if(o.isMesh&&o.material.name==='char')o.material=O.bagcoal.isMesh?O.bagcoal.material:O.bagcoal.children[0].material});
  O.gpot?.traverse(o=>{if(o.isMesh&&/^alu/.test(o.material.name)){const m=o.material=o.material.clone();m.onBeforeCompile=()=>{};m.customProgramCacheKey=()=>'plainpot';mats.add(m)}});
  this.ownOf([...mats],this.light);
  const grp=(n,...k)=>{const g=new THREE.Group();g.name=n;for(const q of k)if(O[q])g.add(O[q]);else console.warn('cook: no',q);this.g.add(g);return this.items[n]=g};
  grp('stove','stove','s2','grate','ashheap','coals','coalbits');grp('pot','pot','basket','ragring');grp('lid','lid');grp('grill','grill');for(let i=0;i<4;i++)grp('parcel'+i,'parcel'+i);grp('fan','fan');const tg=grp("tongs");tg.jL=new THREE.Group();tg.jR=new THREE.Group();for(const[j,k]of[[tg.jL,"tongL"],[tg.jR,"tongR"]]){j.position.y=-.085;O[k].position.y=.085;j.add(O[k]);tg.add(j)}
  for(const n of['stool','log','gpot','mortar','ricebox','bowl'])grp(n,n);grp('bag','bag','bagcoal');grp('tray','tray','leafsheet');O.leafsheet.position.set(.045,.004,.01);O.leafsheet.scale.set(.70,1,.72);
  // the rice: short dark purple grains, still wet
  const gg=new THREE.SphereGeometry(1,7,5);gg.scale(.00185,.0016,.0040);const rm=this.riceM=new THREE.MeshStandardMaterial({color:'#fff',roughness:.24,envMapIntensity:1.5}),bed=new THREE.MeshStandardMaterial({color:'#12060f',roughness:.5});this.ownOf([rm,bed],this.light);
  const rice=(n,R0,f,parent)=>{const im=new THREE.InstancedMesh(gg,rm,n),d=new THREE.Object3D(),c=new THREE.Color();for(let i=0;i<n;i++){const a=i*2.39996,r=R0*Math.sqrt((i+.5)/n);d.position.set(r*Math.cos(a),f(r,a)+rnd(-.0009,.0016),r*Math.sin(a));d.rotation.set(rnd(-.5,.5),rnd(0,6.28),rnd(-.5,.5));d.scale.setScalar(rnd(.88,1.12));d.updateMatrix();im.setMatrixAt(i,d.matrix);const k=Math.random();c.setRGB(mix(.030,.085,k*k),mix(.010,.022,k*k),mix(.026,.060,k*k));im.setColorAt(i,c)}im.castShadow=false;im.receiveShadow=true;im.frustumCulled=false;const b=new THREE.Mesh(new THREE.CircleGeometry(R0*1.02,40),bed);b.rotation.x=-Math.PI/2;b.position.y=f(R0*.7,0)-.004;b.receiveShadow=true;parent.add(im,b)};
  rice(2300,.106,(r,a)=>.299+.019*Math.cos(r*14)+.003*Math.sin(a*2+r*40),this.items.pot);rice(1300,.060,(r,a)=>.040+.030*(1-(r/.060)**2)+.0025*Math.sin(a*3+r*90),this.items.bowl);
  this.home();this.sparks();this.g.traverse(o=>{o.frustumCulled=false});this.ready=true;this.set(this.phase);return this}
 // ---- where everything stands
 at(l,y=0){const p=V(l[0],0,l[1]).applyMatrix4(this.toW);return V(p.x,this.H(p.x,p.z)+y,p.z)}
 low(x,z,r){let m=9;for(let i=0;i<8;i++)m=Math.min(m,this.H(x+r*Math.cos(i*.785),z+r*Math.sin(i*.785)));return m} // the yard slopes: heavy things are bedded in
 home(){const I=this.items,yaw=COOK.yaw,put=(n,p,r=0,rx=0,rz=0)=>{const o=I[n];o.position.copy(p);o.rotation.set(rx,r,rz,'YXZ')};
  const s=this.S=this.at(AT.stove);s.y=this.low(s.x,s.z,.14)-.008;this.O.coalbits.position.y=this.H(s.x,s.z+.18)-s.y;put('stove',s,-.05);this.seatY=this.at([0,SEAT]).y;put('stool',this.at([0,SEAT]),yaw+.05);{const p=this.at(AT.log);p.y=this.low(p.x,p.z,.11);put('log',p,.7);this.logY=p.y}put('bag',this.at(AT.bag,-.004),yaw-.5);for(const n in WORLD){const[x,z,r]=WORLD[n];put(n,V(x,(n==='tray'?this.H(x,z)+.004:this.low(x,z,.07)+.002),z),r)}
  {const t=this.items.tray,b=this.items.bowl;b.position.copy(t.position).add(V(-.045,.006,-.022));b.rotation.y=.4}
  const w=this.toW,L=this.logY+.1765,l2=p=>p.clone().applyMatrix4(w),mt=(p,X,Y,Z)=>{const m=basis(X,Y,Z);const q=Qn().setFromRotationMatrix(m).premultiply(Qn().setFromRotationMatrix(w));return{p,q}},ly=y=>y-w.elements[13];
  const R=this.R={};const stand=.279;
  R.potOn={p:s.clone().add(V(0,stand-.024,0)),q:Qn().setFromAxisAngle(V(0,1,0),yaw+.4)};R.potOff={p:this.at(AT.potRest,.001),q:Qn().setFromAxisAngle(V(0,1,0),yaw+.4)};
  // grill: its handle runs along its own -z. on the stove the handle comes back toward his right hand
  const hd=(x,z)=>Math.atan2(-x,-z);R.grillOn={p:s.clone().add(V(0,stand+.003,0)),q:Qn().setFromAxisAngle(V(0,1,0),yaw+hd(-.42,-.91))};{const p=this.at(AT.log);R.grillOff={p:V(p.x,L+.016,p.z),q:Qn().setFromAxisAngle(V(0,1,0),yaw+hd(.30,-.954))}}
  // fan leans on the log, blade down; tongs lie across it
  {const Y=V(.10,-.965,.05).normalize(),Z=V(-.92,-.12,.40);Z.addScaledVector(Y,-Z.dot(Y)).normalize();const b=this.at([-.33,-.06]),f=mt(l2(V(-.352,ly(b.y)+.292,-.075)),V().crossVectors(Y,Z),Y,Z);R.fan=f}
  {const Y=V(.16,-.005,.987).normalize(),X=V(0,1,0),Z=V().crossVectors(X,Y).normalize(),p=l2(V(-.505,ly(L)+.011,-.155));R.tongs=mt(p,V().crossVectors(Y,Z),Y,Z)}
  this.setObj('fan',R.fan);this.setObj('tongs',R.tongs)}
 setObj(n,s){this.items[n].position.copy(s.p);this.items[n].quaternion.copy(s.q)}
 set(ph){this.phase=ph;if(!this.ready)return;const R=this.R;this.held={};const st=ph==='steam';this.setObj('pot',st?R.potOn:R.potOff);this.setObj('grill',st?R.grillOff:R.grillOn);this.side=[0,0,0,0];this.done=[0,0,0,0].map(()=>Math.random()*.4);this.parcels();this.lidHome();this.act=null;this.setObj('fan',R.fan);this.setObj('tongs',R.tongs);if(this.on)this.take('fan')}
 lidHome(){const p=this.items.pot;this.items.lid.position.set(0,.3035,0).applyQuaternion(p.quaternion).add(p.position);this.items.lid.quaternion.copy(p.quaternion)}
 parcelRest(i){const g=this.items.grill,[x,z,r]=PARCEL[i],q=Qn().setFromAxisAngle(V(0,1,0),r).multiply(Qn().setFromAxisAngle(V(1,0,0),this.side[i]*Math.PI));return{p:V(x,.0122,z).applyQuaternion(g.quaternion).add(g.position),q:g.quaternion.clone().multiply(q)}}
 parcels(){for(let i=0;i<4;i++)if(!this.held['parcel'+i]&&!(this.drop&&this.drop.i===i)){const s=this.parcelRest(i);this.setObj('parcel'+i,s);const k=1+.16*sm(.35,1,this.done[i])+.02*Math.sin(this.t*2.3+i*2)*sm(.5,1,this.done[i]);this.items['parcel'+i].scale.set(1,k,1+.02*(k-1))}}

 // ---- hands on things. each returns a grip in his own space, from where the thing really is
 loc(n){const o=this.items[n];return{p:o.position.clone().applyMatrix4(this.inv),q:this.invq.clone().multiply(o.quaternion)}}
 ax(q,x,y,z){return V(x,y,z).applyQuaternion(q)}
 // fan: thumb side along the blade, blade flat to the palm
 gFan(s){return grip(s.p,this.ax(s.q,0,1,0),this.ax(s.q,0,0,-1),1.12,[.86,.024])}
 gTongs(s){const g=grip(s.p,this.ax(s.q,0,1,0),this.ax(s.q,-1,0,0),1.02,[.90,.022]);g.el=1;return g}
 fanAt(p,Y,N){Y=V(...Y).normalize();const Z=V(...N).negate();Z.addScaledVector(Y,-Z.dot(Y)).normalize();return{p:V(...p),q:Qn().setFromRotationMatrix(basis(V().crossVectors(Y,Z),Y,Z))}}
 tongsAt(p,Y,roll=0){Y=Y.clone().normalize();const X=V(0,1,0);X.addScaledVector(Y,-X.dot(Y)).normalize();const Z=V().crossVectors(X,Y);const q=Qn().setFromRotationMatrix(basis(X,Y,Z));return{p,q:Qn().setFromAxisAngle(Y,roll).multiply(q)}}
 holds(){const T=this.t,y0=this.items.stove.position.y-this.toW.elements[13],st=this.pt||{};return{
  // at the mouth of the stove, swinging from the wrist
  // elbow bent, wrist in line with the forearm, palm down, the blade coming off the thumb side towards the mouth of the stove. The beat is a roll of the forearm with a little lift in it
  fan:()=>{const f=this.fanA||0,F=this.fanTry?.p?this.fanTry:FAN,h=V(...F.h).normalize(),Y=V(...F.Y).normalize(),N=V().crossVectors(Y,h).normalize(),w=Math.sin(this.fanP||0),s=this.fanAt([F.p[0],F.p[1]+.014*Math.sin((this.fanP||0)-.5)*f,F.p[2]],F.Y,N.toArray());s.q.premultiply(Qn().setFromAxisAngle(h,F.a*w*f));return this.gFan(s)},
  // idle: hand on the outside of his knee, fan hanging
  knee:()=>{const k=this.wpp?this.wpp.RightLeg:V(-.25,.45,.15),i=.10*Math.sin(T*.9)+.05*Math.sin(T*2.1);const K=this.kneeTry||KNEE,h=V(...K.h).normalize(),Y=V(K.Y[0],K.Y[1]+i,K.Y[2]).normalize(),s=this.fanAt([k.x+K.p[0],k.y+K.p[1]+.004*Math.sin(T*1.2),k.z+K.p[2]],Y.toArray(),V().crossVectors(Y,h).normalize().toArray());return this.gFan(s)},
  fanRest:()=>this.gFan(this.lo(this.R.fan)),
  fanOver:()=>{const g=this.gFan(this.lo(this.R.fan));g.p.add(V(-.01,.09,.05));return g},
  tongRest:()=>this.gTongs(this.lo(this.R.tongs)),
  tongOver:()=>{const g=this.gTongs(this.lo(this.R.tongs));g.p.add(V(.02,.11,.04));return g},
  tongIdle:()=>this.gTongs(this.tongsAt(V(-.24,y0+.43,.25),V(.55,-.18,.72))),
  // tips round one parcel; roll turns it over
  turnAt:()=>{const s=st.tong;return this.gTongs(s)},
  lid:()=>{const l=this.lidT||this.loc('lid'),k=this.ax(l.q,0,1,0),p=l.p.clone().addScaledVector(k,.049);const ac=V(-1,.02,.18);ac.addScaledVector(k,-ac.dot(k)).normalize();const pn=k.clone().negate();pn.applyAxisAngle(ac,.46);return grip(p,ac,pn,.84,[.86,.052],1)},
  potL:()=>{const l=this.potT||this.loc('pot'),p=l.p.clone().add(V(.103,.181,.012));return grip(p,V(-.18,.80,.55),V(-.97,-.12,.05),.52,[1.02,.020])},
  potR:()=>{const l=this.potT||this.loc('pot'),p=l.p.clone().add(V(-.103,.181,.012));return grip(p,V(.18,.80,.55),V(.97,-.12,.05),.52,[1.02,.020])},
  grill:()=>{const l=this.grT||this.loc('grill'),d=this.ax(l.q,0,0,-1),p=l.p.clone().addScaledVector(d,.215).add(V(0,.009,0));return grip(p,d.negate(),V(.80,-.55,-.1),1.12,[.92,.020])}}}
 lo(s){return{p:s.p.clone().applyMatrix4(this.inv),q:this.invq.clone().multiply(s.q)}}
 // ---- things he does. k: hand keys [time, hold, extra lift on the way]; b: body [time, lean, twist, side]; w: what he watches; e: events
 A={
  fan:()=>{const T=rnd(5.5,8);return{T,R:[[0,'knee'],[1.1,'fan'],[T-1.2,'fan'],[T,'knee']],b:[[0,.33,0,0],[1.1,.72,-.16,-.18],[T-1.2,.72,-.16,-.18],[T,.33,0,0]],w:[[0,'fire'],[T*.55,'mouth'],[T-1,'fire']],run:(t)=>{this.fanA=sm(1.0,1.6,t)*(1-sm(T-1.6,T-1.1,t))}}},
  rest:()=>{const T=rnd(3.5,6.5);return{T,R:[[0,'knee'],[T,'knee']],b:[[0,.33,0,0],[T*.5,.29,.05,0],[T,.33,0,0]],w:[[0,'fire'],[T*.3,Math.random()<.5?'road':'dog'],[T*.75,'fire']]}},
  chat:()=>{const T=3.2;return{T,R:[[0,'knee'],[T,'knee']],b:[[0,.27,-.10,0],[T,.27,-.10,0]],w:[[0,'fire']]}},
  chatfan:()=>{const T=4.4;return{T,R:[[0,'knee'],[1,'fan'],[T-1.1,'fan'],[T,'knee']],b:[[0,.27,-.10,0],[1,.38,-.18,-.05],[T-1.1,.38,-.18,-.05],[T,.27,-.10,0]],w:[[0,'mouth'],[T*.7,'fire']],run:t=>{this.fanA=.75*sm(.9,1.4,t)*(1-sm(T-1.5,T-1,t))}}},
  // lifts the lid, lets the steam out, has a look, puts it back
  lid:()=>{const T=8.2;return{T,R:[[0,'knee'],[T,'knee']],L:[[0,null],[1.25,'lid'],[6.7,'lid'],[7.9,null]],b:[[0,.33,0,0],[1.25,.42,.06,.02],[2.4,.36,.14,.05],[5.2,.44,.10,.04],[6.6,.42,.06,.02],[T,.33,0,0]],w:[[0,'lid'],[2.2,'rice'],[5.6,'lid'],[7.2,'fire']],
   e:[[1.36,()=>this.grab('lid','Left')],[1.5,()=>{this.puff=1}],[6.62,()=>{this.let('lid');this.lidT=null;this.lidHome()}]],
   run:t=>{if(t<1.36||t>6.62){this.lidT=null;return}const h=this.lidAt(),u=mj((t-1.4)/1.2)*(1-mj((t-5.1)/1.45));h.p.add(V(.150*u,.135*Math.sin(Math.min(1,u*1.0)*Math.PI*.5)+.02*Math.sin(u*Math.PI),-.035*u));h.q.premultiply(Qn().setFromAxisAngle(V(.25,0,-1).normalize(),.62*sm(.15,1,u)));h.q.premultiply(Qn().setFromAxisAngle(V(0,0,1),.03*Math.sin(t*3)*u));this.lidT=h}}},
  fanDown:()=>({T:1.9,R:[[0,'knee'],[.75,'fanOver'],[1.2,'fanRest'],[1.9,'fanOver']],b:[[0,.33,0,0],[1.1,.42,-.12,-.16],[1.9,.36,-.08,-.08]],w:[[0,'log']],e:[[1.24,()=>this.let('fan','fan')]]}),
  fanUp:()=>({T:1.9,R:[[0,'fanOver'],[.6,'fanRest'],[1.1,'fanOver'],[1.9,'knee']],b:[[0,.36,-.08,-.08],[.65,.42,-.12,-.16],[1.9,.33,0,0]],w:[[0,'log'],[1.1,'fire']],e:[[.64,()=>this.take('fan')]]}),
  tongUp:()=>({T:2.8,R:[[0,'fanOver'],[1.1,'tongRest'],[1.5,'tongRest'],[1.9,'tongOver'],[2.8,'tongIdle']],b:[[0,.36,-.08,-.08],[1.0,.32,-.28,-.17],[1.5,.32,-.28,-.17],[2.8,.40,-.05,0]],w:[[0,'log'],[1.8,'fire']],e:[[1.45,()=>this.take('tongs')]]}),
  tongDown:()=>({T:2.9,R:[[0,'tongIdle'],[1.1,'tongOver'],[1.6,'tongRest'],[2.0,'tongRest'],[2.9,'fanOver']],b:[[0,.40,-.05,0],[1.2,.32,-.28,-.17],[2.0,.32,-.28,-.17],[2.9,.36,-.08,-.08]],w:[[0,'log']],e:[[1.95,()=>this.let('tongs','tongs')]]}),
  turn:()=>{const i=this.nextP=((this.nextP??-1)+1)%4,T=4.4;let base=null;const tip=.292;return{T,R:[[0,'tongIdle'],[.05,'turnAt'],[T-.05,'turnAt'],[T,'tongIdle']],b:[[0,.42,-.05,0],[1.0,.44,-.06,-.02],[3.2,.44,-.06,-.02],[T,.42,-.05,0]],w:[[0,'grill']],
   e:[[1.32,()=>this.grab('parcel'+i,'Right')],[2.72,()=>{this.side[i]=(this.side[i]+1)%2;this.done[i]=.3;this.drop={i,t:0,from:{p:this.items['parcel'+i].position.clone(),q:this.items['parcel'+i].quaternion.clone()}};this.let('parcel'+i);this.siz=1}]],
   run:t=>{const s=this.lo(this.parcelRest(i)),q=s.p.clone(),X=this.ax(this.lo({p:V(),q:this.items.grill.quaternion.clone().multiply(Qn().setFromAxisAngle(V(0,1,0),PARCEL[i][2]))}).q,1,0,0);if(X.x<0)X.negate();const Y=V(X.x,-.50,X.z).normalize();q.addScaledVector(X,-.034);q.y+=.002;
     const idle=this.tongsAt(V(-.24,this.items.stove.position.y-this.toW.elements[13]+.43,.25),V(.55,-.18,.72)),near=mj(t/1.05)*(1-mj((t-3.2)/1.2)),lift=mj((t-1.42)/.55)*(1-.18*mj((t-2.05)/.6)),roll=mj((t-1.5)/1.05)*(1-mj((t-2.85)/.8));
     const at=this.tongsAt(q.addScaledVector(Y,-tip).add(V(0,.072*lift+.045*(1-sm(.75,1.15,t))*(near)+.040*sm(2.85,3.25,t),0)),Y,Math.PI*.84*roll);this.pt.tong={p:idle.p.lerp(at.p,near),q:idle.q.slerp(at.q,near)};
     this.jaw=1-sm(1.12,1.34,t)*(1-sm(2.66,2.80,t))}}},
  // rice is done: both hands take the whole steamer off, then the grill goes on
  potOff:()=>({T:6.4,R:[[0,'fanOver'],[1.3,'potR'],[4.6,'potR'],[5.3,'knee0'],[6.4,'fanOver']],L:[[0,null],[1.3,'potL'],[4.6,'potL'],[5.8,null]],b:[[0,.36,-.08,-.08],[1.3,.44,0,0],[2.3,.38,.12,.02],[3.9,.60,.52,.12],[4.7,.58,.50,.12],[6.4,.36,-.08,-.08]],w:[[0,'pot'],[5.2,'fire']],
   e:[[1.75,()=>{this.grab('pot','Right',1);this.carry=1}],[4.5,()=>{this.let('pot');this.carry=0;this.potT=null;this.setObj('pot',this.R.potOff);this.lidHome()}]],
   run:t=>{if(t<1.75||t>4.5)return;const a=this.lo(this.R.potOn),b=this.lo(this.R.potOff),u=mj((t-2.0)/1.9);const s={p:a.p.lerp(b.p,u),q:a.q.slerp(b.q,u)};s.p.y=mix(this.lo(this.R.potOn).p.y+.075*mj((t-1.78)/.7),b.p.y+.0,mj((t-2.5)/1.95));this.potT=s;const w={p:s.p.clone().applyMatrix4(this.man.matrixWorld),q:this.manq.clone().multiply(s.q)};this.setObj('pot',w);this.lidHome()}}),
  grillOn:()=>({T:6.2,R:[[0,'fanOver'],[1.4,'grill'],[4.7,'grill'],[6.2,'fanOver']],b:[[0,.36,-.08,-.08],[1.35,.24,-.42,-.20],[2.4,.30,-.18,-.08],[4.6,.42,-.05,0],[6.2,.36,-.08,-.08]],w:[[0,'log'],[2,'grill']],
   e:[[4.6,()=>{this.grT=null;this.setObj('grill',this.R.grillOn);this.siz=1;this.phase='toast'}]],
   run:t=>{if(t<1.8||t>4.6)return;const a=this.lo(this.R.grillOff),b=this.lo(this.R.grillOn),u=mj((t-1.9)/2.1),s={p:a.p.clone().lerp(b.p,u),q:a.q.slerp(b.q,u)};s.p.y=mix(a.p.y,b.p.y,u)+.10*mj((t-1.8)/.7)*(1-mj((t-3.7)/.9));this.grT=s;this.setObj('grill',{p:s.p.clone().applyMatrix4(this.man.matrixWorld),q:this.manq.clone().multiply(s.q)})}})};
 lidAt(){const p=this.lo({p:this.items.pot.position,q:this.items.pot.quaternion});return{p:V(0,.3035,0).applyQuaternion(p.q).add(p.p),q:p.q.clone()}}
 // ---- what next: a running order that depends on the hour, with some chance in it
 next(){const at=this.st.attend>.5,ph=this.want;if(this.q?.length)return this.q.shift();
  if(this.phase!==ph&&!at){this.q=ph==='toast'?['potOff','grillOn','fanUp']:[];if(ph==='steam'){this.set('steam');return'rest'}return'fanDown'}
  if(at)return Math.random()<.30?'chatfan':'chat';
  const l=this.last;if(l==='fan'||l==='chat'||l==='chatfan')return'rest';
  if(this.phase==='steam'){this.n=(this.n||0)+1;return this.n%2?(this.n===1?'fan':'lid'):'fan'}
  this.n=(this.n||0)+1;if(this.n%2){this.q=Math.random()<.5?['tongUp','turn','turn','tongDown','fanUp']:['tongUp','turn','turn','turn','tongDown','fanUp'];return'fanDown'}return'fan'}
 start(n){this.name=n;this.last=n;this.act=this.A[n]();this.at_=0;this.ei=0;this.pt={};this.fanA=0;this.lidT=this.potT=this.grT=null;this.carry=0;for(const k in this.held)if(k!=='fan'&&k!=='tongs')delete this.held[k]}
 take(n){this.held[n]={s:'Right',k:0,from:{p:this.items[n].position.clone(),q:this.items[n].quaternion.clone()}}}
 grab(n,s,free){if(free)return;this.held[n]={s,off:null}}
 let(n,to){delete this.held[n];if(to){this.setObj(n,this.R[to])}}
 hold(k){if(!k||k==='knee0')k=k?'knee':null;return k?this.H_[k]():null}
 // one hand's grip at this moment, moving between keys along a slightly raised path
 along(K,t){if(!K)return null;let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[i+1],u=mj((t-a[0])/(b[0]-a[0])),A=this.hold(a[1]),B=this.hold(b[1]);if(!A&&!B)return null;return{A,B,u}}
 key(K,t,n){let i=0;while(i<K.length-2&&t>=K[i+1][0])i++;const a=K[i],b=K[i+1]||a,u=b===a?0:mj((t-a[0])/(b[0]-a[0])),o=[];for(let j=1;j<=n;j++)o.push(mix(a[j],b[j],u));return o}
 pose(b,talk){const dt=b.dt;this.t+=dt;if(b.fade<1&&b.from)b.fade=Math.max(0,b.fade-dt*(1/.75-1/1.5));
  const man=this.man;this.inv=man.matrixWorld.clone().invert();this.manq=Qn().setFromRotationMatrix(man.matrixWorld);this.invq=this.manq.clone().invert();
  if(!this.act||this.at_>=this.act.T){const c=!this.act&&!this.q?.length;this.start(c?'rest':this.next())}
  const A=this.act,t=this.at_+=dt;this.fanP=(this.fanP||0)+dt*6.283*(1.75+.25*Math.sin(this.t*.7));while(A.e&&this.ei<A.e.length&&t>=A.e[this.ei][0])A.e[this.ei++][1]();A.run?.(t);
  // body
  const p=b.base('idle',b.ping('idle',.7),.42);p.cook=1;p.low=1;p.sit=1;p.lap=1;p.arms=1;p.kind='cook';const g0=man.position.y,seat=this.seatY+.219-g0,br=Math.sin(this.t*1.5)*.007,[ln,tw,sd]=this.key(A.b,t,3),k=1-Math.exp(-dt*7),q=this.post;q.lean+=(ln-q.lean)*k;q.twist+=(tw-q.twist)*k;q.side+=(sd-q.side)*k;
  const up=['Hips','Spine','Spine1','Spine2'],shake=(this.fanA||0)*.012*Math.sin((this.fanP||0)+.6);{ // if a hand cannot quite get there, he leans after it
   const e=this.ex=this.ex||V(),m=V();let n=0,far=0;for(const s of['Left','Right']){const h=this.h[s];if(h.c==null||!h.want||h.w<.35||!b.wp?.[s+'Hand'])continue;const d=h.want.clone().sub(b.wp[s+'Hand']),l=d.length(),g=sm(.35,.55,h.w);far=Math.max(far,l*g);m.addScaledVector(d,g*h.w*Math.max(0,l-.003)/Math.max(l,1e-5));n+=g} // the last few millimetres fade out: a hard limit here made him tremble
   if(n)e.addScaledVector(m,(1-Math.exp(-dt*9))/Math.max(1,n));e.multiplyScalar(Math.exp(-dt*1.6*(1-sm(.001,.006,far))));if(e.length()>.42)e.setLength(.42)}
  const ex=(this.es=this.es||V()).lerp(this.ex,1-Math.exp(-dt*16)),ln2=cl(q.lean+ex.z*1.7-ex.y*.95,.1,1.05),sd2=cl(q.side+ex.x*1.5,-.42,.42);p.hips.set(sd2*.10,seat+.098-b.hipH,SEAT-.035+.10*Math.max(0,ln2-q.lean));b.bend(p,ln2+br-.05*b.tk+.010*Math.sin(this.t*.37),V(1,0,0),up);b.bend(p,q.twist+.03*Math.sin(this.t*.23)+shake,V(0,1,0),up.slice(1));b.bend(p,-sd2,V(0,0,1),up);
  p.feet=[V(.215,0,.135),V(-.205,0,.085)];p.toe=[.50,-.52];p.tool={kind:'',axis:V(0,1,0),R:V(),L:V(),wr:0,wl:0};
  // eyes
  let w='fire';for(const[a,n]of A.w)if(t>=a)w=n;const S=this.lo({p:this.S,q:Qn()}).p,E={fire:()=>S.clone().add(V(0,.26,0)),mouth:()=>S.clone().add(V(-.14,.08,.08)),lid:()=>S.clone().add(V(0,.62,0)),rice:()=>S.clone().add(V(-.02,.55,.02)),grill:()=>S.clone().add(V(0,.29,0)),pot:()=>this.loc('pot').p.add(V(0,.15,0)),log:()=>V(-.48,.16,.02),road:()=>V(-1.6,1.0,3.4),dog:()=>this.dogP?this.dogP.clone().applyMatrix4(this.inv).add(V(0,.35,0)):V(.9,.3,1.6)};p.watch=this.look.lerp(E[w](),1-Math.exp(-dt*3.2)).clone();return p}
 arms(b,p,wp,wq){this.wpp=wp;this.H_=this.holds();const A=this.act,t=this.at_;for(const s of['Right','Left']){const K=s==='Right'?A.R:A.L,h=this.h[s],k=this.along(K,t);if(!k){h.w=0;h.c=null;continue}
   // open-handed rest sits in the same place the lap pose would put it
   const{A:a,B:c,u}=k,oa=a&&turn(s,a),oc=c&&turn(s,c),qa=oa&&Qn().setFromRotationMatrix(oa.m),qc=oc&&Qn().setFromRotationMatrix(oc.m);let P,Qh,cu,o,pi,w=1;
   if(a&&c){P=a.p.clone().lerp(c.p,u);P.y+=Math.sin(u*Math.PI)*.22*Math.min(.35,a.p.distanceTo(c.p))*(a.p.distanceTo(c.p)>.06?1:0);Qh=qa.slerp(qc,u);cu=mix(a.c,c.c,u);o=[mix(a.o[0],c.o[0],u),mix(a.o[1],c.o[1],u)];pi=mix(a.pinch,c.pinch,u)}
   else{const g=a||c,f=a?1-u:u;P=g.p.clone();P.y+=.10*Math.sin(f*Math.PI)*(1-f)*2;Qh=qa||qc;cu=mix(.35,g.c,sm(.55,1,f));o=g.o;pi=g.pinch;w=f}
   const hd=V(1,0,0).applyQuaternion(Qh),ac=V(0,1,0).applyQuaternion(Qh),pn=s==='Left'?V().crossVectors(hd,ac):V().crossVectors(ac,hd),sg=s==='Left'?1:-1;
   // just before closing, the hand is open
   const e=p.armk??1;const el=mix(a?.el??(c?.el||0),c?.el??(a?.el||0),u);place(b,p,wp,wq,s,P,Qh,pn,hd,o,w*e,V(sg*(.80+.2*el),-.62+.62*el,-.42+.1*el));h.w=w*e;h.c=cu;h.want=P.clone().addScaledVector(hd,-b.hand[s].L*o[0]).addScaledVector(pn,-o[1]);h.pinch=pi}
  }
 fingers(b,p){for(const s of['Left','Right']){const h=this.h[s];h.wf=mix(h.wf||0,h.c!=null?h.w:0,1-Math.exp(-b.dt*14));if(h.wf<.02)continue;const H=b.hand[s],k=s==='Left'?1:-1,c=h.c??.4,pi=h.pinch||0;h.cc=mix(h.cc??c,c,1-Math.exp(-b.dt*12));
   for(const f of['Thumb','Index','Middle','Ring','Pinky'])for(let i=1;i<4;i++){const o=b.b[s+'Hand'+f+i];if(!o)continue;const th=f==='Thumb',n=['Index','Middle','Ring','Pinky'].indexOf(f);let a=th?[.25,.45,.5][i-1]*h.cc:mix([1.05,1.15,.75][i-1],[.78,.52,.30][i-1]*(1+.16*n),pi)*h.cc;const l=H.across.clone().applyQuaternion(b.rest[s+'Hand']).applyQuaternion(b.rest[o.name].clone().invert()).normalize(),q=Qn().setFromAxisAngle(l,-a*k*(th?.6:1));
     if(th&&i===1){const e=V().crossVectors(H.across,H.dir).applyQuaternion(b.rest[s+'Hand']).applyQuaternion(b.rest[o.name].clone().invert()).normalize();q.premultiply(Qn().setFromAxisAngle(e,.10*pi))}
     o.quaternion.slerp(o.userData.q0.clone().multiply(q),h.wf)}}}
 // ---- every frame, after his body has been posed. on: he is cooking; near: he is on his way or the evening is young
 step(dt,T,h,man,st,vill,lampv,body,animals){this.man=man;this.st=st;this.tU.value=T;if(body&&!this.sh){this.sh=1;body.root.traverse(o=>{if(o.isMesh&&/shirt/i.test(o.name+o.parent.name))for(const m of[].concat(o.material)){if(m.up)continue;m.up=1;const pr=m.onBeforeCompile,k=m.customProgramCacheKey();m.onBeforeCompile=(q,r)=>{pr?.call(m,q,r);q.vertexShader=q.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n{vec4 q=projectionMatrix*vec4(mvPosition.xy,mvPosition.z+.024,1.);gl_Position.z=q.z/q.w*gl_Position.w;}')};m.customProgramCacheKey=()=>'up'+k;m.needsUpdate=true}})}if(body&&!body.cook)body.cook=this;{const q=this.items?.stool;if(q){const a=this.st0??=q.position.clone(),aside=st.mode==='sit'||h>=OUT-.35&&st.mode!=='cook';this.st1=(this.st1||0)+((aside?1:0)-(this.st1||0))*(1-Math.exp(-dt*5));q.position.set(a.x-.36*this.st1,a.y,a.z-.13*this.st1)}} // he nudges the stool aside before he sits on the bench
  const cooking=st.mode==='cook',eve=h>=FROM-.12&&h<OUT,vis=vill&&(cooking||st.to==='cook'&&st.mode==='walk'||eve);this.want=h>=TOAST&&h<OUT?'toast':'steam';
  this.g.visible=vis&&this.ready;if(!this.ready)return;
  if(Beasts.BLOCK&&vis!==!!this.bl){if(vis)Beasts.BLOCK.push(...this.bl=[[this.S.x,this.S.z,.34],...['log','bag','pot','gpot','mortar','tray'].map(n=>{const p=n==='pot'?this.R.potOff.p:this.items[n].position;return[p.x,p.z,.22]})]);else{for(const b of this.bl)Beasts.BLOCK.splice(Beasts.BLOCK.indexOf(b),1);this.bl=null}}
  if(!cooking&&this.phase!==this.want&&(!vis||!this.was))this.set(this.want);
  if(cooking&&!this.on){this.on=1;if(this.was&&this.phase!==this.want||!this.was)this.set(this.want);this.act=null;this.n=0;this.back=null;if(this.wm==='walk'){this.held={};this.setObj('fan',this.R.fan);this.q=['fanUp']}else{this.q=null;this.take('fan')}}
  if(!cooking&&this.on){this.on=0;this.held={};this.act=null;this.back={t:0};for(const n of['fan','tongs'])this.back[n]={p:this.items[n].position.clone(),q:this.items[n].quaternion.clone()};this.lidHome();if(this.phase!==this.want)this.set(this.want)}
  if(this.back){const b=this.back,u=mj(b.t=Math.min(1,b.t+dt/.6));for(const n of['fan','tongs']){const o=this.items[n],f=b[n],R=this.R[n];o.position.lerpVectors(f.p,R.p,u);o.position.y+=.06*Math.sin(u*Math.PI);o.quaternion.slerpQuaternions(f.q,R.q,u)}if(b.t>=1)this.back=null}this.wm=st.mode;
  this.was=vis;if(!vis){this.top.intensity=this.mouth.intensity=0;this.U.emb.value.w=0;this.U.occN.value=0;this.vl.visible=this.sp.visible=false;if(this.fm)this.fm.visible=false;return}
  // things in his hands follow the hands exactly
  if(cooking&&body){man.updateMatrixWorld(true);for(const n in this.held){const c=this.held[n],o=this.items[n],hm=body.b[c.s+'Hand'].matrixWorld,hq=hm.clone().extractRotation(hm).multiply(new THREE.Matrix4()),R=Qn().setFromRotationMatrix(hq),P=V().setFromMatrixPosition(hm),ri=R.clone().invert();
     if(n==='fan'||n==='tongs'){ // canonical place in the palm
      const H=body.hand.Right,hd=H.dir,ac=H.across,pn=V().crossVectors(ac,hd),oo=n==='fan'?[.86,.024]:[.90,.022],p=hd.clone().multiplyScalar(H.L*oo[0]).addScaledVector(pn,oo[1]),Y=ac.clone(),Z=n==='fan'?pn.clone().negate():null,X=n==='fan'?V().crossVectors(Y,Z):pn.clone().negate();const q=Qn().setFromRotationMatrix(basis(X,Y,Z||V().crossVectors(X,Y)));c.k=Math.min(1,(c.k||0)+dt/.35);const tp=p.applyQuaternion(R).add(P),tq=R.clone().multiply(q);if(c.k<1&&c.from){tp.lerpVectors(c.from.p,tp,mj(c.k));tq.copy(c.from.q.clone().slerp(tq,mj(c.k)))}o.position.copy(tp);o.quaternion.copy(tq);continue}
     if(!c.off)c.off={p:o.position.clone().sub(P).applyQuaternion(ri),q:ri.clone().multiply(o.quaternion)};o.position.copy(c.off.p).applyQuaternion(R).add(P);o.quaternion.copy(R).multiply(c.off.q)}
   if(this.jaw==null)this.jaw=0;const jw=this.held.tongs?this.jaw:0;this.jk=mix(this.jk||0,this.name==='turn'?jw:0,1-Math.exp(-dt*18));const a=.012+.075*this.jk;this.items.tongs.jL.rotation.z=-a;this.items.tongs.jR.rotation.z=a}
  if(this.drop){const d=this.drop,s=this.parcelRest(d.i),o=this.items['parcel'+d.i];d.t=Math.min(1,d.t+dt/.30);const e=d.t*d.t;o.position.lerpVectors(d.from.p,s.p,e);o.quaternion.copy(d.from.q).slerp(s.q,e);if(d.t>=1)this.drop=null}
  for(let i=0;i<4;i++)if(this.phase==='toast')this.done[i]=Math.min(1,this.done[i]+dt/38);this.parcels();if(!this.held.lid&&!this.carry)this.lidHome();
  // ---- the fire: brighter while he fans it, dying down after he has eaten
  const eat=h>TO&&h<OUT?1.02-.30*sm(TO+.5,OUT,h):1,air=cooking?(this.fanA||0):0;this.air+=(air-this.air)*(1-Math.exp(-dt*(air>this.air?1.6:.55)));const n=.5+.28*Math.sin(T*7.3+2*Math.sin(T*2.1))+.22*Math.sin(T*12.7+3*Math.sin(T*3.7));this.fl+=(.80+.36*n*(1+.6*this.air)-this.fl)*(1-Math.exp(-dt*13));const heat=(.72+.62*this.air)*eat*this.fl;this.heat=heat;this.heatU.value=heat;this.lit=heat>.15;
  this.onU.value=1-sm(.02,.12,this.items.pot.position.distanceTo(this.R.potOn.p));const s=this.S,covered=this.phase==='steam';const tall=cl((this.fh||0)/.40-.3),glow=heat*(covered?.075:.105+.06*tall)*(this.gain??1);this.top.position.set(s.x+.02*Math.sin(T*6.1),s.y+.285+.17*tall,s.z+.02*Math.sin(T*7.7+1));this.top.intensity=glow;const m=this.items.stove.rotation.y,dx=Math.sin(m),dz=Math.cos(m);this.mouth.position.set(s.x+dx*.175,s.y+.075,s.z+dz*.175);this.mouth.intensity=heat*.0075*(this.gain??1);
  this.U.emb.value.set(s.x,s.y+.29+.12*tall,s.z,glow*1.45);this.U.emm.value.set(s.x+dx*.075,s.z+dz*.075,dx,dz);
  // round shapes that block the bulb and the coals, for the shadows on the ground
  {const O=this.U.occ.value;let i=0;const add=(x,y,z,r)=>{if(i<12)O[i++].set(x,y,z,r)};add(s.x,s.y+.13,s.z,.135);const pp=this.items.pot.position;add(pp.x,pp.y+.07,pp.z,.10);add(pp.x,pp.y+.27,pp.z,.125);const l=this.items.log.position;add(l.x,l.y+.09,l.z,.13);const bg=this.items.bag.position;add(bg.x,bg.y+.17,bg.z,.15);const q=this.items.stool.position;if(cooking&&body?.wp){const w=body.wp,P=(v,r,y=0)=>{const a=v.clone().applyMatrix4(man.matrixWorld);add(a.x,a.y+y,a.z,r)};P(w.Hips,.16);P(w.Spine2,.17);P(w.Head,.11,.08);P(w.LeftLeg,.075);P(w.RightLeg,.075);P(V().lerpVectors(w.LeftLeg,w.LeftFoot,.6),.06);P(V().lerpVectors(w.RightLeg,w.RightFoot,.6),.06)}else add(q.x,q.y+.2,q.z,.13);this.U.occN.value=i}
  this.flames(dt,T,h);this.air_(dt,T,lampv);this.dogs(dt,animals,cooking,h)}
 // soft dark patches where things touch the ground: [x,y,z,r]
 shade(put){if(!this.g.visible)return;const p=(n,r)=>{const q=this.items[n].position;put(q.x,q.y,q.z,r)};p('stove',.19);p('log',.18);p('bag',.18);if(this.phase!=='steam')p('pot',.12);p('gpot',.125);p('stool',-.24);p('ricebox',.10);p('mortar',.08)}
 // the dogs hope for something: they come and sit just out of reach
 dogs(dt,A,on,h){this.dt_=(this.dt_??4)-dt;const D=(A?.dogs||[]).filter(d=>d.o.visible&&d.mode!=='sleep');this.dogP=D[0]?V(D[0].x,D[0].y,D[0].z):null;if(!on||h>=20.45||this.dt_>0)return;this.dt_=rnd(9,16);const spot=[[-1.12,1.78],[-3.95,.78]];D.forEach((d,i)=>{const[x,z]=spot[i%2],far=Math.hypot(d.x-x,d.z-z);if(d.mode==='go')return;if(far>.55){d.tx=x+rnd(-.08,.08);d.tz=z+rnd(-.08,.08);d.mode='go';d.after=0;d.t=20}else if(d.mode!=='sit'){const w=Math.atan2(this.S.x-d.x,this.S.z-d.z)-d.yaw,e=Math.atan2(Math.sin(w),Math.cos(w));if(Math.abs(e)>.5){d.tx=d.x+Math.sin(d.yaw+e)*.14;d.tz=d.z+Math.cos(d.yaw+e)*.14;d.mode='go';d.t=4}else{d.mode='sit';d.t=rnd(12,24)}}else d.t=Math.max(d.t,10)})}

 // ---- live coals: heat sits in the gaps between them, breathes, and shows through the ash
 glowing(m){const heatU=this.heatU,tU=this.tU,coal=m.name==='char',gk=m.name==='ash'?'.22':'1.',ix=this.lampIx(),pr=m.onBeforeCompile;m.onBeforeCompile=(q,r)=>{pr?.call(m,q,r);q.uniforms.heat=heatU;q.uniforms.tE=tU;q.vertexShader='varying vec3 vE;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvE=position;');
   q.fragmentShader=`varying vec3 vE;uniform float heat,tE;
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 hot(float k){return vec3(1.,.21,.028)*k+vec3(1.,.46,.08)*k*k*.34;}
`+q.fragmentShader.replace('#include <lights_fragment_begin>',THREE.ShaderChunk.lights_fragment_begin.replace('getPointLightInfo( pointLight, geometryPosition, directLight );',`getPointLightInfo( pointLight, geometryPosition, directLight );\nif(UNROLLED_LOOP_INDEX==${ix})directLight.color*=.16;`)).replace('#include <emissivemap_fragment>',coal?`{float a=n3(vE*85.),b=n3(vE*260.+7.),c=n3(vE*22.+vec3(0.,-tE*.10,tE*.07)),br=.82+.18*sin(tE*2.3+c*22.);
 float cr=smoothstep(.62,.05,abs(a-.5)*2.+.30*b);float gap=1.-vAO;float low=smoothstep(.245,.165,vE.y);
 float k=clamp(gap*.95+cr*.34+low*.50-.40+.45*(c-.5),0.,1.2)*heat*br;k*=smoothstep(.04,.35,k);
 // white ash on the parts that have burnt longest
 float w=smoothstep(.46,.80,n3(vE*40.+3.)*.8+b*.2)*smoothstep(.05,.4,vAO);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.24,.225,.215),w*.62);
 totalEmissiveRadiance+=hot(k*(1.-.6*w))*1.05;}`
   :`{float r=length(vE.xz),e=0.;if(vE.y>.150&&r<.107)e=.60*smoothstep(.255,.165,vE.y);else if(vE.y<=.150&&r<.0925)e=.10+.42*smoothstep(.035,.14,vE.y)+.10*smoothstep(.07,.0,r);else if(vE.y<.10&&r<.13&&vE.z>.0)e=.13*smoothstep(.135,.09,r);
 float c=n3(vE*30.+vec3(0.,-tE*.3,0.));totalEmissiveRadiance+=${gk}*(diffuseColor.rgb*2.2+.03)*hot(e*heat*(.75+.5*c));}`)};m.customProgramCacheKey=()=>'ember'+coal}
 // the pot shades itself and the basket from the coals below it, and its own black belly catches their red
 lampIx(){let ix=-1,n=0;this.scene.traverse(o=>{if(o.isPointLight){if(o===this.top)ix=n;n++}});return ix}
 shielded(m){const ix=this.lampIx(),on=this.onU,heat=this.heatU,B=m.name==='alu',keep=m.name==='cone'?'.10+.10*smoothstep(.10,.30,vF.y)':m.name==='cloth'?'.22':'smoothstep(.075,.01,vF.y)';m.onBeforeCompile=q=>{q.uniforms.onF=on;q.uniforms.heat=heat;q.vertexShader='varying vec3 vF;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvF=position;');q.fragmentShader='varying vec3 vF;uniform float onF,heat;\n'+q.fragmentShader.replace('#include <lights_fragment_begin>',THREE.ShaderChunk.lights_fragment_begin.replace('getPointLightInfo( pointLight, geometryPosition, directLight );',`getPointLightInfo( pointLight, geometryPosition, directLight );\nif(UNROLLED_LOOP_INDEX==${ix})directLight.color*=mix(1.,${keep},onF);`));if(B)q.fragmentShader=q.fragmentShader.replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=vec3(1.,.27,.06)*(.013*smoothstep(.040,.0,vF.y)+.003*smoothstep(.10,.03,vF.y))*onF*heat;')};m.customProgramCacheKey=()=>'pot'+m.name+ix}
 // ---- steam and thin smoke: soft lit puffs that rise, spread and drift
 veil(){const N=64,g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,1,-1,0,1,1,0,-1,1,0]),3));g.setIndex([0,1,2,0,2,3]);this.vp=Array.from({length:N},()=>({a:9,T:1}));this.va=new THREE.InstancedBufferAttribute(new Float32Array(N*4),4);this.vb=new THREE.InstancedBufferAttribute(new Float32Array(N*4),4);g.setAttribute('a',this.va);g.setAttribute('b',this.vb);g.instanceCount=N;
  const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),im=x.createImageData(128,128);let sd=11;const R=()=>(sd=(sd*16807)%2147483647)/2147483647,L=[4,8,16,32].map(n=>({n,v:Array.from({length:(n+1)**2},R)})),ns=(u,v)=>{let s=0,w=.5;for(const{n,v:q}of L){const i=Math.min(n-1,u*n|0),j=Math.min(n-1,v*n|0),f=sm(0,1,u*n-i),k=sm(0,1,v*n-j);s+=w*mix(mix(q[j*(n+1)+i],q[j*(n+1)+i+1],f),mix(q[(j+1)*(n+1)+i],q[(j+1)*(n+1)+i+1],f),k);w*=.55}return s/.95};for(let j=0;j<128;j++)for(let i=0;i<128;i++){const d=Math.hypot(i-63.5,j-63.5)/63.5,q=Math.pow(cl(1-d),1.5)*sm(.30,.72,ns(i/128,j/128)+.18*(1-d));im.data.set([255,255,255,q*255],(j*128+i)*4)}x.putImageData(im,0,0);const t=new THREE.CanvasTexture(c);
  this.vU={m:{value:t},amb:{value:new THREE.Color()},fire:{value:new THREE.Vector4()}};this.vl=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:this.vU,transparent:true,depthWrite:false,vertexShader:'attribute vec4 a,b;varying vec2 u;varying float o,k;varying vec3 w;void main(){u=position.xy*.5+.5;float c=cos(b.x),s=sin(b.x);vec2 q=mat2(c,s,-s,c)*position.xy*a.w;q.y*=1.25;vec4 m=viewMatrix*vec4(a.xyz,1.);m.xy+=q;w=a.xyz;o=b.y;k=b.z;gl_Position=projectionMatrix*m;}',
   fragmentShader:'uniform sampler2D m;uniform vec3 amb;uniform vec4 fire;varying vec2 u;varying float o,k;varying vec3 w;void main(){float a=texture2D(m,u).a*o;vec3 d=w-fire.xyz;vec3 c=amb*mix(vec3(1.),vec3(.62,.70,.85),k)+vec3(1.,.36,.10)*fire.w/(dot(d,d)+.03);gl_FragColor=vec4(c,a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'}));this.vl.frustumCulled=false;this.vl.layers.set(1);this.vl.renderOrder=4;this.scene.add(this.vl)}
 sparks(){const n=10,p=this.sq=Array.from({length:n},()=>({a:1,T:1,p:V(),v:V()}));const g=new THREE.BufferGeometry();this.sa=new THREE.BufferAttribute(new Float32Array(n*4),4);g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('q',this.sa);this.sp=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:{s:{value:1}},transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:'attribute vec4 q;uniform float s;varying float a;void main(){vec4 m=viewMatrix*vec4(q.xyz,1.);gl_Position=projectionMatrix*m;a=q.w;gl_PointSize=max(1.5,s/-m.z);}',fragmentShader:'varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(1.,.36,.07)*a*.55*pow(max(0.,1.-r),1.5),1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'}));this.sp.frustumCulled=false;this.sp.layers.set(1);this.sp.renderOrder=5;this.scene.add(this.sp)}
 // ---- the flames themselves: low tongues round the food while he cooks, a proper little fire once they have eaten and feed it with sticks
 flames(dt,T,h){if(!this.fm){const g=new THREE.PlaneGeometry(1,1);g.translate(0,.5,0);this.fU={T:this.tU,h:{value:0},k:{value:1}};this.fm=new THREE.InstancedMesh(g,new THREE.ShaderMaterial({uniforms:this.fU,transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,
   vertexShader:'uniform float T,h;varying vec2 u;varying float s;void main(){u=uv;vec4 c=instanceMatrix*vec4(0.,0.,0.,1.);s=instanceMatrix[0][0]*37.;vec3 w=(modelMatrix*c).xyz;vec3 r=normalize(vec3(viewMatrix[0][0],0.,viewMatrix[2][0]));float a=instanceMatrix[0][0],b=instanceMatrix[1][1]*h*(.82+.30*sin(T*(5.+s)+s*9.));w+=r*position.x*a+vec3(0.,1.,0.)*position.y*b+r*sin(T*3.1+s*5.+position.y*2.6)*.022*position.y*h;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}',
   fragmentShader:'uniform float T,k;varying vec2 u;varying float s;float H(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float N(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(H(i),H(i+vec2(1.,0.)),f.x),mix(H(i+vec2(0.,1.)),H(i+1.),f.x),f.y);}void main(){float y=u.y;vec2 q=vec2(u.x*3.2+s*3.,y*2.6-T*2.5+s*11.);float n=N(q)*.62+N(q*2.3+4.)*.38;float x=(u.x-.5)*2.+(n-.5)*.95*y;float w=mix(.80,.02,pow(y,.75))*smoothstep(-.02,.13,y);float d=1.-smoothstep(w*.25,w+.06,abs(x)+(n-.52)*.42*y);d*=smoothstep(1.02,.55,y+n*.34);float c=clamp(d*1.25-y*.55+.10,0.,1.);vec3 f=mix(vec3(.95,.10,.012),vec3(1.,.40,.06),smoothstep(.05,.45,c));f=mix(f,vec3(1.,.74,.30),smoothstep(.45,.95,c));gl_FragColor=vec4(f*d*k,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'}),7);
   const m=new THREE.Matrix4();for(let i=0;i<7;i++){const a=i*2.4,R=i?.030+.030*(i%3)/2:0;m.makeScale(.105+.022*(i%4),.62+.13*((i*5)%4),1).setPosition(Math.cos(a)*R,0,Math.sin(a)*R);this.fm.setMatrixAt(i,m)}this.fm.frustumCulled=false;this.fm.layers.set(1);this.fm.renderOrder=3;this.scene.add(this.fm)}
  const to=this.phase==='steam'?.10:h>TO&&this.st?.mode!=='cook'?.44*(1-.40*sm(TO+.6,OUT,h)):.14;this.fh=(this.fh??to)+(to-(this.fh??to))*(1-Math.exp(-dt*.5));this.fU.h.value=this.fh*(.85+.35*this.air);this.fU.k.value=(this.flameK??1.0)*Math.min(1.3,this.heat);const s=this.S;this.fm.position.set(s.x,s.y+.225,s.z);this.fm.visible=this.g.visible}
 air_(dt,T,lv){const s=this.S,steam=this.phase==='steam',lifted=!!this.held.lid,pot=this.items.pot.position,U=this.vU,E=this.lightE||0;this.vl.visible=this.sp.visible=true;this.puff=Math.max(0,this.puff-dt/2.2);
  // lit by the bulb behind him, by what is left of the day, and from below by the coals
  U.amb.value.setRGB(.075*lv+.20*E,.050*lv+.22*E,.028*lv+.25*E);U.fire.value.set(s.x,s.y+.24,s.z,.0045*this.heat);
  this.em=(this.em||0)+dt*(steam?(lifted?15+16*this.puff:7.5):6)*Math.min(1,this.heat*1.4);const W=.05*(this.U.wind?.value||1);
  while(this.em>1){this.em--;const q=this.vp.find(q=>q.a>=1);if(!q)break;const hot=steam&&Math.random()<.86;q.a=0;q.k=hot?0:1;q.r=rnd(0,6.28);q.w=rnd(-.35,.35);if(hot){const e=rnd(0,6.28),R=lifted?rnd(0,.085):rnd(.105,.128);q.p=V(pot.x+Math.cos(e)*R,pot.y+(lifted?.30:.325),pot.z+Math.sin(e)*R);q.v=V(rnd(-.02,.02),rnd(.16,.27)*(lifted?1.35:1),rnd(-.02,.02));q.s=lifted?.035:.022;q.g=rnd(.085,.13)*(lifted?1.35:1);q.T=rnd(1.5,2.5);q.o=lifted?.17+.10*this.puff:.12}else{const e=rnd(0,6.28),R=steam?.12:rnd(.02,.11);q.p=V(s.x+Math.cos(e)*R,s.y+.29,s.z+Math.sin(e)*R);q.v=V(rnd(-.02,.02),rnd(.18,.30),rnd(-.02,.02));q.s=.016;q.g=rnd(.08,.13);q.T=rnd(1.8,3);q.o=(steam?.07:.10)*(1+.7*this.air)*(1+(this.siz||0))}}
  this.vp.forEach((q,i)=>{if(q.a<1){q.a+=dt/q.T;const g=Math.sin(T*.7+q.p.y*3)+.5*Math.sin(T*1.9+i);q.v.x+=(W*(1.1+.5*g)-q.v.x)*dt*.9;q.v.z+=(W*.35*g-q.v.z)*dt*.9;q.v.y*=1-dt*.28;q.p.addScaledVector(q.v,dt);q.p.x+=Math.sin(T*2.3+i*1.7+q.p.y*9)*.010*dt*6;q.r+=q.w*dt}const a=q.a;if(a<1&&q.p){this.va.setXYZW(i,q.p.x,q.p.y,q.p.z,q.s+q.g*Math.pow(a,.75));this.vb.setXYZW(i,q.r,q.o*sm(0,.12,a)*Math.pow(1-a,1.3),q.k,0)}else{this.va.setXYZW(i,0,-99,0,0);this.vb.setXYZW(i,0,0,0,0)}});this.va.needsUpdate=this.vb.needsUpdate=true;
  this.siz=Math.max(0,(this.siz||0)-dt*.6);this.sn=(this.sn??2)-dt*(1+3.5*this.air+2*this.siz);if(this.sn<0){this.sn=rnd(1.6,5.5);for(let k=0,c=1+Math.random()*2.4|0;k<c;k++){const q=this.sq.find(q=>q.a>=1);if(!q)break;const e=rnd(0,6.28);q.a=0;q.T=rnd(.35,.9);q.p.set(s.x+Math.cos(e)*.11,s.y+.262,s.z+Math.sin(e)*.11);q.v.set(Math.cos(e)*rnd(.05,.22),rnd(.35,.85),Math.sin(e)*rnd(.05,.22))}this.pop=1}
  this.sq.forEach((q,i)=>{if(q.a<1){q.a+=dt/q.T;q.v.y-=dt*.55;q.v.x+=Math.sin(T*9+i*2)*dt*.8;q.p.addScaledVector(q.v,dt);this.sa.setXYZW(i,q.p.x,q.p.y,q.p.z,cl(1-q.a)*(.7+.3*Math.sin(T*50+i)))}else this.sa.setXYZW(i,0,-99,0,0)});this.sa.needsUpdate=true;this.sp.material.uniforms.s.value=(this.r?this.r.domElement.height:1600)/(2*Math.tan(this.cam.fov*Math.PI/360))*.0085}

 // ---- camera: him and the stove, both clear of the words at the foot of a tall phone screen. e: 0 looking on, 1 talking
 frame(aspect,e,ey){const port=aspect<1,c=V(-2.40,this.toW.elements[13]+(port?.44:.50),.72).sub(ey),D=c.length();const wide=1.62,need=2*Math.atan(wide/2/D/aspect)*57.3;const fov=port?mix(cl(need*1.12,30,50),cl(need*.93,25,42),e):mix(27,20,e);return{ty:Math.atan2(-c.x,-c.z),fov,tp:Math.atan2(c.y,Math.hypot(c.x,c.z))-(port?fov*Math.PI/180*.13:0)}}
}
// ------------------------------------------------------------------ sound: a bed of soft hiss with small cracks in it
export class CookSound{
 constructor(ac,out){this.ac=ac;const g=this.g=ac.createGain();g.gain.value=0;g.connect(out);const n=ac.createBuffer(1,ac.sampleRate*3,ac.sampleRate),d=n.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*(.7+.3*Math.sin(i/ac.sampleRate*6.283*2/3));const s=ac.createBufferSource();s.buffer=n;s.loop=true;const f=this.f=ac.createBiquadFilter();f.type='bandpass';f.frequency.value=5200;f.Q.value=.6;const h=this.h=ac.createGain();h.gain.value=.012;s.connect(f).connect(h).connect(g);
  const l=ac.createBiquadFilter();l.type='lowpass';l.frequency.value=190;const b=this.b=ac.createGain();b.gain.value=.05;s.connect(l).connect(b).connect(g);s.start();
  const c=this.cb=ac.createBuffer(1,ac.sampleRate*.05|0,ac.sampleRate),e=c.getChannelData(0);for(let i=0;i<e.length;i++)e[i]=(Math.random()*2-1)*Math.exp(-i/ac.sampleRate*190);this.t=0}
 crack(v){const ac=this.ac,s=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain(),p=ac.createStereoPanner();s.buffer=this.cb;s.playbackRate.value=rnd(.5,1.7);f.type='bandpass';f.frequency.value=rnd(1100,4200);f.Q.value=1.4;g.gain.value=v;p.pan.value=rnd(-.1,.25);s.connect(f).connect(g).connect(p).connect(this.g);s.start()}
 step(dt,k){if(this.ac.state!=='running')return;const on=!!k&&k.g.visible,T=this.ac.currentTime;this.g.gain.setTargetAtTime(on?1:0,T,.5);if(!on)return;this.h.gain.setTargetAtTime(.006+.010*k.air+(k.phase==='toast'?.010:.003)+.045*(k.siz||0),T,.12);this.b.gain.setTargetAtTime(.03+.10*k.air,T,.2);this.t-=dt;if(k.pop){k.pop=0;this.crack(rnd(.10,.22))}if(this.t<0){this.t=-Math.log(1-Math.random()*.98)*(k.air>.4?.22:.55);this.crack(rnd(.015,.09)*Math.min(1,k.heat))}}
}
