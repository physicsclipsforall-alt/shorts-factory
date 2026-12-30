import sys,os,glob,json,math,io,base64,subprocess,time
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
R=os.environ.get('CLIPS','.'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))  # CLIPS = folder with face/opp/lux/close/mate .mp4
import types; st=types.ModuleType('story')
SET='Kg1,Pf2,Pg2,Ph2,Ra1,Qh6,Pf6,Pb2,Pa2,kg8,pf7,ph7,pg6,rd8,qd5,pa7,pb6'
st.NAME='chess-queen-bait-board'; st.MUSIC='heist'; st.HIT=None
st.LINES=[
("This old man was one move away from getting checkmated,",.05,['THIS *OLD MAN*|p','WAS *ONE MOVE*|y','AWAY FROM GETTING','*CHECKMATED*|r']),
("so he did something that made no sense.",.25,['SO HE DID','SOMETHING THAT','MADE *NO SENSE*|y']),
("He gave away his queen.",.2,['HE *GAVE AWAY*|r','HIS *QUEEN*|p']),
("The strongest piece on the board, for nothing.",.25,['THE *STRONGEST*|y','PIECE ON THE BOARD','FOR *NOTHING*|r']),
("His opponent had to take it. It was the only legal move.",.25,['HIS *OPPONENT*|c','*HAD* TO TAKE IT|r','IT WAS THE','*ONLY* LEGAL MOVE|y']),
("But look closely at the white king.",.2,['BUT *LOOK CLOSELY*|y','AT THE *WHITE KING*|p']),
("It's trapped behind its own pawns,",.1,["IT'S *TRAPPED*|r",'BEHIND ITS','OWN *PAWNS*|y']),
("with only one guard left.",.3,['WITH ONLY','*ONE GUARD* LEFT|c']),
("The rook takes the rook.",.3,['THE *ROOK*|p','TAKES THE *ROOK*|r']),
("Checkmate.",.7,['*CHECKMATE*|r']),
("The queen was never a mistake. It was bait.",.3,['THE *QUEEN*|p','WAS *NEVER*','A MISTAKE','IT WAS *BAIT*|r']),
("So be honest. Would you have seen it?",.45,['SO *BE HONEST*|c','WOULD YOU','HAVE *SEEN IT?*|y'])]
V=lambda src,a,b,c0,c1,**k:dict(src=src,a=a,b=b,c0=c0,c1=c1,**k)   # crop=(cx,cy,zoom)
Q1={'qd5':['d5','d1',1]}; T1={'qd5':['d5','d1',1],'Ra1':['a1','d1',1]}
st.SHOTS=[
[V('face',.3,1.6,(.5,.38,1.0),(.49,.37,1.15)),V('opp',8.6,9.8,(.68,.335,1.35),(.66,.335,1.5)),dict(share=1.15,cam=[[7.3,5.2,-1.7],[6.6,4.5,-1.9]],look=[[2.9,.5,-2.5],[2.9,.5,-2.5]],fov=[37,33],glow=1,gsq='g7',ring=.15)],
[V('opp',9.9,11.6,(.5,.37,1.0),(.5,.38,1.15)),V('face',11.75,12.8,(.5,.36,1.05),(.5,.35,1.2))],
[V('lux',5.0,6.7,(.55,.33,1.0),(.52,.32,1.15))],
[dict(share=1.4,cam=[[-3.9,2.0,6.6],[-2.9,1.7,6.9]],look=[[-.5,.75,2.9],[-.5,.8,3.0]],fov=[38,33],mv=Q1,glow=.8,gsq='d1'),V('close',2.6,3.7,(.5,.5,1.0),(.45,.47,1.12))],
[V('close',.25,1.35,(.55,.36,1.0),(.6,.36,1.12)),dict(share=1.2,cam=[[-4.6,2.6,7.4],[-3.4,2.1,7.2]],look=[[-1.7,.55,3.4],[-.8,.6,3.4]],fov=[40,36],mv={'qd5':['d5','d1',1],'Ra1':['a1','d1',0,.5]},go=('Ra1',.1,.6),out=('qd5',.5),move=(.1,.6)),V('opp',3.2,4.3,(.6,.335,1.3),(.62,.335,1.45))],
[V('mate',5.6,7.4,(.5,.42,1.0),(.52,.38,1.25))],
[dict(share=1,cam=[[5.6,3.4,8.2],[4.8,2.9,7.6]],look=[[2.5,.75,3.0],[2.5,.75,3.0]],fov=[36,32],hide=['qd5'],mv=T1,glow=1,gsq='g1',ring=.1),dict(share=.8,cam=[[2.5,2.4,-1.6],[2.5,2.0,-1.0]],look=[[2.5,.75,3.4],[2.5,.75,3.4]],fov=[38,35],hide=['qd5'],mv=T1,glow=1,gsq='g1')],
[dict(cam=[[1.3,2.3,7.6],[1.0,2.0,7.0]],look=[[-.5,.7,1.0],[-.5,.7,.8]],fov=[36,33],hide=['qd5'],mv=T1,glow=1,gsq='d1')],
[dict(share=1,cam=[[-2.7,1.6,-5.0],[-3.4,1.7,.4]],look=[[-.5,.6,-3.2],[-.9,.5,4.2]],fov=[42,40],hide=['qd5'],mv={**T1,'rd8':['d8','d1',0]},go=('rd8',.02,.85),out=('Ra1',.8),linear=1,move=(.02,.85)),V('mate',2.2,3.3,(.5,.36,1.05),(.52,.36,1.15),share=.9)],
[V('mate',10.85,12.2,(.5,.62,1.0),(.56,.68,1.12),slam=.45,hit=1)],
[V('face',12.0,13.2,(.5,.37,1.0),(.5,.37,1.2)),V('lux',6.5,8.0,(.5,.33,1.0),(.52,.3,1.2))],
[V('mate',15.0,16.3,(.6,.68,1.15),(.55,.66,1.0)),V('opp',12.1,13.3,(.66,.335,1.25),(.66,.335,1.45))]]
sys.modules['story']=st
import cinema as K; from base import W,H,F,CWD
from urllib.parse import quote
CH=850; CY=1070
def browser(w):
    o=K.functools; from playwright.sync_api import sync_playwright
    s=K.http.server.ThreadingHTTPServer(('127.0.0.1',0),K.Hd); K.threading.Thread(target=s.serve_forever,daemon=True).start(); p=sync_playwright().start()
    b=p.chromium.launch(executable_path=glob.glob('/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell')[0],args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=w,height=round(w*CH/1080))); g.on('pageerror',lambda e:print('ERR',e)); g.goto(f'http://127.0.0.1:{s.server_port}/scene.html?w={w}&h={round(w*CH/1080)}&set={quote(SET)}'); g.wait_for_function('window.ready',timeout=60000); return p,b,g
