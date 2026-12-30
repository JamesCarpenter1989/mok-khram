// Every download of the village goes through here. It is never given up for being slow, only when nothing at all arrives for
// a while; then it is dropped and asked for again. NET says how it is going, for the launch page and for faults in plain words.
(()=>{const raw=self.fetch.bind(self),N=self.NET={raw,bytes:0,at:performance.now(),again:0,files:0,bad:''},nap=ms=>new Promise(r=>setTimeout(r,ms));
 self.fetch=async(u,o)=>{const url=new URL(u?.url||u,document.baseURI);if(url.origin!==location.origin||!url.pathname.includes('/assets/'))return raw(u,o);
  for(let k=0;;k++){const c=new AbortController();let t;const live=()=>{N.at=performance.now();clearTimeout(t);t=setTimeout(()=>c.abort(),k?15e3:10e3)};live();
   try{const a=await raw(url.href,{signal:c.signal,cache:k?'reload':'default'});if(a.status>=500)throw Error('busy '+a.status);if(!a.ok){clearTimeout(t);N.bad=a.status+' '+url.pathname.split('/').pop();return a}
    const q=a.body.getReader(),p=[];for(;;){live();const{done,value}=await q.read();if(done)break;p.push(value);N.bytes+=value.length}clearTimeout(t);N.files++;const type=a.headers.get('content-type')||'';return new Response(new Blob(p,{type}),{status:200,headers:{'content-type':type}})}
   catch(e){clearTimeout(t);N.again++;N.bad=(e.name==='AbortError'?'stalled: ':'dropped: ')+url.pathname.split('/').pop();if(k>=7)throw Error('could not fetch '+url.pathname.split('/').pop());if(navigator.onLine===false)await Promise.race([new Promise(r=>addEventListener('online',r,{once:true})),nap(6e3)]);await nap(300+500*k)}}}})();
