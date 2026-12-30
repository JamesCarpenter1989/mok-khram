// Keeps the village on the phone. files.json (made at every deploy) names each file and its fingerprint: a file that has not
// changed comes from the phone, a changed one is fetched once. Anything unexpected falls through to the ordinary network.
const BOX='leng-app',ROOT=new URL('./',self.location.href).href,LIST=ROOT+'files.json';let list=null;
const key=(p,h)=>ROOT+p+'?h='+h,hex=b=>[...new Uint8Array(b)].slice(0,8).map(x=>x.toString(16).padStart(2,'0')).join('');
const known=async()=>list||(list=await(await(await caches.open(BOX)).match(LIST))?.json()||null);
// at every opening: is there a newer village? With no or slow internet the one on the phone opens
const newest=async()=>{try{const r=await fetch(LIST+'?t='+Date.now(),{cache:'no-store',signal:AbortSignal.timeout(await known()?2500:8000)});if(r.ok){const t=await r.text(),j=JSON.parse(t);if(j.files){list=j;await(await caches.open(BOX)).put(LIST,new Response(t,{headers:{'content-type':'application/json'}}))}}}catch{}return known()};
async function give(e,p,nav){const l=nav?await newest():await known(),h=l?.files[p];if(!h)return fetch(e.request);const box=await caches.open(BOX),k=key(p,h);
 if(e.request.cache!=='reload'){const hit=await box.match(k);if(hit)return hit}
 let r;try{r=await fetch(k)}catch(x){const old=nav&&(await box.keys()).find(q=>q.url.startsWith(ROOT+p+'?h='));if(old)return box.match(old);throw x}if(r.status!==200)return r;const c=r.clone();
 e.waitUntil((async()=>{const b=await c.arrayBuffer();if(hex(await crypto.subtle.digest('SHA-256',b))===h)await box.put(k,new Response(b,{headers:{'content-type':r.headers.get('content-type')||''}}))})().catch(()=>{}));return r}
self.addEventListener('install',()=>self.skipWaiting());self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);if(q.method!=='GET'||!u.href.startsWith(ROOT)||u.searchParams.has('h')||q.headers.has('range')||/(\.mp4|files\.json|sw\.js)$/.test(u.pathname))return;
 const nav=q.mode==='navigate',p=decodeURI(u.href.slice(ROOT.length).split(/[?#]/)[0])||'index.html';e.respondWith(give(e,p,nav).catch(()=>fetch(q)))});
