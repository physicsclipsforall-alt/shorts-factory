#!/usr/bin/env python3
"""Chess Shorts: everything is generated, nothing to download by hand.
  setup | check SLUG | stills SLUG | render SLUG | all      (SLUG from chess_stories.json)"""
import sys,os,json,io,math,subprocess
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import base
from base import W,H,F,SR,CWD
THEMES={'wood':((240,217,181),(181,136,99),(38,26,20)),'green':((236,238,212),(116,150,84),(18,30,20)),'ice':((222,232,240),(94,134,170),(12,22,38)),'violet':((232,226,242),(132,108,176),(26,16,42)),'steel':((225,225,225),(120,126,134),(20,22,26))}
def load(slug):
    p=os.path.join(CWD,'chess_stories.json'); p=p if os.path.exists(p) else os.path.join(base.ROOT,'chess_stories.json')
    s=next(x for x in json.load(open(p)) if x['slug']==slug); d=os.path.join(CWD,'work',slug); os.makedirs(d,exist_ok=True); return s,d
def boards(s):
    import chess,chess.pgn
    g=chess.pgn.read_game(io.StringIO(s['pgn'])); assert g and not g.errors,(s['slug'],g and g.errors)
    b=g.board(); B=[b.copy()]; M=[None]; S=['']
    for m in g.mainline_moves(): S.append(b.san(m)); b.push(m); B.append(b.copy()); M.append(m)
    return B,M,S
def check(s,d):
    B,M,S=boards(s); last=s['lines'][-1]['to']; b=B[last]
    print(s['slug'],'| plies',len(M)-1,'| result mate:',B[-1].is_checkmate(),'| ends on',S[last],'|','White' if b.turn else 'Black','to move')
    print('   game continued:',' '.join(S[last+1:last+4]) or '(end)','| mates in one here:',[b.san(m) for m in b.legal_moves if (b.push(m) or True) and (b.is_checkmate(),b.pop())[0]])
