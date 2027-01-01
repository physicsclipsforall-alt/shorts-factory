#!/usr/bin/env python3
"""Duck on a toy loop, 60 fps. Bright playroom look, own camera and captions.
  duck_loop.py stills | render      (run in the work folder, after physics_short.py setup)
Frictionless cart released level with the top of the loop (h = 2R). It leaves the track where
v^2/R + g cos(phi) = 0, which is cos(phi) = -2/3, before the top. Needs h = 2.5R to stay on."""
import sys,os,math,json,subprocess,glob
import numpy as np, cairocffi as cairo
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import base
from base import W,H,F,SR,CWD
g=9.81; R=1.0; SLUG='duck-loop'
LINES=[("Can a rubber duck survive this loop?",.12,['CAN A','*RUBBER DUCK*','*SURVIVE*','THIS LOOP?']),
 ("It starts as high as the top. Make it, stop, or fall?",.3,['IT STARTS','*AS HIGH*','AS THE *TOP*','*MAKE IT,*','*STOP,*','OR *FALL?*']),
 ("It falls.",1.25,['IT *FALLS*']),
 ("At the top, you still need speed to stay on the track.",.35,['AT THE *TOP*','YOU STILL NEED','*SPEED*','TO STAY','ON THE *TRACK*']),
 ("So how much higher should it start?",.45,['SO *HOW MUCH*','*HIGHER*','SHOULD IT START?'])]
# ---------- track and simulation ----------
X0,X1=-2.45,-.75
def ramp(u,h):            # u 0..1 -> x,y   smooth S shaped ramp
    return X0+(X1-X0)*u, h*(1-(u*u*(3-2*u)))
def sim(h):
    dt=1/2400; P=[]                     # x,y,angle,N/mg,phase,phi
    u=np.linspace(0,1,4001); x,y=ramp(u,h); s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]; ang=np.arctan2(np.gradient(y),np.gradient(x))
    q=.012; v=math.sqrt(2*g*max(h-np.interp(q,s,y),0))  # tiny start offset, energy kept
    while q<s[-1]:
        yy=np.interp(q,s,y); v=math.sqrt(max(2*g*(h-yy),1e-4)); P.append((np.interp(q,s,x),yy,np.interp(q,s,ang),1,0,0)); q+=v*dt
    xx=X1; v=math.sqrt(2*g*h)
    while xx<0: P.append((xx,0,0,1,1,0)); xx+=v*dt
    phi=0
    while phi<2*math.pi:
        yy=R*(1-math.cos(phi)); v2=2*g*(h-yy); N=v2/(g*R)+math.cos(phi)
        if N<=0: break
        P.append((R*math.sin(phi),yy,phi,N,2,phi)); phi+=math.sqrt(v2)/R*dt
    if phi<2*math.pi:
        assert abs(math.cos(phi)+2*(h-R)/(3*R))<.01,(phi,h)
        px,py=R*math.sin(phi),R*(1-math.cos(phi)); v=math.sqrt(v2); vx,vy=v*math.cos(phi),v*math.sin(phi); a=phi; w=v/R; lim=R
        out=lambda:math.hypot(px-.62*math.sin(a),py+.62*math.cos(a)-R)>lim or math.hypot(px,py-R)>lim
        while vy>0 or not out():
            P.append((px,py,a,0,4,phi)); vy-=g*dt; px+=vx*dt; py+=vy*dt; a+=w*dt*.55
        r0=math.hypot(px,py-R); th=math.atan2(px,R-py); vt=vx*math.cos(th)+vy*math.sin(th)     # lands on the inside of the loop: keep the sliding part, lose the rest
        a0=(a+math.pi)%(2*math.pi)-math.pi; tt=0
        for _ in range(int(2400*1.6)):
            vt+=(-g*math.sin(th)-2.6*vt)*dt; th+=vt/R*dt; tt+=dt; k=math.exp(-tt*9); rr=R+(r0-R)*k; P.append((rr*math.sin(th),R-rr*math.cos(th),th+(a0-th)*k,0,5,phi))
    else:
        xx=0; v=math.sqrt(2*g*h)
        while xx<2.5: P.append((xx,0,0,1,3,0)); xx+=v*dt
    return P
