# t2.py out w h view "js;t1,t2" ...   renders frames after advancing time
import sys,subprocess,time,io,base64
from playwright.sync_api import sync_playwright as P
from PIL import Image
out,w,h,view=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
sv=subprocess.Popen(['python3','-m','http.server','8123','-d','/home/claude/hm/live/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.7)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=w,height=h));g.on('pageerror',lambda e:print('ERR',str(e)[:900]));g.on('console',lambda m:print('LOG',m.text[:700]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'favicon' not in m.text else None)
    g.goto(f'http://localhost:8123/test.html?v={view}');g.wait_for_function('self.ready',timeout=150000);ims=[]
    for a in sys.argv[5:]:
        js,ts=a.rsplit(';',1);g.evaluate('(async()=>{'+js+'})()');last=0
        for t in map(float,ts.split(',')):
            n=max(1,round((t-last)/.033));g.evaluate(f"(()=>{{const R=W.r.render,C=W.r.clear;W.r.render=()=>{{}};W.r.clear=()=>{{}};for(let i=0;i<{n};i++)W.frame({(t-last)/n});W.r.render=R;W.r.clear=C;W.snapL=1;W.frame(.0001)}})()");last=t
            d=g.evaluate("(W.frame(.0001),W.r.domElement.toDataURL('image/jpeg',.9))");ims.append(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).resize((w,h)))
    c=Image.new('RGB',(w*len(ims),h));[c.paste(i,(k*w,0)) for k,i in enumerate(ims)];c.save(out,quality=88);print(c.size)
finally:sv.terminate()
