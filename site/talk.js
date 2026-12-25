// What Leng says and how he sounds. Two ways to run:
//  - inside claude.ai: Claude writes his lines and a stock voice reads them
//  - on the web with a Google key (kept only on this device): Gemini hears you, and a voice designed for him speaks
const G='https://generativelanguage.googleapis.com/v1beta/',mem={};
export const store={get(k){try{return localStorage.getItem('leng.'+k)??mem[k]}catch{return mem[k]}},set(k,v){mem[k]=v;try{v==null?localStorage.removeItem('leng.'+k):localStorage.setItem('leng.'+k,v)}catch{}}};
const DOING={rake:'raking coffee cherries that are drying on the mat in front of the house, wearing his old camo jacket',chop:'splitting firewood by the log stack, wearing his old camo jacket',sit:'sitting on the step doing nothing much, wearing his Hmong jacket and jeans',farm:'up on the family coffee plot on the hillside, picking red cherries into a basket on his hip, wearing his old camo jacket, the tan stray dog with him',shop:'at Pa Mee’s little wooden corner shop across the road, picking out a snack, wearing his Hmong jacket and jeans',sleep:'in bed under a blanket. He was fast asleep and his friend just woke him up. He is groggy, mumbling, a bit whiny, funny about it, and wants to go back to sleep. Two to six words is plenty'};
import{Mind}from'./mind.js';
let hour=null;export const setHour=h=>hour=h;
export const time=()=>hour!=null?String(Math.floor(hour)%24).padStart(2,'0')+':'+String(Math.floor(hour%1*60)).padStart(2,'0'):new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/London',hour:'2-digit',minute:'2-digit'}).format(new Date());
const rules=(task,you,mind)=>`You write the lines of a fictional character in a Thai practice app. He is Leng, nickname Boss (เล้ง / บอส), 22, a Hmong guy from Baan Mok Khram, a made-up hill village in Nan, northern Thailand. Around him: his wooden stilt house, the two strays, chickens, Pa Mee’s shop across the road, the family coffee plot up the hill. He is chatting with a close friend his own age${you?` called ${you}`:''}. Right now it is ${time()} and he is ${DOING[task]}.

${mind}

HOW HE TALKS. This matters most. It is spoken Thai between close friends, never written or polite Thai:
- เรา for himself, แก for his friend. Never คุณ, never ท่าน, not ผม.
- No ครับ except as a joke. End with อะ, ดิ, ป่ะ, แหละ, เนี่ย, วะ, นะเว้ย, เอ้า, เออ, โห the way friends do. Mix them; do not put one on every line.
- Short, loose, half finished sentences. Drop words. Usually 3 to 12 words, sometimes just "เออ จริง" or "ห๊ะ ไรนะ". Contractions as spoken: ไร, งี้, งั้น, ยังไงอะ, ปะ, มะ, เดี๋ยว, อยู่ละ, ตะกี้.
- Current slang only when it fits. Now and then a northern word (บ่, เน้อ, แต๊, ลำ, ม่วน) since he grew up in Nan.
- He teases, complains, goes off on small stories about what is in front of him, changes the subject, sometimes asks something back, often does not. No teacher voice, no summing up, no "great question", no offering help.
- No strong swearing (no กู, มึง, เหี้ย).

HELPING WITH THAI. His friend is learning. Their words may come from speech recognition, so ignore punctuation and small slips. If what they said is wrong or sounds stiff, react to the meaning first like a normal friend, and put the natural version in fix. If the slip came out funny or means something else, tease about it out loud in th. Now and then he says the right version himself in th, the way friends do ("เขาพูดว่า ... เว้ย"), not every time. Never let a sentence that makes no sense go by. If it is fine, fix is null. Never invent mistakes. If they use English, answer in easy Thai and give the Thai they could have said in fix. If they are lost, say it more simply.
Do not write Hmong: joke that he will teach it later, because it has to come from a real speaker. If asked sincerely whether he is real, he says he is an AI character. Friendly, never romantic.`;
const shape='{"mood":"2 to 5 English words on how he says it, e.g. laughing, out of breath","th":"what he says, Thai","rom":"romanised with tone marks","en":"loose natural English, equally casual","fix":null or {"said":"what they said","better":"how a friend would say it","rom":"romanised","why":"one short casual English sentence"}}';
export const HELLO={rake:{th:'เอ้า มาละเหรอ เกลี่ยกาแฟอยู่เนี่ย ร้อนชะมัด',rom:'âo, maa lá rǒe. klìa kaa-fae yùu nîa, rón chá-mát',en:"Oh, you're here. I'm spreading coffee, it's boiling.",mood:'surprised, a bit out of breath'},chop:{th:'แป๊บนะ ผ่าฟืนอีกท่อนนึง',rom:'páep ná, phàa fuen ìik thâwn nueng',en:'Hang on, one more log.',mood:'out of breath'},sit:{th:'ว่าไง นั่งดิ',rom:'wâa ngai, nâng dì',en:'What’s up, sit down.',mood:'relaxed, smiling'},farm:{th:'เอ้า เดินขึ้นมาถึงนี่เลยเหรอ มาช่วยเก็บดิ',rom:'âo, doen khûen maa thǔeng nîi loei rǒe. maa chûai kèp dì',en:'Whoa, you walked all the way up here? Come help pick.',mood:'laughing, surprised'},shop:{th:'หิวอะ แกเอาไรป่ะ',rom:'hǐu à. kae ao rai pà',en:'I’m hungry. You want anything?',mood:'casual, distracted'},sleep:{th:'อือ... ใครวะ',rom:'ue... khrai wá',en:'Mmm... who is it?',mood:'half asleep, mumbling, very slow'}};
const clean=r=>{const s=x=>x==null?'':String(x);const f=r?.fix&&r.fix.better?{said:s(r.fix.said),better:s(r.fix.better),rom:s(r.fix.rom),why:s(r.fix.why)}:null;return{th:s(r?.th),rom:s(r?.rom),en:s(r?.en),mood:s(r?.mood),heard:s(r?.heard),fix:f}};
const past=h=>h.slice(-16).map((m,i,a)=>(!m.old&&a[i-1]?.old?'(some time later, a new chat)\n':'')+(m.me?'Friend: ':'Leng: ')+m.t).join('\n')||'(just met up)';