PL=sim(2.0); assert any(p[4]==4 for p in PL); assert not any(p[4]==4 for p in sim(2.501)); assert any(p[4]==4 for p in sim(2.49))
iL=next(i for i,p in enumerate(PL) if p[4]==2); iF=next(i for i,p in enumerate(PL) if p[4]==4); iS=next(i for i,p in enumerate(PL) if p[4]==5)
ease=lambda x:(lambda x:x*x*(3-2*x))(max(0,min(1,x)))
hx=lambda s:tuple(int(s[i:i+2],16)/255 for i in(1,3,5))
INK=hx('#2b1a4a'); ORG=hx('#ff6b1a'); PUR=hx('#7a3ff2')
class D:
    def __init__(z):
        z.s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); z.c=cairo.Context(z.s); z.c.set_line_cap(1); z.c.set_line_join(1)
    def fill(z,col,a=1,keep=False): z.c.set_source_rgba(*col,a); (z.c.fill_preserve if keep else z.c.fill)()
    def line(z,w,col,a=1,keep=False): z.c.set_source_rgba(*col,a); z.c.set_line_width(w); (z.c.stroke_preserve if keep else z.c.stroke)()
    def both(z,col,w=.022,ink=INK): z.fill(col,1,True); z.line(w,ink)
    def rr(z,x,y,w,h,r):
        p=math.pi; c=z.c; c.new_path()
        for cx,cy,q in((x+w-r,y+r,-p/2),(x+w-r,y+h-r,0),(x+r,y+h-r,p/2),(x+r,y+r,p)): c.arc(cx,cy,r,q,q+p/2)
        c.close_path()
def room(z,t):
    c=z.c; c.rectangle(-9,-.02,18,12); z.fill(hx('#ffd34f'))
    for i in range(-12,13):
        for j in range(0,14): c.new_path(); c.arc(i*.62+(j%2)*.31,.35+j*.54,.085,0,7); z.fill(hx('#ffe48f'))
    c.rectangle(-9,-.02,18,.16); z.fill((1,1,1)); c.rectangle(-9,-9,18,8.98); z.fill(hx('#19b6a6'))
    for j in range(0,7):
        for i in range(-14,15):
            if (i+j)%2: c.rectangle(i*.55,-.58-j*.55,.55,.55); z.fill(hx('#3fd0bf'))
    for x,y,s,col,ch in((-3.0,0,.5,'#ff4f7b','A'),(-2.95,.5,.4,'#3aa0ff','B'),(1.62,0,.52,'#8a5bff','C'),(1.7,.52,.38,'#ff8a2a','D')):   # toy blocks
        z.rr(x,y,s,s,.05); z.both(hx(col),.03); z.rr(x+.07,y+.07,s-.14,s-.14,.03); z.line(.02,(1,1,1),.8)
        c.save(); c.translate(x+s/2,y+s/2); c.scale(1,-1); c.select_font_face('Montserrat',weight=1); c.set_font_size(s*.62); e=c.text_extents(ch); c.move_to(-e[2]/2-e[0],e[3]/2); c.set_source_rgb(1,1,1); c.show_text(ch); c.restore()
def track(z,h,ghost=None,loopglow=0):
    c=z.c; u=np.linspace(0,1,80); x,y=ramp(u,h)
    for q in(.03,.2,.38,.56):                      # posts
        a,b=ramp(q,h); c.move_to(a,b-.03); c.line_to(a,0); z.line(.10,INK,1,True); z.line(.06,PUR)
    c.move_to(R+.32,0); c.line_to(R+.32,1.25); z.line(.10,INK,1,True); z.line(.06,PUR); c.move_to(R+.32,1.2); c.line_to(R*.97,1.2); z.line(.10,INK,1,True); z.line(.06,PUR)
    def P():
        c.new_path(); c.move_to(x[0]-.28,y[0]-.03)
        for a,b in zip(x,y): c.line_to(a,b-.03)
        c.line_to(3.4,-.03); c.new_sub_path(); c.arc(0,R,R+.03,0,2*math.pi)
    P(); z.line(.135,INK); P(); z.line(.085,ORG); P(); z.line(.02,hx('#ffc08a'))
