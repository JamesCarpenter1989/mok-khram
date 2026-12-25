// Real cloth: each garment has a light proxy that is simulated every frame (inertia, gravity, wind, body contact).
// The detailed mesh follows its proxy in the vertex shader, on top of normal skinning.
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
// held: how far (m) cloth may move where it lies on chest, shoulders and upper arms; room: the same at the free edges. top/hem: heights (standing) between which it goes from held to free.
const TUNE={jacket_hmong:{held:.0025,room:.030,sleeve:.007,top:1.22,hem:.98,back:.003,k:46,drag:9,wind:.09,grav:.45,bend:.5},jacket_camo:{held:.0025,room:.032,sleeve:.007,top:1.18,hem:.88,back:.003,k:42,drag:9,wind:.09,grav:.45,bend:.5},jeans:{held:.004,room:.020,sleeve:0,top:.86,hem:.12,back:.005,k:60,drag:8,wind:.05,grav:.7,bend:.6},tshirt:{held:.0015,room:.007,sleeve:.003,top:1.12,hem:.86,back:.003,k:80,drag:10,wind:.03,grav:.4,bend:.6}};
export class Garment{
 constructor(name,d,bin,meshes,bones,rest){const mesh=meshes[0];
  this.name=name;this.mesh=mesh;const n=this.n=d.n,u=this.u=TUNE[name];this.free=Float32Array.from(d.free);this.edge=d.edge;
  // reach of every point: small on the chest, growing smoothly to the hem; sleeves barely move apart from the cuff
  {const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};this.room=new Float32Array(n);this.stiff=new Float32Array(n);for(let i=0;i<n;i++){let arm=0;d.joints[i].forEach((q,k)=>{if(/Arm/.test(q))arm+=d.weights[i][k]});arm=ss(.25,.75,arm);const y=d.pos[i][1],e=ss(u.top,u.hem,y),body=u.held+(u.room-u.held)*e*this.free[i],r=body+(u.held+(u.sleeve-u.held)*this.free[i]-body)*arm;this.room[i]=r;this.stiff[i]=1+5*(1-Math.min(1,r/u.room))}}this.bend=d.bend;this.tri=d.tri;
  this.r=new Float32Array(d.pos.flat());this.p=new Float32Array(n*3);this.v=new Float32Array(n*3);this.t=new Float32Array(n*3);this.tp=new Float32Array(n*3);this.tn=new Float32Array(n*3);this.pn=new Float32Array(n*3);this.first=true;
  this.bones=bones;this.ji=d.joints.map(a=>a.map(k=>bones.findIndex(b=>b.name===k)));this.jw=d.weights;this.rest=rest; // rest = inverse bind matrices
  const L=(a)=>a.map(([i,j])=>Math.hypot(this.r[i*3]-this.r[j*3],this.r[i*3+1]-this.r[j*3+1],this.r[i*3+2]-this.r[j*3+2]));this.el=L(this.edge);this.bl=L(this.bend);
  this.w=128;this.h=Math.ceil(n/this.w)*2;this.data=new Float32Array(this.w*this.h*4);const T=this.tex=new THREE.DataTexture(this.data,this.w,this.h,THREE.RGBAFormat,THREE.FloatType);T.needsUpdate=true;
  const U={cT:{value:T},cH:{value:this.h/2}},inj=(s,depth)=>{Object.assign(s.uniforms,U);s.vertexShader='attribute vec3 cId,cW;uniform highp sampler2D cT;uniform float cH;vec3 cG(float i,float o){return texelFetch(cT,ivec2(int(mod(i,128.)),int(floor(i/128.)+o)),0).xyz;}\n'+s.vertexShader.replace('#include <skinning_vertex>','#include <skinning_vertex>\ntransformed+=cG(cId.x,0.)*cW.x+cG(cId.y,0.)*cW.y+cG(cId.z,0.)*cW.z;');
   // the outer layer wins where cloth layers touch
   if(!depth&&/jacket|tshirt/.test(name))s.vertexShader=s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n{vec4 q=projectionMatrix*vec4(mvPosition.xy,mvPosition.z+'+(/jacket/.test(name)?'.022':'.003')+',1.);gl_Position.z=q.z/q.w*gl_Position.w;}');
   if(!depth)s.vertexShader=s.vertexShader.replace('#include <skinnormal_vertex>','#include <skinnormal_vertex>\nobjectNormal=normalize(objectNormal+(cG(cId.x,cH)*cW.x+cG(cId.y,cH)*cW.y+cG(cId.z,cH)*cW.z));')};
  this.meshes=meshes;const dm=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});dm.onBeforeCompile=s=>inj(s,1);dm.customProgramCacheKey=()=>'clothd'+name;this.depth=dm;
  meshes.forEach((m,k)=>{const q=d.parts[k],g=m.geometry;if(g.attributes.position.count!==q.count)console.warn('cloth count',name,g.attributes.position.count,q.count);g.setAttribute('cId',new THREE.BufferAttribute(Float32Array.from(new Uint16Array(bin,q.idx,q.count*3)),3));g.setAttribute('cW',new THREE.BufferAttribute(new Float32Array(bin,q.wt,q.count*3),3));const t=m.material=m.material.clone();t.onBeforeCompile=s=>inj(s);t.customProgramCacheKey=()=>'cloth'+name+k;m.customDepthMaterial=dm});
  this.M=bones.map(()=>new THREE.Matrix4());this.gd=new Float32Array(n*3)}
 // root: character group; wind: world vector function(x,y,z,t)
 step(dt,root,wind,time){
  const{n,r,p,v,t,tp,tn,pn,free,u}=this,M=this.M;for(let b=0;b<M.length;b++)M[b].multiplyMatrices(this.bones[b].matrixWorld,this.rest[b]);
  tp.set(t);const g0=9.8;
  for(let i=0;i<n;i++){const x=r[i*3],y=r[i*3+1],z=r[i*3+2];let X=0,Y=0,Z=0,gx=0,gy=0,gz=0;for(let k=0;k<4;k++){const w=this.jw[i][k];if(!w)continue;const e=M[this.ji[i][k]].elements;X+=w*(e[0]*x+e[4]*y+e[8]*z+e[12]);Y+=w*(e[1]*x+e[5]*y+e[9]*z+e[13]);Z+=w*(e[2]*x+e[6]*y+e[10]*z+e[14]);gx+=w*e[4];gy+=w*e[5];gz+=w*e[6]}t[i*3]=X;t[i*3+1]=Y;t[i*3+2]=Z;
   // gravity relative to the way the cloth already hangs at rest
   this.gd[i*3]=g0*gx;this.gd[i*3+1]=g0*(gy-1);this.gd[i*3+2]=g0*gz}
  this.normals(t,tn);
  let jump=0;for(let i=0;i<n*3;i+=30)jump=Math.max(jump,Math.abs(t[i]-tp[i]));if(this.first||jump>.6||dt>.2){p.set(t);v.fill(0);tp.set(t);this.first=false}
  const S=dt>.024?3:2,h=dt/S,dr=Math.exp(-u.drag*h);
  for(let s=1;s<=S;s++){const f=s/S,air=[0,0,0];
   for(let i=0;i<n;i++){const a=i*3,F=free[i],tx=tp[a]+(t[a]-tp[a])*f,ty=tp[a+1]+(t[a+1]-tp[a+1])*f,tz=tp[a+2]+(t[a+2]-tp[a+2])*f;
    if(F<.02){p[a]=tx;p[a+1]=ty;p[a+2]=tz;v[a]=v[a+1]=v[a+2]=0;continue}
    if(i%6===0||i===0)wind(tx,ty,tz,time,air);const vx=(t[a]-tp[a])/dt,vy=(t[a+1]-tp[a+1])/dt,vz=(t[a+2]-tp[a+2])/dt,k=u.k*this.stiff[i]*3;
    // wind pushes along the cloth normal
    const nx=tn[a],ny=tn[a+1],nz=tn[a+2],wn=((air[0]-v[a])*nx+(air[1]-v[a+1])*ny+(air[2]-v[a+2])*nz)*u.wind*1.6;
    v[a]+=(k*(tx-p[a])+this.gd[a]*u.grav+nx*wn)*h;v[a+1]+=(k*(ty-p[a+1])+this.gd[a+1]*u.grav+ny*wn)*h;v[a+2]+=(k*(tz-p[a+2])+this.gd[a+2]*u.grav+nz*wn)*h;
    v[a]=vx+(v[a]-vx)*dr;v[a+1]=vy+(v[a+1]-vy)*dr;v[a+2]=vz+(v[a+2]-vz)*dr;
    pn[a]=p[a];pn[a+1]=p[a+1];pn[a+2]=p[a+2];p[a]+=v[a]*h;p[a+1]+=v[a+1]*h;p[a+2]+=v[a+2]*h}
   for(let it=0;it<3;it++){this.solve(this.edge,this.el,.85);if(it===0)this.solve(this.bend,this.bl,u.bend)}
   for(let i=0;i<n;i++){const a=i*3,F=free[i];if(F<.02)continue;const tx=tp[a]+(t[a]-tp[a])*f,ty=tp[a+1]+(t[a+1]-tp[a+1])*f,tz=tp[a+2]+(t[a+2]-tp[a+2])*f;let dx=p[a]-tx,dy=p[a+1]-ty,dz=p[a+2]-tz;
     // stay outside the body, and within reach of the tailored shape
     const dn=dx*tn[a]+dy*tn[a+1]+dz*tn[a+2],lim=-Math.min(u.back,this.room[i]*.6);if(dn<lim){const q=lim-dn;dx+=tn[a]*q;dy+=tn[a+1]*q;dz+=tn[a+2]*q}
     const m=this.room[i],l=Math.hypot(dx,dy,dz);if(l>m){const q=m/l;dx*=q;dy*=q;dz*=q}p[a]=tx+dx;p[a+1]=ty+dy;p[a+2]=tz+dz;
     const q=.92/h;v[a]=v[a]*.08+(p[a]-pn[a])*q;v[a+1]=v[a+1]*.08+(p[a+1]-pn[a+1])*q;v[a+2]=v[a+2]*.08+(p[a+2]-pn[a+2])*q}}
  // displacement and normal change, in the mesh's own space
  this.normals(p,pn);const iv=(this.im||(this.im=new THREE.Matrix4())).copy(this.mesh.matrixWorld).invert().elements,D=this.data,o=this.w*this.h/2*4;
  for(let i=0;i<n;i++){const a=i*3,b=i*4,x=p[a]-t[a],y=p[a+1]-t[a+1],z=p[a+2]-t[a+2],nx=pn[a]-tn[a],ny=pn[a+1]-tn[a+1],nz=pn[a+2]-tn[a+2];
   D[b]=iv[0]*x+iv[4]*y+iv[8]*z;D[b+1]=iv[1]*x+iv[5]*y+iv[9]*z;D[b+2]=iv[2]*x+iv[6]*y+iv[10]*z;D[o+b]=iv[0]*nx+iv[4]*ny+iv[8]*nz;D[o+b+1]=iv[1]*nx+iv[5]*ny+iv[9]*nz;D[o+b+2]=iv[2]*nx+iv[6]*ny+iv[10]*nz}
  this.tex.needsUpdate=true}
 solve(E,L,k){const p=this.p,F=this.free;for(let e=0;e<E.length;e++){const i=E[e][0],j=E[e][1],a=i*3,b=j*3,wi=F[i]<.02?0:1,wj=F[j]<.02?0:1,W=wi+wj;if(!W)continue;const x=p[b]-p[a],y=p[b+1]-p[a+1],z=p[b+2]-p[a+2],l=Math.sqrt(x*x+y*y+z*z)||1e-6,q=k*(l>L[e]?1:.12)*(l-L[e])/l/W;p[a]+=x*q*wi;p[a+1]+=y*q*wi;p[a+2]+=z*q*wi;p[b]-=x*q*wj;p[b+1]-=y*q*wj;p[b+2]-=z*q*wj}}
 normals(P,N){N.fill(0);for(const[i,j,k]of this.tri){const a=i*3,b=j*3,c=k*3,ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2],vx=P[c]-P[a],vy=P[c+1]-P[a+1],vz=P[c+2]-P[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const q of[a,b,c]){N[q]+=x;N[q+1]+=y;N[q+2]+=z}}for(let i=0;i<N.length;i+=3){const l=Math.hypot(N[i],N[i+1],N[i+2])||1;N[i]/=l;N[i+1]/=l;N[i+2]/=l}
  if(this.flip===undefined){let s=0;const cx=[0,0,0];for(let i=0;i<P.length;i+=3){cx[0]+=P[i];cx[2]+=P[i+2]}cx[0]*=3/P.length;cx[2]*=3/P.length;for(let i=0;i<P.length;i+=3)s+=(P[i]-cx[0])*N[i]+(P[i+2]-cx[2])*N[i+2];this.flip=s<0?-1:1}if(this.flip<0)for(let i=0;i<N.length;i++)N[i]=-N[i]}
}
// washing on the line. Shirts hang from two pegs, cloths are folded over the rail.
const css=(r,g,b,a=1)=>`rgba(${r|0},${g|0},${b|0},${a})`;
function garment(kind,w,h){ // paints one real-looking piece: weave, seams, hems, prints, creases
 const W=768,H=Math.round(W*h/w),c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');let s=kind.seed||1;const R=()=>{s=(s*16807)%2147483647;return s/2147483647},tee=kind.tee;
 const outline=()=>{g.beginPath();if(!tee){g.rect(0,0,W,H);return}const X=x=>x*W,Y=y=>y*H;g.moveTo(X(.385),Y(.004));g.quadraticCurveTo(X(.5),Y(.075),X(.615),Y(.004));g.lineTo(X(.70),Y(.022));g.quadraticCurveTo(X(.80),Y(.06),X(.985),Y(.27));g.lineTo(X(.855),Y(.375));g.quadraticCurveTo(X(.80),Y(.30),X(.765),Y(.265));g.quadraticCurveTo(X(.752),Y(.6),X(.765),Y(.99));g.quadraticCurveTo(X(.5),Y(1.0),X(.235),Y(.99));g.quadraticCurveTo(X(.248),Y(.6),X(.235),Y(.265));g.quadraticCurveTo(X(.20),Y(.30),X(.145),Y(.375));g.lineTo(X(.015),Y(.27));g.quadraticCurveTo(X(.20),Y(.06),X(.30),Y(.022));g.closePath()};
 g.save();outline();g.clip();const b=kind.c;g.fillStyle=css(...b);g.fillRect(0,0,W,H);kind.draw?.(g,W,H,R);
 // worn, uneven dye
 for(let i=0;i<26;i++){const x=R()*W,y=R()*H,r=(.12+.3*R())*W,q=g.createRadialGradient(x,y,0,x,y,r),v=R()<.55;q.addColorStop(0,v?'rgba(255,248,235,.075)':'rgba(20,12,8,.075)');q.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=q;g.fillRect(0,0,W,H)}
 // creases
 for(let i=0;i<34;i++){const top=R()<.5,x=tee?(R()<.5?.3:.7)*W+(R()-.5)*W*.08:R()*W,y=top?0:R()*H,a=tee&&top?(R()-.5)*1.5:(R()-.5)*.5,l=(.15+.5*R())*H,lw=2+R()*9;for(const[o,q]of[[0,`rgba(0,0,0,${.05+.09*R()})`],[lw*.9,`rgba(255,250,240,${.04+.06*R()})`]]){g.strokeStyle=q;g.lineWidth=lw;g.lineCap='round';g.beginPath();g.moveTo(x+o,y);g.quadraticCurveTo(x+o+Math.sin(a)*l*.5+(R()-.5)*20,y+l*.5,x+o+Math.sin(a)*l,y+Math.cos(a)*l);g.stroke()}}
 const dash=(f,o=.35)=>{g.setLineDash([5,4]);g.lineWidth=1.6;g.strokeStyle=`rgba(0,0,0,${o})`;f();g.stroke();g.setLineDash([])};
 if(tee){ // inside of the back, neck band, sleeves and hem
  g.fillStyle='rgba(0,0,0,.42)';g.beginPath();g.moveTo(.385*W,.004*H);g.quadraticCurveTo(.5*W,.02*H,.615*W,.004*H);g.quadraticCurveTo(.5*W,.125*H,.385*W,.004*H);g.fill();g.fillStyle='rgba(240,236,228,.8)';g.fillRect(.478*W,.018*H,.044*W,.018*H);
  g.lineWidth=.022*W;g.strokeStyle=css(b[0]*.86,b[1]*.86,b[2]*.86);g.beginPath();g.moveTo(.372*W,.006*H);g.quadraticCurveTo(.5*W,.150*H,.628*W,.006*H);g.stroke();dash(()=>{g.beginPath();g.moveTo(.352*W,.010*H);g.quadraticCurveTo(.5*W,.178*H,.648*W,.010*H)});
  for(const m of[0,1]){const X=x=>(m?1-x:x)*W;g.lineWidth=2.4;g.strokeStyle='rgba(0,0,0,.30)';g.beginPath();g.moveTo(X(.30),.022*H);g.quadraticCurveTo(X(.262),.14*H,X(.238),.268*H);g.stroke();dash(()=>{g.beginPath();g.moveTo(X(.045),.252*H);g.lineTo(X(.170),.352*H)})}
  dash(()=>{g.beginPath();g.moveTo(.24*W,.962*H);g.lineTo(.76*W,.962*H)});dash(()=>{g.beginPath();g.moveTo(.24*W,.970*H);g.lineTo(.76*W,.970*H)},.25)}
 else{dash(()=>{g.beginPath();g.rect(9,9,W-18,H-18)});g.fillStyle='rgba(0,0,0,.10)';g.fillRect(0,0,12,H);g.fillRect(W-12,0,12,H);g.fillRect(0,H-14,W,14)}
 // threads
 const id=g.getImageData(0,0,W,H),d=id.data;for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4,n=1+(R()-.5)*.13+((x%3===0)?-.045:0)+((y%3===0)?-.045:0);d[i]*=n;d[i+1]*=n;d[i+2]*=n}g.putImageData(id,0,0);g.restore();
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t}
const KIND={0:{tee:1,seed:7,c:[205,200,190],draw(g,W,H,R){g.fillStyle='rgba(120,30,40,.72)';g.font=`700 ${W*.10}px Anuphan,sans-serif`;g.textAlign='center';g.fillText('MOK KHRAM',W/2,H*.40);g.font=`600 ${W*.045}px Anuphan,sans-serif`;g.fillText('coffee · 1,200 m',W/2,H*.465)}},
 1:{seed:21,c:[44,66,112],draw(g,W,H){const l=(x,w,q,v)=>{g.fillStyle=q;v?g.fillRect(x*W,0,w*W,H):g.fillRect(0,x*W,W,w*W)};for(const v of[1,0])for(let k=0;k<(v?1:H/W);k+=.115){l(k,.042,'rgba(180,48,52,.62)',v);l(k+.055,.018,'rgba(232,224,204,.55)',v);l(k+.09,.008,'rgba(20,24,40,.6)',v)}}},
 2:{seed:33,c:[118,34,42],draw(g,W,H){const S=(y,h,q)=>{g.fillStyle=q;g.fillRect(0,y*H,W,h*H)};const P=['#d8a53a','#e7e0cf','#2d6a63','#d24a5c'];for(const y0 of[.06,.70]){S(y0,.23,'#1c1d2b');S(y0+.006,.012,P[0]);S(y0+.212,.012,P[0]);for(let x=0;x<W;x+=W/16){const m=x+W/32,cy=(y0+.115)*H,r=W/36;for(const[k,q]of[[1,P[(x/(W/16)|0)%4]],[.62,'#1c1d2b'],[.36,P[1]]]){g.fillStyle=q;g.beginPath();g.moveTo(m,cy-r*k*1.35);g.lineTo(m+r*k,cy);g.lineTo(m,cy+r*k*1.35);g.lineTo(m-r*k,cy);g.fill()}g.fillStyle=P[3];g.fillRect(x-2,cy-r*1.2,4,r*2.4)}S(y0+.032,.010,P[2]);S(y0+.186,.010,P[2])}}},
 3:{tee:1,seed:45,c:[38,42,60],draw(g,W,H,R){g.strokeStyle='rgba(200,196,184,.55)';g.lineWidth=7;for(let i=0;i<3;i++){g.beginPath();g.arc(W/2,H*.46,W*(.06+i*.045),Math.PI*1.08,Math.PI*1.92);g.stroke()}g.fillStyle='rgba(200,196,184,.5)';for(let i=0;i<60;i++)g.fillRect(W*(.38+.24*R()),H*(.47+.03*R()),W*.02*R(),3)}},
 4:{tee:1,seed:58,c:[176,132,58],draw(g,W,H){for(let y=.30;y<.62;y+=.085){g.fillStyle='rgba(52,46,48,.72)';g.fillRect(0,y*H,W,.030*H);g.fillStyle='rgba(226,214,186,.75)';g.fillRect(0,(y+.036)*H,W,.010*H)}}}};
