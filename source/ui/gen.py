import json,os,re
A=dict(sit='2b69376582238b7b3067e89d83d84f78',sit2='bfc6b307cd4d96088bf1638825b87645',dawn='10dba4fbbb31baa6446c6977a01f9029',dusk='eeaaa9e02ddb870f23b8d10501cac6a4',rake='102fd2f1a3e23a777e9869fad4d3f0e1',farmw='542d66db097e42c2adb104576d1a3c96',street='912a8ac475726cc1bbd086e297433250',room='ffa2c03c8ceb6624a1e5d7da5f08f790',face='45fe05d6e7ea595c79fd7b0d40e14de6',letter='68a544b8431c9f21a734f3d1efa40b32',bubble='69b049080b6ea1b40cecc10c55204bbf',rooster='209549260a1993317667139671d57698',wave='22de1f07daa7918eb7ff4d60b79ad456',word='8653d4c060cfde7ceb71a84f67290e65',band='b2b84a81051ada3186bf7c6a7072ca1d',shop='81c64c3c6e3b14826d4d1fad4f8729e3')
B=lambda k:'/_blob/'+A[k]
IND,PNK,HMP,MAR,TEA='#1b2042','#d42f50','#fff6e8','#f6b338','#1f8f8c'
def ic(n,s=26,c='currentColor',w=2):
    P=dict(mic='<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',key='<rect x="3" y="6" width="18" height="12" rx="2.5"/><path d="M7 10h.01M11 10h.01M15 10h.01M8 14h8"/>',x='<path d="M6 6l12 12M18 6L6 18"/>',spk='<path d="M4 10v4h4l5 4V6L8 10zM16.5 9a4.5 4.5 0 0 1 0 6M19 6.5a8 8 0 0 1 0 11"/>',cap='<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M7 11h5M15 11h2M7 15h2M12 15h5"/>',pin='<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>',call='<path d="M6.500 3.500l3 1 1 4-2 1.700a12 12 0 0 0 5.300 5.300l1.700-2 4 1 1 3c0 1.800-1.500 3-3 3A15.500 15.500 0 0 1 3.500 6.500c0-1.500 1.200-3 3-3z"/>',up='<path d="M6 14l6-6 6 6"/>',play='<path d="M8 5l11 7-11 7z"/>',book='<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3zM5 17a3 3 0 0 1 3-3h11"/>',set='<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',stop='<rect x="7" y="7" width="10" height="10" rx="1.500"/>')
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{P[n]}</svg>'
THREAD='''<svg width="{w}" height="{h}" viewBox="0 0 390 {vh}" role="img" aria-label="{label}" style="display: block{st}"><path d="{{{{t.a}}}}" fill="#fff6e8"/><path d="{{{{t.b}}}}" fill="#f6b338"/><path d="{{{{t.c}}}}" fill="{pc}"/><path d="{{{{t.d}}}}" fill="{tc}"/></svg>'''
def thread(h=170,label='เสียง',pc='#ff5b7c',tc='#3fc0bb',st=''):return THREAD.format(w=390,h=h,vh=h,label=label,pc=pc,tc=tc,st=st)
JS='''class Component extends DCLogic {
state = { k: 0, hold: false };
componentDidMount() {
this.mq = matchMedia('(prefers-reduced-motion: reduce)');
this.go = () => { clearInterval(this.iv); if (!this.mq.matches && AMP > .05) this.iv = setInterval(() => this.setState({ k: this.state.k + 1 }), 110); };
this.go(); this.mq.addEventListener('change', this.go);
}
componentWillUnmount() { clearInterval(this.iv); this.mq.removeEventListener('change', this.go); }
stitch() {
const o = { a: '', b: '', c: '', d: '' }, k = this.state.k, H = HGT / 2, s = 11, n = 35, max = Math.floor(H / s) - 1;
for (let i = 0; i < n; i++) {
const u = i / (n - 1) * 2 - 1, env = Math.pow(Math.max(0, 1 - u * u), 1.2), v = Math.abs(Math.sin(i * 1.9 + k * .55)) * .6 + Math.abs(Math.sin(i * .7 - k * .31)) * .5;
const a = Math.round(Math.min(1, AMP * env * v) * max), x = 8 + i * 11;
for (let q = -a; q <= a; q++) {
const y = H + q * s, r = 5, z = Math.abs(q), p = `M${x} ${y - r}L${x + r} ${y}L${x} ${y + r}L${x - r} ${y}Z`;
o[z === 0 ? 'a' : z > a * .66 ? 'c' : z > a * .33 ? 'b' : 'd'] += p;
}
}
return o;
}
renderVals() {
return { t: this.stitch(), hold: this.state.hold, rest: !this.state.hold, down: () => this.setState({ hold: true }), up: () => this.setState({ hold: false }) };
}
}'''
B0={};N={}
def out(f,title,body,x,y,w=390,h=844,amp=0,hg=170,inter=False,name=None,bg=IND,rad=36):
    js=JS.replace('AMP',str(amp)).replace('HGT',str(hg)) if '{{' in body else 'class Component extends DCLogic {\nrenderVals() { return {}; }\n}'
    body=re.sub(r'<div style="([^"]*?)background-image: url\(\'[^\']*\'\); ?([^"]*?)background-repeat: repeat-x; background-position: center"',r'<div class="band" style="\1\2"',body)
    html=f'''<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Anuphan:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#fff6e8}}a:hover{{color:#ffffff}}
button{{font:inherit;cursor:pointer}}
.band{{background-image:url({B('band')});background-repeat:repeat-x;background-position:center}}
</style>
</helmet>
<div style="position: relative; width: {w}px; height: {h}px; overflow: hidden; background: {bg}; color: #fff6e8; font-family: Anuphan, 'Noto Sans Thai', sans-serif">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
{js}
</script>
</body>
</html>
'''
    open(f'c/project/{f}.dc.html','w').write(html);B0[f+'.dc.html']=dict(x=x,y=y,w=w,h=h,title=name or title,**({'radius':rad} if rad else {}),**({'is_interactive':True} if inter else {}))
