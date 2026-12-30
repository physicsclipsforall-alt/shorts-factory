#!/usr/bin/env python3
"""Cinematic 3D chess stories. stills | render"""
import sys,os,json,base64,io,math,subprocess,threading,http.server,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import base
from base import W,H,F,SR,CWD
HERE=os.path.dirname(os.path.abspath(__file__)); THREE=os.environ.get('THREE','node_modules/three')
class Hd(http.server.SimpleHTTPRequestHandler):
    def translate_path(z,p):
        p=p.split('?')[0]; return THREE+p[6:] if p.startswith('/three/') else HERE+p
    def log_message(z,*a): pass
def browser(w):
    from playwright.sync_api import sync_playwright
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),Hd); threading.Thread(target=s.serve_forever,daemon=True).start()
    p=sync_playwright().start(); import glob
    ex=glob.glob('/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell'); b=p.chromium.launch(executable_path=ex[0] if ex else None,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=w,height=w*16//9)); g.on('console',lambda m:m.type=='error' and print('JS',m.text)); g.on('pageerror',lambda e:print('ERR',e)); g.goto(f'http://127.0.0.1:{s.server_port}/scene.html?w={w}'); g.wait_for_function('window.ready',timeout=60000); return p,b,g
from story import LINES,SHOTS,MUSIC,HIT,NAME
def timeline(B):
    S=[]
    for i,l in enumerate(SHOTS):
        a,b=B[i]; n=sum(q.get('share',1) for q in l); t=a
        for q in l: e=t+(b-a)*q.get('share',1)/n; S.append((t,e,q)); t=e
    return S
def state(q,t0,t1,t):
    u=max(0,min(1,(t-t0)/(t1-t0))); f={k:v for k,v in q.items() if k not in('share','ring','anim')}; f.update(u=u,t=t); f.setdefault('fov',[35,35]); f.setdefault('bq',['a7','a7',0]); f.setdefault('wq',['e4','e4',0])
    for k,(a,b,x,y) in q.get('anim',{}).items():           # value from x to y between fractions a..b
        v=max(0,min(1,(u-a)/(b-a))); v=v*v*(3-2*v); val=x+(y-x)*v
        if k in('bqm','wqm'): f[k[:2]]=[*q[k[:2]][:2],val,q[k[:2]][3] if len(q[k[:2]])>3 else 0]
        else: f[k]=val
    return f
COL=dict(p=(196,92,255),y=(255,222,40),c=(70,220,255),r=(255,60,60),g=(90,240,110))
class Cap:
    def __init__(z,B):
        import glob
        z.f=ImageFont.truetype(glob.glob('/usr/share/fonts/**/Montserrat[[]wght[]].ttf',recursive=True)[0],70); z.f.set_variation_by_axes([900]); z.C=[]
        for (a,b),(say,gap,caps) in zip(B,LINES):
            n=[len(c.split('|')[0])+4 for c in caps]; e=b-gap*.7; t=a
            for c,m in zip(caps,n): v=t+(e-a)*m/sum(n); z.C.append([t,v,z.make(c)]); t=v
            z.C[-1][1]=b
    def make(z,c):
        t,_,k=c.partition('|'); rows=t.split('/'); im=Image.new('RGBA',(W,240),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); d,s=ImageDraw.Draw(im),ImageDraw.Draw(sh)
        for i,r in enumerate(rows):
            y=120+(i-(len(rows)-1)/2)*80; parts=[]; on=False
            for w in r.split('*'): parts.append((w,on)); on=not on
            x=(W-sum(z.f.getlength(w) for w,_ in parts))/2
            for w,o in parts: c_=COL[k or 'y'] if o else (255,255,255); s.text((x,y),w,font=z.f,fill=(c_ if o else (0,0,0))+(255,),anchor='lm',stroke_width=7,stroke_fill=(0,0,0,255)); d.text((x,y),w,font=z.f,fill=c_+(255,),anchor='lm',stroke_width=2,stroke_fill=(0,0,0,150)); x+=z.f.getlength(w)
        return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)),im)
    def put(z,im,t):
        for a,b,c in z.C:
            if a<=t<b:
                u=(t-a)/.10; o=c
                if u<1: k=.86+.14*u; o=c.resize((int(W*k),int(240*k))).filter(ImageFilter.GaussianBlur(5*(1-u)))
                im.paste(o,((W-o.width)//2,930-o.height//2),o)
_v=None
def grade(im,i):
    global _v
    if _v is None: y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j]; _v=(1-.42*np.clip((x*x*.8+y*y*.75)-.35,0,1))[...,None].astype('f4')
    a=np.asarray(im,dtype='f4')*_v; r=np.random.default_rng(i); n=r.normal(0,4.5,(H//2,W//2)).astype('f4').repeat(2,0).repeat(2,1)[...,None]; return Image.fromarray((a+n).clip(0,255).astype('u1'))
def frame(g,S,cap,t,i,w):
    k=max(j for j,q in enumerate(S) if q[0]<=t+1e-6); a,b,q=S[k]; o=g.evaluate('f=>window.draw(f)',state(q,a,b,t)); im=Image.open(io.BytesIO(base64.b64decode(o['img'].split(',')[1]))).convert('RGB')
    if im.width!=W: im=im.resize((W,H),Image.LANCZOS)
    lt=t-a
    if lt<.12 and k: z=1+.16*(1-lt/.12); m=im.resize((int(W*z),int(H*z)),Image.BILINEAR); x,y=(m.width-W)//2,(m.height-H)//2; im=m.crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(7*(1-lt/.12)))
    if q.get('slam') is not None:
        v=t-(a+(b-a)*q['slam'])
        if 0<=v<.4: r=np.random.default_rng(i); dx,dy=r.uniform(-1,1,2)*34*(1-v/.4); im=im.transform((W,H),Image.AFFINE,(.95,0,27+dx,0,.95,48+dy),Image.BILINEAR)
    im=grade(im,i)
    if q.get('ring'):
        u=min(1,max(0,(lt-q['ring'])/.22))
        if u>0: d=ImageDraw.Draw(im); R=min(330,max(70,o['r']*W*1.15))*(1+.5*(1-u)); x,y=o['x']*W,o['y']*H; d.arc((x-R,y-R,x+R,y+R),-90,-90+360*u,fill=(235,20,25),width=12)
    cap.put(im,t); return im
def main(mode):
    d=f'{CWD}/work/{NAME}'; os.makedirs(d,exist_ok=True); s=dict(slug=NAME,speed=1.13,voice='am_michael',lines=[dict(say=a,gap=b) for a,b,_ in LINES],music=MUSIC,music_level=.075); B=base.voice(s,d); S=timeline(B); cap=Cap(B); L=B[-1][1]; w=int(os.environ.get('RW',720))
    import time; p,b,g=browser(w)
    if mode=='stills':
        n=len(S); o=Image.new('RGB',(270*8,480*math.ceil(n*2/8))); t0=time.time()
        for i in range(n*2): a,e,q=S[i//2]; o.paste(frame(g,S,cap,a+(e-a)*(.3 if i%2==0 else .88),i,w).resize((270,480),Image.LANCZOS),(270*(i%8),480*(i//8)))
        o.save(d+'/stills.png'); print(n,'shots',f'{L:.1f}s','sec/frame',(time.time()-t0)/(n*2)); b.close(); p.stop(); return
    A,Z=[int(x) for x in os.environ.get('PART','0/1').split('/')]; N=round(L*F); r=range(N*A//Z,N*(A+1)//Z); out=f'{d}/part{A}.mp4'
    q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in r: q.stdin.write(frame(g,S,cap,i/F,i,w).tobytes())
    q.stdin.close(); assert q.wait()==0; b.close(); p.stop(); print('part',A,'done')
def finish():
    d=f'{CWD}/work/{NAME}'; B=json.load(open(d+'/beats.json')); S=timeline(B)
    class M(base.Film):
        def __init__(z): z.s=dict(music=MUSIC,music_level=float(os.environ.get('ML','.075'))); z.d=d; z.B=B; z.L=B[-1][1]; z.hit=next(a+(b-a)*q['slam'] for a,b,q in S if q.get('slam') is not None and q.get('hit'))
    M().audio(d+'/mix.wav'); n=len([x for x in os.listdir(d) if x.startswith('part') and x.endswith('.mp4')]); open(d+'/l.txt','w').write(''.join(f"file 'part{i}.mp4'\n" for i in range(n))); o=f'{CWD}/out/{NAME}.mp4'
    base.sh('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',d+'/l.txt','-i',d+'/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),'-c:a','aac','-b:a','192k','-movflags','+faststart',o); print('MADE',o,B[-1][1]); print('HEARD:',base.hear(o))
if __name__=='__main__': finish() if sys.argv[1]=='finish' else main(sys.argv[1])
