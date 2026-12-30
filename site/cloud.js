// His story can also live in a private place on GitHub, so it goes on overnight without this phone. What goes there: his life
// (made up) and the short notes he keeps about his friend. Never what was said word for word, and never a key.
const REPO='JamesCarpenter1989/mok-khram-private',API='https://api.github.com/repos/'+REPO+'/contents/',enc=s=>{const u=new TextEncoder().encode(s);let b='';for(let i=0;i<u.length;i+=32768)b+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(b)},dec=s=>new TextDecoder().decode(Uint8Array.from(atob(s.replace(/\s/g,'')),c=>c.charCodeAt(0)));
export class Cloud{
 constructor(store,mind,life){this.store=store;this.mind=mind;this.life=life;this.key=store.get('keyS')||'';this.sha={};life.cloud=this}
 get on(){return!!this.key}
 rekey(k){this.key=k;this.store.set('keyS',k||null);this.sha={};this.sent=''}
 async call(path,opt={}){const r=await fetch(API+path+(opt.method?'':'?t='+Date.now()),{...opt,cache:'no-store',signal:AbortSignal.timeout?.(20000),headers:{authorization:'Bearer '+this.key,accept:'application/vnd.github+json','x-github-api-version':'2022-11-28'}});if(r.status===404&&!opt.method)return null;if(!r.ok){const e=Error('github '+r.status);e.status=r.status;try{e.detail=(await r.json()).message}catch{}throw e}return r.json()}
 async read(path){const j=await this.call(path);if(!j){delete this.sha[path];return null}this.sha[path]=j.sha;return JSON.parse(dec(j.content))}
 async put(path,data,why){const go=()=>this.call(path,{method:'PUT',body:JSON.stringify({message:why,content:enc(JSON.stringify(data,null,1)+'\n'),...(this.sha[path]?{sha:this.sha[path]}:{})})});let j;try{j=await go()}catch(e){if(e.status!==409&&e.status!==422)throw e;await this.read(path);j=await go()}this.sha[path]=j.content.sha}
 // the newer of the two stories is the true one
 newer(a,b){return!b||!!a&&((a.day||'')>(b.day||'')||a.day===b.day&&(a.at||0)>(b.at||0))}
 pull(){if(!this.on)return null;return this.pulling??=(async()=>{const r=await this.read('story/state.json'),l=this.life.s;if(r?.v===1&&this.newer(r,l)){this.mind.m.story=r;this.mind.save();this.got=Date.now();return'got'}if(l&&this.newer(l,r)){await this.put('story/state.json',l,'Story from the phone');return'sent'}return'same'})().finally(()=>this.pulling=null)}
 async story(){if(!this.on||!this.life.s)return;try{await this.read('story/state.json');await this.put('story/state.json',this.life.s,'Story from the phone')}catch(e){this.err=e}}
 // short notes only: facts he remembers, what chats were about, what he promised to ask
 notes(){const m=this.mind.m,f=(k,n)=>(m[k]||[]).slice(-n).map(q=>({d:q.d,en:q.en}));return{v:1,you:f('you',14),talks:f('talks',5),us:f('us',6),fah:f('fah',8),mood:m.mood||''}}
 async note(){if(!this.on)return;const n=this.notes(),t=JSON.stringify(n);if(t===this.sent)return;try{const was=await this.read('story/notes.json');if(!was||JSON.stringify({...was,at:undefined})!==JSON.stringify({...n,at:undefined}))await this.put('story/notes.json',{...n,at:Date.now()},'Notes from the phone');this.sent=t}catch(e){this.err=e}}
 // in and out, quietly; says how it went
 async sync(){if(!this.on)return null;try{const r=await this.pull();await this.note();this.err=null;return r}catch(e){this.err=e;return null}}
 why(e=this.err){return!e?'':e.status===401?'GitHub did not accept the key. It may be mistyped or expired.':e.status===403?'The key does not have permission. It needs Contents: Read and write.':e.status===404?'The key cannot see the private repo. Check that it was chosen when the key was made.':e.name==='TimeoutError'?'GitHub took too long to answer.':e instanceof TypeError?'No connection to GitHub.':'GitHub said: '+(e.detail||e.message)}
}