def photo(k,alt,pos='center',up=0):return f'<img src="{B(k)}" alt="{alt}" style="position: absolute; left: 0; top: {-up}px; width: 390px; height: 844px; object-fit: cover; object-position: {pos}">'
def scrim(h,op=.94,top=False):
    s='<div style="position: absolute; left: 0; right: 0; bottom: 0; height: %dpx; background: linear-gradient(rgba(27,32,66,0), rgba(27,32,66,%s) 58%%, #1b2042)"></div>'%(h,op)
    return s+('<div style="position: absolute; left: 0; right: 0; top: 0; height: 130px; background: linear-gradient(rgba(27,32,66,.72), rgba(27,32,66,0))"></div>' if top else '')
def rnd(label,i,href=None,s=56,bg='rgba(255,246,232,.16)',c=HMP,isz=25,ex=''):
    st=f'display: flex; align-items: center; justify-content: center; flex: none; width: {s}px; height: {s}px; border-radius: 50%; border: 0; padding: 0; background: {bg}; color: {c}; {ex}'
    return f'<a href="{href}" aria-label="{label}" style="{st}">{ic(i,isz)}</a>' if href else f'<button type="button" aria-label="{label}" style="{st}">{ic(i,isz)}</button>'
def top(place,time,href='VoiceMenu.dc.html'):
    return f'''<div style="position: absolute; left: 20px; right: 20px; top: 22px; display: flex; align-items: center; justify-content: space-between"><a href="{href}" style="display: flex; align-items: center; gap: 7px; height: 44px; padding: 0 16px 0 12px; border-radius: 22px; background: rgba(27,32,66,.62); text-decoration: none; font-size: 17px; font-weight: 600">{ic('pin',20)}{place}</a><span style="font-size: 20px; font-weight: 600">{time}</span></div>'''