def duck(z,x,y,a,t,panic=0,s=1.0):
    c=z.c; c.save(); c.translate(x,y); c.rotate(a); c.scale(s,s)
    for w in(-.13,.13): c.new_path(); c.arc(w,.055,.055,0,7); z.both(hx('#ffffff'),.025)
    z.rr(-.23,.08,.46,.17,.05); z.both(hx('#e8213f'),.025)
    c.save(); c.translate(0,.25); q=.04*math.sin(t*26)*panic
    c.new_path(); c.move_to(-.19,.0); c.curve_to(-.25,.1,-.27,.19,-.25,.22); c.curve_to(-.15,.15,.0,.17,.06,.19); c.curve_to(.2,.17,.2,.02,.15,0); c.close_path(); z.both(hx('#ffe11a'),.022)
    c.save(); c.translate(-.04,.09); c.rotate(.9*panic*abs(math.sin(t*22))); c.new_path(); c.move_to(.06,0); c.curve_to(.02,-.07,-.12,-.05,-.15,.04); c.curve_to(-.08,.05,.02,.06,.06,0); z.both(hx('#ffc400'),.018); c.restore()
    c.new_path(); c.arc(.09,.27+q*.3,.125,0,7); z.both(hx('#ffe11a'),.022)
    c.new_path(); op=.05*panic; c.move_to(.19,.30); c.line_to(.33,.275+op); c.line_to(.2,.245); c.close_path(); z.both(hx('#ff7a00'),.016)
    if panic: c.new_path(); c.move_to(.19,.25); c.line_to(.30,.215-op); c.line_to(.17,.225); c.close_path(); z.both(hx('#e65c00'),.014)
    e=.030+.016*panic; c.new_path(); c.arc(.125,.305,e,0,7); z.both((1,1,1),.010); c.new_path(); c.arc(.135,.305,.016,0,7); z.fill(INK); c.restore(); c.restore()
_f={}
def font(n,w=900):
    if (n,w) not in _f: f=ImageFont.truetype(glob.glob('/usr/share/fonts/**/Montserrat[[]wght[]].ttf',recursive=True)[0],n); f.set_variation_by_axes([w]); _f[n,w]=f
    return _f[n,w]
