# Films the launch road as seamless loops. python3 film_road.py night night_rain ...   (frames kept, so it can carry on after a stop)
import subprocess,time,base64,sys,os
from playwright.sync_api import sync_playwright as P
HR=dict(dawn=6.72,day=9.6,dusk=17.75,night=20.5);FPS=24;F='/home/claude/hm/launch/f/';port=8197
sv=subprocess.Popen(['python3','-m','http.server',str(port),'-d','/home/claude/hm/launch/fs'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.7)
try:
  with P() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=390,height=844),device_scale_factor=2.5);g.on('pageerror',lambda e:print('ERR',str(e)[:300]));g.goto(f'http://localhost:{port}/test.html?v=street');g.wait_for_function('self.ready',timeout=300000)
    for n in sys.argv[1:]:
        h=HR[n.split('_')[0]];N=144+18;d=F+n;os.makedirs(d,exist_ok=True)
        g.evaluate("(async()=>{W.hour=%s;W.film=.7;{const R=W.r.render;W.r.render=()=>0;const k=setInterval(()=>W.frame(1/24),15);await W.setView('street');clearInterval(k);W.r.render=R}W.cut('farm');W.hold={yaw:1.27,pitch:.035,fov:()=>38.584,h:%s};const R=W.r.render,C=W.r.clear;W.r.render=()=>{};W.r.clear=()=>{};for(let i=0;i<90;i++)W.frame(1/24);W.r.render=R;W.r.clear=C;W.snapL=1;W.frame(1/24)})()"%(h,h))
        t=time.time()
        for i in range(N):
            f=f'{d}/{i:04d}.jpg'
            if os.path.exists(f):g.evaluate("(()=>{const R=W.r.render,C=W.r.clear;W.r.render=()=>{};W.r.clear=()=>{};W.frame(1/24);W.r.render=R;W.r.clear=C})()");continue
            q=g.evaluate("(W.frame(1/24),W.r.domElement.toDataURL('image/jpeg',.97))");open(f+'.t','wb').write(base64.b64decode(q.split(',')[1]));os.rename(f+'.t',f)
        print(n,N,'frames',round(time.time()-t),'s',flush=True)
finally:sv.terminate()