class Film(base.Film):
    def __init__(z,s,d):
        import glob,cairosvg,chess,chess.svg
        from PIL import Image,ImageFont,ImageDraw
        z.s,z.d=s,d; z.T=json.load(open(d+'/beats.json')); z.L=z.T[-1][1]
        f=glob.glob('/usr/share/fonts/**/Montserrat[[]wght[]].ttf',recursive=True); g=glob.glob('/usr/share/fonts/**/Poppins-Bold.*',recursive=True)+glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True)
        def font(n,w=900):
            x=ImageFont.truetype((f or g)[0],n)
            if f: x.set_variation_by_axes([w])
            return x
        z.font=font; z.C=[]; z.hit=None; z.B,z.M,z.S=boards(s); z.flip=s.get('flip',False)
        for (a,b),l in zip(z.T,s['lines']):
            n=[len(c.replace('*',''))+4 for c in l['caps']]; t=a
            for c,m in zip(l['caps'],n): e=t+(b-a)*m/sum(n); z.C.append((t,e,z.cap(c))); t=e
        z.ev=[]; p=s.get('start',0); z.p0=p               # (time, ply)
        for (a,b),l in zip(z.T,s['lines']):
            q=l['to']; n=q-p
            if n>0:
                t0=a+(b-a)*l.get('from',.12); t1=a+(b-a)*l.get('until',.85)
                for i in range(n): z.ev.append((t0+(t1-t0)*(i/max(1,n)),p+i+1))
            p=q
        h=s.get('hit_ply')
        if h: z.hit=next(t for t,q in z.ev if q==h)+.12
        z.pc={}
        for sym in 'PNBRQKpnbrqk':
            png=cairosvg.svg2png(chess.svg.piece(chess.Piece.from_symbol(sym)).encode(),output_width=125,output_height=125); z.pc[sym]=Image.open(io.BytesIO(png)).convert('RGBA')
        lt,dk,bgc=THEMES[s.get('theme','wood')]
        yy=np.linspace(0,1,H)[:,None,None]; c=np.array(bgc)[None,None]; z.bgim=Image.fromarray(np.broadcast_to((c*(2.1-1.5*yy)).clip(0,255),(H,W,3)).astype('u1'))
        bd=Image.new('RGB',(1000,1000)); dr=ImageDraw.Draw(bd)
        for r in range(8):
            for q in range(8): dr.rectangle((q*125,r*125,q*125+124,r*125+124),fill=lt if (q+r)%2==0 else dk)
        z.bd=bd; z.mask=Image.new('L',(1000,1000),0); ImageDraw.Draw(z.mask).rounded_rectangle((0,0,999,999),26,fill=255); z.lab=z.font(34,700)
    def xy(z,sq):
        f,r=sq%8,sq//8; return ((7-f) if z.flip else f)*125,(r if z.flip else 7-r)*125
    def frame(z,i):
        import chess
        from PIL import Image,ImageDraw
        t=i/F; done=[e for e in z.ev if e[0]<=t+1e-6]; ply=done[-1][1] if done else z.p0; t0=done[-1][0] if done else -9
        li=max(j for j,b in enumerate(z.T) if b[0]<=t+1e-6); l=z.s['lines'][li]
        b=z.B[ply]; mv=z.M[ply] if done else None; dur=.2
        if len(done)>1: dur=min(dur,max(.08,(done[-1][0]-done[-2][0])*.7))
        u=min(1,(t-t0)/dur) if mv else 1; e=1-(1-u)**3
        im=z.bd.convert('RGBA'); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
        if mv:
            for sq in(mv.from_square,mv.to_square): x,y=z.xy(sq); d.rectangle((x,y,x+124,y+124),fill=(255,214,40,120))
        if b.is_check() and u>=1: x,y=z.xy(b.king(b.turn)); d.ellipse((x-6,y-6,x+131,y+131),fill=(235,30,30,170))
        im=Image.alpha_composite(im,ov); moving=[]
        if mv and u<1:
            old=z.B[ply-1]; moving=[(mv.from_square,mv.to_square)]
            if old.is_castling(mv): r0=mv.to_square//8*8; moving.append((r0+7,r0+5) if mv.to_square%8==6 else (r0,r0+3))
        mt={m[1] for m in moving}
        if moving and z.B[ply-1].piece_at(mv.to_square) and u<.6: im.alpha_composite(z.pc[z.B[ply-1].piece_at(mv.to_square).symbol()],z.xy(mv.to_square))
        tip=z.s.get('topple')
        for sq,p in b.piece_map().items():
            if sq in mt: continue
            g=z.pc[p.symbol()]; x,y=z.xy(sq)
            if tip and p.symbol()==tip['piece'] and li>=tip['line']:
                v=min(1,(t-z.T[tip['line']][0]-tip.get('delay',0))/.35); g=g.rotate(-84*max(0,v)**2,resample=Image.BICUBIC,center=(62,105))
            im.alpha_composite(g,(x,y))
        for a,c in moving:
            (x0,y0),(x1,y1)=z.xy(a),z.xy(c); im.alpha_composite(z.pc[b.piece_at(c).symbol()],(int(x0+(x1-x0)*e),int(y0+(y1-y0)*e)))
        k=l.get('mark')
        if k and done and ply==k['ply'] and u>=1:
            x,y=z.xy(z.M[ply].to_square); q=min(1,(t-t0-dur)/.12); r=int(38*(1.25-.25*q)*max(.2,q)); cx,cy=min(955,x+112),max(45,y+14); d=ImageDraw.Draw(im)
            d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(255,122,0,255),outline='white',width=5); d.text((cx,cy-2),k['text'],font=z.font(max(12,int(r*1.05))),fill='white',anchor='mm')
        zo=l.get('zoom')
        if zo:
            v=(t-z.T[li][0])/(z.T[li][1]-z.T[li][0]); m=1+(zo.get('to',1.3)-1)*min(1,v*1.3)
            sq=b.king(zo['king']=='w') if 'king' in zo else chess.parse_square(zo['sq']); x,y=z.xy(sq); w=1000/m
            if 'king' in zo and mv and u<1 and mv.to_square==sq: xa,ya=z.xy(mv.from_square); x,y=xa+(x-xa)*e,ya+(y-ya)*e
            cx=min(max(x+62-w/2,0),1000-w); cy=min(max(y+62-w/2,0),1000-w); im=im.resize((1000,1000),Image.BICUBIC,box=(cx,cy,cx+w,cy+w))
        out=z.bgim.copy(); d=ImageDraw.Draw(out); d.rounded_rectangle((30,490,1050,1510),34,fill=(0,0,0)); out.paste(im.convert('RGB'),(40,500),z.mask)
        d.text((W/2,1552),z.s['label'],font=z.lab,fill=(235,235,235),anchor='mm')
        c0,_,ci=z.C[max(j for j,c in enumerate(z.C) if c[0]<=t+1e-6)]; n=round((t-c0)*F); sc=[.62,.95,1.12,1.06,1.02][n] if 0<=n<5 else 1
        o=ci.resize((int(ci.width*sc),int(ci.height*sc)),Image.BICUBIC); out.paste(o,((W-o.width)//2,325-o.height//2),o)
        v=t-z.hit if z.hit else -1
        if 0<=v<.4:
            r=np.random.default_rng(i); dx,dy=r.uniform(-1,1,2)*20*(1-v/.4); out=out.transform((W,H),Image.AFFINE,(.97,0,16+dx,0,.97,29+dy),Image.BILINEAR)
        return out
    def audio(z,p):
        import soundfile as sf
        super().audio(p); x,_=sf.read(p); rng=np.random.default_rng(3); t=np.arange(int(.12*SR))/SR   # wooden piece taps
        for a,q in z.ev:
            k=np.sin(2*np.pi*(210 if q%2 else 180)*t)*np.exp(-t*45)+.5*np.convolve(rng.normal(size=len(t)),np.ones(9)/9,'same')*np.exp(-t*90); i=int((a+.12)*SR); n=min(len(k),len(x)-i)
            if n>0: x[i:i+n]+=k[:n]*(.30 if z.B[q-1].is_capture(z.M[q]) else .18)
        sf.write(p,np.tanh(x),SR)

INK=(24,18,30)
def king(side,mood,size=520):
    """Original cartoon king: side 'w' or 'b'; mood smug, happy, shock, sweat, angry, sad, dead, think."""
    from PIL import Image,ImageDraw
    n=1040; im=Image.new('RGBA',(n,n),(0,0,0,0)); d=ImageDraw.Draw(im); w=14
    body,shade,acc=((250,244,230),(222,208,186),(255,196,40)) if side=='w' else ((108,122,226),(78,90,184),(255,92,120))
    d.polygon([(250,1040),(300,820),(740,820),(790,1040)],fill=shade,outline=INK,width=w)
    d.rounded_rectangle((250,770,790,860),44,fill=acc,outline=INK,width=w)
    d.polygon([(270,380),(210,150),(375,270),(520,90),(665,270),(830,150),(770,380)],fill=acc,outline=INK,width=w)
    for x,y in((210,150),(520,90),(830,150)): d.ellipse((x-34,y-34,x+34,y+34),fill=(255,255,255),outline=INK,width=w)
    d.ellipse((215,330,825,830),fill=body,outline=INK,width=w)
    L,R=(400,540),(640,540); sh=mood=='shock'
    for (x,y),k in((L,-1),(R,1)):
        if mood=='dead':
            for q in(-1,1): d.line((x-50,y-50*q,x+50,y+50*q),fill=INK,width=26)
            continue
        r=82 if sh else 66; d.ellipse((x-r,y-r,x+r,y+r),fill='white',outline=INK,width=w)
        px,py=dict(smug=(22,8),think=(20,-30),shock=(0,0),sweat=(-18,18),sad=(0,24),angry=(-k*14,12)).get(mood,(0,0)); q=20 if sh else 32
        d.ellipse((x+px-q,y+py-q,x+px+q,y+py+q),fill=INK)
        if mood in('smug','angry'): d.pieslice((x-r,y-r,x+r,y+r),180,360,fill=body,outline=INK,width=w) if mood=='smug' else None
        b=dict(shock=(-150,-150),smug=(-92,-74),angry=(-60,-104) if k>0 else (-104,-60),sad=(-124,-84) if k>0 else (-84,-124),sweat=(-128,-96) if k>0 else (-96,-128),think=(-130,-104),happy=(-108,-108)).get(mood,(-108,-108))
        bc=INK if side=='w' else (18,12,24); d.line((x-70,y+b[0],x+70,y+b[1]),fill=bc,width=30)
    m=(520,700)
    if sh: d.ellipse((460,650,580,800),fill=(120,24,40),outline=INK,width=w)
    elif mood=='smug': d.arc((410,600,680,760),20,130,fill=INK,width=22)
    elif mood=='happy': d.chord((400,600,640,790),0,180,fill=(120,24,40),outline=INK,width=w)
    elif mood in('sad','dead'): d.arc((420,690,620,850),200,340,fill=INK,width=22)
    elif mood=='angry': d.rounded_rectangle((430,680,610,740),20,fill='white',outline=INK,width=w); [d.line((x,680,x,740),fill=INK,width=10) for x in(475,520,565)]
    else: d.line((450,710,600,700),fill=INK,width=22)
    if mood in('sweat','sad'):
        for x,y in(((760,430),(250,470)) if mood=='sweat' else ((330,660),(710,660))): d.polygon([(x,y-60),(x-30,y+6),(x+30,y+6)],fill=(96,190,255)); d.ellipse((x-32,y-18,x+32,y+44),fill=(96,190,255))
    return im.resize((size,size),Image.LANCZOS)
class Split(Film):
    """Reaction panel on top, full-width board below, rapid captions, arrows, circles, labels."""
    TOP=600
    def __init__(z,s,d):
        super().__init__(s,d); z.C=[]; z.k={}
        for (a,b),l in zip(z.T,s['lines']):
            ch=[];cur=''
            for w in l['say'].split():
                if cur and (len(cur)+len(w)>12 or cur[-1] in '.,?!'): ch.append(cur);cur=w
                else: cur=(cur+' '+w).strip()
            ch.append(cur); b2=b-l.get('gap',.18)*.8; n=[len(c)+2+(4 if c[-1] in '.,?!' else 0) for c in ch]; t=a
            for c,m in zip(ch,n): e=t+(b2-a)*m/sum(n); z.C.append((t,e,z.word(c.strip('.,').upper()))); t=e
    def word(z,t):
        from PIL import Image,ImageDraw,ImageFilter
        n=96
        while z.font(n).getlength(t)>960: n-=4
        f=z.font(n); g=Image.new('RGBA',(1080,220),(0,0,0,0)); d=ImageDraw.Draw(g); d.text((540,110),t,font=f,fill=(226,70,255),anchor='mm',stroke_width=16,stroke_fill=(226,70,255)); g=g.filter(ImageFilter.GaussianBlur(7))
        d=ImageDraw.Draw(g); d.text((540,110),t,font=f,fill='white',anchor='mm',stroke_width=9,stroke_fill=(150,20,190)); return g
    def face(z,side,mood,size):
        k=(side,mood,size)
        if k not in z.k: z.k[k]=king(side,mood,size)
        return z.k[k]
    def scene(z,sc,lt,dur,h=1080):
        """Illustrated scene. items: icon | king+mood | text | count [from,to] | bar, with x,y,s,in,out,fx (pop,left,right,drop,shake,pulse,stamp,walk,fade)."""
        from PIL import Image,ImageDraw
        a,b=[tuple(int(c[i:i+2],16) for i in(1,3,5)) for c in sc.get('bg',['#2b2350','#120e22'])]; yy=np.linspace(0,1,h)[:,None,None]
        im=Image.fromarray(np.broadcast_to(np.array(a)*(1-yy)+np.array(b)*yy,(h,1080,3)).astype('u1')); d=ImageDraw.Draw(im,'RGBA')
        for q in range(-2,14): x=q*150+(lt*30)%150; d.polygon([(x,0),(x+60,0),(x+60-h*.35,h),(x-h*.35,h)],fill=(255,255,255,12))
        im=im.convert('RGBA')
        for k in sc['items']:
            v=lt-k.get('in',0)
            if v<0 or ('out' in k and lt>=k['out']): continue
            n=k.get('s',300); fx=k.get('fx','pop'); x,y=k.get('x',540),k.get('y',540); u=min(1,v/.22); e=1-(1-u)**3; sc_=1; rot=k.get('rot',0); al=1
            if fx in('pop','shake','pulse'): sc_=e*(1+.22*math.sin(math.pi*u))
            if fx=='left': x-=(1-e)*900
            if fx=='right': x+=(1-e)*900
            if fx=='drop': y-=(1-e)*900
            if fx=='stamp': sc_=1+1.6*(1-e); al=u
            if fx=='fade': al=u
            if fx=='walk': x+=v*k.get('vx',200); y-=abs(math.sin(v*9))*22; rot+=6*math.sin(v*9)
            if fx=='shake' and u>=1: rot+=7*math.sin(v*26)
            if fx=='pulse' and u>=1: sc_=1+.05*math.sin(v*8)
            if u>=1 and fx in('pop','drop','left','right'): y+=6*math.sin(v*3+x)
            if 'icon' in k or 'king' in k:
                m=max(4,int(n*sc_)); key=(k.get('icon'),k.get('king'),k.get('mood'))
                if key not in z.k: z.k[key]=Image.open(os.path.join(base.ROOT,'icons',k['icon']+'.png')).convert('RGBA') if 'icon' in k else king(k['king'],k.get('mood','think'),640)
                g=z.k[key].resize((m,m),Image.LANCZOS)
            else:
                t=k.get('text')
                if 'count' in k: c0,c1=k['count']; t=str(round(c0+(c1-c0)*min(1,max(0,(v-k.get('hold',.2))/k.get('over',.7)))))
                f=z.font(max(8,int(n*sc_))); w=int(f.getlength(t))+90; hh=int(n*sc_*1.5)+60; g=Image.new('RGBA',(w,hh),(0,0,0,0)); gd=ImageDraw.Draw(g)
                if k.get('box'): gd.rounded_rectangle((8,8,w-9,hh-9),26,fill=k['box'] if k['box']!='outline' else None,outline=k.get('color','#ffffff'),width=12)
                gd.text((w/2,hh/2-4),t,font=f,fill=k.get('color','#ffffff'),anchor='mm',stroke_width=0 if k.get('box') else 10,stroke_fill='black')
            if rot: g=g.rotate(rot,expand=True,resample=Image.BICUBIC)
            if al<1: g.putalpha(g.getchannel('A').point(lambda q:int(q*al)))
            im.paste(g,(int(x-g.width/2),int(y-g.height/2)),g)
        return im.convert('RGB')
    def frame(z,i):
        from PIL import Image,ImageDraw
        t=i/F; hit,z.hit=z.hit,None; full=super().frame(i); z.hit=hit
        li=max(j for j,b in enumerate(z.T) if b[0]<=t+1e-6); l=z.s['lines'][li]; lt=t-z.T[li][0]; T=z.TOP
        out=Image.new('RGB',(W,H),(14,12,20)); fc=l.get('face',{}); foc=fc.get('focus'); mw,mb=fc.get('w','think'),fc.get('b','think')
        big='shock' in((mw if foc!='b' else ''),(mb if foc!='w' else '')); lt_,dk,bg=THEMES[z.s.get('theme','wood')]
        pn=Image.new('RGB',(W,T),dk); d=ImageDraw.Draw(pn); cx=540
        for a in range(0,360,20):                                   # rotating rays
            q=math.radians(a+t*(40 if big else 12)); p=math.radians(a+10+t*(40 if big else 12)); d.polygon([(cx,T*.6),(cx+1400*math.cos(q),T*.6+1400*math.sin(q)),(cx+1400*math.cos(p),T*.6+1400*math.sin(p))],fill=tuple(int(v*.78) for v in dk) if not big else (214,60,60))
        bob=lambda s:int(9*math.sin(t*7+s)); jit=(lambda:int(np.random.default_rng(i).integers(-9,10))) if big and lt<.6 else (lambda:0); pop=1+.16*max(0,1-lt/.16)
        if foc:
            f=z.face(foc,mw if foc=='w' else mb,640); f=f.resize((int(640*pop),)*2) if pop>1.001 else f; pn.paste(f,(540-f.width//2+jit(),T-f.height+58+bob(0)),f)
        else:
            for sd,m,x in(('w',mw,280),('b',mb,800)):
                f=z.face(sd,m,500); f=f.resize((int(500*pop),)*2) if pop>1.001 else f; pn.paste(f,(x-f.width//2+jit(),T-f.height+34+bob(x)),f)
        out.paste(pn,(0,0)); bd=full.crop((40,500,1040,1500)).resize((1080,1080),Image.BICUBIC); sc=l.get('scene')
        if sc and sc.get('full'): out=z.scene(sc,lt,z.T[li][1]-z.T[li][0],H)
        else: out.paste(z.scene(sc,lt,z.T[li][1]-z.T[li][0]) if sc else bd,(0,T))
        d=ImageDraw.Draw(out)
        if not(sc and sc.get('full')): d.rectangle((0,T-5,W,T+5),fill=(14,12,20))
        sc and sc.get('full') or d.text((W/2,T+1080+46),z.s['label'],font=z.lab,fill=(200,200,205),anchor='mm')
        zm=bool(l.get('zoom')); c=lambda sq:(lambda p:(int((p[0]+62)*1.08),int(T+(p[1]+62)*1.08)))(z.xy(sq)); import chess
        done=[e for e in z.ev if e[0]<=t+1e-6]; ply=done[-1][1] if done else z.p0
        def sqof(v): return z.B[ply].king(v=='wk') if v in('wk','bk') else chess.parse_square(v)
        if l.get('circle') and not zm:
            u=min(1,max(0,lt-l.get('at',.15))/.28)
            if u>0: x,y=c(sqof(l['circle'])); d.arc((x-98,y-98,x+98,y+98),-90,-90+360*u,fill=(255,255,255),width=22); d.arc((x-94,y-94,x+94,y+94),-90,-90+360*u,fill=(230,20,30),width=14)
        if l.get('arrow') and not zm:
            u=min(1,max(0,lt-l.get('at',.15))/.2)
            if u>0:
                x,y=c(sqof(l['arrow'])); sx=1 if x<600 else -1; sy=1 if y<T+300 else -1; o=(1-u)**2*420+10*math.sin(t*12)+42; r2=1/math.sqrt(2); ux,uy=sx*r2,sy*r2; tx,ty=x+ux*o,y+uy*o; px,py=-uy,ux
                P=[(0,0),(95,78),(95,34),(230,34),(230,-34),(95,-34),(95,-78)]; q=[(tx+ux*m+px*n,ty+uy*m+py*n) for m,n in P]; d.line(q+q[:2],fill='white',width=20,joint='curve'); d.polygon(q,fill=(232,22,32))
        if l.get('tag') and lt>l.get('at',.15):
            u=min(1,(lt-l.get('at',.15))/.12); f=z.font(int(84*(.5+.5*u))); g=Image.new('RGBA',(1080,240),(0,0,0,0)); ImageDraw.Draw(g).text((540,120),l['tag'],font=f,fill=(255,232,0),anchor='mm',stroke_width=11,stroke_fill='black'); g=g.rotate(4,resample=Image.BICUBIC); out.paste(g,(0,T+1080-400),g)
        c0,_,ci=z.C[max(j for j,k in enumerate(z.C) if k[0]<=t+1e-6)]; n=round((t-c0)*F); sc=[.78,1.08,1.03][n] if 0<=n<3 else 1
        o=ci.resize((int(1080*sc),int(220*sc)),Image.BICUBIC) if sc!=1 else ci; out.paste(o,((W-o.width)//2,T-14-o.height//2),o)
        v=t-hit if hit else -1
        if 0<=v<.35: r=np.random.default_rng(i); dx,dy=r.uniform(-1,1,2)*18*(1-v/.35); out=out.transform((W,H),Image.AFFINE,(.97,0,16+dx,0,.97,29+dy),Image.BILINEAR)
        return out
def make(s,d,only=False):
    from PIL import Image
    check(s,d); base.voice(s,d); z=Split(s,d)
    if only:
        im=Image.new('RGB',(270*len(z.T),480))
        for i,(a,b) in enumerate(z.T): im.paste(z.frame(int((a+(b-a)*.93)*F)).resize((270,480)),(270*i,0))
        im.save(d+'/stills.png'); return
    z.audio(d+'/mix.wav'); os.makedirs(CWD+'/out',exist_ok=True); o=f"{CWD}/out/chess-{s['slug']}.mp4"; tmp=d+'/tmp.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',d+'/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),'-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    for i in range(round(z.L*F)): p.stdin.write(z.frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,o); print('MADE',o,f'{z.L:.1f}s'); print('HEARD:',base.hear(o))
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else ''
    if c=='setup': base.setup(); subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages','chess','cairosvg'],check=True)
    elif c=='all':
        p=os.path.join(CWD,'chess_stories.json'); p=p if os.path.exists(p) else os.path.join(base.ROOT,'chess_stories.json')
        for s in json.load(open(p)): make(*load(s['slug']))
    elif len(sys.argv)>2 and c in('check','stills','render'): a=load(sys.argv[2]); check(*a) if c=='check' else make(*a,only=c=='stills')
    else: print(__doc__)