class Show:
    def __init__(z,B):
        z.B=B; b0,b1,b2,b3,b4=[b[0] for b in B]; z.L=B[-1][1]; e1=B[1][1]; d1=b2-b1
        z.q=b1+.15                                 # freeze starts
        m=.5*d1
        # camera: start, centre, width of view in metres (from -> to), tilt
        z.cam=[(0,(-2.0,1.95),1.6,(-1.55,1.35),2.1,-.10),(b0+(b1-b0)*.36,(-1.1,.55),2.0,(-.55,.45),2.3,.06),(b0+(b1-b0)*.72,(-.6,1.0),4.9,(-.5,1.0),4.5,0),
          (b1,(-.05,.6),1.9,(.1,.75),1.7,-.08),(b1+d1*.17,(-2.1,1.95),2.2,(.05,1.9),2.7,0),(b1+d1*.40,(-.55,1.05),5.0,(-.55,1.05),4.6,0),(b1+d1*.60,(0,1.1),3.0,(0,1.15),2.7,.05),(b1+d1*.80,(-.0,.42),1.5,(.05,.45),1.25,-.06),
          (b2,(.35,.9),2.6,(.35,1.0),2.5,.04),(b2+.52,(.35,1.5),1.7,(.05,1.5),1.6,-.06),(b2+1.12,(0,1.0),2.9,(0,.95),2.7,0),(b2+1.75,(-.2,.5),1.8,(-.05,.45),1.5,.05),
          (b3,(.6,1.3),2.0,(.6,1.45),1.85,-.05),(b3+(b4-b3)*.36,(.6,1.55),1.5,(.55,1.6),1.4,.05),(b3+(b4-b3)*.70,(.15,1.1),3.1,(.15,1.15),2.9,0),
          (b4,(-1.2,1.9),3.9,(-1.0,1.7),4.3,0),(b4+(z.L-b4)*.45,(-2.1,2.6),1.9,(-2.0,2.7),1.7,.07),(b4+(z.L-b4)*.78,(-.55,1.35),5.2,(-.55,1.35),5.0,0)]
        z.C=[]
        for (a,b),(say,gap,caps) in zip(B,LINES):
            e=b-gap+.12 if gap>.5 else b; n=[len(c.replace('*',''))+4 for c in caps]; t=a
            for c,k in zip(caps,n): u=t+(e-a)*k/sum(n); z.C.append([t,u,c]); t=u
            z.C[-1][1]=b if gap<1.2 else e+.5
        z.drop=b2+.02; z.hit=z.drop+(iS-iL)/2400/.85
    def state(z,t):
        b0,b1,b2,b3,b4=[b[0] for b in z.B]
        if t<z.q: u=t/z.q; return PL[int(iL*(.30+.70*u))],0
        if t<b2: return PL[iL],0
        if t<b3: i=iL+int((t-z.drop)*.85*2400); i=max(iL,min(len(PL)-1,i)); return PL[i],(1 if PL[i][4]>=4 else 0)
        if t<b4:
            u=(t-b3)/(b4-b3); ph0,ph1=1.15,PL[iF-1][5]; ph=ph0+(ph1-ph0)*ease(u/.74) if u<.74 else None
            if ph is None: return PL[min(iS-1,iF+int((iS-iF)*.55*(u-.74)/.26))],1
            return min(PL[iL:iF],key=lambda p:abs(p[5]-ph)),0
        return None,0
    def frame(z,i):
        t=i/F; c=D(); k=c.c; b0,b1,b2,b3,b4=[b[0] for b in z.B]; j=max(n for n,q in enumerate(z.cam) if q[0]<=t+1e-6); s,p0,w0,p1,w1,tl=z.cam[j]; e=z.cam[j+1][0] if j+1<len(z.cam) else z.L; u=ease((t-s)/(e-s))*.5+.5*(t-s)/(e-s)
        cx,cy=[a+(b-a)*u for a,b in zip(p0,p1)]; w=w0+(w1-w0)*u; lt=t-s
        if lt<.10 and j: w*=1-.10*(1-lt/.10)
        shk=0
        if 0<=t-z.hit<.35 and t<b3: shk=.03*(1-(t-z.hit)/.35)
        sc=W/w; k.translate(540,860); k.scale(sc,-sc); k.rotate(tl*(1-.5*u)); k.translate(-cx+shk*math.sin(t*90),-cy+shk*math.cos(t*77))
        z.M=k.get_matrix(); last=t>=b4; h=2.0
        if last: h=2.0+.75*(.5-.5*math.cos((t-b4)*3.3))
        room(c,t);
        st,pan=z.state(t)
        if b1<=t<b2 or last:                                   # height line
            a=ease((t-b1)/.25) if not last else 1; x=-3.2;
            while x<1.5: k.move_to(x,2.0); k.line_to(x+.10,2.0); c.line(.05,(1,1,1),a,True); c.line(.028,hx('#e8213f'),a); x+=.2
        track(c,h)
        if b2<=t<b3 or b3<=t<b4:
            I=next((n for n in range(iL,len(PL)) if PL[n] is st),iL); pts=[PL[n] for n in range(max(iL,I-900),I,40)]
            for n,p in enumerate(pts): k.new_path(); k.arc(p[0],p[1]+.0,.035*(n+1)/max(1,len(pts)),0,7); c.fill((1,1,1),.75)
        if last: x,y=ramp(0,h); duck(c,x+.05,y,-.06,t,.35)
        else: duck(c,st[0],st[1],st[2],t,pan)
        if b3<=t<b4 and st[4]==2:                              # push from the track
            ph=st[5]; n=st[3]; L=min(.75,n*.24); ox,oy=st[0]*1.0,st[1]; dx,dy=-math.sin(ph),math.cos(ph)
            if L>.03: a,b=ox+dx*.62,oy+dy*.62; k.move_to(a,b); k.line_to(a+dx*L,b+dy*L); c.line(.12,INK,1,True); c.line(.075,hx('#1c7cff')); q=math.atan2(dy,dx); k.new_path(); k.move_to(a+dx*(L+.17),b+dy*(L+.17)); [k.line_to(a+dx*L+.13*math.cos(q+v),b+dy*L+.13*math.sin(q+v)) for v in(1.57,-1.57)]; k.close_path(); c.both(hx('#1c7cff'),.025)
        im=Image.frombuffer('RGB',(W,H),bytes(c.s.get_data()),'raw','BGRX',c.s.get_stride(),1).copy(); d=ImageDraw.Draw(im)
        def pill(x,y,tx,col,n=58,fg='white',pop=1):
            f=font(max(8,int(n*pop))); w=f.getlength(tx)+n*.9; q=n*.85; d.rounded_rectangle((x-w/2,y-q,x+w/2,y+q),n*.45,fill=col,outline=(43,26,74),width=6); d.text((x,y),tx,font=f,fill=fg,anchor='mm')
        bump=lambda v:1+.25*max(0,1-v/.12)
        if b1+(b2-b1)*.38<=t<b2:
            for n,(tx,col) in enumerate((('MAKE IT',(28,160,80)),('STOP',(28,124,255)),('FALL',(232,33,63)))):
                v=t-(b1+(b2-b1)*.38)-n*.08
                if v>0: pill((210,560,850)[n],330,tx,col,56,pop=bump(v))
        if b1+.25<=t<b1+(b2-b1)*.38: pill(540,330,'SAME HEIGHT',(232,33,63),62)
        if z.drop+(iF-iL)/2400/.85<=t<b3: v=t-(z.drop+(iF-iL)/2400/.85); pill(540,330,'OFF THE TRACK!',(232,33,63),68,pop=bump(v))
        if b3<=t<b4:
            if st[4]==2: pill(540,300,'TRACK PUSH: %d%%'%round(100*st[3]/PL[iL][3]),(28,124,255),60)
            else: pill(540,300,'NO PUSH = FALL',(232,33,63),64)
        if last: pill(540,330,'+ ? ? ?',(122,63,242),80)
        d.text((540,1800),'no friction, simulated',font=font(28,700),fill='white',anchor='mm',stroke_width=3,stroke_fill=(43,26,74))
        for a,b,cp in z.C:
            if a<=t<b:
                v=t-a; sz=int(104*(.72+.28*min(1,v/.07)+.07*math.sin(min(1,v/.16)*math.pi))); f=font(sz); on=False; parts=[]
                for w_ in cp.split('*'): w_ and parts.append((w_,on)); on=not on
                W_=sum(f.getlength(w_) for w_,_ in parts)
                if W_>1000: f=font(int(sz*1000/W_)); W_=sum(f.getlength(w_) for w_,_ in parts)
                x=540-W_/2
                for w_,o in parts: d.text((x+4,1484),w_,font=f,fill=(43,26,74),anchor='lm',stroke_width=15,stroke_fill=(43,26,74)); x+=f.getlength(w_)
                x=540-W_/2
                for w_,o in parts: d.text((x,1474),w_,font=f,fill=(104,243,255) if o else 'white',anchor='lm',stroke_width=3,stroke_fill=(43,26,74)); x+=f.getlength(w_)
        return im