P=470
# ---------------- launch 2, 3
out('LaunchRooster','Launch, rooster',f'''<img src="{B('rooster')}" alt="ไก่ปักลายครอสติช" style="position: absolute; left: -36px; top: -38px; width: 462px; height: 462px">
<div style="position: absolute; left: 0; right: 0; top: 404px; bottom: 0; background: {IND}"></div>
<div style="position: absolute; left: 0; top: 404px; width: 390px; height: 58px; background: url('{B('band')}') center / auto 50px repeat-x"></div>
<div style="position: absolute; left: 28px; right: 28px; bottom: 44px; display: flex; flex-direction: column; gap: 20px">
<h1 style="margin: 0; line-height: 0"><img src="{B('word')}" alt="เล้ง" style="width: 200px; height: auto"></h1>
<p style="margin: 0; font-size: 19px; line-height: 1.45; font-weight: 500">ไก่ขันแล้ว เล้งตื่นแล้ว<br>คุยไทยกันแบบเพื่อน</p>
<a href="VoiceIdle.dc.html" style="display: flex; align-items: center; justify-content: center; height: 60px; border-radius: 30px; background: {MAR}; color: {IND}; font-size: 21px; font-weight: 700; text-decoration: none">ไปหาเล้ง</a>
</div>'''.replace("background: url('","background-image: url('").replace("') center / auto 50px repeat-x","'); background-size: auto 46px; background-repeat: repeat-x; background-position: center"),P,0,bg='#ecdcba',name='Launch 2: the rooster')
out('LaunchThread','Launch, voice thread',f'''<div style="position: absolute; left: 0; right: 0; top: 0; bottom: 0; background: #c62a49"></div>
<div style="position: absolute; left: 0; right: 0; top: 150px; display: flex; justify-content: center"><h1 style="margin: 0; line-height: 0"><img src="{B('word')}" alt="เล้ง" style="width: 268px; height: auto"></h1></div>
<div style="position: absolute; left: 0; top: 352px">{thread(230,'เสียงเล้งเป็นลายปัก',pc='#1b2042',tc='#ffd98a')}</div>
<div style="position: absolute; left: 28px; right: 28px; bottom: 44px; display: flex; flex-direction: column; gap: 20px; text-align: center">
<p style="margin: 0; font-size: 19px; line-height: 1.45; font-weight: 500">พูดเลย เดี๋ยวเล้งฟัง</p>
<a href="VoiceIdle.dc.html" style="display: flex; align-items: center; justify-content: center; height: 60px; border-radius: 30px; background: {HMP}; color: {IND}; font-size: 21px; font-weight: 700; text-decoration: none">เริ่มคุย</a>
</div>''',P*2,0,amp=1.0,hg=230,bg='#c62a49',name='Launch 3: the voice thread')
# ---------------- icons
def app(k,s,r=.225):return f'<img src="{B(k)}" alt="" style="display: block; width: {s}px; height: {s}px; border-radius: {round(s*r)}px; object-fit: cover">'
names=[('wave','Voice thread'),('bubble','Talking'),('letter','ล for Leng'),('rooster','Rooster')]
big=''.join(f'<div style="display: flex; flex-direction: column; gap: 14px; align-items: center">{app(k,200)}<span style="font-size: 18px; font-weight: 600">{n}</span></div>' for k,n in names)
small=''.join(f'<div style="display: flex; flex-direction: column; gap: 7px; align-items: center">{app(k,62)}<span style="font-size: 13px; color: #ffffff">เล้ง</span></div>' for k,_ in names)
tiny=''.join(app(k,58) for k,_ in names)+''.join(app(k,26) for k,_ in names)
out('Icons','App icons',f'''<div style="position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: space-between; padding: 48px 48px; box-sizing: border-box">
<h1 style="margin: 0; font-size: 34px; line-height: 1.2; font-weight: 700">Four icons, stitched like his jacket</h1>
<div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 24px">{big}</div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px">
<div style="position: relative; height: 200px; border-radius: 24px; overflow: hidden"><img src="{B('shop')}" alt="" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover"><div style="position: absolute; inset: 0; background: rgba(27,32,66,.42)"></div><div style="position: absolute; left: 20px; right: 20px; top: 24px; display: flex; justify-content: space-between">{small}</div><span style="position: absolute; left: 22px; bottom: 18px; font-size: 15px">On a phone home screen</span></div>
<div style="height: 200px; border-radius: 24px; background: {HMP}; color: {IND}; padding: 24px; box-sizing: border-box; display: flex; flex-direction: column; justify-content: space-between"><div style="display: grid; grid-template-columns: repeat(4, 58px); gap: 16px 26px; align-items: center">{tiny}</div><span style="font-size: 15px">Small, as in notifications and tabs</span></div>
</div></div>''',P*3,0,w=960,h=700,rad=None,name='App icons')
# ---------------- A voice thread
R2=1360
say='เอ้า มาละเหรอ นั่งดิ'
mic=lambda href,i='mic',bg=PNK,lab='พูด':f'<a href="{href}" aria-label="{lab}" style="display: flex; align-items: center; justify-content: center; width: 88px; height: 88px; border-radius: 50%; background: {bg}; color: #ffffff; box-shadow: 0 0 0 5px rgba(255,246,232,.9)">{ic(i,40,w=2.2)}</a>'
def dock(l,m,r):return f'<div style="position: absolute; left: 34px; right: 34px; bottom: 46px; display: flex; align-items: center; justify-content: space-between">{l}{m}{r}</div>'
out('VoiceIdle','A1 Ready to talk',photo('sit2','เล้งนั่งอยู่หน้าบ้าน',up=40)+scrim(400,.80,True)+top('หน้าบ้าน','09:20')+f'''<div style="position: absolute; left: 24px; right: 24px; bottom: 236px; display: flex; flex-direction: column; gap: 4px"><p style="margin: 0; font-size: 27px; line-height: 1.35; font-weight: 600">{say}</p></div>
<div style="position: absolute; left: 0; bottom: 146px">{thread(70,'เส้นเสียง ยังเงียบอยู่')}</div>'''+dock(rnd('พิมพ์','key'),mic('VoiceListen.dc.html'),rnd('เมนู','up','VoiceMenu.dc.html')),0,R2,amp=.02,hg=70,inter=True,name='A1: ready to talk')
out('VoiceListen','A2 Listening',photo('sit2','เล้งกำลังฟัง',up=84)+scrim(560,.86,True)+top('หน้าบ้าน','09:20')+f'''<div style="position: absolute; left: 0; bottom: 156px">{thread(230,'เสียงของคุณ')}</div>
<p style="position: absolute; left: 24px; right: 24px; bottom: 402px; margin: 0; text-align: center; font-size: 25px; line-height: 1.4; font-weight: 600">ผมชอบดื่มกาแฟมาก…</p>'''+dock('<span style="width: 56px"></span>',mic('VoiceReply.dc.html','stop',HMP,'พูดจบแล้ว').replace('color: #ffffff','color: '+PNK).replace('rgba(255,246,232,.9)','rgba(212,47,80,.95)'),rnd('ยกเลิก','x','VoiceIdle.dc.html')),P,R2,amp=1.0,hg=230,inter=True,name='A2: listening to you')
out('VoiceReply','A3 He answers',photo('sit','เล้งกำลังตอบ',up=84)+scrim(600,.86,True)+top('หน้าบ้าน','09:21')+f'''<div style="position: absolute; left: 24px; right: 24px; bottom: 156px; display: flex; flex-direction: column; gap: 16px">
<button type="button" onPointerDown="{{{{down}}}}" onPointerUp="{{{{up}}}}" onPointerLeave="{{{{up}}}}" style="display: block; border: 0; padding: 0; background: none; color: {HMP}; text-align: left; user-select: none"><span style="display: block; font-size: 29px; line-height: 1.35; font-weight: 600">โห จริงดิ งั้นเดี๋ยวชงให้ชิม ของเราหอมกว่าอีก</span><sc-if value="{{{{hold}}}}" hint-placeholder-val="{{{{ false }}}}"><span style="display: block; margin-top: 6px; font-size: 18px; line-height: 1.4; color: #ffd98a">No way. I’ll make you one then, ours smells better anyway.</span></sc-if><sc-if value="{{{{rest}}}}" hint-placeholder-val="{{{{ true }}}}"><span style="display: block; margin-top: 6px; font-size: 15px; line-height: 1.4; color: #e6dccd">กดค้างเพื่อดูคำแปล</span></sc-if></button>
<div style="margin: 0 -24px">{thread(96,'เสียงเล้ง')}</div>
<div style="display: flex; align-items: center; gap: 12px; padding: 13px 10px 13px 18px; border-radius: 18px; background: {HMP}; color: {IND}"><div style="flex: 1; display: flex; flex-direction: column; gap: 1px"><span style="font-size: 15px">เพื่อนกันพูดงี้</span><span style="font-size: 20px; font-weight: 700">เราโคตรชอบกาแฟเลยอะ</span></div>{rnd('ฟัง','play',None,48,PNK,'#ffffff',22)}</div></div>'''+dock(rnd('พิมพ์','key'),mic('VoiceListen.dc.html'),rnd('เมนู','up','VoiceMenu.dc.html')),P*2,R2,amp=.8,hg=96,inter=True,name='A3: he answers (hold his words)')
def tile(k,n,pos,on='',href='VoiceIdle.dc.html'):return f'<a href="{href}" style="position: relative; display: block; height: 116px; border-radius: 18px; overflow: hidden; text-decoration: none; {"box-shadow: 0 0 0 3px "+MAR if on else ""}"><img src="{B(k)}" alt="" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: {pos}"><span style="position: absolute; left: 0; right: 0; bottom: 0; padding: 26px 12px 8px; background: linear-gradient(rgba(27,32,66,0), rgba(27,32,66,.92)); font-size: 17px; font-weight: 700; display: flex; justify-content: space-between">{n}<span style="font-size: 14px; font-weight: 600; color: #ffd98a">{on}</span></span></a>'
def rng(n,v,i):return f'<label style="display: flex; align-items: center; gap: 12px; height: 46px; font-size: 17px; font-weight: 500">{ic(i,22)}<span style="width: 104px">{n}</span><input type="range" min="0" max="100" value="{v}" style="flex: 1; min-width: 0; height: 40px; accent-color: {MAR}"></label>'
chip=lambda t,on=0:f'<button type="button" style="height: 46px; padding: 0 17px; border-radius: 23px; border: 0; background: {HMP if on else "rgba(255,246,232,.14)"}; color: {IND if on else HMP}; font-size: 17px; font-weight: 600">{t}</button>'
menu=f'''<div style="position: absolute; left: 0; right: 0; bottom: 0; top: 108px; border-radius: 30px 30px 0 0; background: {IND}; padding: 22px 22px 30px; box-sizing: border-box; display: flex; flex-direction: column; gap: 17px">
<div style="display: flex; align-items: center; justify-content: space-between"><h1 style="margin: 0; font-size: 25px; font-weight: 700">ไปไหนดี</h1>{rnd('ปิดเมนู','x','VoiceIdle.dc.html',44,isz=22)}</div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px">{tile('sit2','หน้าบ้าน','50% 34%','เล้งอยู่นี่')}{tile('shop','ร้านป้าหมี่','30% 60%')}{tile('farmw','ไร่กาแฟ','50% 38%')}{tile('room','ห้องนอน','50% 60%')}</div>
<div style="display: flex; flex-direction: column; gap: 10px"><h2 style="margin: 0; font-size: 19px; font-weight: 700">ชวนเล้งทำอะไรดี</h2><div style="display: flex; flex-wrap: wrap; gap: 8px">{chip('นั่งคุย',1)}{chip('เกลี่ยกาแฟ')}{chip('ผ่าฟืน')}{chip('ไปร้านกัน')}{chip('เก็บกาแฟ')}</div></div>
<div style="display: flex; flex-direction: column"><h2 style="margin: 0 0 2px; font-size: 19px; font-weight: 700">เสียง</h2>{rng('เล้ง',82,'spk')}{rng('หมู่บ้าน',45,'spk')}</div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px"><button type="button" style="display: flex; align-items: center; justify-content: center; gap: 9px; height: 52px; border-radius: 16px; border: 0; background: rgba(255,246,232,.14); color: {HMP}; font-size: 17px; font-weight: 600">{ic('book',22)}คำที่เก็บไว้</button><button type="button" style="display: flex; align-items: center; justify-content: center; gap: 9px; height: 52px; border-radius: 16px; border: 0; background: rgba(255,246,232,.14); color: {HMP}; font-size: 17px; font-weight: 600">{ic('set',22)}ตั้งค่า</button></div>
</div>'''
out('VoiceMenu','A4 Menu',photo('sit2','')+menu,P*3,R2,inter=True,name='A4: the one menu, swiped up')
# ---------------- B phone call
R3=2720
call=lambda href,lab,bg,rot=0,s=84:f'<a href="{href}" aria-label="{lab}" style="display: flex; align-items: center; justify-content: center; width: {s}px; height: {s}px; border-radius: 50%; background: {bg}; color: #ffffff"><span style="display: flex; transform: rotate({rot}deg)">{ic("call",38)}</span></a>'
rec=lambda a,b,c:f'<div style="display: flex; align-items: center; justify-content: space-between; min-height: 62px; border-top: 1px solid rgba(27,32,66,.16)"><div style="display: flex; flex-direction: column"><span style="font-size: 18px; font-weight: 600">{a}</span><span style="font-size: 15px; color: #565a73">{b}</span></div><span style="font-size: 15px; color: #565a73">{c}</span></div>'
out('CallHome','B1 Call him',f'''<div style="position: absolute; left: 0; right: 0; top: 0; height: 452px; overflow: hidden"><img src="{B('sit2')}" alt="เล้งนั่งอยู่หน้าบ้าน" style="position: absolute; left: -165px; top: -190px; width: 780px; height: 1688px; max-width: none"><div style="position: absolute; left: 0; right: 0; bottom: 0; height: 190px; background: linear-gradient(rgba(27,32,66,0), rgba(27,32,66,.93))"></div>
<div style="position: absolute; left: 24px; right: 24px; bottom: 26px; display: flex; align-items: flex-end; justify-content: space-between"><div><h1 style="margin: 0; font-size: 40px; line-height: 1.1; font-weight: 700">เล้ง (บอส)</h1><p style="margin: 5px 0 0; font-size: 18px">ว่างอยู่ นั่งเล่นหน้าบ้าน</p></div>{call('CallTalk.dc.html','โทรหาเล้ง','#1c7f7c',0,76)}</div></div>
<div style="position: absolute; left: 24px; right: 24px; top: 472px; bottom: 0; color: {IND}; display: flex; flex-direction: column"><h2 style="margin: 0 0 8px; font-size: 20px; font-weight: 700">คุยกันล่าสุด</h2>{rec('วันนี้ 08:10','เก็บกาแฟด้วยกัน','8 นาที')}{rec('เมื่อวาน 17:32','ไปร้านป้าหมี่','12 นาที')}{rec('เมื่อวาน 23:40','ไม่รับสาย หลับอยู่','')}{rec('พุธ 09:05','ผ่าฟืน','5 นาที')}</div>''',0,R3,bg='#f4ead8',inter=True,name='B1: call him, like a real friend')
ctl=lambda l,i,on=0:f'<div style="display: flex; flex-direction: column; align-items: center; gap: 7px">{rnd(l,i,None,62,HMP if on else "rgba(255,246,232,.20)",IND if on else HMP,27)}<span style="font-size: 14px">{l}</span></div>'
out('CallTalk','B2 On the call',photo('farmw','เล้งเก็บกาแฟอยู่ในไร่')+scrim(500,.84,True)+f'''<div style="position: absolute; left: 24px; right: 24px; top: 26px; display: flex; justify-content: space-between; align-items: baseline"><h1 style="margin: 0; font-size: 26px; font-weight: 700">เล้ง (บอส)</h1><span style="font-size: 20px; font-weight: 600">03:42</span></div>
<p style="position: absolute; left: 24px; right: 24px; bottom: 338px; margin: 0; font-size: 26px; line-height: 1.38; font-weight: 600">ปีนี้เม็ดสวยนะ แต่มดเยอะชะมัด</p>
<div style="position: absolute; left: 0; bottom: 252px">{thread(74,'เสียงเล้ง')}</div>
<div style="position: absolute; left: 24px; right: 24px; bottom: 148px; display: flex; justify-content: space-between">{ctl('ปิดไมค์','mic')}{ctl('ลำโพง','spk',1)}{ctl('ซับไทย','cap',1)}{ctl('ไปที่อื่น','pin')}</div>
<div style="position: absolute; left: 0; right: 0; bottom: 42px; display: flex; justify-content: center">{call('CallAfter.dc.html','วางสาย',PNK,135,78)}</div>''',P,R3,amp=.8,hg=74,inter=True,name='B2: hands free, just talk')
fx=lambda a,b:f'<div style="display: flex; align-items: center; gap: 12px; padding: 21px 0; border-top: 1px solid rgba(27,32,66,.16)"><div style="flex: 1; display: flex; flex-direction: column; gap: 2px"><s style="font-size: 16px; color: #8c2c41">{a}</s><span style="font-size: 22px; font-weight: 700">{b}</span></div>{rnd("ฟัง","play",None,48,IND,HMP,21)}</div>'
out('CallAfter','B3 After the call',f'''<div style="position: absolute; left: 0; right: 0; top: 0; height: 236px; background: {IND}"></div><div style="position: absolute; left: 0; top: 182px; width: 390px; height: 54px; background-image: url('{B('band')}'); background-size: auto 44px; background-repeat: repeat-x; background-position: center"></div>
<div style="position: absolute; left: 24px; right: 24px; top: 46px; display: flex; flex-direction: column; gap: 4px"><h1 style="margin: 0; font-size: 34px; line-height: 1.2; font-weight: 700">คุยไป 8 นาที</h1><p style="margin: 0; font-size: 19px; line-height: 1.45">เล้งบอกว่าสำเนียงดีขึ้นนะ<br>วันนี้ได้คำใหม่ 3 คำ</p></div>
<div style="position: absolute; left: 24px; right: 24px; top: 262px; bottom: 34px; color: {IND}; display: flex; flex-direction: column; justify-content: space-between"><div><h2 style="margin: 0 0 10px; font-size: 20px; font-weight: 700">คราวหน้าลองพูดงี้</h2>{fx('ผมชอบดื่มกาแฟมากครับ','เราโคตรชอบกาแฟเลยอะ')}{fx('คุณกำลังทำอะไรอยู่','ทำไรอยู่อะ')}{fx('ผมหิวมาก','หิวว่ะ')}</div>
<a href="CallHome.dc.html" style="display: flex; align-items: center; justify-content: center; height: 58px; border-radius: 29px; background: {PNK}; color: #ffffff; font-size: 20px; font-weight: 700; text-decoration: none">เก็บไว้ทั้งหมด</a></div>''',P*2,R3,bg='#f4ead8',inter=True,name='B3: what to try next time')
# ---------------- C hold to talk + village ribbon
R4=4080
def ribbon(on,time):
    s=[('ห้องนอน',0),('หน้าบ้าน',1),('ร้าน',2),('ไร่กาแฟ',3)]
    d=''.join(f'<a href="{["HoldSleep","HoldIdle","HoldIdle","HoldIdle"][k]}.dc.html" style="display: flex; flex-direction: column; align-items: center; gap: 5px; width: 78px; min-height: 58px; text-decoration: none; font-size: 15px; font-weight: {700 if k==on else 500}; color: {HMP}">'+(f'<img src="{B("face")}" alt="เล้งอยู่ที่นี่" style="width: 34px; height: 34px; border-radius: 50%; object-fit: cover; box-shadow: 0 0 0 3px {MAR}">' if k==on else f'<span style="display: flex; align-items: center; height: 34px"><span style="width: 13px; height: 13px; transform: rotate(45deg); background: {HMP}"></span></span>')+f'{n}</a>' for n,k in s)
    return f'<div style="position: absolute; left: 0; right: 0; top: 0; height: 150px; background: linear-gradient(rgba(27,32,66,.90), rgba(27,32,66,.62) 62%, rgba(27,32,66,0))"></div><div style="position: absolute; left: 60px; right: 60px; top: 38px; height: 2px; background: repeating-linear-gradient(90deg, {HMP} 0 7px, rgba(255,246,232,0) 7px 12px)"></div><div style="position: absolute; left: 21px; right: 21px; top: 22px; display: flex; justify-content: space-between">{d}</div>'
