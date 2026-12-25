// The voice thread: sound drawn as cross-stitch, like the embroidery on his jacket.
const COL={w:'#fff6e8',y:'#f6b338',p:'#ff5b7c',t:'#3fc0bb',i:'#1b2042',c:'#ffd98a'};
function sprite(col,g){const c=document.createElement('canvas');c.width=c.height=Math.ceil(g*1.25);const x=c.getContext('2d');x.lineCap='round';const m=g*.2,w=g*.34,l=(a,b,d,e,q,s)=>{x.strokeStyle=q;x.lineWidth=s;x.beginPath();x.moveTo(a,b);x.lineTo(d,e);x.stroke()};const o=g*.1;l(m+o,m+o*2,g-m+o,g-m+o*2,'rgba(0,0,0,.32)',w*1.2);l(g-m+o,m+o*2,m+o,g-m+o*2,'rgba(0,0,0,.32)',w*1.2);x.filter='brightness(.88)';l(m,m,g-m,g-m,col,w);x.filter='none';l(g-m,m,m,g-m,col,w);l(g-m,m-w*.12,m,g-m-w*.12,'rgba(255,255,255,.28)',w*.26);return c}
export class Thread{
 constructor(cv,pal={edge:'p',mid:'y',core:'t'}){this.c=cv;this.x=cv.getContext('2d');this.pal=pal;this.h=new Float32Array(64);this.t=0;this.lv=0;this.amp=0;this.fill=1;this.calm=matchMedia('(prefers-reduced-motion:reduce)')}
 // level 0..1 is the loudness now; amp is how tall the pattern may grow, in stitches
 draw(dt,level,amp){const c=this.c,W=c.clientWidth,H=c.clientHeight,D=Math.min(3,devicePixelRatio||1);if(!W)return;if(c.width!==Math.round(W*D)||c.height!==Math.round(H*D)){c.width=Math.round(W*D);c.height=Math.round(H*D);this.S=null}
  const n=Math.max(27,Math.round(W/11.5)|1),g=c.width/n;if(!this.S){this.S={};for(const k in COL)this.S[k]=sprite(COL[k],g)}
  this.amp+=(amp-this.amp)*(1-Math.exp(-dt*7));this.lv+=(level-this.lv)*(1-Math.exp(-dt*(level>this.lv?26:9)));this.t+=dt;const step=.045;while(this.t>step){this.t-=step;this.h.copyWithin(1,0);this.h[0]=Math.min(1,this.lv*(.62+.55*Math.random()))}
  const x=this.x,mid=(n-1)/2,cy=c.height/2-g/2,rows=Math.floor((c.height/g-1)/2);x.clearRect(0,0,c.width,c.height);const lim=this.fill*n;
  for(let i=0;i<n;i++){if(i>=lim)break;const d=Math.abs(i-mid),env=Math.pow(Math.max(0,1-(d/mid)**2),.9),v=this.calm.matches?this.lv*(.55+.45*Math.abs(Math.sin(i*1.9))):this.h[Math.min(63,d|0)]*(.72+.28*Math.abs(Math.sin(i*1.7))),a=Math.min(rows,Math.round(v*env*this.amp));
   for(let q=-a;q<=a;q++){const z=Math.abs(q),k=z===0?'w':z>a*.66?this.pal.edge:z>a*.33?this.pal.mid:this.pal.core;x.drawImage(this.S[k],i*g,cy+q*g)}}}
}
