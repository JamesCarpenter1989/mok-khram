// The other people who live here: Grandma, Fah when she comes, and Ton, who turns up most evenings to sit by the fire and never says a word to you. Each stands or sits in one place at a time and is alive there:
// breathing, blinking, looking about, sewing. Where they are follows the clock, the date and, for Fah, how things stand with Leng.
import*as THREE from'three';
import{today,plan as his}from'./day.js?v=1798834097';import{BLOCK}from'./animals.js?v=1798834097';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),Q=()=>new THREE.Quaternion(),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ease=(d,r)=>1-Math.exp(-d*r),X=V(1),Y=V(0,1),Z=V(0,0,1);
const seed=s=>{let h=2166136261;for(const c of s)h=Math.imul(h^c.charCodeAt(0),16777619);return()=>{h=Math.imul(h^h>>>15,2246822507);h=Math.imul(h^h>>>13,3266489909);return((h^=h>>>16)>>>0)/4294967296}};
const L=globalThis.FOLKL||{};
export const SIZE={gran:.895,fah:.935,ton:.985};
// p: where their hips (sitting) or feet (standing) are; y: height of the seat above the ground there
export const SPOT={steps:{pose:'sit',p:[-1.36,-.83],abs:.755,open:[.46,.74],yaw:-1.22,lean:.05,view:'house'},shop:{pose:'stand',p:[-10.50,10.06],open:[.8,1],yaw:2.05,view:'street'},outside:{pose:'sit',p:[-9.95,8.72],y:.33,yaw:1.95,view:'street',stool:1},beside:{pose:'sit',p:[-1.88,.09],y:.40,yaw:.0,view:'house'},fire:{pose:'sit',p:[-1.48,.57],y:.33,yaw:-.92,lean:-.012,view:'house',stool:1,solid:.42},call:{pose:'stand',p:[-9.40,8.42],yaw:1.72,view:'street'},...L.spot};
export const where={
 gran(h,d=today()){const r=seed('gran '+d),a=r(),b=r(),up=5.7+r()*.4,bed=20.4+r()*.5;if(h<up||h>bed)return null;if(h<8)return'steps';if(h<10.9)return a<.55?'shop':'outside';if(h<13.3)return'steps';if(h<15.6)return b<.5?'outside':'shop';if(h>16.6&&h<18.2&&r()<.55)return'shop';return'steps'},
 // she works in town, so a visit is an event; the closer they are the more often she rides up
 fah(h,d=today(),stage='liking'){const r=seed('fah '+d),n=r(),k=r(),day=new Date(d+'T12:00').getDay(),odds={liking:.5,close:.62,dating:.6,couple:.75}[stage];if(stage==='married')return h<6||h>21.6?null:h<8?'beside':h>18.3?'beside':h>16.7&&n<.6?'call':h>11.8&&h<13.2?'beside':null;if(!odds||n>odds)return null;
  // at first she only stops at the shop after work, for something she says she needs; later she stays for dinner
  const from=16.85+k*.35;if(h>=from&&h<18.25)return'call';if(h>=18.35&&h<20.9&&(stage==='couple'||stage==='dating'&&k<.6))return'beside';return null},
 // he comes when he smells the charcoal and goes home when it is time for bed. If Fah is there for dinner he leaves them to it
 ton(h,d=today(),stage='liking'){const r=seed('ton '+d),a=r(),b=r(),c=r();if(h<18.72+a*.45||h>21.25+b*.5||/sleep|shop|farm/.test(his(h,d)))return null;if(where.fah(20,d,stage)==='beside')return null;return c<(stage==='married'?.45:.94)?'fire':null}};
