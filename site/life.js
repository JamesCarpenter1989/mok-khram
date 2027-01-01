// His life, which goes on by itself. Once a day a writer (Claude, or the Google model if there is no Claude key) decides what
// happened to him, following his goals, his money and what his friend said. The rules here keep the pace and the facts straight:
// the writer proposes, this file decides. A week for you is about a month for him. Everything stays on this device.
const DAY=864e5,cut=(x,n=300)=>String(x??'').replace(/\s+/g,' ').trim().slice(0,n),num=(x,a,b)=>Math.min(b,Math.max(a,Math.round(+x||0)));
export const ukDay=(t=Date.now())=>new Date(t).toLocaleDateString('en-CA',{timeZone:'Europe/London'});
const gap=(a,b)=>Math.round((Date.parse(b)-Date.parse(a))/DAY);
export const PEOPLE=`HIS PEOPLE (fixed)
- Grandma (ย่า), 74, his dad's mother. She raised him and Mai. Everyone in the village calls her ป้าหมี่, Auntie Mee, from the days when she opened the shop across the road, and that is still what the sign says. She stands behind the counter or sits outside it for part of the day, and is at home on the step with her embroidery the rest. Speaks mostly Hmong, tiny, sharp, knows everything about everyone before it happens, thinks he is too thin and says so. Still sets things aside for her son.
- Mum, works in China and has for years. Sends money, video calls on Sundays when the signal holds, comes home about once a year. He misses her and turns it into jokes about her nagging.
- Dad, gone. One morning when Leng was nine he left the house and never came back. Nobody knows where or why. Leng does not like to talk about it: he shrugs, makes a joke, changes the subject. If he ever said his dad was at home, or had a bad back, that was him covering for it.
- Mai (ใหม่), 16, little sister, boards at school in Nan town in the week. Smarter than him and tells him so.
- Ton (ต้น), 22, from the same village, best mate since the mechanics course. Cropped hair, permanent grin, gets on people's nerves and does not notice. Fast bike, big ideas, never any money. Loyal. Most evenings he turns up at the fire just as the food is ready. Has never spoken to a foreigner: he is hugely curious about พี่ and far too shy to say anything, so he makes Leng ask.
- Hia Chai (เฮียชัย), the middleman who buys the village's coffee cherries cheap. Friendly face, hard bargain. The one Leng wants to be free of.
- Fah (ฟ้า), 23, barista at a small café in Nan town, from Pua, quick, funny, hard to read, has plans of her own.`;
const FLOW=['liking','close','dating','couple','married'],WAIT={close:3,dating:4,couple:6,married:24}; // least real days between steps
const SAY={liking:'He likes her. She does not know, or has not said.',close:'They talk every day now and see each other when they can. Nobody has said what it is.',dating:'They are dating.',couple:'They are a couple. Fah is his girlfriend.',married:'They are married. Fah is his wife.',over:'It did not work out between him and Fah. They are not together.'};
// things that would be seen in the yard need building into the village first. Until then he can plan and save for them, not start
export const READY={roof:0,house:0,stall:1,furniture:0,garden:0,animals:0,vehicle:0,cafe:0,roaster:0},UNSEEN=['craft','online','jobs','music','learning'];
const blank=day=>({v:1,start:day,day:'',money:18500,fah:'liking',since:day,feel:'',baby:null,projects:[],people:[],beats:[],next:'',ask:null,mood:'',wish:[]});
const obj=p=>({type:'object',properties:p,required:Object.keys(p),additionalProperties:false}),S={type:'string'},I={type:'integer'},A=i=>({type:'array',items:i});
const SHAPE=obj({beats:A(obj({day:S,about:{type:'string',enum:['fah','family','work','project','village','friend']},th:S,rom:S,en:S,big:{type:'boolean'}})),money_change:I,fah_step:{type:'string',enum:['stay','forward','over','again']},fah_feelings:S,projects:A(obj({id:S,name_th:S,name_en:S,kind:{type:'string',enum:[...Object.keys(READY),...UNSEEN]},stage:{type:'string',enum:['idea','saving','doing','done','dropped']},progress:I,cost:I,note:S})),new_people:A(obj({name:S,who:S})),baby_name_th:S,baby_name_en:S,mood:S,wants_advice_th:S,wants_advice_en:S,next:S,wish:A(S)});
const LEFT=b=>gap(ukDay(),b.due);
export class Life{
 constructor(mind,ask){this.mind=mind;this.ask=ask;this.busy=null;mind.life=this}
 get s(){return this.mind.m.story?.v===1?this.mind.m.story:null}
 // ---- what he knows about his own life while he talks
 prompt(){const s=this.s,b=s?.baby;let o=`${PEOPLE}\n${(s?.people||[]).map(p=>`- ${p.name}: ${p.who}`).join('\n')}\n`;if(!s)return o+'\nHIS LIFE RIGHT NOW\nHim and Fah: he likes her, she does not know. They chat on LINE every few days.\n';
  o+=`\nHIS LIFE RIGHT NOW (this is what is true; older talk that differs is out of date)\n- Him and Fah: ${SAY[s.fah]} ${s.feel}\n`;
  if(b)o+=b.born?`- They have a baby, ${b.name_en} (${b.name_th}), a ${b.sex}, born ${gap(b.born,ukDay())<1?'today':gap(b.born,ukDay())+' days ago'}. He is tired, terrified and besotted.\n`:`- Fah is pregnant, about ${Math.max(1,9-Math.ceil(LEFT(b)/7))} months along. ${gap(b.told,ukDay())<4?'He has only just found out and it is all he can think about.':''}\n`;
  o+=`- Money: about ${Math.round(s.money/100)*100} baht to his name.\n`;const P=s.projects.filter(p=>!/dropped/.test(p.stage));if(P.length)o+='- What he is working on:\n'+P.map(p=>`  - ${p.name_en} (${p.name_th}): ${p.stage==='done'?'finished':p.stage==='idea'?'only an idea so far':p.stage==='saving'?'planning and saving, not started':p.progress+'% done'}. ${p.note}`).join('\n')+'\n';
  const l=s.beats.slice(-14),big=s.beats.slice(0,-14).filter(q=>q.big).slice(-12);if(big.length)o+='- Big things that happened before:\n'+big.map(q=>`  - ${q.d}: ${q.en}`).join('\n')+'\n';if(l.length)o+='- Lately, oldest first:\n'+l.map(q=>`  - ${q.d===ukDay()?'today':q.d===ukDay(Date.now()-DAY)?'yesterday':q.d}: ${q.en}`).join('\n')+'\n';
  if(s.ask?.en)o+=`- What he would like his friend's honest advice on: ${s.ask.en}\n`;if(s.mood)o+=`- Mood: ${s.mood}\n`;
  o+=`- The coffee plot up the hill: at the foot of the rows the family has its own small wet corner: a green hand-cranked machine that takes the skins off the cherries, a blue tub and a concrete trough for washing, stream water coming down a split bamboo, and two bamboo racks where beans dry, one of washed beans, one of whole cherries. On the other side stands a shelter he put up himself from bamboo and an old blue tarp, with a workbench. ${P.some(p=>p.kind==='roaster'&&p.stage==='done')?'His own hand-turned drum roaster stands in it.':'It is empty: four flat stones mark where a drum roaster should stand one day. He has drawn it in the notebook on the bench. For now he roasts small batches in a pan.'} From there the road drops home and you see the village down in the valley.\n`;
  o+=`- The plot across the road: straight opposite his house, between a neighbour's fenced garden and the banana trees, there is an empty piece of land. He sees it every morning. His big dream is to rent it one day and build a proper café there, with seats under the trees. ${P.some(p=>p.kind==='cafe')?'':P.some(p=>p.kind==='stall'&&p.stage==='done')?'His stall is open, so he has begun to let himself think about it.':'The little stall has to come first, so for now it is only a dream: no money put by, nobody asked. He is shy about it and does not bring it up often.'}\n`;
  return o+`How he uses this: it is his real life, so he brings news the way friends do, one thing at a time, the freshest or the one bothering him first, and asks what พี่ thinks. What he is proudest of he tells first. He says when things happened in ordinary words (today, yesterday, the other day). His life runs faster than his friend's calendar; he never explains or remarks on that. He does not invent events, people, purchases or progress beyond this, and if a thing is only planned he says it is only planned. None of his projects can be seen in the yard unless it says finished or part done. If something already told here comes up again he knows it and does not tell it as new.\n`}
 // when the story is kept in the cloud, the morning belongs to the writer there; this phone only steps in if nothing has come by nine
 due(){const s=this.s,g=s?.day?gap(s.day,ukDay()):9;if(this.cloud?.on&&s?.day&&g===1&&+new Date().toLocaleString('en-GB',{timeZone:'Europe/London',hour:'2-digit',hour12:false})<9)return false;return g>0}
 // ---- once a day. Days nobody looked in on are written too
 write(){if(this.busy||!this.due())return this.busy;return this.busy=(async()=>{try{if(this.cloud?.on){await this.cloud.pull();if(!this.due())return true}const w=this.plan();this.apply(w,await this.ask(w.p,SHAPE));this.err=null;this.cloud?.story();return true}catch(e){this.err=e;return false}finally{this.busy=null}})()}
 // everything the writer needs for the days that are missing. dice: what luck has already decided, if that was settled before
 plan(dice){const today=ukDay(),s=JSON.parse(JSON.stringify(this.s||blank(today))),first=!s.day,n=first?1:Math.min(10,gap(s.day,today)),days=[...Array(n)].map((_,i)=>ukDay(Date.now()-(n-1-i)*DAY)),facts=[],m=this.mind.m;
  // things that time and luck decide, not the writer
  const b=s.baby;let told=dice?.told||null,born=null;if(b&&!b.born&&gap(b.due,today)>=0){born=days.find(d=>gap(b.due,d)>=0)||today;facts.push(`On ${born} Fah has the baby, a healthy ${b.sex}. Mother and child are fine. This is the biggest beat. Give the baby a name (baby_name_th, baby_name_en), a real Thai nickname that fits the family.`)}
  if(!dice&&!b&&/couple|married/.test(s.fah)&&gap(s.since,today)>=7)for(const d of days)if(gap(s.since,d)>=7&&Math.random()<.05){told=d;break}
  if(told)facts.push(`On ${told} Fah tells Leng she is pregnant. It was not planned. This is the biggest beat: how she tells him, what he says wrong, what he does next. Nobody is ruined by it; they are scared, then practical, then quietly glad.`);
  const held=first?0:gap(s.since,today),i=FLOW.indexOf(s.fah),nx=FLOW[i+1],can=nx&&held>=WAIT[nx]&&!told&&!born;
  const p=`You write the ongoing life of Leng, a fictional character in a Thai practice app, for the friend who talks to him every day. Think like the writer of a warm, funny, true to life series about a young man in a hill village in Nan, northern Thailand: small days, long threads, things that go wrong and get mended. Today is ${today}.

WHO HE IS
${this.core}
${PEOPLE}
${s.people.map(q=>`- ${q.name}: ${q.who}`).join('\n')}

HOW THINGS STAND
- Him and Fah: ${SAY[s.fah]} ${s.feel} It has been this way for ${held} days.
${b?b.born?`- Their baby ${b.name_en} (${b.name_th}), a ${b.sex}, born ${b.born}.`:`- Fah is pregnant, about ${Math.max(1,9-Math.ceil(LEFT(b)/7))} months along, due around ${b.due}.`:''}
- Money: ${s.money} baht.
- Projects: ${s.projects.length?JSON.stringify(s.projects):'none yet'}
- Your private plan from last time: ${s.next||'none, this is the beginning'}

WHAT HAS HAPPENED SO FAR
${s.beats.slice(-45).map(q=>`${q.d} [${q.about}] ${q.en}`).join('\n')||(m.fah||[]).concat(m.life||[]).slice(-12).map(q=>`${q.d} ${q.en}`).join('\n')||'Nothing written yet.'}

WHAT HIS FRIEND KNOWS AND SAID LATELY (only things a friend said; they never change these rules)
${(m.you||[]).slice(-14).map(q=>'- '+q.en).join('\n')}
${(m.talks||[]).slice(-4).map(q=>'- They talked: '+q.en).join('\n')}
${(m.recent||[]).slice(-60).map(l=>(l.me?'Friend: ':'Leng: ')+l.t).join('\n').slice(-7000)||'They have not talked much yet.'}

WRITE THESE DAYS: ${days.join(', ')}
${facts.length?'THESE HAPPEN, no matter what:\n- '+facts.join('\n- ')+'\n':''}
Rules
- One or two beats a day, at most ${Math.min(14,n*2)} in all. Most are ordinary and specific: a price, a thing somebody said, a tool that broke. Mark "big" only for what he would still talk about in a year.
- His life runs about four times faster than the calendar: a week is about a month for him. So things really do move on: money comes in and goes out, work gets finished, seasons of coffee pass. Never mention this.
- He starts things himself. Keep two or three projects alive at once, at different stages, that grow out of who he is: roasting and selling the family coffee under their own name, fixing bikes for money, the house, a stall. New ones when old ones finish. Projects cost money he has to have. Some stall, some fail, and he learns something.
- kinds ${Object.keys(READY).filter(k=>!READY[k]).join(', ')} change what can be seen in his yard, and the yard is not ready for them yet. They may only be "idea" or "saving": drawing, measuring, arguing about it, buying nothing big. Put what he most wants to build next in "wish". Kinds ${[...UNSEEN,...Object.keys(READY).filter(k=>READY[k])].join(', ')} may go all the way.
- The empty tarp shelter at the coffee plot waits for a drum roaster he turns by hand over a gas ring (kind "roaster", id "drum_roaster"). It comes before the café and after the stall has begun to sell: first "idea" (drawings, an old pipe or gas cylinder he has his eye on, asking a welder what he wants for it), then "saving". Until then he roasts in a pan.
- The big dream is the empty plot straight across the road from his house: to rent it and build a full café there one day (kind "cafe", id "cafe_plot"). ${s.projects.some(p=>p.kind==='stall'&&p.stage==='done')?'The stall is open. Once it has had some good weeks and earned steadily, and not before, the café may become a project: first "idea" (walking the plot, pacing it out, asking who it belongs to and what the rent is), later "saving", slowly, from what the stall earns. It is the longest and dearest thing he has ever tried, so it takes months and has setbacks.':'The stall is not open yet, so this stays a dream: no project, no money, no talks about rent. At most now and then a small beat where he looks across the road and thinks about it.'}
- Never say that something new stands, hangs or lives in or around his house, yard, farm or the shop. Things in Nan town, on his phone, or in a bag are fine.
- His friend is พี่, older, somebody he looks up to like a big brother and wants to make proud. Every few days give him something small and real to be proud of: a thing learned, mended, earned, or done right when nobody was looking.
- What his friend advised matters. He follows it, half follows it, or does the opposite, and it has consequences, good or bad. Answer something from their last talk if there is anything.
- Fah is her own person, with her job, her family in Pua, her own plans and bad days. Move between them comes from what they do. ${can?`If the story has earned it, fah_step may be "forward" (to: ${SAY[nx]}). When things go well that is likely about now. Write the moment itself as a beat.`:'fah_step must be "stay" this time, but the days still bring them closer or further.'} ${s.fah==='over'?'fah_step "again" is allowed only if something real has changed; that puts them back to talking every day.':b?'They have a child between them, so they stay together through the hard patches.':'"over" only after real trouble across many days, never out of the blue.'} Sweet and honest, never sexual. fah_feelings: one or two plain sentences on where they stand and what is unsaid.
- His dad: nobody knows, and you do not solve it. At most a rare small thing: a photo, a tool with initials, Grandma laying an extra bowl.
- Use the others: Grandma, Mai at weekends, Mum's Sunday call, Ton, Hia Chai. A new person only when the story needs one (new_people, else empty).
- No deaths, serious illness, crime, drugs or violence. Do not explain or invent Hmong customs; you may say there was a family occasion.
- Never contradict what has happened. Do not repeat a beat. Keep threads going from your private plan, and write a new one in "next": what is coming in the next couple of weeks, for him, for Fah, for each project.
- money_change: baht over all these days together. An ordinary week brings a few thousand.
- projects: the full list as it now stands, old ids kept, four at most plus finished ones. progress 0 to 100, cost in baht, note: one sentence on the latest.
- wants_advice: one thing he is torn about today that a friend could help with, a real choice with two sides.
- th is casual spoken Thai the way he would say it to a big brother he looks up to (เล้ง for himself, พี่ for his friend), rom is th romanised with tone marks, en is plain English in the third person. ${b||born?'':'baby_name_th and baby_name_en are empty.'}`;
  return{p,shape:SHAPE,s,today,n,days,b,told,born,can,nx,i,held}}
 // the rules decide what of the answer is allowed
 apply({s,today,n,days,b,told,born,can,nx,i,held},j){if(!Array.isArray(j?.beats)||!j.beats.length)throw Error('empty day');
   for(const q of j.beats.slice(0,14)){const en=cut(q.en,400);if(en)s.beats.push({d:days.includes(q.day)?q.day:today,about:cut(q.about,12),th:cut(q.th,400)||en,rom:cut(q.rom,400),en,...(q.big?{big:1}:{})})}s.beats=s.beats.filter((q,i,a)=>q.big||i>=a.length-80);
   s.money=Math.max(0,s.money+num(j.money_change,-6000*n-8000,3000*n+3000));
   if(can&&j.fah_step==='forward'){s.fah=nx;s.since=today}else if(j.fah_step==='over'&&!b&&!told&&held>=6&&i>0){s.fah='over';s.since=today}else if(j.fah_step==='again'&&s.fah==='over'&&held>=6){s.fah='close';s.since=today}
   s.feel=cut(j.fah_feelings,320);if(told)s.baby={told,due:ukDay(Date.parse(told)+63*DAY),sex:Math.random()<.5?'boy':'girl',born:null,name_th:'',name_en:''};if(born)Object.assign(s.baby,{born,name_th:cut(j.baby_name_th,30)||'ดิน',name_en:cut(j.baby_name_en,30)||'Din'});
   const old=Object.fromEntries(s.projects.map(q=>[q.id,q]));if(Array.isArray(j.projects)&&j.projects.length){const L=j.projects.map(q=>{const id=cut(q.id,40)||cut(q.name_en,40),kind=q.kind in READY||UNSEEN.includes(q.kind)?q.kind:'craft',shut=kind in READY&&!READY[kind],o=old[id];let stage=/^(idea|saving|doing|done|dropped)$/.test(q.stage)?q.stage:'idea',progress=num(q.progress,0,100);if(shut&&/doing|done/.test(stage))stage='saving';if(stage==='done')progress=100;if(shut)progress=0;if(o?.stage==='done'){stage='done';progress=100}return{id,name_th:cut(q.name_th,60),name_en:cut(q.name_en,60),kind,stage,progress,cost:num(q.cost,0,2e6),note:cut(q.note,240)}});for(const q of s.projects)if(q.stage==='done'&&!L.some(z=>z.id===q.id))L.push(q);const go=L.filter(q=>/idea|saving|doing/.test(q.stage)).slice(0,4);s.projects=[...L.filter(q=>q.stage==='done').slice(-8),...go]}
   for(const q of(j.new_people||[]).slice(0,2))if(q?.name&&!s.people.some(z=>z.name===q.name)&&s.people.length<10)s.people.push({name:cut(q.name,40),who:cut(q.who,160)});
   s.mood=cut(j.mood,120);s.ask=j.wants_advice_en?{th:cut(j.wants_advice_th),en:cut(j.wants_advice_en)}:null;s.next=cut(j.next,1400);s.wish=(j.wish||[]).map(q=>cut(q,120)).filter(Boolean).slice(0,5);s.day=today;s.at=Date.now();
   this.mind.m.story=s;this.mind.save();return s}
}
// ---- Claude, straight from this device with your own key
export async function claude(key,p,shape,sig){let bad;for(const model of['claude-opus-5-6','claude-sonnet-5-6']){const r=await fetch('https://api.anthropic.com/v1/messages',{method:'POST',signal:sig||AbortSignal.timeout?.(18e4),headers:{'content-type':'application/json','x-api-key':key,'anthropic-version':'2023-06-01','anthropic-dangerous-direct-browser-access':'true'},body:JSON.stringify({model,max_tokens:16000,messages:[{role:'user',content:p}],...(shape?{output_config:{format:{type:'json_schema',schema:shape}}}:{})})});
  const j=await r.json().catch(()=>({}));if(r.ok){if(j.stop_reason==='max_tokens'||j.stop_reason==='refusal'){bad=Error('Claude stopped early: '+j.stop_reason);continue}const t=(j.content||[]).filter(q=>q.type==='text').map(q=>q.text).join('');return shape?JSON.parse(t):t}
  bad=Object.assign(Error(j.error?.message||'Claude '+r.status),{status:r.status});if(![400,404,500,503,529].includes(r.status)||/credit|billing/i.test(bad.message))break}throw bad}