def prep():
    for c in ['face','opp','lux','close','mate']:
        d=f'{R}/f/{c}'
        if not os.path.isdir(d): os.makedirs(d); subprocess.run(['ffmpeg','-v','error','-i',f'{R}/{c}.mp4','-q:v','2',d+'/%04d.jpg'],check=True)
def foot(q,u):
    t=q['a']+(q['b']-q['a'])*u; n=len(os.listdir(f"{R}/f/{q['src']}")); im=Image.open(f"{R}/f/{q['src']}/{min(n,1+int(t*23.976)):04d}.jpg").convert('RGB'); w,h=im.size
    x,y,z=[a+(b-a)*u for a,b in zip(q['c0'],q['c1'])]; cw=w/z; ch=cw*CH/W; l=min(max(x*w-cw/2,0),w-cw); tp=min(max(y*h-ch/2,0),h-ch)
    im=im.resize((W,CH),Image.LANCZOS,box=(l,tp,l+cw,tp+ch)).filter(ImageFilter.UnsharpMask(2.2,70,2)); a=np.asarray(im,'f4')/255
    a=a*1.28; a=a/(1+np.maximum(a-.75,0)*.6); a=a+.10*(a-.4)*(a<1); return Image.fromarray((a.clip(0,1)*255).astype('u1'))