def main(mode):
    d=f'{CWD}/work/{SLUG}'; os.makedirs(d,exist_ok=True); os.makedirs(CWD+'/out',exist_ok=True)
    s=dict(slug=SLUG,speed=1.14,voice='am_michael',lines=[dict(say=a,gap=b) for a,b,_ in LINES],music='heist',music_level=.06); B=base.voice(s,d); z=Show(B)
    if mode=='stills':
        T=[x for j,q in enumerate(z.cam) for e in[(z.cam[j+1][0] if j+1<len(z.cam) else z.L)] for x in(q[0]+(e-q[0])*.15,q[0]+(e-q[0])*.85)]; o=Image.new('RGB',(200*12,356*3))
        for i,t in enumerate(T): o.paste(z.frame(int(t*F)).resize((200,356),Image.LANCZOS),(200*(i%12),356*(i//12)))
        o.save(d+'/stills.png'); print(len(z.cam),'shots',round(z.L,1),'s, answer at',round(z.drop+(iF-iL)/2400/.85,2)); return
    class M(base.Film):
        def __init__(m): m.s=s; m.d=d; m.B=B; m.L=z.L; m.hit=z.hit
    M().audio(d+'/mix.wav'); o=f'{CWD}/out/physics-{SLUG}.mp4'
    q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',d+'/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),'-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',o],stdin=subprocess.PIPE)
    for i in range(round(z.L*F)): q.stdin.write(z.frame(i).tobytes())
    q.stdin.close(); assert q.wait()==0; print('MADE',o,round(z.L,1)); print('HEARD:',base.hear(o))
if __name__=='__main__': main(sys.argv[1])
