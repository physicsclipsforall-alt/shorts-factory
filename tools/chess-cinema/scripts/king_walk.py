"""Edward Lasker v George Thomas, London 1912. Board and 3D shots read the same move list, so they cannot drift apart. stills | render A/Z | finish"""
import sys,os,glob,json,math,io,base64,subprocess,time
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
R=os.environ.get('CLIPS','.'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))  # CLIPS = folder with the Mixkit clips, named <id>.mp4
import types; st=types.ModuleType('story')
SET='ra8,nb8,rf8,kg8,pa7,bb7,pc7,pd7,qe7,pg7,ph7,pb6,pe6,bf6,Ne5,Qh5,Pd4,Ne4,Bd3,Pa2,Pb2,Pc2,Pf2,Pg2,Ph2,Ra1,Ke1,Rh1'
st.NAME='chess-king-walk'; st.MUSIC='dark-beat'; st.HIT=None
FEN='rn3rk1/pbppq1pp/1p2pb2/4N2Q/3PN3/3B4/PPP2PPP/R3K2R w KQ - 6 11'
SAN='Qxh7+ Kxh7 Nxf6+ Kh6 Neg4+ Kg5 h4+ Kf4 g3+ Kf3 Be2+ Kg2 Rh2+ Kg1 Kd2#'.split()   # Edward Lasker v George Thomas, London 1912
st.LINES=[
("In nineteen twelve, this king went on the worst walk in chess.",.12,['IN *1912*|y','THIS *KING*|r','WENT ON THE','*WORST WALK*|r','IN CHESS']),
("White gives away his queen. The king has to take it.",.12,['WHITE *GIVES AWAY*|r','HIS *QUEEN*|p','THE KING','*HAS* TO TAKE IT|y']),
("Now it's check from two pieces at once.",.15,["NOW IT'S *CHECK*|r",'FROM *TWO PIECES*|y','AT ONCE']),
("Check. Check. Check. Each time, he has one legal move.",.15,['*CHECK*|r','*CHECK*|y','*CHECK*|r','EACH TIME','HE HAS *ONE*|y','*LEGAL MOVE*|y']),
("The bishop. The rook. Now he's on the wrong side of the board.",.25,['THE *BISHOP*|c','THE *ROOK*|c',"NOW HE'S ON",'THE *WRONG SIDE*|r','OF THE BOARD']),
("So how does white finish it? He moves his own king.",.15,['SO HOW DOES','WHITE *FINISH IT?*|y','HE MOVES','HIS *OWN KING*|p']),
("Checkmate.",.6,['*CHECKMATE*|r']),
("Eight moves. No escape.",.2,['*EIGHT* MOVES|y','*NO ESCAPE*|r']),
("But there was a second checkmate here. Can you find it?",.5,['BUT THERE WAS','A *SECOND*|y','*CHECKMATE* HERE|r','*CAN YOU*|c','*FIND IT?*|c'])]
V=lambda src,a,b,c0,c1,**k:dict(src=src,a=a,b=b,c0=c0,c1=c1,**k)   # crop=(cx,cy,zoom)
def pos(q): return 'abcdefgh'.index(q[0])-3.5,3.5-(int(q[1])-1)
def T(q,dx,y,dz,q2=None,dx2=None,y2=None,dz2=None,fov=(36,32),**k):   # 3D shot aimed at square q (ending on q2); the pieces follow the board by themselves
    a,b=pos(q),pos(q2 or q); dx2=dx if dx2 is None else dx2; y2=y*.9 if y2 is None else y2; dz2=dz if dz2 is None else dz2
    return dict(cam=[[a[0]+dx,y,a[1]+dz],[b[0]+dx2,y2,b[1]+dz2]],look=[[a[0],.6,a[1]],[b[0],.6,b[1]]],fov=list(fov),**k)