KEYS=('share','ring','src','go','out','anim','slam','hit','move')
def d3(g,q,u,t):
    f={k:v for k,v in q.items() if k not in KEYS}; f.update(u=u,t=t); f.setdefault('bq',['a7','a7',0]); f.setdefault('wq',['e4','e4',0]); f.setdefault('fov',[35,35])
    f['mv']={k:list(v) for k,v in q.get('mv',{}).items()}
    if 'go' in q: n,a,b=q['go']; v=max(0,min(1,(u-a)/(b-a))); f['mv'][n][2]=v*v*(3-2*v)
    f['hide']=list(q.get('hide',[]))
    if 'out' in q and u>=q['out'][1]: f['hide'].append(q['out'][0])
    o=g.evaluate('f=>window.draw(f)',f); im=Image.open(io.BytesIO(base64.b64decode(o['img'].split(',')[1]))).convert('RGB')
    if im.width!=W: im=im.resize((W,CH),Image.LANCZOS)
    a=np.asarray(im,'f4')*np.array([1.05,.98,.84],'f4'); return Image.fromarray(a.clip(0,255).astype('u1')),o

import chess,chess.svg,cairosvg
from PIL import ImageFont
SQ=107; BX,BY=(W-8*SQ)//2,150; SS=2
fnt=lambda n:(lambda f:(f.set_variation_by_axes([900]),f)[1])(ImageFont.truetype(glob.glob('/usr/share/fonts/**/Montserrat[[]wght[]].ttf',recursive=True)[0],n))
PC={p:Image.open(io.BytesIO(cairosvg.svg2png(chess.svg.piece(chess.Piece.from_symbol(p)).encode(),output_width=SQ+2,output_height=SQ+2))).convert('RGBA') for p in 'KQRPkqrp'}
xy=lambda q:(BX+(ord(q[0])-97)*SQ,BY+(8-int(q[1]))*SQ)
START={x[1:]:x[0] for x in SET.split(',')}
MOV=[('d5','d1'),('a1','d1'),('d8','d1')]
def after(n):
    p=dict(START)
    for a,b in MOV[:n]: p[b]=p.pop(a)
    return p
_f=fnt(20); F1=fnt(34); F2=fnt(46); _bg=None
def bg():
    global _bg
    if _bg is None:
        im=Image.new('RGB',(W,H),(16,12,10)); d=ImageDraw.Draw(im); d.rounded_rectangle((BX-10,BY-10,BX+8*SQ+9,BY+8*SQ+9),12,fill=(58,38,24))
        for f in range(8):
            for r_ in range(8):
                c=(238,216,180) if (f+r_)%2 else (150,98,62); x,y=BX+f*SQ,BY+(7-r_)*SQ; d.rectangle((x,y,x+SQ-1,y+SQ-1),fill=c)
                o=(150,98,62) if (f+r_)%2 else (238,216,180)
                if f==0: d.text((x+5,y+3),str(r_+1),font=_f,fill=o)
                if r_==0: d.text((x+SQ-7,y+SQ-3),'abcdefgh'[f],font=_f,fill=o,anchor='rs')
        for t,y,c in (('OLD MAN',BY-38,(20,18,18)),('OPPONENT',BY+8*SQ+36,(245,236,220))):
            d.ellipse((BX,y-14,BX+28,y+14),fill=c,outline=(200,180,150),width=3); d.text((BX+42,y),t,font=F1,fill=(236,226,210),anchor='lm')
        _bg=im
    return _bg.copy()
def arrow(ov,a,b,c):
    d=ImageDraw.Draw(ov); (x0,y0),(x1,y1)=[(x+SQ/2,y+SQ/2) for x,y in (xy(a),xy(b))]; L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; x0+=ux*30;y0+=uy*30; x1-=ux*12;y1-=uy*12; hx,hy=x1-ux*46,y1-uy*46; w=11
    d.polygon([(x0-uy*w,y0+ux*w),(hx-uy*w,hy+ux*w),(hx-uy*34,hy+ux*34),(x1,y1),(hx+uy*34,hy-ux*34),(hx+uy*w,hy-ux*w),(x0+uy*w,y0-ux*w)],fill=c)
