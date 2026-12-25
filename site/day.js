// Leng's own day. Every date turns out a bit different, but the same date always gives the same day,
// so what he did this morning stays true all evening.
const seed=d=>{let h=2166136261;for(const c of d){h^=c.charCodeAt(0);h=Math.imul(h,16777619)}return()=>{h=Math.imul(h^h>>>15,2246822507);h=Math.imul(h^h>>>13,3266489909);return((h^=h>>>16)>>>0)/4294967296}};
export const SAY={farm:'picking coffee up the hill',rake:'raking the coffee in the yard',chop:'splitting firewood',sit:'hanging about on the bench',shop:'at Pa Mee’s shop',cook:'cooking dinner on the charcoal stove',sleep:'asleep'};
const cache={};
// list of [from hour, what]
export function day(date){if(cache[date])return cache[date];const r=seed('leng '+date),j=(a,b)=>a+(b-a)*r(),lie=r()<.16,noChop=r()<.28,noFarm=r()<.12,lazy=r()<.22;for(let i=0;i<3;i++)r();
 const up=lie?j(6.9,7.7):j(5.2,5.8),go=up+j(.5,1),back=noFarm?go:j(9.3,10.4),l=[[0,'sleep'],[up,'sit']];if(!noFarm)l.push([go,'farm']);l.push([back,'rake'],[j(11.8,12.3),lazy?'sit':r()<.4?'shop':'sit'],[j(13.1,13.7),'rake'],[j(15.1,15.7),noChop?'sit':'chop'],[j(16.7,17.2),'shop'],[j(18.25,18.4),'cook'],[j(20.6,20.9),'sit'],[j(21.9,22.5),'sleep']);
 return cache[date]=l.filter((q,i)=>!i||q[1]!==l[i-1][1])}
export const today=()=>new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/London'}).format(new Date());
export const plan=(h,d=today())=>{let w='sleep';for(const[a,t]of day(d))if(h>=a)w=t;return w};
const hm=h=>String(Math.floor(h)).padStart(2,'0')+':'+String(Math.floor(h%1*60)).padStart(2,'0');
// what he can truthfully say about today
export const story=(h,d=today())=>{const l=day(d),i=l.findLastIndex(q=>h>=q[0]),past=l.slice(1,i+1).map(q=>`${hm(q[0])} ${SAY[q[1]]}`).join(', '),n=l[i+1];return`${past?`His day so far: ${past}.`:'He has not been up yet today.'}${n?` Next he means to be ${SAY[n[1]]}, around ${hm(n[0])}.`:''}`};

// showers: about one day in three, once or twice. sky: 'auto' follows this, 'sun' and 'rain' are your own choice
let sky='auto';export const setSky=v=>sky=v,getSky=()=>sky;const wet={};
export const showers=d=>{if(wet[d])return wet[d];const r=seed('rain '+d);for(let i=0;i<4;i++)r();const l=[];if(r()<.34){const n=r()<.35?2:1;let a=5+r()*13;for(let i=0;i<n&&a<23;i++){const e=a+.35+r()*1.1;l.push([a,e,.45+.55*r()]);a=e+1.5+r()*6}}return wet[d]=l};
export const rainAt=(h,d=today())=>{if(sky!=='auto')return sky==='rain'?.9:0;const q=showers(d).find(q=>h>=q[0]&&h<q[1]);return q?q[2]:0};
// what he does about it: nobody rakes coffee or climbs the hill in the rain
export const doing=(h,d=today())=>{const t=plan(h,d);return rainAt(h,d)>.2&&/farm|rake|chop/.test(t)?'sit':t};
export const weather=(h,d=today())=>rainAt(h,d)>.2?'It is raining right now, so the coffee is covered up, the washing is getting wet and he is keeping under a roof.':showers(d).some(q=>sky==='auto'&&h>=q[1]&&h<q[1]+1.5)?'It rained a little while ago and the road is full of puddles.':'It is dry.';