st.SHOTS=[
[V('5339',.9,2.3,(.5,.5,1.45),(.52,.5,1.6)),T('g8',3.2,2.6,-4.6,dx2=2.2,ring=.1),V('49733',.0,1.2,(.5,.4,1.0),(.5,.42,1.2))],
[T('h6',5.0,3.0,3.4,'h7',share=1.2),V('5339',5.6,6.8,(.55,.5,1.5),(.55,.5,1.7),share=.9),T('h7',3.6,3.2,-4.4,dx2=3.0,share=1.1)],
[T('g6',4.6,3.4,3.8,share=1),T('h6',4.4,2.8,2.6,dx2=3.6,ring=.1,share=1)],
[T('g5',4.6,3.4,3.6,share=1),V('100108',2.0,3.2,(.72,.5,1.5),(.7,.52,1.7),share=.8),T('g5',4.8,3.6,-3.6,'f4',share=1),T('f4',4.6,3.6,3.8,'f3',share=1)],
[T('f3',-4.6,3.6,3.4,'f2',share=1),T('g2',4.6,3.4,3.0,share=.9),T('g1',4.4,2.8,3.6,dx2=3.2,ring=.1,share=1)],
[V('49735',.2,1.5,(.5,.42,1.0),(.5,.42,1.2),share=1),V('5338',2.2,3.3,(.45,.5,1.45),(.48,.5,1.65),share=.8),T('e1',-3.6,3.0,4.4,'d2',share=1.3)],
[dict(T('f1',2.0,4.6,6.0,'g1',1.2,2.6,4.2),slam=.10,hit=1)],
[T('g7',6.6,7.0,2.0,'f4',6.0,6.4,2.4,share=1),T('f4',6.0,6.4,2.4,'g1',4.8,5.0,3.4,share=1)],
[V('49721',.3,1.5,(.5,.5,1.45),(.55,.5,1.6)),T('e1',-4.4,3.6,4.2,'f1',-2.5,3.2,4.6),T('g1',3.4,2.6,3.8,dx2=2.6)]]
sys.modules['story']=st
import cinema as K; from base import W,H,F,CWD
from urllib.parse import quote
CH=850; CY=1070
def browser(w):
    o=K.functools; from playwright.sync_api import sync_playwright
    s=K.http.server.ThreadingHTTPServer(('127.0.0.1',0),K.Hd); K.threading.Thread(target=s.serve_forever,daemon=True).start(); p=sync_playwright().start()
    b=p.chromium.launch(executable_path=next(f for f in glob.glob('/opt/pw-browsers/chromium_headless_shell*/*/*') if os.path.basename(f) in('chrome-headless-shell','headless_shell')),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport=dict(width=w,height=round(w*CH/1080))); g.on('pageerror',lambda e:print('ERR',e)); g.goto(f'http://127.0.0.1:{s.server_port}/scene.html?w={w}&h={round(w*CH/1080)}&set={quote(SET)}'); g.wait_for_function('window.ready',timeout=60000); return p,b,g
def prep():
    for c in sorted({q['src'] for l in st.SHOTS for q in l if 'src' in q}):
        d=f'{R}/f/{c}'
        if not os.path.isdir(d): os.makedirs(d); subprocess.run(['ffmpeg','-v','error','-i',f'{R}/{c}.mp4','-q:v','2',d+'/%04d.jpg'],check=True)
def foot(q,u):
    t=q['a']+(q['b']-q['a'])*u; n=len(os.listdir(f"{R}/f/{q['src']}")); im=Image.open(f"{R}/f/{q['src']}/{min(n,1+int(t*23.976)):04d}.jpg").convert('RGB'); w,h=im.size
    x,y,z=[a+(b-a)*u for a,b in zip(q['c0'],q['c1'])]; cw=min(w/z,h*W/CH); ch=cw*CH/W; l=min(max(x*w-cw/2,0),w-cw); tp=min(max(y*h-ch/2,0),h-ch)
    im=im.resize((W,CH),Image.LANCZOS,box=(l,tp,l+cw,tp+ch)).filter(ImageFilter.UnsharpMask(2.2,70,2)); a=np.asarray(im,'f4')/255
    a=a*1.28; a=a/(1+np.maximum(a-.75,0)*.6); a=a+.10*(a-.4)*(a<1); return Image.fromarray((a.clip(0,1)*255).astype('u1'))