RED,YEL,GRN=(235,40,40),(255,205,40),(60,200,120)
def board(t,E):
    """E: list of (start,dict(n=moves done, anim=(idx,dur), hl={sq:col}, arr=[(a,b,col)], tag=text, bad=sq))"""
    a,e=[x for x in E if x[0]<=t+1e-6][-1]; im=bg(); lt=t-a; ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov); pul=.5+.5*math.sin(t*9)
    p=after(e['n']); mv=None
    if e['n']: 
        for q in MOV[e['n']-1]: x,y=xy(q); d.rectangle((x,y,x+SQ-1,y+SQ-1),fill=(255,214,60,120))
    if 'anim' in e:
        v=min(1,lt/e['anim']); v=v*v*(3-2*v); A,B=MOV[e['n']-1]
        if v<1: pc=p.pop(B); prev=after(e['n']-1); (prev.get(B) and p.__setitem__(B,prev[B])); (x0,y0),(x1,y1)=xy(A),xy(B); mv=(pc,x0+(x1-x0)*v,y0+(y1-y0)*v)
    for q,c in e.get('hl',{}).items(): x,y=xy(q); d.rectangle((x,y,x+SQ-1,y+SQ-1),fill=c+(int(130+90*pul),))
    im.paste(ov,(0,0),ov)
    for q,c in p.items(): x,y=xy(q); im.paste(PC[c],(x-1,y-1),PC[c])
    if mv: c,x,y=mv; g=PC[c].resize((int(SQ*1.16),)*2,Image.LANCZOS); im.paste(g,(int(x-SQ*.08),int(y-SQ*.12)),g)
    ov=Image.new('RGBA',(W,H),(0,0,0,0))
    for A,B,c in e.get('arr',[]): arrow(ov,A,B,c+(215,))
    im.paste(ov,(0,0),ov); d=ImageDraw.Draw(im)
    if e.get('badge') and lt>e.get('anim',0): q,tx,c=e['badge']; x,y=xy(q); u=min(1,(lt-e.get('anim',0))/.15); R_=30*(1.5-.5*u); cx,cy=x+SQ-12,y+14; d.ellipse((cx-R_,cy-R_,cx+R_,cy+R_),fill=c,outline=(255,255,255),width=4); d.text((cx,cy-1),tx,font=F1,fill=(255,255,255),anchor='mm')
    if e.get('tag'): tx,c=e['tag']; w=F1.getlength(tx); x=BX+8*SQ; y=BY-38 if e.get('top',1) else BY+8*SQ+36; d.rounded_rectangle((x-w-36,y-26,x,y+26),26,fill=c); d.text((x-w/2-18,y),tx,font=F1,fill=(255,255,255) if c!=YEL else (30,20,0),anchor='mm')
    return im
def events(B,S):
    m=[(a+(b-a)*q['move'][0],(b-a)*(q['move'][1]-q['move'][0])) for a,b,q in S if 'move' in q]; hit=next(a+(b-a)*q['slam'] for a,b,q in S if q.get('hit')); TEAL=(30,170,165)
    r0,r1=B[10]; step=(r1-r0)/4
    P={'f2':YEL,'g2':YEL,'h2':YEL}
    E=[(0,dict(n=0,hl={'g7':RED},arr=[('h6','g7',RED)],tag=('1 MOVE FROM MATE',RED),top=0)),
     (B[1][0],dict(n=0,tag=('BLACK TO MOVE',(90,70,55)))),
     (B[2][0]+.45,dict(n=1,anim=.45,badge=('d1','?',(225,60,50)),tag=('QUEEN TO D1',(150,70,210)))),
     (m[0][0],dict(n=2,anim=m[0][1],tag=('ROOK TAKES QUEEN',(60,130,190)),top=0)),
     (B[5][0],dict(n=2,hl={'g1':RED})),
     (B[6][0],dict(n=2,hl={'g1':RED,**P},tag=('NO WAY OUT',RED),top=0)),
     (B[7][0],dict(n=2,hl={'d1':GRN},arr=[('d8','d1',RED)],tag=('ONLY ONE GUARD',(40,150,90)),top=0)),
     (m[1][0],dict(n=3,anim=m[1][1],tag=('ROOK TAKES ROOK',(150,70,210)))),
     (B[9][0],dict(n=3,hl={'g1':RED},arr=[('d1','g1',RED)],badge=('g1','#',(225,40,40)),tag=('CHECKMATE',RED))),
     (r0,dict(n=0,tag=('REPLAY',(90,70,55)))),(r0+step*.8,dict(n=1,anim=.3,badge=('d1','!!',TEAL),tag=('1. THE BAIT',TEAL))),(r0+step*1.9,dict(n=2,anim=.3,tag=('2. FORCED',(60,130,190)),top=0)),(r0+step*3,dict(n=3,anim=.3,hl={'g1':RED},tag=('3. CHECKMATE',RED))),
     (B[11][0]+.35,dict(n=0,tag=('BLACK TO MOVE',(90,70,55))))]
    assert all(E[i][0]<E[i+1][0] for i in range(len(E)-1)),[round(x[0],2) for x in E]; return E