slab=lambda h,bg,c,inner,href:f'<a href="{href}" style="position: absolute; left: 0; right: 0; bottom: 0; height: {h}px; background: {bg}; color: {c}; text-decoration: none; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px">{inner}</a>'
bandt=lambda b:f'<div style="position: absolute; left: 0; bottom: {b}px; width: 390px; height: 44px; background-color: {IND}; background-image: url(\'{B("band")}\'); background-size: auto 38px; background-repeat: repeat-x; background-position: center"></div>'
out('HoldIdle','C1 Hold to talk',photo('rake','เล้งเกลี่ยกาแฟอยู่หน้าบ้าน')+scrim(470,.70)+ribbon(1,'10:00')+f'''<p style="position: absolute; left: 24px; right: 24px; bottom: 216px; margin: 0; font-size: 27px; line-height: 1.36; font-weight: 600">เกลี่ยกาแฟอยู่เนี่ย ร้อนชะมัด</p>'''+bandt(152)+slab(152,PNK,'#ffffff',ic('mic',42,w=2.2)+'<span style="font-size: 23px; font-weight: 700">กดค้างแล้วพูด</span>','HoldTalk.dc.html'),0,R4,inter=True,name='C1: big hold-to-talk, village line on top')
out('HoldTalk','C2 Holding',photo('rake','เล้งหยุดฟัง',up=96)+ribbon(1,'10:00')+f'''<div style="position: absolute; left: 0; right: 0; bottom: 0; height: 430px; background: #c62a49"></div>'''+bandt(430)+f'''<p style="position: absolute; left: 24px; right: 24px; bottom: 336px; margin: 0; text-align: center; font-size: 26px; line-height: 1.38; font-weight: 600">ให้ช่วยมั้ย</p><div style="position: absolute; left: 0; bottom: 104px">{thread(230,'เสียงของคุณ',pc='#1b2042',tc='#ffd98a')}</div><a href="HoldIdle.dc.html" style="position: absolute; left: 24px; right: 24px; bottom: 34px; height: 48px; display: flex; align-items: center; justify-content: center; font-size: 19px; font-weight: 600; text-decoration: none">ปล่อยเมื่อพูดจบ</a>''',P,R4,amp=1.0,hg=230,inter=True,name='C2: your voice fills the cloth')
out('HoldSleep','C3 Asleep',photo('room','เล้งหลับอยู่ในห้อง')+scrim(400,.7)+ribbon(0,'23:20')+f'''<div style="position: absolute; left: 24px; right: 24px; bottom: 216px"><h1 style="margin: 0; font-size: 28px; line-height: 1.3; font-weight: 700">ชู่ว… เล้งหลับอยู่</h1><p style="margin: 3px 0 0; font-size: 18px">ตื่นประมาณตีห้าครึ่ง</p></div>'''+bandt(152)+slab(152,'#2c3a7d',HMP,ic('mic',42,w=2.2)+'<span style="font-size: 23px; font-weight: 700">กดค้างเพื่อปลุก</span>','HoldTalk.dc.html'),P*2,R4,inter=True,name='C3: he is asleep')
# main tweak
s=open('c/project/Main.dc.html').read().replace('#e23b5a','#d42f50');open('c/project/Main.dc.html','w').write(s)
j=json.load(open('c/project/canvas.json'));j['boards']={'Main.dc.html':dict(x=0,y=0,w=390,h=844,title='Launch 1: morning mist',radius=36,is_interactive=True),**B0};j['order']=list(j['boards']);j['notes']={
 't1':dict(x=0,y=-320,text='Launch screens and app icons',kind='title1',maxW=2370),
 't2':dict(x=0,y=R2-320,text='A. Voice thread',kind='title1',maxW=1800),
 't3':dict(x=0,y=R3-320,text='B. Phone call',kind='title1',maxW=1800),
 't4':dict(x=0,y=R4-320,text='C. Hold to talk',kind='title1',maxW=1800)}
json.dump(j,open('c/project/canvas.json','w'),ensure_ascii=False,indent=1);print(list(j['boards']))
