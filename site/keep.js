// Saves what is still missing on the phone, quietly, once you are in the village. sw.js serves it from there.
const BOX='leng-app',ROOT=new URL('./',document.baseURI).href;
export const Keep={have:0,all:0,done:false,err:'',
 async count(){const box=await caches.open(BOX),l=await(await box.match(ROOT+'files.json'))?.json();if(!l)return null;const on=new Set((await box.keys()).map(q=>q.url));this.all=0;this.have=0;const miss=[];for(const p in l.files){const s=l.size[p]||0,k=ROOT+p+'?h='+l.files[p];this.all+=s;on.has(k)?this.have+=s:miss.push([p,l.files[p],s,k])}this.done=!miss.length;return{box,l,on,miss}},
 async fill(road){if(this.busy||!self.caches||!navigator.serviceWorker)return;this.busy=1;const get=self.NET?.raw||fetch;try{navigator.storage?.persist?.().catch(()=>{});let c=await this.count();
   if(!c){const r=await get(ROOT+'files.json?t='+Date.now(),{cache:'no-store'});if(!r.ok)return;const t=await r.text();if(!JSON.parse(t).files)return;await(await caches.open(BOX)).put(ROOT+'files.json',new Response(t,{headers:{'content-type':'application/json'}}));c=await this.count()}
   const n=navigator.connection;if(n?.saveData||n?.type==='cellular'){this.err='Waiting for Wi-Fi to save the rest.';return}this.err='';
   await new Promise((ok,no)=>{const w=new Worker('keepwork.js');w.onmessage=({data:d})=>{if(d.s)this.have+=d.s;if(d.done){w.terminate();ok()}if(d.err){w.terminate();no(Error(d.err))}};w.onerror=()=>{w.terminate();no(Error('worker'))};w.postMessage({ROOT,BOX,miss:c.miss,files:c.l.files,road,ctl:!!navigator.serviceWorker.controller})});this.done=true}
  catch(e){this.err=/quota/i.test(e.name+e.message)?'This phone has no room left to save it.':'Some of it is not saved yet. It carries on next time.'}finally{this.busy=0}},
 get text(){const m=x=>Math.round(x/1e6);return this.done?'All of it, '+m(this.all)+' MB':this.all?m(this.have)+' of '+m(this.all)+' MB':'Not yet'}};
