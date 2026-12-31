// Leng's own day. Every date turns out a bit different, but the same date always gives the same day,
// so what he did this morning stays true all evening.
const seed=d=>{let h=2166136261;for(const c of d){h^=c.charCodeAt(0);h=Math.imul(h,16777619)}return()=>{h=Math.imul(h^h>>>15,2246822507);h=Math.imul(h^h>>>13,3266489909);return((h^=h>>>16)>>>0)/4294967296}};
export const SAY={farm:'picking coffee up the hill',rake:'raking the coffee in the yard',chop:'splitting firewood',fix:'mending his motorbike in the yard',sit:'hanging about on the bench',shop:'at Grandma’s shop',cook:'cooking dinner on the charcoal stove',sleep:'asleep'};
// Grandma's shop: shutters up a little after sunrise prayers and rice, down before dinner
export const SHOP=[6.5,18.5],shopOpen=h=>h>=SHOP[0]&&h<SHOP[1];
const cache={};
// list of [from hour, what]
export function day(date){if(cache[date])return cache[date];const r=seed('leng '+date),j=(a,b)=>a+(b-a)*r(),lie=r()<.16,noChop=r()<.28,noFarm=r()<.12,lazy=r()<.22,fix=()=>noChop||seed('bike '+date)()<.30; // some afternoons it is the motorbike instead of the firewood
 for(let i=0;i<3;i++)r();
 const up=lie?j(6.9,7.7):j(5.2,5.8),go=up+j(.5,1),back=noFarm?go:j(9.3,10.4),l=[[0,'sleep'],[up,'sit']];if(!noFarm)l.push([go,'farm']);l.push([back,'rake'],[j(11.8,12.3),lazy?'sit':r()<.4?'shop':'sit'],[j(13.1,13.7),'rake'],[j(15.1,15.7),fix()?'fix':'chop'],[j(16.7,17.2),'shop'],[j(18.25,18.4),'cook'],[j(20.6,20.9),'sit'],[j(21.9,22.5),'sleep']);
 return cache[date]=l.filter((q,i)=>!i||q[1]!==l[i-1][1])}
// what is wrong with it this time. The same date always gives the same trouble
const JOB=['it will not idle: the carburettor is full of dirt','the clutch slips on the hill up to the farm','it is long overdue an oil change and the old oil is black','the chain is loose and jumps when he pulls away','it takes twenty kicks to start on a cold morning','an engine cover weeps oil and he is changing the gasket'];
export const trouble=(d=today())=>JOB[Math.floor(seed('job '+d)()*JOB.length)];
export const today=()=>new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/London'}).format(new Date());
export const plan=(h,d=today())=>{let w='sleep';for(const[a,t]of day(d))if(h>=a)w=t;return w};
const hm=h=>String(Math.floor(h)).padStart(2,'0')+':'+String(Math.floor(h%1*60)).padStart(2,'0');
// what he can truthfully say about today
export const story=(h,d=today())=>{const l=day(d),i=l.findLastIndex(q=>h>=q[0]),past=l.slice(1,i+1).map(q=>`${hm(q[0])} ${SAY[q[1]]}`).join(', '),n=l[i+1];return`${past?`His day so far: ${past}.`:'He has not been up yet today.'}${n?` Next he means to be ${SAY[n[1]]}, around ${hm(n[0])}.`:''}`};

