// His story can also live in a private place on GitHub, so it goes on overnight without this phone. What goes there: his life
// (made up) and the short notes he keeps about his friend. Never what was said word for word, and never a key.
const REPO='JamesCarpenter1989/mok-khram-private',API='https://api.github.com/repos/'+REPO+'/contents/',enc=s=>{const u=new TextEncoder().encode(s);let b='';for(let i=0;i<u.length;i+=32768)b+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(b)},dec=s=>new TextDecoder().decode(Uint8Array.from(atob(s.replace(/\s/g,'')),c=>c.charCodeAt(0)));
export class Cloud{
 constructor(store,mind,life){this.store=store;this.mind=mind;this.life=life;this.key=store.get('keyS')||'';this.sha={};life.cloud=this;this.asks=this.load('asks',[]);this.ans=this.load('ans',[])}
 load(k,d){try{return JSON.parse(this.store.get(k))||d}catch{return d}}
 keep(k){this.store.set(k,JSON.stringify(this[k]))}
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
 async sync(){if(!this.on)return null;try{const r=await this.pull();await this.note();await this.table();this.err=null;return r}catch(e){this.err=e;return null}}
 // ---- designs waiting for a yes. The builder leaves a picture and a question; the answer goes back as one short note
 said(a){return this.ans.find(x=>x.id===a.id&&x.v===a.v)}
 get due(){return this.on?this.asks.find(a=>a.url&&!this.said(a))||null:null}
 async table(){const l=await this.read('design/asks.json');if(Array.isArray(l)){this.asks=l.filter(a=>a?.id&&a.pic&&a.th).map(a=>({...a,url:this.asks.find(o=>o.id===a.id&&o.v===a.v)?.url}));this.store.set('asks',JSON.stringify(this.asks.map(a=>({...a,url:undefined}))))}
  const a=this.asks.find(x=>!this.said(x));if(a&&!a.url)a.url=URL.createObjectURL(await this.pic(a));if(this.ans.some(x=>!x.sent))await this.send()}
 async pic(a){const box=await self.caches?.open('leng-design').catch(()=>null),k='design-'+a.id+'-'+a.v,hit=await box?.match(k).catch(()=>null);if(hit)return hit.blob();const r=await fetch(API+a.pic,{cache:'no-store',signal:AbortSignal.timeout?.(30000),headers:{authorization:'Bearer '+this.key,accept:'application/vnd.github.raw+json','x-github-api-version':'2022-11-28'}});if(!r.ok){const e=Error('github '+r.status);e.status=r.status;throw e}const b=new Blob([await r.arrayBuffer()],{type:'image/jpeg'});if(box){for(const q of await box.keys())await box.delete(q);box.put(k,new Response(b)).catch(()=>{})}return b}
 async answer(a,verdict,note){this.ans=[...this.ans.filter(x=>!(x.id===a.id&&x.v===a.v)),{id:a.id,v:a.v,what:a.what,...(a.by==='app'?{by:'app'}:{}),verdict,note:String(note||'').slice(0,300),d:new Date().toISOString().slice(0,10),at:Date.now()}].slice(-30);this.keep('ans');try{await this.send();return true}catch(e){this.err=e;return false}}
 async send(){const mine=this.ans.filter(x=>!x.sent);if(!mine.length||!this.on)return;const old=await this.read('design/answers.json')||[],l=[...old.filter(o=>!mine.some(m=>m.id===o.id&&m.v===o.v)),...mine];await this.put('design/answers.json',l,'Answer from the phone: '+mine.map(m=>m.id+' '+m.verdict).join(', '));for(const m of mine)m.sent=1;this.keep('ans')}
 // what he knows about it while he talks
 prompt(){const a=this.due,w={yes:'said yes to it',change:'wants it changed first',no:'said no to it'},old=this.ans.filter(x=>x.by!=='app'&&!this.asks.some(q=>q.id===x.id&&q.v>x.v)).slice(-4).map(x=>`- He showed พี่ his design for ${x.what} on ${x.d}. พี่ ${w[x.verdict]}${x.note?': '+x.note:''}. ${x.verdict==='yes'?'It is not built until HIS LIFE or what is around him says so.':x.verdict==='change'?'He is still redoing the drawing.':''}`).join('\n');
  return(old?`\nDESIGNS HE HAS SHOWN พี่\n${old}\n`:'')+(a&&a.by!=='app'?`\nA DESIGN HE WANTS พี่'S OPINION ON. He has drawn up ${a.what} on his phone and ${this.shown?'is holding the picture out right now, พี่ is looking at it':'wants to show พี่ the picture'}. What the picture shows: ${a.see} He will not start without a clear yes from พี่. He is proud and nervous, wants an honest opinion, and can answer questions about any part of it. If พี่ talks about something else he follows that; he does not push.
"design" is null unless พี่ has just given his verdict, or asked to see the picture:
- {"verdict":"yes","note":""} only when พี่ clearly approves it as it is ("เอาเลย", "สวยแล้ว ทำเลย", "yes, build it"). Praise alone ("สวยดี", "nice") is not a yes: he thanks him and asks whether he should go ahead.
- {"verdict":"change","note":"..."} when พี่ wants something different. note lists in short plain English every change asked for so far, nothing added.
- {"verdict":"no","note":"why, in short plain English"} when พี่ does not want it at all.
- {"verdict":"show","note":""} when พี่ asks to see the picture (again).
With yes, change or no, th says back in a few words what he understood, so พี่ can tell whether he heard right, and asks him to tap to confirm. If any of it was a guess, design is null and he asks.\n`:'')}
 why(e=this.err){return!e?'':e.status===401?'GitHub did not accept the key. It may be mistyped or expired.':e.status===403?'The key does not have permission. It needs Contents: Read and write.':e.status===404?'The key cannot see the private repo. Check that it was chosen when the key was made.':e.name==='TimeoutError'?'GitHub took too long to answer.':e instanceof TypeError?'No connection to GitHub.':'GitHub said: '+(e.detail||e.message)}
}