KEYS=('share','ring','src','go','out','anim','slam','hit','move')
def d3(g,q,u,t):
    f={k:v for k,v in q.items() if k not in KEYS}; f.update(u=u,t=t,bq=['a7','a7',0],wq=['e4','e4',0]); n,v=ply(t); f['mv'],f['hide']=men3d(n,v)
    k=KING[n] if v>=1 or n%2 else KING[n-1]; f['gsq']=k; f['glow']=1 if (n%2 and v>=1) or n>=15 else .0
    o=g.evaluate('f=>window.draw(f)',f); im=Image.open(io.BytesIO(base64.b64decode(o['img'].split(',')[1]))).convert('RGB')
    if im.width!=W: im=im.resize((W,CH),Image.LANCZOS)
    a=np.asarray(im,'f4')*np.array([1.25,1.18,1.02],'f4'); return Image.fromarray(a.clip(0,255).astype('u1')),o

import chess,chess.svg,cairosvg
from PIL import ImageFont
SQ=107; BX,BY=(W-8*SQ)//2,150; SS=2
fnt=lambda n:(lambda f:(f.set_variation_by_axes([900]),f)[1])(ImageFont.truetype(glob.glob('/usr/share/fonts/**/Montserrat[[]wght[]].ttf',recursive=True)[0],n))
PC={p:Image.open(io.BytesIO(cairosvg.svg2png(chess.svg.piece(chess.Piece.from_symbol(p)).encode(),output_width=SQ+2,output_height=SQ+2))).convert('RGBA') for p in 'KQRBNPkqrbnp'}
xy=lambda q:(BX+(ord(q[0])-97)*SQ,BY+(8-int(q[1]))*SQ)
START={x[1:]:x[0] for x in SET.split(',')}
_b=chess.Board(FEN); assert {chess.square_name(k):v.symbol() for k,v in _b.piece_map().items()}==START; MOV=[]; KING=['g8']; ONLY=[]
for _m in SAN:
    ONLY.append(_b.legal_moves.count()); _x=_b.parse_san(_m); MOV.append((chess.square_name(_x.from_square),chess.square_name(_x.to_square))); _b.push(_x); KING.append(chess.square_name(_b.king(False)))
assert _b.is_checkmate() and all(ONLY[i]==1 for i in(1,5,7,9,11,13)),ONLY
_c=chess.Board(FEN); [_c.push_san(m) for m in SAN[:-1]]; _c.push_san('O-O-O'); assert _c.is_checkmate()
def after(n):
    p=dict(START)
    for a,b in MOV[:n]: p[b]=p.pop(a)
    return p
def men3d(n,v):
    at={q:c+q for q,c in START.items()}; where={x:x[1:] for x in at.values()}; hide=[]; out={}
    for i,(a,b) in enumerate(MOV[:n]):
        m=at.pop(a)
        if b in at and (i<n-1 or v>.75): hide.append(at[b])
        at[b]=m; where[m]=b
        out[m]=[a,b,v if i==n-1 else 1,.45 if m[0] in 'Nn' and i==n-1 else .12 if i==n-1 else 0]
    return out,hide
