import sys,subprocess,time
from playwright.sync_api import sync_playwright as P
# t.py out w h hash mode:t1,t2,.. ...
out,w,h,hs=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
sv=subprocess.Popen(['python3','-m','http.server','8123','-d','/home/claude/hm/live/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.7)
from PIL import Image;import io
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=w,height=h));g.on('pageerror',lambda e:print('ERR',str(e)[:600]));g.on('console',lambda m:print('LOG',m.text[:500]) if m.type in('error','warning') and 'GPU stall' not in m.text else None)
    g.goto('http://localhost:8123/test.html'+('#'+hs if hs!='-' else ''));g.wait_for_function('self.ready',timeout=120000);ims=[]
    for a in sys.argv[5:]:
        m,ts=a.rsplit(':',1);m,_,js=m.partition('+');g.evaluate(f"W.cut('{m}');{js or ''};step(.01)");last=0
        for t in map(float,ts.split(',')):
            n=max(1,int((t-last)/.05));g.evaluate(f"step({t-last},{n})") if n<4 else g.evaluate(f"(()=>{{const R=W.r.render;W.r.render=()=>{{}};step({t-last},{n});W.r.render=R;W.frame(.001)}})()");last=t
            d=g.evaluate("(W.frame(.001),W.r.domElement.toDataURL('image/jpeg',.9))");import base64;ims.append(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))))
    W=sum(i.width for i in ims);c=Image.new('RGB',(W,ims[0].height));x=0
    for i in ims:c.paste(i,(x,0));x+=i.width
    c.save(out,quality=88);print(c.size)
finally:sv.terminate()
