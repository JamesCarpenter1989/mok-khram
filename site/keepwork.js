// The saving itself, away from the drawing so the village stays smooth. Started by keep.js
const hex=b=>[...new Uint8Array(b)].slice(0,8).map(x=>x.toString(16).padStart(2,'0')).join('');
onmessage=async({data:{ROOT,BOX,miss,files,road,ctl}})=>{try{const box=await caches.open(BOX),todo=[...miss];
 const one=async()=>{for(let f;f=todo.shift();){const[p,h,s,k]=f;let ok=false;for(const[u,m]of ctl?[[k,'default'],[k,'reload']]:[[ROOT+p,'force-cache'],[k,'reload'],[k,'reload']]){const r=await fetch(u,{cache:m}).catch(()=>null);if(r?.status!==200)continue;const b=await r.arrayBuffer().catch(()=>null);if(!b||hex(await crypto.subtle.digest('SHA-256',b))!==h)continue;await box.put(k,new Response(b,{headers:{'content-type':r.headers.get('content-type')||''}}));ok=true;break}
  if(!ok)throw Error('could not save '+p);postMessage({s})}};
 await Promise.all([one(),one()]);
 const want=new Set(Object.entries(files).map(([p,h])=>ROOT+p+'?h='+h));want.add(ROOT+'files.json');for(const q of await box.keys())if(!want.has(q.url))await box.delete(q);
 if(road){const b=await caches.open(road);for(const t of['dawn','day','dusk','night']){const f=ROOT+'ui/road_'+t+'.mp4';if(!await b.match(f)){const r=await fetch(f);if(r.status===200)await b.put(f,r)}}}postMessage({done:1})}
 catch(e){postMessage({err:String(e.name+' '+e.message)})}};