def ply(t):
    a,e=[x for x in EV if x[0]<=t+1e-6][-1]; d=e.get('anim',0); v=min(1,(t-a)/d) if d else 1; return e['n'],v*v*(3-2*v)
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
        for t,y,c in (('THOMAS',BY-38,(20,18,18)),('LASKER',BY+8*SQ+36,(245,236,220))):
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
    if e.get('path'):                                   # the king's walk, drawn step by step
        d=ImageDraw.Draw(ov); K_=[KING[0]]+[KING[i] for i in range(2,15,2)]; u=min(1,lt/e['path'])*(len(K_)-1); P=[(x+SQ/2,y+SQ/2) for x,y in map(xy,K_)]; m=int(u); L=P[:m+1]
        if m<len(P)-1: L=L+[(P[m][0]+(P[m+1][0]-P[m][0])*(u-m),P[m][1]+(P[m+1][1]-P[m][1])*(u-m))]
        if len(L)>1: d.line(L,fill=RED+(235,),width=16,joint='curve')
        for x,y in L[1:]: d.ellipse((x-15,y-15,x+15,y+15),fill=RED+(255,))
    im.paste(ov,(0,0),ov); d=ImageDraw.Draw(im)
    if e.get('badge') and lt>e.get('anim',0): q,tx,c=e['badge']; x,y=xy(q); u=min(1,(lt-e.get('anim',0))/.15); R_=30*(1.5-.5*u); cx,cy=x+SQ-12,y+14; d.ellipse((cx-R_,cy-R_,cx+R_,cy+R_),fill=c,outline=(255,255,255),width=4); d.text((cx,cy-1),tx,font=F1,fill=(255,255,255),anchor='mm')
    if e.get('tag'): tx,c=e['tag']; w=F1.getlength(tx); x=BX+8*SQ; y=BY-38 if e.get('top',1) else BY+8*SQ+36; d.rounded_rectangle((x-w-36,y-26,x,y+26),26,fill=c); d.text((x-w/2-18,y),tx,font=F1,fill=(255,255,255) if c!=YEL else (30,20,0),anchor='mm')
    return im
def events(B,S):
    TEAL=(30,170,165); PU=(150,70,210); BR=(90,70,55); E=[(0,dict(n=0,path=(B[0][1]-B[0][0])*.8,tag=("THE KING'S WALK",RED)))]
    def put(l,f,n,tag=None,dur=.28,**k): a,b=B[l]; e=dict(n=n,anim=dur,**k); e['hl']={**({KING[n]:RED} if n%2 else {}),**k.get('hl',{})}; (tag and e.__setitem__('tag',tag)); e['top']=1 if n>6 and n<15 else 1; E.append((a+(b-a)*f,e))
    CK=('CHECK',RED); O=('ONLY MOVE',BR)
    put(1,.16,1,('QUEEN TAKES PAWN',PU),.38,badge=('h7','!!',TEAL)); put(1,.66,2,O,.32)
    put(2,.10,3,('DOUBLE CHECK',RED),.38,arr=[('f6','h7',RED),('d3','h7',RED)]); put(2,.66,4,('RUN',BR),.3)
    for i,(w,o) in enumerate(((5,6),(7,8),(9,10))): put(3,.02+i*.32,w,CK,.24); put(3,.18+i*.32,o,O,.24)
    put(4,.02,11,CK,.26); put(4,.14,12,O,.24); put(4,.27,13,CK,.26); put(4,.42,14,O,.28)
    E.append((B[5][0],dict(n=14,tag=('WHITE TO MOVE',BR)))); put(5,.72,15,('KING TO D2',PU),.4)
    E.append((B[6][0]+.02,dict(n=15,hl={'g1':RED},arr=[('a1','g1',RED)],badge=('g1','#',(225,40,40)),tag=('CHECKMATE',RED))))
    a,b=B[7]; st_=(b-a)/16
    E.append((a,dict(n=0,tag=('REPLAY',BR))))
    for n in range(1,16): E.append((a+st_*n,dict(n=n,anim=st_*.7,tag=('MOVE %d'%((n+1)//2),TEAL if n<15 else RED))))
    E.append((B[8][0],dict(n=14,hl={'g1':YEL},tag=('FIND THE OTHER MATE',(30,120,200)))))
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
