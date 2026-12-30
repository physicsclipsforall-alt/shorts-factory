import sys,os,glob,json,math,io,base64,subprocess,time
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
R=os.environ.get('CLIPS','.'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))  # CLIPS = folder with face/opp/lux/close/mate .mp4
import types; st=types.ModuleType('story')
SET='Kg1,Pf2,Pg2,Ph2,Ra1,Qh6,Pf6,Pb2,Pa2,kg8,pf7,ph7,pg6,rd8,qd5,pa7,pb6'
st.NAME='chess-queen-bait'; st.MUSIC='heist'; st.HIT=None
st.LINES=[
("This old man was one move away from getting checkmated,",.05,['THIS *OLD MAN*|p','WAS *ONE MOVE*|y','AWAY FROM GETTING','*CHECKMATED*|r']),
("so he did something that made no sense.",.25,['SO HE DID','SOMETHING THAT','MADE *NO SENSE*|y']),
("He gave away his queen.",.2,['HE *GAVE AWAY*|r','HIS *QUEEN*|p']),
("The strongest piece on the board, for nothing.",.25,['THE *STRONGEST*|y','PIECE ON THE BOARD','FOR *NOTHING*|r']),
("His opponent had to take it. It was the only legal move.",.25,['HIS *OPPONENT*|c','*HAD* TO TAKE IT|r','IT WAS THE','*ONLY* LEGAL MOVE|y']),
("But look closely at the white king.",.2,['BUT *LOOK CLOSELY*|y','AT THE *WHITE KING*|p']),
("It's trapped behind its own pawns,",.1,["IT'S *TRAPPED*|r",'BEHIND ITS','OWN *PAWNS*|y']),
("with only one guard left.",.3,['WITH ONLY','*ONE GUARD* LEFT|c']),
("Rook takes rook.",.3,['*ROOK*|p','TAKES *ROOK*|r']),
("Checkmate.",.7,['*CHECKMATE*|r']),
("The queen was never a mistake. It was bait.",.3,['THE *QUEEN*|p','WAS *NEVER*','A MISTAKE','IT WAS *BAIT*|r']),
("So be honest. Would you have seen it?",.45,['SO *BE HONEST*|c','WOULD YOU','HAVE *SEEN IT?*|y'])]
V=lambda src,a,b,c0,c1,**k:dict(src=src,a=a,b=b,c0=c0,c1=c1,**k)   # crop=(cx,cy,zoom)
Q1={'qd5':['d5','d1',1]}; T1={'qd5':['d5','d1',1],'Ra1':['a1','d1',1]}
st.SHOTS=[
[V('face',.3,1.6,(.5,.5,1.0),(.48,.42,1.18)),V('opp',8.6,9.8,(.68,.36,1.75),(.66,.36,1.9)),dict(share=1.15,cam=[[7.3,5.2,-1.7],[6.6,4.5,-1.9]],look=[[2.9,.45,-2.5],[2.9,.45,-2.5]],fov=[37,33],glow=1,gsq='g7',ring=.15)],
[V('opp',9.9,11.6,(.5,.42,1.05),(.5,.42,1.22)),V('face',11.75,12.8,(.5,.46,1.12),(.5,.44,1.32))],
[V('lux',5.0,6.7,(.55,.35,1.0),(.52,.3,1.2))],
[dict(share=1.4,cam=[[-3.6,2.3,4.8],[-3.4,1.9,6.6]],look=[[-.5,.75,-.5],[-.1,.55,2.9]],fov=[40,38],mv={'qd5':['d5','d1',0]},go=('qd5',0,.6),slam=.6),V('close',2.6,3.7,(.5,.5,1.0),(.45,.45,1.12))],
[V('close',.25,1.35,(.55,.42,1.0),(.6,.4,1.15)),dict(share=1.1,cam=[[-4.6,2.6,7.4],[-3.4,2.1,7.2]],look=[[-1.7,.35,3.4],[-.6,.5,3.4]],fov=[40,36],mv={'qd5':['d5','d1',1],'Ra1':['a1','d1',0,.5]},go=('Ra1',.1,.7),out=('qd5',.55)),V('opp',3.2,4.3,(.6,.36,1.6),(.62,.35,1.8))],
[V('mate',5.6,7.4,(.5,.45,1.0),(.52,.4,1.35))],
[dict(share=1,cam=[[5.6,3.4,8.2],[4.8,2.9,7.6]],look=[[2.5,.45,3.0],[2.5,.45,3.0]],fov=[34,31],hide=['qd5'],mv=T1,glow=1,gsq='g1',ring=.1),dict(share=.8,cam=[[2.5,2.0,-.8],[2.5,1.6,-.2]],look=[[2.5,.6,3.4],[2.5,.6,3.4]],fov=[42,38],hide=['qd5'],mv=T1,glow=1,gsq='g1')],
[dict(cam=[[1.3,2.3,7.6],[1.0,2.0,7.0]],look=[[-.6,.6,1.0],[-.6,.6,.8]],fov=[36,33],hide=['qd5'],mv=T1,glow=1,gsq='d1')],
[dict(share=.9,cam=[[-2.7,1.6,-5.0],[-3.4,1.7,.4]],look=[[-.5,.6,-3.2],[-.9,.5,4.2]],fov=[42,40],hide=['qd5'],mv={**T1,'rd8':['d8','d1',0]},go=('rd8',.02,.85),out=('Ra1',.8),linear=1),V('mate',2.2,3.3,(.5,.4,1.15),(.52,.38,1.25),share=1)],
[V('mate',10.85,12.2,(.5,.6,1.0),(.6,.68,1.25),slam=.45,hit=1)],
[V('face',12.0,13.2,(.5,.42,1.15),(.5,.38,1.4)),V('lux',6.5,8.0,(.5,.33,1.1),(.52,.27,1.4))],
[V('mate',15.0,16.3,(.6,.65,1.25),(.55,.62,1.05)),V('opp',12.1,13.3,(.66,.36,1.55),(.66,.35,1.85))]]
sys.modules['story']=st
import cinema as K; from base import W,H,F,CWD
from urllib.parse import quote
src=open(K.__file__).read()
def browser(w):
    o=K.functools; from playwright.sync_api import sync_playwright
    s=K.http.server.ThreadingHTTPServer(('127.0.0.1',0),K.Hd); K.threading.Thread(target=s.serve_forever,daemon=True).start(); p=sync_playwright().start()
    b=p.chromium.launch(executable_path=glob.glob('/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell')[0],args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=w,height=w*16//9)); g.on('pageerror',lambda e:print('ERR',e)); g.goto(f'http://127.0.0.1:{s.server_port}/scene.html?w={w}&set={quote(SET)}'); g.wait_for_function('window.ready',timeout=60000); return p,b,g
def prep():
    for c in ['face','opp','lux','close','mate']:
        d=f'{R}/f/{c}'
        if not os.path.isdir(d): os.makedirs(d); subprocess.run(['ffmpeg','-v','error','-i',f'{R}/{c}.mp4','-q:v','2',d+'/%04d.jpg'],check=True)
def foot(q,u):
    t=q['a']+(q['b']-q['a'])*u; n=len(os.listdir(f"{R}/f/{q['src']}")); im=Image.open(f"{R}/f/{q['src']}/{min(n,1+int(t*23.976)):04d}.jpg").convert('RGB'); w,h=im.size
    x,y,z=[a+(b-a)*u for a,b in zip(q['c0'],q['c1'])]; cw,ch=w/z,h/z; l=min(max(x*w-cw/2,0),w-cw); tp=min(max(y*h-ch/2,0),h-ch)
    im=im.resize((W,H),Image.LANCZOS,box=(l,tp,l+cw,tp+ch)).filter(ImageFilter.UnsharpMask(2.2,70,2)); a=np.asarray(im,'f4')/255
    a=a*1.28; a=a/(1+np.maximum(a-.75,0)*.6); a=a+.10*(a-.4)*(a<1); return Image.fromarray((a.clip(0,1)*255).astype('u1'))
KEYS=('share','ring','src','go','out','anim','slam','hit')
def d3(g,q,u,t):
    f={k:v for k,v in q.items() if k not in KEYS}; f.update(u=u,t=t); f.setdefault('bq',['a7','a7',0]); f.setdefault('wq',['e4','e4',0]); f.setdefault('fov',[35,35])
    f['mv']={k:list(v) for k,v in q.get('mv',{}).items()}
    if 'go' in q: n,a,b=q['go']; v=max(0,min(1,(u-a)/(b-a))); f['mv'][n][2]=v*v*(3-2*v)
    f['hide']=list(q.get('hide',[]))
    if 'out' in q and u>=q['out'][1]: f['hide'].append(q['out'][0])
    o=g.evaluate('f=>window.draw(f)',f); im=Image.open(io.BytesIO(base64.b64decode(o['img'].split(',')[1]))).convert('RGB')
    if im.width!=W: im=im.resize((W,H),Image.LANCZOS)
    a=np.asarray(im,'f4')*np.array([1.05,.98,.84],'f4'); return Image.fromarray(a.clip(0,255).astype('u1')),o
def frame(g,S,cap,t,i):
    k=max(j for j,q in enumerate(S) if q[0]<=t+1e-6); a,b,q=S[k]; u=min(1,(t-a)/(b-a)); lt=t-a; o=None
    im=foot(q,u) if 'src' in q else None
    if im is None: im,o=d3(g,q,u,t)
    if lt<.12 and k: z=1+.16*(1-lt/.12); m=im.resize((int(W*z),int(H*z)),Image.BILINEAR); x,y=(m.width-W)//2,(m.height-H)//2; im=m.crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(7*(1-lt/.12)))
    if q.get('hit'):
        v=t-(a+(b-a)*q['slam'])
        if 0<=v<.4: r=np.random.default_rng(i); dx,dy=r.uniform(-1,1,2)*30*(1-v/.4); im=im.transform((W,H),Image.AFFINE,(.95,0,27+dx,0,.95,48+dy),Image.BILINEAR)
    im=K.grade(im,i)
    if q.get('ring') and o:
        v=min(1,max(0,(lt-q['ring'])/.22))
        if v>0: d=ImageDraw.Draw(im); r=min(330,max(90,o['r']*W*1.15))*(1+.5*(1-v)); x,y=o['x']*W,o['y']*H; d.arc((x-r,y-r,x+r,y+r),-90,-90+360*v,fill=(235,20,25),width=12)
    for A,B,c in cap.C:
        if A<=t<B:
            v=(t-A)/.10; c2=c
            if v<1: z=.86+.14*v; c2=c.resize((int(W*z),int(240*z)))
            im.paste(c2,((W-c2.width)//2,1390-c2.height//2),c2)
    return im
if __name__=='__main__':
    m=sys.argv[1]; d=f'{CWD}/work/{st.NAME}'; os.makedirs(d,exist_ok=True); os.chdir(CWD)
    if m=='finish': K.finish(); sys.exit()
    s=dict(slug=st.NAME,speed=1.13,voice='am_michael',lines=[dict(say=a,gap=b) for a,b,_ in st.LINES],music=st.MUSIC,music_level=.075)
    if m=='stills' or not os.path.exists(d+'/beats.json'): B=K.base.voice(s,d)
    B=json.load(open(d+'/beats.json')); S=K.timeline(B); cap=K.Cap(B); L=B[-1][1]; prep(); p,b,g=browser(720 if m=='stills' else 1080)
    if m=='stills':
        n=len(S); o=Image.new('RGB',(2400,427*math.ceil(n*2/10)))
        for i in range(n*2): a,e,q=S[i//2]; o.paste(frame(g,S,cap,a+(e-a)*(.3 if i%2==0 else .9),i).resize((240,427),Image.LANCZOS),(240*(i%10),427*(i//10)))
        o.save(d+'/stills.png'); print(n,'shots',L)
    else:
        A,Z=map(int,sys.argv[2].split('/')); N=round(L*F); q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-b:v','11M','-maxrate','15M','-bufsize','22M','-preset','veryfast','-pix_fmt','yuv420p',f'{d}/part{A}.mp4'],stdin=subprocess.PIPE)
        for i in range(N*A//Z,N*(A+1)//Z): q.stdin.write(frame(g,S,cap,i/F,i).tobytes())
        q.stdin.close(); assert q.wait()==0; print('done',A)
    b.close(); p.stop()
