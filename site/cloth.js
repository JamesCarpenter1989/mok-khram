// Real cloth: each garment has a light proxy that is simulated every frame (inertia, gravity, wind, body contact).
// The detailed mesh follows its proxy in the vertex shader, on top of normal skinning.
import * as THREE from 'three';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const TUNE={jacket_hmong:{room:.11,back:.006,k:14,drag:1.1,wind:1.0,bend:.35},jacket_camo:{room:.12,back:.006,k:12,drag:1.0,wind:.9,bend:.30},jeans:{room:.05,back:.006,k:34,drag:2.2,wind:.55,bend:.5},tshirt:{room:.045,back:.012,k:26,drag:1.8,wind:.5,bend:.4}};
export class Garment{
 constructor(name,d,bin,meshes,bones,rest){const mesh=meshes[0];
  this.name=name;this.mesh=mesh;const n=this.n=d.n,u=this.u=TUNE[name];this.free=Float32Array.from(d.free);this.edge=d.edge;this.bend=d.bend;this.tri=d.tri;
  this.r=new Float32Array(d.pos.flat());this.p=new Float32Array(n*3);this.v=new Float32Array(n*3);this.t=new Float32Array(n*3);this.tp=new Float32Array(n*3);this.tn=new Float32Array(n*3);this.pn=new Float32Array(n*3);this.first=true;
  this.bones=bones;this.ji=d.joints.map(a=>a.map(k=>bones.findIndex(b=>b.name===k)));this.jw=d.weights;this.rest=rest; // rest = inverse bind matrices
  const L=(a)=>a.map(([i,j])=>Math.hypot(this.r[i*3]-this.r[j*3],this.r[i*3+1]-this.r[j*3+1],this.r[i*3+2]-this.r[j*3+2]));this.el=L(this.edge);this.bl=L(this.bend);
  this.w=128;this.h=Math.ceil(n/this.w)*2;this.data=new Float32Array(this.w*this.h*4);const T=this.tex=new THREE.DataTexture(this.data,this.w,this.h,THREE.RGBAFormat,THREE.FloatType);T.needsUpdate=true;
  const U={cT:{value:T},cH:{value:this.h/2}},inj=(s,depth)=>{Object.assign(s.uniforms,U);s.vertexShader='attribute vec3 cId,cW;uniform highp sampler2D cT;uniform float cH;vec3 cG(float i,float o){return texelFetch(cT,ivec2(int(mod(i,128.)),int(floor(i/128.)+o)),0).xyz;}\n'+s.vertexShader.replace('#include <skinning_vertex>','#include <skinning_vertex>\ntransformed+=cG(cId.x,0.)*cW.x+cG(cId.y,0.)*cW.y+cG(cId.z,0.)*cW.z;');
   // the outer layer wins where cloth layers touch
   if(!depth&&/jacket|tshirt/.test(name))s.vertexShader=s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n{vec4 q=projectionMatrix*vec4(mvPosition.xy,mvPosition.z+'+(/jacket/.test(name)?'.035':'.018')+',1.);gl_Position.z=q.z/q.w*gl_Position.w;}');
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
    if(i%6===0||i===0)wind(tx,ty,tz,time,air);const vx=(t[a]-tp[a])/dt,vy=(t[a+1]-tp[a+1])/dt,vz=(t[a+2]-tp[a+2])/dt,k=u.k*(1.6-F)*4;
    // wind pushes along the cloth normal
    const nx=tn[a],ny=tn[a+1],nz=tn[a+2],wn=((air[0]-v[a])*nx+(air[1]-v[a+1])*ny+(air[2]-v[a+2])*nz)*u.wind*1.6;
    v[a]+=(k*(tx-p[a])+this.gd[a]*.8+nx*wn)*h;v[a+1]+=(k*(ty-p[a+1])+this.gd[a+1]*.8+ny*wn)*h;v[a+2]+=(k*(tz-p[a+2])+this.gd[a+2]*.8+nz*wn)*h;
    v[a]=vx+(v[a]-vx)*dr;v[a+1]=vy+(v[a+1]-vy)*dr;v[a+2]=vz+(v[a+2]-vz)*dr;
    pn[a]=p[a];pn[a+1]=p[a+1];pn[a+2]=p[a+2];p[a]+=v[a]*h;p[a+1]+=v[a+1]*h;p[a+2]+=v[a+2]*h}
   for(let it=0;it<3;it++){this.solve(this.edge,this.el,.85);if(it===0)this.solve(this.bend,this.bl,u.bend)}
   for(let i=0;i<n;i++){const a=i*3,F=free[i];if(F<.02)continue;const tx=tp[a]+(t[a]-tp[a])*f,ty=tp[a+1]+(t[a+1]-tp[a+1])*f,tz=tp[a+2]+(t[a+2]-tp[a+2])*f;let dx=p[a]-tx,dy=p[a+1]-ty,dz=p[a+2]-tz;
     // stay outside the body, and within reach of the tailored shape
     const dn=dx*tn[a]+dy*tn[a+1]+dz*tn[a+2],lim=-u.back*F;if(dn<lim){const q=lim-dn;dx+=tn[a]*q;dy+=tn[a+1]*q;dz+=tn[a+2]*q}
     const m=u.room*F,l=Math.hypot(dx,dy,dz);if(l>m){const q=m/l;dx*=q;dy*=q;dz*=q}p[a]=tx+dx;p[a+1]=ty+dy;p[a+2]=tz+dz;
     const q=.92/h;v[a]=v[a]*.08+(p[a]-pn[a])*q;v[a+1]=v[a+1]*.08+(p[a+1]-pn[a+1])*q;v[a+2]=v[a+2]*.08+(p[a+2]-pn[a+2])*q}}
  // displacement and normal change, in the mesh's own space
  this.normals(p,pn);const iv=(this.im||(this.im=new THREE.Matrix4())).copy(this.mesh.matrixWorld).invert().elements,D=this.data,o=this.w*this.h/2*4;
  for(let i=0;i<n;i++){const a=i*3,b=i*4,x=p[a]-t[a],y=p[a+1]-t[a+1],z=p[a+2]-t[a+2],nx=pn[a]-tn[a],ny=pn[a+1]-tn[a+1],nz=pn[a+2]-tn[a+2];
   D[b]=iv[0]*x+iv[4]*y+iv[8]*z;D[b+1]=iv[1]*x+iv[5]*y+iv[9]*z;D[b+2]=iv[2]*x+iv[6]*y+iv[10]*z;D[o+b]=iv[0]*nx+iv[4]*ny+iv[8]*nz;D[o+b+1]=iv[1]*nx+iv[5]*ny+iv[9]*nz;D[o+b+2]=iv[2]*nx+iv[6]*ny+iv[10]*nz}
  this.tex.needsUpdate=true}
 solve(E,L,k){const p=this.p,F=this.free;for(let e=0;e<E.length;e++){const i=E[e][0],j=E[e][1],a=i*3,b=j*3,wi=F[i]<.02?0:1,wj=F[j]<.02?0:1,W=wi+wj;if(!W)continue;const x=p[b]-p[a],y=p[b+1]-p[a+1],z=p[b+2]-p[a+2],l=Math.sqrt(x*x+y*y+z*z)||1e-6,q=k*(l-L[e])/l/W;p[a]+=x*q*wi;p[a+1]+=y*q*wi;p[a+2]+=z*q*wi;p[b]-=x*q*wj;p[b+1]-=y*q*wj;p[b+2]-=z*q*wj}}
 normals(P,N){N.fill(0);for(const[i,j,k]of this.tri){const a=i*3,b=j*3,c=k*3,ux=P[b]-P[a],uy=P[b+1]-P[a+1],uz=P[b+2]-P[a+2],vx=P[c]-P[a],vy=P[c+1]-P[a+1],vz=P[c+2]-P[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(const q of[a,b,c]){N[q]+=x;N[q+1]+=y;N[q+2]+=z}}for(let i=0;i<N.length;i+=3){const l=Math.hypot(N[i],N[i+1],N[i+2])||1;N[i]/=l;N[i+1]/=l;N[i+2]/=l}
  if(this.flip===undefined){let s=0;const cx=[0,0,0];for(let i=0;i<P.length;i+=3){cx[0]+=P[i];cx[2]+=P[i+2]}cx[0]*=3/P.length;cx[2]*=3/P.length;for(let i=0;i<P.length;i+=3)s+=(P[i]-cx[0])*N[i]+(P[i+2]-cx[2])*N[i+2];this.flip=s<0?-1:1}if(this.flip<0)for(let i=0;i<N.length;i++)N[i]=-N[i]}
}
// washing on the line: a full cloth sheet per item
export class Washing{
 constructor(scene,item,mat,H){const{x,y,w,h,z,sleeves}=item;this.nx=sleeves?14:Math.round(w/.055);this.ny=Math.round(h/.055);const X=this.nx,Y=this.ny,n=(X+1)*(Y+1);this.p=new Float32Array(n*3);this.r=new Float32Array(n*3);this.q=new Float32Array(n*3);
  const uv=new Float32Array(n*2),ix=[];for(let j=0;j<=Y;j++)for(let i=0;i<=X;i++){const k=j*(X+1)+i,a=i/X,b=j/Y;let px=x+w*a,py=z-h*b;if(sleeves){const s=Math.max(0,1-b*3.2);px=x+w/2+(a-.5)*w*(1+s*.75);py-=s*Math.abs(a-.5)*.16}this.r.set([px,py,-y+Math.sin(a*9+x)*.012*(1+b)],k*3);uv.set([a*w*3,b*h*3],k*2);if(i<X&&j<Y)ix.push(k,k+X+1,k+1,k+1,k+X+1,k+X+2)}
  this.p.set(this.r);this.q.set(this.r);const g=this.g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(this.p,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();const m=this.mesh=new THREE.Mesh(g,mat);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;scene.add(m);
  this.e=[];const L=(a,b,k)=>this.e.push([a,b,Math.hypot(this.r[a*3]-this.r[b*3],this.r[a*3+1]-this.r[b*3+1],this.r[a*3+2]-this.r[b*3+2]),k]);for(let j=0;j<=Y;j++)for(let i=0;i<=X;i++){const k=j*(X+1)+i;if(i<X)L(k,k+1,.9);if(j<Y)L(k,k+X+1,.9);if(i<X&&j<Y){L(k,k+X+2,.35);L(k+1,k+X+1,.35)}if(i<X-1)L(k,k+2,.12);if(j<Y-1)L(k,k+2*X+2,.12)}
  // pegged a little slack, so it hangs in folds
  for(let j=0;j<=Y;j++)for(let i=0;i<=X;i++){const k=(j*(X+1)+i)*3,a=i/X,pg=Math.abs(Math.sin(a*Math.PI*3));this.p[k]=this.q[k]=x+w/2+(this.r[k]-x-w/2)*.90;this.p[k+1]-=.022*pg*(1-j/Y);this.q[k+1]=this.p[k+1];this.p[k+2]+=Math.sin(a*w*19+x*7)*.030*(.35+.65*j/Y);this.q[k+2]=this.p[k+2]}}
 step(dt,wind,t){dt=Math.min(dt,.033);const X=this.nx,p=this.p,q=this.q,N=this.g.attributes.normal.array,a=[0,0,0],g=-9.8*dt*dt;for(let k=X+1;k<p.length/3;k++){const i=k*3;wind(p[i],p[i+1],p[i+2],t,a);const vx=(p[i]-q[i])*.985,vy=(p[i+1]-q[i+1])*.985,vz=(p[i+2]-q[i+2])*.985,wn=((a[0]-vx/dt)*N[i]+(a[1]-vy/dt)*N[i+1]+(a[2]-vz/dt)*N[i+2])*1.5*dt*dt;q[i]=p[i];q[i+1]=p[i+1];q[i+2]=p[i+2];p[i]+=vx+N[i]*wn+a[0]*.25*dt*dt;p[i+1]+=vy+N[i+1]*wn+g;p[i+2]+=vz+N[i+2]*wn+a[2]*.25*dt*dt}
  for(let it=0;it<5;it++)for(const[A,B,l,k]of this.e){const u=A*3,v=B*3,x=p[v]-p[u],y=p[v+1]-p[u+1],z=p[v+2]-p[u+2],d=Math.sqrt(x*x+y*y+z*z)||1e-6,wa=A<=X?0:1,wb=B<=X?0:1,W=wa+wb;if(!W)continue;const s=k*(d-l)/d/W;p[u]+=x*s*wa;p[u+1]+=y*s*wa;p[u+2]+=z*s*wa;p[v]-=x*s*wb;p[v+1]-=y*s*wb;p[v+2]-=z*s*wb}
  this.g.attributes.position.needsUpdate=true;this.g.computeVertexNormals()}
}