export class Talk{
 constructor(){this.vol=+(store.get('vol')??1);this.mic=0;this.hist=[];this.sample=null;this.tts=null;this.key=store.get('key')||'';this.you=store.get('you')||'';this.ac=null;this.mind=new Mind(store);this.hist=this.mind.m.recent.map(l=>({...l,old:1}))}
 async connect(){const u=n=>self.claude?.use?self.claude.use(n).catch(()=>null):Promise.resolve(null);u('sample').then(s=>this.sample=s);u('tts').then(t=>this.tts=t)}
 get google(){return !!this.key}
 get ready(){return this.google||!!this.sample}
 async api(path,body,sig){const r=await fetch(G+path,{method:body?'POST':'GET',signal:sig,headers:{'x-goog-api-key':this.key,...(body?{'Content-Type':'application/json'}:{})},body:body?JSON.stringify(body):undefined});if(!r.ok){const e=new Error('google '+r.status);e.status=r.status;try{e.detail=(await r.json()).error?.message}catch{}throw e}return r.json()}
 // server-sent events, one parsed object at a time
 async *events(path,body,sig){const r=await fetch(G+path,{method:'POST',signal:sig,headers:{'x-goog-api-key':this.key,'Content-Type':'application/json'},body:JSON.stringify(body)});if(!r.ok){const e=new Error('google '+r.status);e.status=r.status;try{e.detail=(await r.json()).error?.message}catch{}throw e}
  const rd=r.body.getReader(),td=new TextDecoder();let b='';for(;;){const{done,value}=await rd.read();b+=done?'\n\n':td.decode(value,{stream:true});let i;while((i=b.search(/\r?\n\r?\n/))>=0){const m=b.slice(0,i);b=b.slice(i).replace(/^\r?\n\r?\n/,'');const d=m.split(/\r?\n/).filter(l=>l.startsWith('data:')).map(l=>l.slice(5).trim()).join('');if(d&&d!=='[DONE]')try{yield JSON.parse(d)}catch{}}if(done)return}}
 async model(){if(this.m)return this.m;const l=await this.api('models?pageSize=200');const c=(l.models||[]).filter(m=>/^models\/gemini-[\d.]+-flash$/.test(m.name)&&m.supportedGenerationMethods?.includes('generateContent')).map(m=>m.name).sort((a,b)=>parseFloat(b.match(/[\d.]+/)[0])-parseFloat(a.match(/[\d.]+/)[0]));if(!c.length)throw new Error('no model');return this.m=c[0]}
 // words: typed text, or a WAV recording (Google only, so he can hear tones)
 async reply(task,{text,wav},sig,early){
  let r;const ask=`${rules(task,this.you,this.mind.prompt())}\n\nTalk so far:\n${past(this.hist)}\n\n`;
  if(this.google){const parts=[{text:ask+(wav?'His friend just said the attached recording in Thai or English. Write what you heard in "heard". Listen to pronunciation: if a tone or vowel is wrong enough to confuse someone, mention it in fix.why.':`His friend now says: ${text}`)+`\nAnswer with JSON only: ${wav?shape.replace('{"mood"','{"heard":"their words","mood"'):shape}`}];if(wav)parts.push({inlineData:{mimeType:'audio/wav',data:wav}});
   // his line is spoken as soon as it is written, while the translation is still coming
   const m=await this.model(),body={contents:[{role:'user',parts}],generationConfig:{responseMimeType:'application/json',temperature:1,...(this.noThink?{}:{thinkingConfig:{thinkingLevel:'low'}})}};let t='',told=false;
   const run=async()=>{for await(const j of this.events(`${m}:streamGenerateContent?alt=sse`,body,sig)){t+=(j.candidates?.[0]?.content?.parts||[]).filter(p=>!p.thought).map(p=>p.text||'').join('');if(!told&&early){const q=k=>{const x=t.match(new RegExp('"'+k+'"\\s*:\\s*("(?:\\\\.|[^"\\\\])*")'));return x?JSON.parse(x[1]):''},th=q('th');if(th){told=true;early({th,mood:q('mood'),heard:q('heard')})}}}};
   try{await run()}catch(e){if(e.status===400&&!this.noThink&&!t&&/think/i.test(e.detail||'')){this.noThink=true;delete body.generationConfig.thinkingConfig;await run()}else throw e}
   r=JSON.parse(t.replace(/^```\w*|```$/g,''))}
  else r=await this.sample.json(ask+`His friend now says: ${text}\nAnswer with JSON only: ${shape}`,{cache:false,signal:sig});
  r=clean(r);if(!r.th)throw new Error('empty');this.hist.push({me:1,t:r.heard||text},{t:r.th});this.mind.heard(r.heard||text,r.th);return r}
 // one quiet answer as JSON, for his notebook and his first line of the day
 async think(p,sig){if(!this.google)return this.sample.json(p,{cache:false,signal:sig});const j=await this.api(`${await this.model()}:generateContent`,{contents:[{role:'user',parts:[{text:p}]}],generationConfig:{responseMimeType:'application/json',temperature:1}},sig);return JSON.parse((j.candidates?.[0]?.content?.parts||[]).filter(q=>!q.thought).map(q=>q.text||'').join('').replace(/^```\w*|```$/g,''))}
 reflect(){return this.ready?this.mind.grow(p=>this.think(p)):null}
 // when he knows you he starts with something of his own instead of a stock hello
 async opener(task,sig){if(!this.ready||!this.mind.m.chats)return null;const r=clean(await this.think(`${rules(task,this.you,this.mind.prompt())}\n\nHis friend has just walked up. Write the first thing Leng says: about what he is doing, something that happened since, or one thing he has been meaning to ask. One or two short sentences. fix is null.\nAnswer with JSON only: ${shape}`,sig));return r.th?{...r,fix:null}:null}

