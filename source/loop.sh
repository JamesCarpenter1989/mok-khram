# frames -> seamless loop + matching first picture:  loop.sh night
cd /home/claude/hm/launch; n=$1; case $n in *rain) L=96;X=12;; *) L=144;X=18;; esac
python3 - $n $L $X <<'P'
import cv2,sys,subprocess
n,L,X=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);d=f'f/{n}/';W,H=974,2110
out=f'/home/claude/hm/live/site/ui/road_{n}'
raw=dict(stdin=subprocess.PIPE)
p=[subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-vf',('' if 'rain' in n else 'hqdn3d=1.5:1.5:9:9,')+f'trim=start_frame={L},setpts=PTS-STARTPTS,format=yuv420p','-c:v','libx264','-preset','slow','-crf','25' if 'rain' in n else '19','-tune','film','-x264-params','ipratio=1.1:keyint=300:scenecut=0:aq-mode=3','-movflags','+faststart','-an',out+'.mp4'],**raw)]
g=lambda i:cv2.imread(d+f'{i:04d}.jpg')[:H,:W]
for i in list(range(L))*2: # twice round, keeping the second, so start and end match
    a=g(i)
    if i<X:k=(i+1)/(X+1);a=cv2.addWeighted(a,k,g(L+i),1-k,0) # the end melts into the start
    for q in p:q.stdin.write(a.tobytes())
for q in p:q.stdin.close();q.wait()
ok,a=cv2.VideoCapture(out+'.mp4').read();cv2.imwrite(out+'.webp',a,[cv2.IMWRITE_WEBP_QUALITY,86])
P
ls -la /home/claude/hm/live/site/ui/road_$n.*