// in plain words, for Leng, who is about right now
export const SAYS={steps:'on the house steps, sewing',shop:'behind the counter of the shop',outside:'on a stool outside the shop, sewing',beside:'on the bench at the house',call:'at the shop counter',fire:'on a stool on the other side of the fire'};
export class Folk{
 constructor(scene,o){Object.assign(this,o);this.scene=scene;this.all=[];this.p={gran:this.one('gran'),fah:this.one('fah'),ton:this.one('ton')};this.stage='liking';this.box={}}
 one(who){const g=new THREE.Group();g.visible=false;g.scale.setScalar(SIZE[who]);this.scene.add(g);const o={who,o:g,g,light:{value:V(1,1,1)},x:0,y:0,z:0,r:-.30,at:null,m:{},t:Math.random()*50,blink:1+Math.random()*3,look:V(0,1.2,3),lt:0,talk:0,mouth:0};this.all.push(o);return o}
 // one figure at a time is fetched, the first time it is needed
 async load(o,pose){if(o.m[pose])return o.m[pose];return o.m[pose]=(async()=>{const{GLTFLoader}=await import('./lib/GLTFLoader.js');const g=await new GLTFLoader().loadAsync(`assets/${o.who}_${pose}.glb`),f=g.scene,A={f,b:{},w:{},q0:{},morph:[],head:null};f.visible=false;o.g.add(f);f.updateMatrixWorld(true);
  const inv=Q().setFromRotationMatrix(f.matrixWorld).invert();f.traverse(n=>{if(n.isBone){A.b[n.name]=n;A.w[n.name]=inv.clone().multiply(n.getWorldQuaternion(Q()));A.q0[n.name]=n.quaternion.clone()}if(n.morphTargetDictionary)A.morph.push(n);
   // her ponytail starts with the head and ends lying on the shoulder
   if(o.who==='fah'&&n.isSkinnedMesh&&/^hair/.test(n.name)){const B=n.skeleton.bones,iH=B.findIndex(b=>b.name==='Head'),iS=B.findIndex(b=>b.name==='Spine2'),hy=V().setFromMatrixPosition(n.skeleton.boneInverses[iH].clone().invert()).y,P=n.geometry.attributes.position,I=n.geometry.attributes.skinIndex,W_=n.geometry.attributes.skinWeight;if(iS>=0)for(let i=0;i<P.count;i++){const k=cl((hy+.02-P.getY(i))/.13),w=k*k*(3-2*k);if(w>0){I.setXYZW(i,iH,iS,0,0);W_.setXYZW(i,1-w,w,0,0)}}}
   if(n.isMesh){n.castShadow=n.receiveShadow=true;n.frustumCulled=false;for(const m of[].concat(n.material)){if(m.done)continue;m.done=1;m.envMapIntensity=.35;for(const k of['map','normalMap'])if(m[k])m[k].anisotropy=8;
    if(/^hair/i.test(m.name)){m.alphaToCoverage=true;m.alphaTest=.02;m.side=THREE.DoubleSide;m.color.multiplyScalar(o.who==='gran'?.62:.55);m.roughness=.5;m.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>\n{vec2 tx=vMapUv*vec2(textureSize(map,0));float lod=max(0.,.5*log2(max(dot(dFdx(tx),dFdx(tx)),dot(dFdy(tx),dFdy(tx)))));float a=diffuseColor.a*(1.+lod*.55);float w=max(fwidth(a),.02);diffuseColor.a=clamp((a-.32)/w+.5,0.,1.);}`)}}
    if(/^eye$/i.test(m.name)){m.envMapIntensity=1.1;m.color.set('#d9cfc8')}if(/^teeth/.test(m.name)){m.color.set('#a39a8c');m.envMapIntensity=.1}if(/^gums/.test(m.name)){m.color.multiplyScalar(.55);m.envMapIntensity=.1}if(/^skin/.test(m.name))m.color.setRGB(...(L.skin?.[o.who]||(o.who==='gran'?[.80,.80,.80]:o.who==='ton'?[.92,.92,.92]:[1,.97,.955])))}
    this.ownOf(n.material,o.light)}});
  // the soft shade in folds, under the chin and between arm and body, as on him
  try{const[ix,ab]=await(this.ao??=Promise.all([fetch('assets/ao_folk.json').then(q=>q.json()),fetch('assets/ao_folk.bin').then(q=>q.arrayBuffer())])),I=ix[o.who+'_'+pose];for(const n in I){const ms=[];f.traverse(q=>{if(q.isMesh&&(q.name===n||q.parent?.name===n))ms.push(q)});ms.forEach((m,k)=>{const q=I[n][k];if(!q||q[1]!==m.geometry.attributes.position.count)return console.warn('ao',o.who,n,k);m.geometry.setAttribute('aoV',new THREE.BufferAttribute(new Uint8Array(ab,q[0],q[1]),1,true));for(const t of[].concat(m.material))t.defines={...t.defines,VAO:''}})}}catch(e){this.ao=null;console.warn('ao',e)}
  return A})()}
 // a plastic stool of her own, from the same set as the ones in the yard
 seat(s,y){const q=this.stool?.();if(!q)return;const g=this.st??=(()=>{const c=q.clone(true),b=new THREE.Box3().setFromObject(c),n=b.getSize(V()),m=b.getCenter(V()),w=new THREE.Group();c.visible=true;c.traverse(o=>o.visible=true);c.position.sub(V(m.x,b.min.y,m.z));w.add(c);w.userData.h=n.y;this.scene.add(w);return w})();const k=(s.y-.01)/g.userData.h;g.scale.set(k,k,k);g.position.set(s.p[0]-.05*Math.sin(s.yaw),y,s.p[1]-.05*Math.cos(s.yaw));g.rotation.y=s.yaw}
 // when somebody sits near him, the picture makes a little room for them
 room(man){let d=0;for(const o of this.all)if(o.g.visible&&o.at&&SPOT[o.at].view==='house'){const x=o.x-man.position.x,w=o.who==='ton'?.60:.42;if(Math.abs(x)<1.7)d=Math.abs(x*w)>Math.abs(d)?x*w:d}return d}
 // how much of the open sky reaches that spot, by day and by lamplight, against the bench where Leng sits (measured in the village model)
 open(o,day){const q=SPOT[o.at]?.open;return q?q[1]+(q[0]-q[1])*cl((day-.02)/.2):1}
 // whoever is in this picture, for the light
 seen(view){return this.all.find(o=>o.g.visible&&o.at&&SPOT[o.at].view===view)||null}
 hears(k){const o=this.all.find(q=>q.who===k),m=globalThis.W;return!!o?.at&&SPOT[o.at].view===this.view&&m?.st?.mode!=='sleep'}
 speaks(k,on){for(const o of this.all)o.talk=on&&o.who===k?1:0}
 about(){const p=k=>this.all.find(o=>o.who===k)?.at,g=p('gran'),f=p('fah'),near=a=>a&&SPOT[a].view===this.view;return`${g?` Grandma is ${SAYS[g]}${near(g)?', close enough to hear him':''}.`:' Grandma is indoors.'}${f?` Fah is here right now, ${SAYS[f]}${near(f)?', a few steps from him, so he keeps his voice down about her':''}.`:''}${p('ton')?` Ton is here, sitting ${SAYS.fire}, listening to every word.`:''}`}
 // turn a bone by D, given in the figure's own frame (x to her left, y up, z forward)
 turn(A,n,D){const b=A.b[n];if(!b)return;const w=A.w[n];b.quaternion.copy(A.q0[n]).multiply(w.clone().invert().multiply(D).multiply(w))}
 // the animals walk round whoever sits in the yard
 solid(o,r){const i=BLOCK.indexOf(o.blk);if(i>=0)BLOCK.splice(i,1);o.blk=r?[SPOT[o.at].p[0]-.12,SPOT[o.at].p[1]+.08,r]:null;if(r)BLOCK.push(o.blk)}
 // where they should be now; anything not on screen may change at once, otherwise it waits until you look away
 plan(h,view,snap){for(const o of this.all){let to=L.at?.[o.who]!==undefined?L.at[o.who]:where[o.who](h,undefined,this.stage);if(to===o.at||o.busy)continue;const seen=o.at&&SPOT[o.at].view===view&&o.g.visible,will=to&&SPOT[to].view===view;if(!snap&&!L.at&&(seen||will&&o.at!==null&&o.since<20))continue;
   if(!to){o.at=null;o.g.visible=false;this.solid(o,0);continue}o.busy=1;const s=SPOT[to];this.load(o,s.pose).then(A=>{o.busy=0;o.at=to;o.since=0;o.x=0;for(const k in o.m)Promise.resolve(o.m[k]).then(q=>q.f.visible=q===A);o.A=A;o.x=s.p[0];o.z=s.p[1];const y=this.ground(...s.p);o.y=y;o.g.position.set(o.x,s.pose==='sit'?(s.abs??y+s.y)-.417*SIZE[o.who]:y,o.z);o.y=o.g.position.y;if(s.stool)this.seat(s,y);this.solid(o,s.solid);o.g.rotation.y=s.yaw;o.lt=0},e=>{o.busy=0;console.warn('folk',o.who,e)})}}
 step(dt,T,h,view,man,eye,snap){this.view=view;this.stage=globalThis.T?.life?.s?.fah||this.stage;this.plan(h,view,snap);if(this.st)this.st.visible=this.vill()&&this.all.some(o=>o.at&&SPOT[o.at].stool);
  for(const o of this.all){o.since=(o.since||0)+dt;const s=o.at&&SPOT[o.at];o.g.visible=!!s&&!!o.A&&this.vill();if(!o.g.visible||s.view!==view)continue;const A=o.A,t=o.t+=dt,sit=s.pose==='sit',sew=o.who==='gran'&&sit;
   // what she looks at: her sewing, him, you, the road
   if((o.lt-=dt)<0||o.talk&&o.to!=='you'){const r=Math.random(),near=man&&Math.hypot(man.position.x-o.x,man.position.z-o.z)<4.5;if(globalThis.T?.endRec&&near)o.lt=.6;if(o.who==='ton'){const hush=globalThis.T?.an||globalThis.speechSynthesis?.speaking;o.to=globalThis.T?.endRec?'you':hush?(r<.62?'him':r<.9?'you':'work'):(r<.40?'work':r<.68?'you':r<.93&&near?'him':'far');o.lt=o.to==='you'?(globalThis.T?.endRec?.8:1.1+Math.random()*2):1.6+Math.random()*3.4;o.side=(Math.random()-.5)*2}else{o.to=o.talk||globalThis.T?.endRec&&near?'you':sew?(r<.62?'work':r<.80&&near?'him':r<.92?'you':'far'):(r<.40&&near?'him':r<.72?'you':'far');o.lt=o.to==='work'?5+Math.random()*7:1.6+Math.random()*3.2;o.side=(Math.random()-.5)*2.4}}
   const HY=(sit?1.24:1.62),w=o.to==='him'?man.position.clone().add(V(0,1.45,0)):o.to==='you'?eye.clone():null,tg=w?o.g.worldToLocal(w):o.to==='work'?(o.who==='ton'?V(0,.42,1.0):V(-.02,.74,.34)):V(o.side,HY-.1,3);o.look.lerp(tg,ease(dt,2.6));
   const d=o.look.clone().sub(V(0,HY,.03)),yaw=cl(Math.atan2(d.x,d.z),-1.05,1.05),pit=cl(-Math.atan2(d.y,Math.hypot(d.x,d.z)),-.45,.62),br=Math.sin(t*(o.who==='gran'?1.35:1.5)),sw=Math.sin(t*.43)*.6+Math.sin(t*.27+1)*.4,E=(x,y,z)=>Q().setFromEuler(new THREE.Euler(x,y,z,'YXZ')),lean=s.lean??(o.who==='gran'?(sit?.13:.07):.02);
   this.turn(A,'Spine',E(lean*.6+.004*br,sw*.012,sw*.010));this.turn(A,'Spine1',E(lean*.4+.006*br,sw*.010+yaw*.05,0));this.turn(A,'Spine2',E(-.010*br+lean*.2,yaw*.07,-sw*.008));this.turn(A,'Neck',E(pit*.40-lean*.3,yaw*.34,-yaw*.04));this.turn(A,'Head',E(pit*.42-lean*.35+.006*Math.sin(t*.9),yaw*.44,sw*.02+(o.talk?.05*Math.sin(t*1.7):0)));
   {const q=E(cl(pit*.35,-.2,.3),cl(yaw*.30,-.35,.35),0);this.turn(A,'EyeL',q);this.turn(A,'EyeR',q)}
   for(const S of[1,-1]){const n=S>0?'Left':'Right';this.turn(A,n+'Shoulder',E(0,0,S*.010*br))}
   if(sew){// a stitch: down through the cloth, then the thread drawn out to the side
    const c=(t*.46)%1,on=o.to==='work'?1:.0;o.sw=(o.sw||0)+(on-(o.sw||0))*ease(dt,3);const pull=Math.sin(Math.PI*cl((c-.35)/.6))**2*o.sw,dip=Math.exp(-(((c-.16)/.10)**2))*o.sw;this.turn(A,'RightArm',E(-.10*pull,0,-.12*pull));this.turn(A,'RightForeArm',E(-.26*pull+.05*dip,-.34*pull,0));this.turn(A,'RightHand',E(.22*dip-.10*pull,-.25*pull,0));this.turn(A,'LeftHand',E(.03*Math.sin(t*.9),0,0))}
   // lids, mouth
   if((o.blink-=dt)<-.16)o.blink=2.2+Math.random()*3.6;const bl=o.blink<0?Math.sin(Math.PI*cl(-o.blink/.16)):0,down=cl(pit*.9,0,.5),gr=o.who==='gran';if(o.talk&&!globalThis.T?.an&&!globalThis.speechSynthesis?.speaking)o.talk=0;{const l=globalThis.W?.st?.level;o.level=l>=0?l*.9:.18+.32*Math.abs(Math.sin(t*8.3)*Math.sin(t*3.1))}o.mouth+=((o.talk?o.level:0)-o.mouth)*ease(dt,22);const tn=o.who==='ton',sm=(gr?.34:tn?.78:.30)+(o.to==='him'||o.to==='you'?(tn?.22:.16):0);o.smile=(o.smile??sm)+(sm-(o.smile??sm))*ease(dt,1.8);
   const M={eyeBlink:Math.max(bl,down*.75+(gr?.13:tn?.02:.17)),cheekSquint:gr?.42:tn?o.smile*.30:.16,eyeSquint:gr?.42:tn?.10:.20,mouthSmile:o.smile*(1-o.mouth*.4),jawOpen:o.mouth*.55,mouthFunnel:o.mouth*.18*(1+Math.sin(t*9)),mouthLowerDown:o.mouth*.3,browInnerUp:gr?.10:tn&&o.to==='you'?.32:.04+.1*o.mouth};
   for(const m of A.morph)for(const k in m.morphTargetDictionary){const v=M[k.replace(/(Left|Right)$/,'')];if(v!==undefined)m.morphTargetInfluences[m.morphTargetDictionary[k]]=v}}}
 shade(put){for(const o of this.all)if(o.g.visible&&o.at){const s=SPOT[o.at],f=SIZE[o.who],c=Math.cos(s.yaw),n=Math.sin(s.yaw),z=s.pose==='sit'?.44*f:.04;for(const q of[-.1,.1])put(o.x+q*c+z*n,o.y,o.z-q*n+z*c,.15);if(s.pose!=='sit')put(o.x,o.y,o.z,-.36)}}
}