export class Washing{
 constructor(scene,item,light,own,nm){const K=KIND[item.c],tee=!!K.tee,{x,h,z}=item,w=tee?item.w*1.55:item.w,x0=item.x-(w-item.w)/2,y0=-item.y+.07;this.z0=y0-.045;const s=.034,X=this.nx=Math.round(w/s),Y=this.ny=Math.round(h/s),n=(X+1)*(Y+1);this.p=new Float32Array(n*3);this.q=new Float32Array(n*3);this.pin=new Uint8Array(n);const r=new Float32Array(n*3),uv=new Float32Array(n*2),ix=[],peg=tee?[.30,.70]:null;
  for(let j=0;j<=Y;j++)for(let i=0;i<=X;i++){const k=j*(X+1)+i,a=i/X,b=j/Y;r.set([x0+w*a,z-h*b,y0],k*3);uv.set([a,1-b],k*2);if(j===0&&(!peg||peg.some(p=>Math.abs(a-p)<.6/X+.02)))this.pin[k]=1;const sl=tee?.93:.92,xx=x0+w/2+(a-.5)*w*sl;this.p.set([xx,z-h*b-(tee?0:.012*Math.abs(Math.sin(a*9))*(1-b)),y0+Math.sin(a*w*24+x*7)*.022*(.3+.7*b)+(tee?0:.012)],k*3);if(i<X&&j<Y)ix.push(k,k+X+1,k+1,k+1,k+X+1,k+X+2)}
  this.q.set(this.p);const g=this.g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(this.p,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();const nn=nm.clone();nn.wrapS=nn.wrapT=THREE.RepeatWrapping;nn.repeat.set(w*5,h*5);nn.needsUpdate=true;
  const m=new THREE.MeshStandardMaterial({map:garment(K,w,h),normalMap:nn,normalScale:new THREE.Vector2(.8,.8),roughness:.95,side:THREE.DoubleSide,envMapIntensity:.25,...(tee?{alphaTest:.5}:{})});own(m,light);this.mesh=new THREE.Mesh(g,m);this.mesh.castShadow=this.mesh.receiveShadow=true;this.mesh.frustumCulled=false;scene.add(this.mesh);
  if(peg)for(const a of peg){const q=new THREE.Mesh(new THREE.BoxGeometry(.011,.062,.020),new THREE.MeshStandardMaterial({color:'#a98a5c',roughness:.8}));own(q.material,light);q.position.set(x0+w/2+(a-.5)*w*.93,z+.004,y0-.004);q.castShadow=true;this.mesh.add(q)}
  this.e=[];const L=(a,b,k)=>this.e.push([a,b,Math.hypot(r[a*3]-r[b*3],r[a*3+1]-r[b*3+1],r[a*3+2]-r[b*3+2]),k]);for(let j=0;j<=Y;j++)for(let i=0;i<=X;i++){const k=j*(X+1)+i;if(i<X)L(k,k+1,.9);if(j<Y)L(k,k+X+1,.95);if(i<X&&j<Y){L(k,k+X+2,.3);L(k+1,k+X+1,.3)}if(i<X-1)L(k,k+2,.16);if(j<Y-1)L(k,k+2*X+2,.16)}this.a=0}
 step(dt,wind,t){dt=Math.min(dt,.033);const p=this.p,q=this.q,pin=this.pin,N=this.g.attributes.normal.array,a=[0,0,0],H=1/90;this.a=Math.min(this.a+dt,.05);
  while(this.a>=H){this.a-=H;const g=-9.8*H*H;for(let k=0;k<pin.length;k++){if(pin[k])continue;const i=k*3;if(k%3===0)wind(p[i],p[i+1],p[i+2],t,a);const vx=(p[i]-q[i])*.988,vy=(p[i+1]-q[i+1])*.988,vz=(p[i+2]-q[i+2])*.988,wn=((a[0]-vx/H)*N[i]+(a[1]-vy/H)*N[i+1]+(a[2]-vz/H)*N[i+2])*1.35*H*H;q[i]=p[i];q[i+1]=p[i+1];q[i+2]=p[i+2];p[i]+=vx+N[i]*wn;p[i+1]+=vy+N[i+1]*wn+g;p[i+2]+=vz+N[i+2]*wn}
   for(let it=0;it<6;it++)for(const[A,B,l,k]of this.e){const wa=pin[A]?0:1,wb=pin[B]?0:1,W=wa+wb;if(!W)continue;const u=A*3,v=B*3,x=p[v]-p[u],y=p[v+1]-p[u+1],z=p[v+2]-p[u+2],d=Math.sqrt(x*x+y*y+z*z)||1e-6,s=k*(d-l)/d/W;p[u]+=x*s*wa;p[u+1]+=y*s*wa;p[u+2]+=z*s*wa;p[v]-=x*s*wb;p[v+1]-=y*s*wb;p[v+2]-=z*s*wb}
   for(let i=2;i<p.length;i+=3)if(p[i]<this.z0)p[i]=this.z0} // never swings back through the posts
  this.g.attributes.position.needsUpdate=true;this.g.computeVertexNormals()}
}