_v2=None
def clip(g,S,t,i):
    global _v2
    k=max(j for j,q in enumerate(S) if q[0]<=t+1e-6); a,b,q=S[k]; u=min(1,(t-a)/(b-a)); lt=t-a; o=None
    im=foot(q,u) if 'src' in q else None
    if im is None: im,o=d3(g,q,u,t)
    if lt<.12 and k: z=1+.16*(1-lt/.12); m=im.resize((int(W*z),int(CH*z)),Image.BILINEAR); x,y=(m.width-W)//2,(m.height-CH)//2; im=m.crop((x,y,x+W,y+CH)).filter(ImageFilter.GaussianBlur(7*(1-lt/.12)))
    if q.get('hit'):
        v=t-(a+(b-a)*q['slam'])
        if 0<=v<.4: r=np.random.default_rng(i); dx,dy=r.uniform(-1,1,2)*22*(1-v/.4); im=im.transform((W,CH),Image.AFFINE,(.95,0,27+dx,0,.95,21+dy),Image.BILINEAR)
    if q.get('ring') and o:
        v=min(1,max(0,(lt-q['ring'])/.22))
        if v>0: d=ImageDraw.Draw(im); r=min(230,max(80,o['r']*W*1.15))*(1+.5*(1-v)); x,y=o['x']*W,o['y']*CH; d.arc((x-r,y-r,x+r,y+r),-90,-90+360*v,fill=(235,20,25),width=10)
    if _v2 is None: y,x=np.mgrid[-1:1:CH*1j,-1:1:W*1j]; _v2=(1-.35*np.clip((x*x*.7+y*y*.6)-.35,0,1))[...,None].astype('f4')
    n=np.random.default_rng(i).normal(0,3.5,(CH//2,W//2)).astype('f4').repeat(2,0).repeat(2,1)[...,None]
    return Image.fromarray((np.asarray(im,'f4')*_v2+n).clip(0,255).astype('u1'))
EV=None
def frame(g,S,cap,t,i):
    global EV
    if EV is None: EV=events([(cap.B[j][0],cap.B[j][1]) for j in range(len(cap.B))],S)
    im=board(t,EV); im.paste(clip(g,S,t,i),(0,CY))
    for A,B,c in cap.C:
        if A<=t<B:
            v=(t-A)/.10; c2=c
            if v<1: z=.86+.14*v; c2=c.resize((int(W*z),int(240*z)))
            im.paste(c2,((W-c2.width)//2,1150-c2.height//2),c2)
    return im
if __name__=='__main__':
    m=sys.argv[1]; d=f'{CWD}/work/{st.NAME}'; os.makedirs(d,exist_ok=True); os.chdir(CWD)
    if m=='finish': K.finish(); sys.exit()
    s=dict(slug=st.NAME,speed=1.13,voice='am_michael',lines=[dict(say=a,gap=b) for a,b,_ in st.LINES],music=st.MUSIC,music_level=.075)
    if m=='stills' or not os.path.exists(d+'/beats.json'): B=K.base.voice(s,d)
    B=json.load(open(d+'/beats.json')); S=K.timeline(B); cap=K.Cap(B); cap.B=B; L=B[-1][1]; prep(); p,b,g=browser(720 if m=='stills' else 1080)
    if m=='stills':
        n=len(S); o=Image.new('RGB',(2400,427*math.ceil(n*2/10)))
        for i in range(n*2): a,e,q=S[i//2]; o.paste(frame(g,S,cap,a+(e-a)*(.3 if i%2==0 else .9),i).resize((240,427),Image.LANCZOS),(240*(i%10),427*(i//10)))
        o.save(d+'/stills.png'); print(n,'shots',L)
    else:
        A,Z=map(int,sys.argv[2].split('/')); N=round(L*F); q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-b:v','11M','-maxrate','15M','-bufsize','22M','-preset','veryfast','-pix_fmt','yuv420p',f'{d}/part{A}.mp4'],stdin=subprocess.PIPE)
        for i in range(N*A//Z,N*(A+1)//Z): q.stdin.write(frame(g,S,cap,i/F,i).tobytes())
        q.stdin.close(); assert q.wait()==0; print('done',A)
    b.close(); p.stop()