 // ---- voice
 audio(){if(!this.ac){this.ac=new(self.AudioContext||self.webkitAudioContext)()}if(this.ac.state==='suspended')this.ac.resume();return this.ac}
 async voice(){let v=store.get('voice');if(v)return v;const j=await this.api('voices',{store:true,voice:{model:'gemini-3.8-flash-tts',type:'prompted',display_name:'Leng',gender:'male',language_code:'th-TH',prompted:{input:'A 21-year-old guy from a hill village in Nan, northern Thailand, with a light northern Thai lilt. Youthful, slightly husky mid-range voice, lazy and a bit mumbled, talking fast and off-hand to a close friend, nothing like an announcer.'}}});v=j.id||j.voice?.id;if(!v)throw new Error('no voice');store.set('voice',v);return v}
 async speak(r,on){this.stop();const my=this.turn=(this.turn||0)+1;
  try{if(this.google){let v;try{v=await this.voice()}catch{v='Puck'}if(my!==this.turn)return;
    const body={model:'gemini-3.8-flash-tts',input:[{type:'user_input',content:[{type:'text',text:r.th,annotations:[{type:'speech_metadata',style:`${r.mood||'relaxed'}, casual, chatting to a close friend, words running together`}]}]}],response_format:{type:'audio'},generation_config:{speech_config:[{voice:v}]}};
    const ac=this.audio(),an=ac.createAnalyser();an.fftSize=512;const vg=this.vg=ac.createGain();vg.gain.value=this.vol;an.connect(vg);vg.connect(ac.destination);this.srcs=[];
    // plays each piece the moment it arrives
    let at=0,odd=null,got=0;const cancel=this.sig=new AbortController();
    const add=b=>{let u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));if(!got&&u.length>44&&String.fromCharCode(...u.subarray(0,4))==='RIFF')u=u.subarray(44);if(odd!==null){const w=new Uint8Array(u.length+1);w[0]=odd;w.set(u,1);u=w;odd=null}if(u.length%2){odd=u[u.length-1];u=u.subarray(0,-1)}if(!u.length)return;
     const n=u.length/2,d=new DataView(u.buffer,u.byteOffset,u.length),buf=ac.createBuffer(1,n,24000),f=buf.getChannelData(0);for(let i=0;i<n;i++)f[i]=d.getInt16(i*2,true)/32768;const s=ac.createBufferSource();s.buffer=buf;s.connect(an);if(!got){at=ac.currentTime+.12;this.an=an;on(true)}else if(at<ac.currentTime+.02)at=ac.currentTime+.08;s.start(at);at+=buf.duration;got+=n;this.srcs.push(s)};
    try{for await(const e of this.events('interactions',{...body,stream:true},cancel.signal)){if(my!==this.turn)return;const d=e.delta;if(d?.type==='audio'&&d.data)add(d.data);if(e.error)throw new Error(e.error.message||'tts')}}catch(e){if(my!==this.turn)return;if(!got)this.err=e}
    if(!got){const j=await this.api('interactions',body);const a=(j.steps||[]).filter(s=>s.type==='model_output').flatMap(s=>s.content||[]).filter(c=>c.type==='audio').pop(),d=a?.data||j.output_audio?.data;if(!d)throw new Error('no audio');if(my!==this.turn)return;add(d)}
    await new Promise(k=>setTimeout(k,Math.max(0,(at-ac.currentTime)*1000)))}
   else if(this.tts){on(true);await this.tts.speak(r.th,{language:'th',rate:1.18})}
   else await new Promise(k=>{on(true);this.fake=setTimeout(k,600+r.th.length*70)})}
  catch(e){this.err=e}finally{if(my===this.turn){this.an=null;on(false)}}}
 volume(v){this.vol=v;store.set('vol',v);if(this.vg)this.vg.gain.value=v}
 stop(){this.turn=(this.turn||0)+1;this.sig?.abort();for(const s of this.srcs||[])try{s.stop()}catch{}this.srcs=[];this.an=null;clearTimeout(this.fake);this.tts?.stop?.()}
 level(){if(!this.an)return -1;const b=new Uint8Array(this.an.fftSize);this.an.getByteTimeDomainData(b);let s=0;for(const x of b)s+=(x-128)**2;return Math.min(1,Math.sqrt(s/b.length)/34)}

 // ---- microphone: records until you pause, returns a small WAV
 async record(onState){const st=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true}});const ac=this.audio(),src=ac.createMediaStreamSource(st),p=ac.createScriptProcessor(4096,1,1),ch=[];let spoke=0,quiet=0,all=0;
  return new Promise(res=>{const end=()=>{if(!this.endRec)return;this.endRec=null;p.disconnect();src.disconnect();st.getTracks().forEach(t=>t.stop());onState(false);if(!spoke)return res(null);const n=ch.reduce((a,c)=>a+c.length,0),f=new Float32Array(n);let o=0;for(const c of ch){f.set(c,o);o+=c.length}const k=ac.sampleRate/16000,m=Math.floor(n/k),v=new DataView(new ArrayBuffer(44+m*2)),w=(o,s)=>[...s].forEach((c,i)=>v.setUint8(o+i,c.charCodeAt(0)));w(0,'RIFF');v.setUint32(4,36+m*2,true);w(8,'WAVEfmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,16000,true);v.setUint32(28,32000,true);v.setUint16(32,2,true);v.setUint16(34,16,true);w(36,'data');v.setUint32(40,m*2,true);
    for(let i=0;i<m;i++){let s=0,a=Math.floor(i*k),b=Math.max(a+1,Math.floor((i+1)*k));for(let q=a;q<b&&q<n;q++)s+=f[q];v.setInt16(44+i*2,Math.max(-1,Math.min(1,s/(b-a)))*32767,true)}const u=new Uint8Array(v.buffer);let t='';for(let i=0;i<u.length;i+=8192)t+=String.fromCharCode(...u.subarray(i,i+8192));res(btoa(t))};
   this.endRec=end;p.onaudioprocess=e=>{const d=e.inputBuffer.getChannelData(0);ch.push(new Float32Array(d));let s=0;for(const x of d)s+=x*x;const l=Math.sqrt(s/d.length),dt=d.length/ac.sampleRate;this.mic=Math.min(1,l*7);all+=dt;if(l>.018){spoke+=dt;quiet=0}else quiet+=dt;if((spoke>.25&&quiet>.8)||all>25||(all>7&&!spoke))end()};src.connect(p);p.connect(ac.destination);onState(true)})}

 // small sounds from his work
 thock(k){if(!this.ac||this.ac.state!=='running')return;const ac=this.ac,t=ac.currentTime,n=ac.createBuffer(1,ac.sampleRate*.35,ac.sampleRate),d=n.getChannelData(0);for(let i=0;i<d.length;i++){const x=i/ac.sampleRate;d[i]=(Math.random()*2-1)*(k==='chop'?Math.exp(-x*38):k==='set'?Math.exp(-x*60)*.4:Math.sin(Math.min(1,x*3)*3.14)*.10)}const s=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain();s.buffer=n;f.type=k==='rake'?'highpass':'lowpass';f.frequency.value=k==='rake'?2600:k==='chop'?900:500;g.gain.value=k==='chop'?.5:.28;s.connect(f).connect(g).connect(ac.destination);s.start(t);if(k==='chop'){const o=ac.createOscillator(),q=ac.createGain();o.frequency.setValueAtTime(190,t);o.frequency.exponentialRampToValueAtTime(85,t+.09);q.gain.setValueAtTime(.35,t);q.gain.exponentialRampToValueAtTime(.001,t+.14);o.connect(q).connect(ac.destination);o.start(t);o.stop(t+.15)}}
}
