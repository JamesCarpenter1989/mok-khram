import cairocffi as C,math,random,numpy as np,glob
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
for n in('anuphan-thai-700','chonburi-thai-400','mitr-thai-600'):
    for p in glob.glob(f'f/**/{n}-normal.woff2',recursive=True):
        t=TTFont(p);t.flavor=None;t.save(f'f/{n}.ttf')
IND=(.105,.125,.30);PNK=(.91,.23,.38);HMP=(.965,.92,.83);MAR=(.965,.70,.22);TEA=(.13,.56,.55);SKY=(.45,.62,.86);BRN=(.45,.26,.16)
P={'p':PNK,'w':HMP,'y':MAR,'t':TEA,'s':SKY,'b':BRN,'i':IND,'k':(.07,.08,.17),'r':(.80,.16,.20)}
def cloth(c,W,H,col,g):
    c.set_source_rgb(*col);c.paint();R=random.Random(4)
    for i in range(int(W/g*4)):
        x=i*g/4;c.set_source_rgba(1,1,1,.018+.03*R.random());c.rectangle(x,0,g/9,H);c.fill()
    for i in range(int(H/g*4)):
        y=i*g/4;c.set_source_rgba(0,0,0,.03+.05*R.random());c.rectangle(0,y,W,g/9);c.fill()
def X(c,x,y,g,col,R):
    lw=g*.34;c.set_line_cap(C.LINE_CAP_ROUND);m=g*.17
    c.set_line_width(lw*1.25);c.set_source_rgba(0,0,0,.30)
    for a in((m,m,g-m,g-m),(g-m,m,m,g-m)):c.move_to(x+a[0]+g*.05,y+a[1]+g*.10);c.line_to(x+a[2]+g*.05,y+a[3]+g*.10);c.stroke()
    for k,a in enumerate(((m,m,g-m,g-m),(g-m,m,m,g-m))):
        v=1+(R.random()-.5)*.10-(0 if k else .10);c.set_line_width(lw);c.set_source_rgb(*[min(1,q*v) for q in col]);c.move_to(x+a[0],y+a[1]);c.line_to(x+a[2],y+a[3]);c.stroke()
        c.set_line_width(lw*.26);c.set_source_rgba(1,1,1,.26);c.move_to(x+a[0]+(0 if k else lw*.1),y+a[1]-lw*.14);c.line_to(x+a[2],y+a[3]-lw*.14);c.stroke()
def draw(rows,g,bg=None,pad=0,W=None,H=None,out='o.png'):
    n=max(map(len,rows));W=W or int((n+2*pad)*g);H=H or int((len(rows)+2*pad)*g);s=C.ImageSurface(C.FORMAT_ARGB32,W,H);c=C.Context(s)
    if bg:cloth(c,W,H,bg,g)
    ox=(W-n*g)/2;oy=(H-len(rows)*g)/2;R=random.Random(1)
    for j,r in enumerate(rows):
        for i,q in enumerate(r):
            if q in P:X(c,ox+i*g,oy+j*g,g,P[q],R)
    s.write_to_png(out);return W,H
def text(t,font,h,ch='w',thr=110):
    f=ImageFont.truetype(font,h*8);im=Image.new('L',(h*8*len(t)+200,h*22),0);ImageDraw.Draw(im).text((60,h*5),t,font=f,fill=255);im=im.crop(im.getbbox());w=round(im.width/8);H=round(im.height/8);a=np.array(im.resize((w,H),Image.BOX));return[''.join(ch if v>thr else ' ' for v in r) for r in a]
def over(rows,n,m,dy=0,dx=0):
    W=[[' ']*n for _ in range(m)];w=max(map(len,rows));y0=(m-len(rows))//2+dy;x0=(n-w)//2+dx
    for j,r in enumerate(rows):
        for i,q in enumerate(r):
            if q!=' ' and 0<=y0+j<m and 0<=x0+i<n:W[y0+j][x0+i]=q
    return W
def border(W,cols='pyt'):
    n=len(W[0]);m=len(W)
    for k in range(n):
        for(y,x)in((1,k),(m-2,k)):
            if 1<=k<n-1:W[y][x]='p' if (k%4 in(0,1)) else 'y'
    for k in range(m):
        for x in(1,n-2):
            if 1<=k<m-1:W[k][x]='p' if (k%4 in(0,1)) else 'y'
    return W
S=lambda W:[''.join(r) for r in W]
if __name__=='__main__':
    # wordmarks
    for n,h in(('mitr-thai-600',26),('chonburi-thai-400',28),('anuphan-thai-700',26)):
        r=text('เล้ง',f'f/{n}.ttf',h);print(n,len(r),len(r[0]));print('\n'.join(r)) if n.startswith('mitr') else 0;draw(r,16,out=f'p/word_{n[:4]}.png')
    # 1 the letter
    l=text('ล','f/mitr-thai-600.ttf',30);W=border(over(l,32,32));draw(S(W),32,IND,W=1024,H=1024,out='p/i_letter.png')
    # 2 bubble with a diamond
    n=32;W=[[' ']*n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            u,v=x-15.5,y-13.5
            if abs(u)<=12.5 and abs(v)<=9.5 and not(abs(u)>11 and abs(v)>8):W[y][x]='w'
            if 23<=y<=27 and 7<=x<=7+(28-y):W[y][x]='w'
            d=abs(u)+abs(v)
            if d<=8.1:W[y][x]='p'
            if d<=5.1:W[y][x]='y'
            if d<=2.1:W[y][x]='i'
            for cx in(-10.5,10.5):
                if abs(u-cx)+abs(v)<=1.6:W[y][x]='t'
    draw(S(W),32,IND,W=1024,H=1024,out='p/i_bubble.png')
    # 3 rooster
    ro="""
.........rr.r...............
........rrrrrr..............
........wwwwrr..........t...
.......wwkwww.........tttt..
......yywwwww........tt.ttt.
.....yyywwwyy.......ttt..tt.
......rwwyyyy......ttt.t.tt.
......rrwyyyyy.....tt.tt..t.
.......r.yyppyy...ttt.tt....
.........yppppyyyyttt.tt....
........yyppppppyyytt.t.....
........yppppppppppytt......
........yppptttttpppyt......
........yppptttttttppy......
........pppptttttttpp.......
.........ppppttttpppp.......
.........pppppppppppb.......
..........ppppppppbb........
...........bbbbbbb..........
............bb.bb...........
.............y..y...........
.............y..y...........
............yyyyyy..........
...........y..yy..y.........
""".strip('\n').replace('.',' ').split('\n')
    W=border(over(ro,34,34,0,0));draw(S(W),30,(.93,.86,.73),W=1024,H=1024,out='p/i_rooster.png')
    # 4 voice thread
    n=32;W=[[' ']*n for _ in range(n)];A=[1,2,1,3,5,2,4,8,5,10,6,9,4,7,3,5,2,3,1,2,1]
    for k,a in enumerate(A):
        x=5+k
        for d in range(-a,a+1):
            q=abs(d);W[16+d][x]='w' if q==0 else('w' if q>a*.62 else 'y' if q>a*.3 else 't')
    draw(S(W),32,(.80,.17,.31),W=1024,H=1024,out='p/i_wave.png')
    # strip used as a border in the UI
    n=60;r=[]
    for y in range(9):r.append(''.join(('p' if abs((x%12)-6)+abs(y-4)in(3,4) else 'y' if abs((x%12)-6)+abs(y-4)==2 else 't' if abs((x%12)-6)+abs(y-4)==0 else 'w' if (x%12==0 and y==4) else ' ') for x in range(n)))
    draw(r,12,out='p/band.png')
