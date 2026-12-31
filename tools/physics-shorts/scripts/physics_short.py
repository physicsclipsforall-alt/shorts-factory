#!/usr/bin/env python3
"""Physics Shorts: simulated, code-drawn problems. Usage: setup | stills SLUG | render SLUG"""
import sys,os,math,io,json,subprocess
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import base
from base import W,H,F,SR,CWD
CY,PK,YE,WH,GR,DM=(.20,.84,.84),(1,.18,.50),(1,.82,.12),(.95,.96,1),(.25,.90,.50),(.42,.46,.56)
g=9.81
_t={}
def tex(s,size,col):
    """LaTeX-style text -> cairo surface"""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, cairocffi as cairo
    k=(s,size,col)
    if k not in _t:
        matplotlib.rcParams.update({'mathtext.fontset':'cm','font.family':'cmr10','axes.formatter.use_mathtext':True,'axes.unicode_minus':False})
        f=plt.figure(figsize=(.1,.1)); f.text(0,0,s,fontsize=size,color=col); b=io.BytesIO(); f.savefig(b,dpi=100,transparent=True,bbox_inches='tight',pad_inches=.06); plt.close(f); b.seek(0); _t[k]=cairo.ImageSurface.create_from_png(b)
    return _t[k]
class C:
    """small drawing helper"""
    def __init__(z):
        import cairocffi as cairo
        z.cr=cairo; z.s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); z.c=cairo.Context(z.s); z.c.set_line_cap(1); z.c.set_line_join(1)
        p=cairo.RadialGradient(540,800,60,540,900,1250); p.add_color_stop_rgb(0,.055,.065,.115); p.add_color_stop_rgb(1,.018,.020,.040); z.c.set_source(p); z.c.paint()
    def path(z,P,close=False):
        z.c.new_path(); z.c.move_to(*P[0]); [z.c.line_to(*q) for q in P[1:]]; close and z.c.close_path()
    def stroke(z,col,w=6,a=1,glow=True,dash=None):
        z.c.set_dash(dash or [])
        if glow:
            for m,b in((5,.05),(3,.09),(1.9,.14)): z.c.set_source_rgba(*col,b*a); z.c.set_line_width(w*m); z.c.stroke_preserve()
        z.c.set_source_rgba(*col,a); z.c.set_line_width(w); z.c.stroke(); z.c.set_dash([])
    def line(z,P,col,w=6,a=1,**k): z.path(P); z.stroke(col,w,a,**k)
    def circ(z,x,y,r,col,w=6,fill=.16,a=1):
        z.c.new_path(); z.c.arc(x,y,r,0,2*math.pi)
        if fill: z.c.set_source_rgba(*[.04+v*fill for v in col],a); z.c.fill_preserve()
        z.stroke(col,w,a)
    def dot(z,x,y,r,col,a=1): z.c.new_path(); z.c.arc(x,y,r,0,2*math.pi); z.c.set_source_rgba(*col,a); z.c.fill()
    def arrow(z,x0,y0,x1,y1,col,w=8,a=1):
        L=math.hypot(x1-x0,y1-y0)
        if L<14: return
        ux,uy=(x1-x0)/L,(y1-y0)/L; h=min(30,L*.5); z.line([(x0,y0),(x1-ux*h*.8,y1-uy*h*.8)],col,w,a)
        z.path([(x1,y1),(x1-ux*h-uy*h*.55,y1-uy*h+ux*h*.55),(x1-ux*h+uy*h*.55,y1-uy*h-ux*h*.55)],True); z.c.set_source_rgba(*col,a); z.c.fill()
    def text(z,s,x,y,size,col=WH,a=1,anchor='c'):
        m=tex(s,size,tuple(col)); w,h=m.get_width(),m.get_height(); x-= {'c':w/2,'l':0,'r':w}[anchor]; z.c.set_source_surface(m,x,y-h/2); z.c.paint_with_alpha(max(0,min(1,a))); return w
    def box(z,x,y,w,h,col,a=1,r=16,fill=.05):
        z.c.new_path(); p=math.pi
        for cx,cy,q in((x+w-r,y+r,-p/2),(x+w-r,y+h-r,0),(x+r,y+h-r,p/2),(x+r,y+r,p)): z.c.arc(cx,cy,r,q,q+p/2)
        z.c.close_path(); z.c.set_source_rgba(*col,fill*a); z.c.fill_preserve(); z.stroke(col,3,a,glow=False)
    def meter(z,y,label,val,frac,col,a=1,x=330,w=500):
        z.text(label,x-24,y,25,col,a,'r'); z.c.rectangle(x,y-19,w,38); z.c.set_source_rgba(.10,.12,.18,a); z.c.fill()
        f=max(0,min(1,frac)); z.c.rectangle(x,y-19,w*f,38); z.c.set_source_rgba(*col,.88*a); z.c.fill(); z.c.rectangle(x+w*f-3,y-24,5,48); z.c.set_source_rgba(*WH,a); z.c.fill(); z.text(val,x+w+22,y,25,WH,a,'l')
    def image(z):
        from PIL import Image
        b=np.frombuffer(z.s.get_data(),'u1').reshape(H,z.s.get_stride()//4,4)[:,:W,[2,1,0]]; return Image.fromarray(b.copy())
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def frame_ui(c,title,boxtex,a_box,think=None):
    c.text(title,540,235,50,WH); c.line([(330,292),(750,292)],CY,3)
    if think is not None and think>0:
        n=math.ceil(think); u=think-n+1; c.circ(540,392,46,YE,4,0); c.c.new_path(); c.c.arc(540,392,46,-math.pi/2,-math.pi/2+2*math.pi*u); c.stroke(YE,9); c.text(str(n),540,392,36,YE)
    if a_box>0:
        m=tex(boxtex,33,WH); w=m.get_width()+70; c.box(540-w/2,340,w,108,CY,a_box); c.text(boxtex,540,394,33,WH,a_box)
# ---------- problems: each returns draw(c,t,B) ; B = narration line times ----------
def roller(c,nm,x,y,r,ph,col):
    k=c.c; pi2=2*math.pi
    if nm=='Solid ball':                                    # shaded sphere with seams that turn in 3D
        p=c.cr.RadialGradient(x-r*.38,y-r*.42,r*.05,x-r*.1,y-r*.1,r*1.12)
        for o,m in((0,1.9),(.25,1.12),(.7,.55),(1,.16)): p.add_color_stop_rgb(o,*[min(1,v*m+(.35 if m>1.5 else 0)) for v in col])
        k.new_path(); k.arc(x,y,r,0,pi2); k.set_source(p); k.fill()
        for tilt in(.55,-.55):
            e1=np.array([1,0,0.]); e2=np.array([0,math.sin(tilt),math.cos(tilt)]); run=[]
            for q in np.linspace(0,pi2,90):
                v=math.cos(q)*e1+math.sin(q)*e2; X=v[0]*math.cos(ph)-v[1]*math.sin(ph); Y=v[0]*math.sin(ph)+v[1]*math.cos(ph)
                if v[2]>=0: run.append((x+X*r*.97,y+Y*r*.97))
                elif len(run)>1: c.line(run,(.02,.10,.13),4,.8,glow=False); run=[]
            if len(run)>1: c.line(run,(.02,.10,.13),4,.8,glow=False)
        k.new_path(); k.arc(x,y,r,0,pi2); c.stroke(col,3); c.dot(x-r*.38,y-r*.44,r*.13,(1,1,1),.85); return
    dx,dy=20,-13; hoop=nm=='Hoop'; dk=tuple(v*.38 for v in col); ri=r*.70   # flat faces with visible thickness
    for i in range(20,0,-1):
        k.new_path(); k.arc(x+dx*i/20,y+dy*i/20,r,0,pi2)
        if hoop: k.new_sub_path(); k.arc_negative(x+dx*i/20,y+dy*i/20,ri,pi2,0)
        k.set_source_rgb(*dk); k.fill()
    k.new_path(); k.arc(x+dx,y+dy,r,-2.3,.9); c.stroke(col,3,.8)
    k.new_path(); k.arc(x,y,r,0,pi2)
    if hoop: k.new_sub_path(); k.arc_negative(x,y,ri,pi2,0)
    k.set_source_rgb(*[v*.80 for v in col]); k.fill(); k.new_path(); k.arc(x,y,r,0,pi2); c.stroke(col,4)
    if hoop:
        k.new_path(); k.arc(x,y,ri,0,pi2); c.stroke(col,3,glow=False)
        for q in range(6): a=ph+q*pi2/6; c.dot(x+r*.85*math.cos(a),y+r*.85*math.sin(a),3.6,(.12,.02,.07))
    else:
        for q in(0,1): k.new_path(); k.move_to(x,y); k.arc(x,y,r*.93,ph+q*math.pi,ph+q*math.pi+math.pi/2); k.close_path(); k.set_source_rgb(*[v*.50 for v in col]); k.fill()
def race(c,t,B):
    th=math.radians(18); L=3.0; items=[('Solid ball',.4,CY),('Solid disk',.5,YE),('Hoop',1.0,PK)]; go=B[2][0]+.05; slow=1.0
    tau=max(0,t-go)/slow; px=236; r=42; tw=lambda k:math.sqrt(2*L*(1+k)/(g*math.sin(th)))
    rev=ease((t-B[4][0])/.4); frame_ui(c,'Which one wins the race?',r'$a=\dfrac{g\,\sin\theta}{1+k}$',ease((t-B[4][0])/.4),vote(c,t,B,[('Ball',CY),('Disk',YE),('Hoop',PK)]))
    for i,(nm,k,col) in enumerate(items):
        x0,y0=130,545+i*188; ex,ey=x0+L*px*math.cos(th),y0+L*px*math.sin(th)
        c.line([(x0,y0),(ex,ey)],DM,5,glow=False); c.line([(ex,ey-90),(ex,ey+16)],WH,4,.6,dash=[10,10],glow=False)
        s=min(L,.5*g*math.sin(th)/(1+k)*tau**2); done=s>=L; x,y=x0+s*px*math.cos(th)+r*math.sin(th),y0+s*px*math.sin(th)-r*math.cos(th); ph=s*px/r
        if tau>0 and not done:
            for j in range(4): c.line([(x-60-j*24,y-22+j*14-j*24*math.tan(th)),(x-60-j*24-26-s*22,y-22+j*14-(j*24+26+s*22)*math.tan(th))],col,3,.35,glow=False)
        roller(c,nm,x,y,r,ph,col)
        c.text(nm,228,y0+122,30,col,1,'l')
        if done: n=1+sum(tw(o[1])<tw(k)-1e-9 for o in items); u=ease((tau-tw(k))/.2); c.text(['1st','2nd','3rd'][n-1],ex+128,ey-48,38,col,u)
        if rev: c.text(r'$k=%s$'%{.4:r'\frac{2}{5}',.5:r'\frac{1}{2}',1.0:'1'}[k],430,y0+180,34,col,rev,'l')
    if tau>0 and t<B[4][0]:
        for i,(nm,k,col) in enumerate(items): tt=min(tau,tw(k)); v=g*math.sin(th)/(1+k)*tt; c.meter(1238+i*60,nm,'%.1f m/s'%v,v/4,col,ease(tau/.3))
    if rev:
        c.text('Energy going forward, not into spin',540,1205,28,WH,rev)
        for i,(nm,k,col) in enumerate(items): f=1/(1+k); u=ease((t-B[4][0]-.2-i*.15)/.6); c.meter(1262+i*56,nm,'%d%%'%round(100*f*u),f*u,col,rev)
def drop(c,t,B):
    sc=112; ox,oy=140,1120; hx,hy=6.6,5.0; th=math.atan2(hy,hx); X=lambda x:ox+x*sc; Y=lambda y:oy-y*sc
    fr=ease((t-B[4][0])/.4); frame_ui(c,'Where do you aim?',r'$\mathrm{both\ fall}\ \ \Delta y=\frac{1}{2}\,g\,t^{2}$',fr,(B[1][1]-t)/(B[1][1]-B[1][0])*3 if B[1][0]<=t<B[1][1] else None)
    c.line([(40,Y(0)+52),(1040,Y(0)+52)],DM,4,glow=False); [c.line([(60+i*62,Y(0)+54),(36+i*62,Y(0)+78)],DM,2,.6,glow=False) for i in range(16)]
    shots=[(B[2][0]+.1,B[3][0],15.0),(B[3][0]+.25,B[4][0]+.1,9.6),(B[4][0]+.3,B[5][0],11.5)]; cur=next((q for q in reversed(shots) if t>=q[0] and t<q[1]),None)
    tm=0; v=15.0
    if cur: v=cur[2]; T=hx/(v*math.cos(th)); tm=min(T,(t-cur[0])*(.36 if cur is not shots[2] else .4)); hit=(t-cur[0])*(.36 if cur is not shots[2] else .4)>=T
    else: hit=False
    c.line([(X(0),Y(0)),(X(hx),Y(hy))],WH,3,.55,glow=False,dash=[14,14])
    d=.5*g*tm*tm; dx=v*math.cos(th)*tm; dy=v*math.sin(th)*tm-d
    if cur:
        P=[(X(v*math.cos(th)*q),Y(v*math.sin(th)*q-.5*g*q*q)) for q in np.linspace(0,max(tm,1e-3),40)]; c.line(P,YE,5)
        lx,ly=X(dx),Y(v*math.sin(th)*tm)
        if d*sc>16:
            c.arrow(lx,ly,lx,Y(dy)-20,PK,6); c.arrow(X(hx),Y(hy),X(hx),Y(hy-d)-34,PK,6)
            if d*sc>70 and not hit: c.text(r'$\frac{1}{2}gt^2$',lx-62,(ly+Y(dy))/2,27,PK); 
            if d*sc>70: c.text(r'$\frac{1}{2}gt^2$',X(hx)+68,(Y(hy)+Y(hy-d))/2,27,PK)
    c.line([(X(hx)-60,Y(hy)-58),(X(hx)+60,Y(hy)-58)],DM,8,glow=False)
    if tm==0: c.line([(X(hx),Y(hy)-56),(X(hx),Y(hy)-32)],DM,4,glow=False)
    ax,ay=X(hx),Y(hy-d); c.circ(ax,ay,34,GR if not hit else YE,6,.3); c.line([(ax,ay-34),(ax+10,ay-52)],GR,5,glow=False)
    c.c.save(); c.c.translate(X(0),Y(0)); c.c.rotate(-th); c.box(-70,-24,130,48,CY,1,12,.2); c.c.restore(); c.circ(X(0)-8,Y(0)+22,28,CY,6,.2)
    if cur and not hit: c.circ(X(dx),Y(dy),13,YE,5,1)
    if hit:
        q=(t-cur[0])-hx/(v*math.cos(th))/(.36 if cur is not shots[2] else .4); u=min(1,q/.35)
        if u<1: [c.line([(ax+math.cos(a)*(40+60*u),ay+math.sin(a)*(40+60*u)),(ax+math.cos(a)*(58+95*u),ay+math.sin(a)*(58+95*u))],YE,6,1-u) for a in np.arange(0,6.28,.63)]
        c.text('HIT',ax-10,ay+78,40,YE,ease(q/.15))
    if cur: a=ease((t-B[2][0])/.3); c.meter(1290,'Ball drop','%.2f m'%d,d/3.6,YE,a); c.meter(1352,'Apple drop','%.2f m'%d,d/3.6,GR,a); c.text(r'$\mathrm{launch\ speed}\ v=%.1f\ \mathrm{m/s}$'%v,540,Y(0)+108,28,CY,a)
    if t>=B[5][0]: a=ease((t-B[5][0])/.3); c.text(r'$\mathrm{Moon:}\ g=1.62\ \mathrm{m/s^2}$',540,1255,38,CY,a); c.circ(200,640,62,WH,5,.35,a); c.circ(178,622,13,WH,3,.1,a); c.circ(222,660,9,WH,3,.1,a)
_lp={}; AN=math.radians(65); TN=math.tan(AN)
def looptraj(h,R=1.0):
    if h in _lp: return _lp[h]
    # frictionless slider: ramp (45 deg) -> flat -> loop -> flat exit
    P=[];s0=(h)*math.sqrt(2); x=-1.5-h/TN; y=h; v=1e-3; dt=1/480; phase=0; phi=0; tt=0; N=1.0; vx=vy=0; t=0
    while t<9:
        P.append((x,y,v,N,phase))
        if phase==0:
            v+=g*math.sin(AN)*dt; x+=v*math.cos(AN)*dt; y-=v*math.sin(AN)*dt; N=math.cos(AN)
            if y<=0: y=0; phase=1; v=math.sqrt(2*g*h)
        elif phase==1:
            x+=v*dt; N=1
            if x>=0: phase=2
        elif phase==2:
            phi+=v/R*dt; y=R*(1-math.cos(phi)); x=R*math.sin(phi); v=math.sqrt(max(0,2*g*(h-y))); N=v*v/(g*R)+math.cos(phi)
            if N<-1e-6 : phase=4; vx,vy=v*math.cos(phi),v*math.sin(phi); N=0
            if phi>=2*math.pi: phase=3; y=0
        elif phase==3: x+=v*dt; N=1
        elif phase==4:
            vy-=g*dt; x+=vx*dt; y+=vy*dt; v=math.hypot(vx,vy); N=0
            if y<=.0: y=0; phase=5; v=0
        t+=dt
        if phase==5: P.append((x,y,0,0,5)); break
    _lp[h]=P; return P
def loop(c,t,B):
    R=1.0; sc=226; ox,oy=706,1150; X=lambda x:ox+x*sc; Y=lambda y:oy-y*sc
    fr=ease((t-B[4][0])/.4); frame_ui(c,'How high to survive the loop?',r'$v_{top}^{2}=gR\ \ \Rightarrow\ \ h=\frac{5}{2}R$',fr,(B[1][1]-t)/(B[1][1]-B[1][0])*3 if B[1][0]<=t<B[1][1] else None)
    second=t>=B[3][0]; h=2.52 if second else 2.0; t0=B[3][0]+.15 if second else B[2][0]+.05; tau=max(0,t-t0)*.72; P=looptraj(h); ask=t<B[2][0] or t>=B[5][0]
    if B[4][0]<=t<B[5][0]: j=next(j for j,q in enumerate(P) if q[4]==2); u=(t-B[4][0])/(B[5][0]-B[4][0]); e=next(j for j,q in enumerate(P) if q[4]==3); tau=(j+(e-j)*(.12+.76*u))/480
    if t>=B[5][0]: tau=0
    i=min(len(P)-1,int(tau*480)); x,y,v,N,ph=P[i]
    lab=2.5 if second else 2.0; rx=lambda q:-1.5-q/TN
    c.line([(X(rx(2.75)),Y(2.75)),(X(-1.5),Y(0)),(1060,Y(0))],CY,6); c.c.new_path(); c.c.arc(X(0),Y(R),R*sc,0,2*math.pi); c.stroke(CY,6)
    c.line([(40,Y(2)),(X(0),Y(2))],WH,3,.35,glow=False,dash=[10,12]); c.text('top of loop',X(0)+120,Y(2)-36,24,DM,1)
    hx=X(-1.24); c.arrow(hx,Y(0)-6,hx,Y(h),PK,6); c.text('$h=\\ ?$' if ask else r'$h=%sR$'%('2' if not second else r'\frac{5}{2}'),hx+10,Y(h)-38,34,PK)
    c.line([(X(0),Y(R)),(X(R*.7),Y(R+R*.7))],WH,3,.7,glow=False); c.text('$R$',X(.28),Y(R+.52),30,WH)
    T=[(X(q[0]),Y(q[1])) for q in P[max(0,i-150):i+1:6]]
    if len(T)>1: c.line(T,YE,5,.55)
    if ph==2: n=(-math.sin(math.atan2(x,R-y)),0); ux,uy=-x/R,(R-y)/R
    elif ph==0: ux,uy=math.sin(AN),math.cos(AN)
    else: ux,uy=0,1
    bx,by=X(x)+ux*20,Y(y)-uy*20
    if t>=B[5][0]: q=t*3; c.circ(bx,by,20,YE,5,.3); [c.line([(bx,by),(bx+15*math.cos(q+m),by+15*math.sin(q+m))],YE,3,glow=False) for m in(0,2.09,4.19)]
    else: c.c.save(); c.c.translate(bx,by); c.c.rotate(math.atan2(ux,uy)); c.box(-26,-17,52,31,YE,1,8,.55); c.c.restore()
    if ph==2 and N>.12: c.arrow(bx,by,bx+ux*min(150,N*26),by-uy*min(150,N*26),GR,6)
    if ph>=4: c.text('FALLS OFF',X(0),Y(R)+60,40,PK,ease((tau*480-next(j for j,q in enumerate(P) if q[4]==4))/480/.15))
    if second and ph==3 and t<B[4][0]: c.text('MAKES IT',X(0),Y(R)+60,40,GR,ease((tau-next(j for j,q in enumerate(P) if q[4]==3)/480)/.15))
    if B[2][0]<=t<B[5][0]: a=ease((t-B[2][0])/.3); c.meter(1275,'Speed','%.1f m/s'%v,v/7.2,YE,a); c.meter(1340,'Track push',r'$%.1f\,mg$'%max(0,N),N/6.2,GR if N>.02 else PK,a)
def vote(c,t,B,opts):
    """countdown value + 'comment' prompt during the guess line (B[1])"""
    if B[1][0]<=t<B[1][1]:
        a=ease((t-B[1][0])/.3); c.text('Comment your guess:',540,1262,30,WH,a); w=230
        for i,(l,col) in enumerate(opts): x=540+(i-(len(opts)-1)/2)*w; c.box(x-88,1300,176,82,col,a,18,.14); c.text(l,x,1341,36,col,a)
        return (B[1][1]-t)/(B[1][1]-B[1][0])*3
_pt={}
def tracks():
    if _pt: return _pt
    R=3/math.pi; Hh=2*R; q=np.linspace(0,math.pi,1500); cyc=np.c_[R*(q-np.sin(q)),R*(1-np.cos(q))]
    st=np.c_[np.linspace(0,3,1500),np.linspace(0,Hh,1500)]
    r=.3; x0=.10; a=np.linspace(math.pi,math.pi/2,300); L=np.r_[np.c_[np.linspace(0,x0,700),np.linspace(0,Hh-r,700)],np.c_[x0+r+r*np.cos(a),Hh-r+r*np.sin(a)],np.c_[np.linspace(x0+r,3,700),np.full(700,Hh)]]
    for k,P_ in(('A',st),('B',cyc),('C',L)):
        v=np.sqrt(2*g*np.maximum(P_[:,1],0)); ds=np.hypot(*np.diff(P_,axis=0).T); T=np.r_[0,np.cumsum(2*ds/np.maximum(v[1:]+v[:-1],1e-6))]; _pt[k]=(P_,T,v)
    assert _pt['B'][1][-1]<_pt['C'][1][-1]<_pt['A'][1][-1]
    # equal-time property used in the closing question
    i=900; v=np.sqrt(2*g*(cyc[i:,1]-cyc[i,1])); ds=np.hypot(*np.diff(cyc[i:],axis=0).T); T2=np.cumsum(2*ds/np.maximum(v[1:]+v[:-1],1e-6))[-1]; assert abs(T2/_pt['B'][1][-1]-1)<.02,T2
    return _pt
def fastest(c,t,B):
    K=tracks(); col=dict(A=CY,B=YE,C=PK); sc=278; X=lambda x:130+x*sc; Y=lambda y:560+y*sc; go=B[2][0]+.25; tau=max(0,t-go)*.36; last=t>=B[5][0]
    frame_ui(c,'Which path is fastest?',r'$\mathrm{fastest\ curve:\ a\ cycloid}$',ease((t-B[4][0])/.4),vote(c,t,B,[('A',CY),('B',YE),('C',PK)]))
    c.line([(X(3),Y(1.91)-74),(X(3),Y(1.91)+26)],WH,4,.7,glow=False,dash=[10,10])
    order=sorted('ABC',key=lambda k:K[k][1][-1])
    for k in 'CAB':
        a=.16 if last and k!='B' else 1; P_=K[k][0]; c.line([(X(x),Y(y)) for x,y in P_[::12]]+[(X(3),Y(P_[-1,1]))],col[k],6,a)
        if not last: lx,ly=dict(A=(1.72,.86),B=(1.10,1.24),C=(.42,1.66))[k]; c.text(k,X(lx),Y(ly),40,col[k])
    if last:
        for nm,i in(('start',0),('halfway',900)):
            x,y=K['B'][0][i]; b=5*math.sin(t*6); c.circ(X(x)+22,Y(y)-24+b*.3,24,YE if i==0 else GR,5,.3)
        x,y=K['B'][0][900]; c.arrow(X(x)+150,Y(y)-150,X(x)+58,Y(y)-58,GR,7); c.text('start here',X(x)+190,Y(y)-180,30,GR)
        return
    for j,k in enumerate('ACB'):
        P_,T,v=K[k]; i=min(len(T)-1,int(np.searchsorted(T,tau))); x,y=P_[i]; d=P_[min(i+1,len(P_)-1)]-P_[max(i-1,0)]; n=np.array([d[1],-d[0]])/max(1e-9,np.hypot(*d)); bx,by=X(x)+n[0]*22,Y(y)+n[1]*22
        if tau==0: bx,by=X(0)+[-44,0,44][j],Y(0)-40
        if tau>0 and i<len(T)-1: q=[tuple((X(a),Y(b))) for a,b in P_[max(0,i-170):i+1:10]]; len(q)>1 and c.line(q,WH,4,.5,glow=False)
        c.circ(bx,by,22,col[k],5,.5)
        if tau>=T[-1]: r=order.index(k); c.text(k+'  '+['1st','2nd','3rd'][r],X(3)-10,Y(1.91)-250+r*58,36,col[k],ease((tau-T[-1])/.05),'r')
        if tau>0: a=ease((t-go)/.3); c.meter(1218+'ABC'.index(k)*58,'Speed '+k,'%.1f m/s'%v[i],v[i]/6.6,col[k],a)
def dropshoot(c,t,B):
    Hh=4.0; vx=5.6; sc=140; X=lambda x:190+x*sc; Y=lambda y:560+y*sc; go=B[2][0]+.3; T=math.sqrt(2*Hh/g); tau=min(T,max(0,t-go)*.40); last=t>=B[5][0]; tau=0 if last else tau
    frame_ui(c,'Which lands first?',r'$t=\sqrt{2h/g}$',ease((t-B[4][0])/.4),vote(c,t,B,[('A',CY),('B',PK),('Tie',YE)]))
    c.line([(40,Y(Hh)+26),(1040,Y(Hh)+26)],DM,5,glow=False); [c.line([(60+i*62,Y(Hh)+28),(36+i*62,Y(Hh)+52)],DM,2,.6,glow=False) for i in range(16)]
    c.line([(X(-.95),Y(0)+30),(X(-.2),Y(0)+30)],DM,8,glow=False); y=.5*g*tau**2
    if t>=go and not last:
        for q in np.arange(0,tau+1e-6,T/6):
            yy=.5*g*q*q; c.line([(X(0),Y(yy)),(X(vx*q),Y(yy))],WH,2,.30,glow=False,dash=[8,10]); c.circ(X(0),Y(yy),24,CY,3,0,.35); c.circ(X(vx*q),Y(yy),24,PK,3,0,.35)
    a=1 if not last else .25
    c.circ(X(0),Y(y),26,CY,6,.35); c.circ(X(vx*tau)+(56 if tau==0 else 0),Y(y),26,PK,6,.35)
    c.text('A',X(0)-58,Y(y)-4,38,CY); c.text('B',X(vx*tau)+(56 if tau==0 else 0),Y(y)-62,38,PK)
    if tau==0: c.arrow(X(0)+100,Y(0),X(0)+260,Y(0),PK,7); c.text('shot sideways' if not last else 'a bullet?',X(0)+400,Y(0),30,PK); c.arrow(X(0),Y(0)+44,X(0),Y(0)+170,CY,7); c.text('dropped',X(0)+24,Y(0)+215,30,CY,1,'l')
    if tau>=T: u=ease((t-go-T/.40)/.15); c.text('TIE',860,Y(1.0),74,YE,u)
    if t>=go and not last: a=ease((t-go)/.3); v=g*tau; c.meter(1232,'A falling','%.1f m/s'%v,v/9.6,CY,a); c.meter(1290,'B falling','%.1f m/s'%v,v/9.6,PK,a); c.meter(1348,'B sideways','%.1f m/s'%vx,vx/9.6,YE,a)
def tennewton(c,t,B):
    m,F_=1.0,10.0; M=F_/g; aA=F_/m; aB=F_/(m+M); D=1.25; sc=440; go=B[2][0]+.25; tau=max(0,t-go)*.20; last=t>=B[5][0]; tau=0 if last else tau; x0=170; Lx=x0+D*sc
    frame_ui(c,'Same 10 newtons. Who wins?',r'$a_A=\frac{F}{m}\quad\ \ a_B=\frac{F}{m+M}$',ease((t-B[4][0])/.4),vote(c,t,B,[('A',CY),('B',PK),('Tie',YE)]))
    for k,yy,a,col in(('A',660,aA,CY),('B',905,aB,PK)):
        s=min(D,.5*a*tau**2); done=s>=D and tau>0; x=x0+s*sc; v=a*min(tau,math.sqrt(2*D/a)); gh=.18 if last and k=='A' else 1
        c.line([(60,yy+44),((900 if k=='A' else 868),yy+44)],DM,6,gh,glow=False); c.line([(Lx+62,yy-70),(Lx+62,yy+40)],WH,4,.6*gh,glow=False,dash=[10,10])
        ex=x+62+ (0)
        if k=='A':
            c.line([(ex,yy-12),(ex+52,yy-12)],WH,4,gh,glow=False); c.arrow(ex+52,yy-12,ex+165,yy-12,YE,11,gh); c.text('10 N',ex+105,yy-58,32,YE,gh)
        else:
            py=yy-12; c.line([(ex,py),(900,py)],WH,4,glow=False); c.circ(900,py+32,32,DM,6,.2); wy=py+105+s*sc*.19; big=last; w=48 if not big else 92; c.line([(932,py+32),(932,wy)],WH,4,glow=False); c.box(932-w,wy,2*w,72 if not big else 130,YE,1,10,.25); c.text('10 N' if not big else 'x 1000',932,wy+(36 if not big else 65),28 if not big else 34,YE)
            if t>=B[4][0] and not last: c.text(r'$\mathrm{pull\ on\ cart}\approx 5\ \mathrm{N}$',360,yy+92,32,PK,ease((t-B[4][0]-1.2)/.4))
        c.box(x-62,yy-48,124,70,col,gh,14,.28); c.text(k,x,yy-14,38,col,gh)
        for w in(-34,34): c.circ(x+w,yy+26,17,col,5,.2,gh); q=s*sc/17; c.line([(x+w,yy+26),(x+w+13*math.cos(q),yy+26+13*math.sin(q))],col,3,gh,glow=False)
        if done: tt=(tau-math.sqrt(2*D/a))/.03; c.text('1st' if k=='A' else '2nd',x-150,yy-16,44,col,ease(tt))
        if tau>0: c.meter((1262 if k=='A' else 1326),'Speed '+k,'%.1f m/s'%v,v/5.4,col,ease((t-go)/.3))
_sb={}
def stackpath():
    """basketball + tennis ball dropped 1 m, perfect bounces, no air. h = tennis height above the basketball's resting top, b = basketball height off the floor"""
    if _sb: return _sb['P']
    M,m=.600,.058; h=b=1.0; vh=vb=0.0; dt=1/4000; P=[]; hit=None; t=0
    while t<3.2:
        P.append((h,b,vh,vb)); vh-=g*dt; vb-=g*dt; h+=vh*dt; b+=vb*dt
        if b<=0 and vb<0: b=0; vb=-vb
        if h<=b and vh<vb:
            h=b; vh,vb=((m-M)*vh+2*M*vb)/(M+m),((M-m)*vb+2*m*vh)/(M+m)
            if hit is None: hit=t
        t+=dt
    k=(3*M-m)/(M+m); pk=max(range(len(P)),key=lambda i:P[i][0]); assert abs(P[pk][0]-k*k)<.06 and 6.8<k*k<7.2,(P[pk][0],k*k)
    _sb.update(P=P,hit=hit,peak=pk*dt); return P
OR,TB=(1,.50,.12),(.80,.95,.18)
def bball(c,x,y,r,ph=0):
    k=c.c; p=c.cr.RadialGradient(x-r*.38,y-r*.42,r*.05,x-r*.1,y-r*.1,r*1.12)
    for o,m in((0,1.5),(.3,1.0),(.75,.70),(1,.35)): p.add_color_stop_rgb(o,*[min(1,v*m) for v in OR])
    k.new_path(); k.arc(x,y,r,0,2*math.pi); k.set_source(p); k.fill(); k.save(); k.new_path(); k.arc(x,y,r,0,2*math.pi); k.clip(); w=max(2,r*.055); dk=(.12,.05,.02)
    k.translate(x,y); k.rotate(ph); c.line([(-r,0),(r,0)],dk,w,glow=False); c.line([(0,-r),(0,r)],dk,w,glow=False)
    for q in(-1,1): k.new_path(); k.arc(q*r*1.25,0,r*.85,0,2*math.pi); c.stroke(dk,w,glow=False)
    k.restore(); k.new_path(); k.arc(x,y,r,0,2*math.pi); c.stroke(OR,3)
def tball(c,x,y,r):
    k=c.c; k.new_path(); k.arc(x,y,r,0,2*math.pi); k.set_source_rgb(*TB); k.fill(); k.save(); k.new_path(); k.arc(x,y,r,0,2*math.pi); k.clip()
    for q in(-1,1): k.new_path(); k.arc(x+q*r*1.3,y,r*.95,0,2*math.pi); c.stroke((1,1,1),max(2,r*.13),glow=False)
    k.restore(); k.new_path(); k.arc(x,y,r,0,2*math.pi); c.stroke(TB,3)
def camera(c,t,shots):
    """shots: (start, (zoom,x,y), (zoom,x,y)) in time order; centers x,y in the scene area. Call c.c.restore() before drawing meters."""
    i=max(j for j,q in enumerate(shots) if q[0]<=t or j==0); a=shots[i]; e=shots[i+1][0] if i+1<len(shots) else a[0]+3; u=ease((t-a[0])/(e-a[0])); z,x,y=[p+(q-p)*u for p,q in zip(a[1],a[2])]
    c.c.save(); c.c.rectangle(0,450,W,750); c.c.clip(); c.c.translate(540,830); c.c.scale(z,z); c.c.translate(-x,-y); return z
def stack(c,t,B):
    P=stackpath(); go=B[2][0]+.25; hit,pk=_sb['hit'],_sb['peak']; gy=1165; X=400; f1=hit/.40
    u=max(0,t-go); tau=u*.40 if u<f1 else hit+(u-f1)*.62; tau=min(tau,pk); last=t>=B[5][0]; why=B[4][0]<=t<B[5][0]
    frame_ui(c,'How high does it bounce?',r'$v\approx 2.65\,v_0\ \ \Rightarrow\ \ h\approx 7\,h_0$',ease((t-B[4][0])/.4) if not last else 0,vote(c,t,B,[('Same',CY),('3x',PK),('7x',YE)]))
    b0,b1,b2,b4,b5=B[0][0],B[1][0],B[2][0],B[4][0],B[5][0]; wide=(1,540,830); hx=go+f1; q0=(b1-b0)/3; q1=(b2-b1)/4; m=(b5-b4)
    zm=camera(c,t,[(b0,(2.05,330,625),(1.85,330,630)),(b0+q0,(1,540,830),(1.08,540,830)),(b0+2*q0,(1.12,545,800),(1.24,545,760)),
      (b1,(1.24,545,760),(1.12,545,790)),(b1+q1,(2.8,X,620),(3.1,X,615)),(b1+2*q1,(1.9,330,635),(2.0,330,635)),(b1+3*q1,wide,(1.15,545,810)),
      (go,(1.1,500,830),(1.1,500,830)),(hx-.25,(1.8,X,960),(2.4,X,1015)),(hx+.03,wide,(1.04,540,832)),(hx+1.1,(1.7,X+130,690),(1.6,X+130,700)),(go+f1+(pk-hit)/.62-.1,wide,(1.04,530,832)),
      (B[3][0]+.3,(2.0,X+10,640),(2.1,X+10,640)),(B[3][0]+1.4,wide,(1.06,540,838)),
      (b4,(1.0,540,830),(1.06,560,835)),(b4+m*.28,(1.15,625,870),(1.2,625,870)),(b4+m*.5,wide,wide),(b4+m*.75,(1.4,690,670),(1.5,700,650)),
      (b5,(1.5,560,900),(1.4,560,800)),(b5+1.1,wide,(1.08,540,830)),(b5+2.1,(1.8,600,650),(1.95,600,650))])
    c.line([(-300,gy),(1380,gy)],DM,6,glow=False); [c.line([(80+i*62,gy+2),(56+i*62,gy+26)],DM,2,.6,glow=False) for i in range(16)]
    if last:
        b=6*math.sin(t*6); r1,r2,r3=120,62,30; y=gy-70+b; bball(c,540,y-r1,r1); tball(c,540,y-2*r1-r2,r2); c.circ(540,y-2*r1-2*r2-r3,r3,PK,6,.9)
        c.text('?',760,y-2*r1-2*r2-r3,90,PK); c.arrow(540,y-2*r1-2*r2-2*r3-16,540,y-2*r1-2*r2-2*r3-130-16*math.sin(t*6),PK,8); c.c.restore(); return
    if why:                                                  # slow close-up of the double hit
        w=(t-B[4][0])/(B[4][1]-B[4][0]); R,r=170,74; by=gy; a=.50
        lift=0 if w<a else (w-a)/(1-a); up=min(1,w/.28)
        if w<.28: hb,ht=(1-up)*110,(1-up)*110+0
        elif w<a: q=(w-.28)/(a-.28); hb=34*q; ht=34*q+70*(1-q)*(q>0)*min(1,q*6)
        else: hb=34+lift*60; ht=34+lift*165
        cy=by-R-hb; ty=by-2*R-ht-r; bball(c,X+60,cy,R); tball(c,X+60,ty,r); ax=X+60+R+70
        if w<.28: c.arrow(ax,cy-60,ax,cy+60,CY,9); c.text('$v_0$',ax+46,cy,40,CY,1,'l'); c.arrow(ax,ty-60,ax,ty+60,CY,9); c.text('$v_0$',ax+46,ty,40,CY,1,'l')
        elif w<a: c.arrow(ax,cy+60,ax,cy-60,OR,9); c.text('$v_0$ up',ax+46,cy,40,OR,1,'l'); c.arrow(ax,ty-60,ax,ty+60,CY,9); c.text('$v_0$ down',ax+46,ty,40,CY,1,'l')
        else: z_=min(1,lift*4); c.arrow(ax,ty+100,ax,ty+100-190*z_,TB,13); c.text(r'$2.65\,v_0$ up',ax+46,ty,44,TB,z_,'l')
        c.c.restore(); return
    h,b,vh,vb=P[min(len(P)-1,int(tau*4000))]; mx=max(1.0,h) if tau>hit else 1.0
    s=min(455,610/(mx+.42)); Rd=max(.12*s,30); rd=max(.034*s,19) if tau>hit else max(.034*s,24); base_=gy-2*Rd; Y=lambda q:base_-q*s
    if tau==0: y0=4*math.sin(t*5); 
    else: y0=0
    for n in range(1,8):
        if Y(n)>470 and (n==1 or tau>hit): c.line([(X-90,Y(n)),(X+300,Y(n))],WH if n==1 else DM,3 if n==1 else 2,.6,glow=False,dash=[12,12]); c.text(('start height' if n==1 and tau<=hit else '%dx'%n),X+325,Y(n),34,WH if n==1 else (YE if h>=n-.02 else DM),1,'l')
    if tau>hit: c.line([(X,Y(b)),(X,Y(h))],TB,6,.45)
    bball(c,X,gy-b*s-Rd+y0,Rd,0); tball(c,X,Y(h)-rd+y0,rd)
    if tau==0 and zm<2.5: c.text('tennis ball',X-60,Y(h)-rd,34,TB,1,'r'); c.text('basketball',X-Rd-26,gy-b*s-Rd,34,OR,1,'r')
    if tau>=pk: v=ease((t-go-f1-(pk-hit)/.62)/.18); c.text('7x',X-150,Y(h)+70,92,YE,v)
    c.c.restore()
    if tau>0: a=ease((t-go)/.3); c.meter(1245,'Tennis','%.1f m/s'%abs(vh),abs(vh)/12.4,TB,a); c.meter(1310,'Basket','%.1f m/s'%abs(vb),abs(vb)/12.4,OR,a); c.text('perfect bounces, no air',540,1372,25,DM,a)
P={
'stacked-balls':dict(draw=stack,music='heist',hit=(2,0),lines=[("Put a tennis ball on a basketball, and drop them together.",.15),("How high does the tennis ball bounce?",2.5),("Watch.",3.75),("Seven times higher than where it started.",.35),("The basketball bounces first, and slams into it on the way up.",.75),("So what happens if you stack three balls?",1.0)]),
'fastest-path':dict(draw=fastest,music='dark-beat',hit=(2,0),lines=[("Three tracks. Same start, same finish.",.15),("Which ball gets there first?",2.4),("Go!",3.55),("The curve wins, even though it's longer than the straight line.",.3),("It drops early, so it's fast for the whole trip.",.4),("Now start a ball halfway down the curve. Does it take less time, more time, or the same?",1.0)]),
'drop-vs-shoot':dict(draw=dropshoot,music='cinematic',hit=(2,0),lines=[("One ball is dropped. One is shot sideways, at the same instant.",.15),("Which one hits the ground first?",2.4),("Watch.",2.3),("It's a tie. Exactly the same time.",.35),("Moving sideways doesn't slow down the fall.",.4),("So would a bullet hit the ground with a dropped ball?",1.0)]),
'ten-newtons':dict(draw=tennewton,music='heist',hit=(2,0),lines=[("Two identical carts, both pulled by ten newtons. But B uses a hanging weight.",.15),("Which cart wins?",2.6),("Go!",3.5),("Cart A wins, and it's not even close.",.35),("The weight has to pull itself along too. So cart B only feels about five newtons.",.5),("But what if the weight was a thousand times heavier?",1.0)]),
'rolling-race':dict(draw=race,music='dark-beat',hit=(2,0),title='Which One Wins? Almost Everyone Gets This Wrong',lines=[
 ("Same mass, same size, same ramp. A ball, a disk, and a hoop.",.15),("Which one gets to the bottom first?",2.0),("They all start together.",2.1),("The ball wins. The hoop comes last.",.3),("The hoop spends half its energy just spinning.",.4),("So would a heavier ball be even faster?",.9)],pin='No! Mass cancels out. Only the shape matters.'),
'falling-apple':dict(draw=drop,music='heist',hit=(2,0),title='The Apple Drops The Instant You Shoot',lines=[
 ("An apple drops the exact instant you shoot at it.",.15),("Do you aim above it, below it, or right at it?",2.0),("Right at it.",2.0),("Even with a slower shot, it still hits.",2.0),("Gravity pulls both down by the same amount.",.5),("So what if you did this on the moon?",1.1)],pin='Still a hit. Weaker gravity, but it is weaker for both of them. (Ignoring air resistance.)'),
'loop-height':dict(draw=loop,music='cinematic',hit=(3,0),title='How High Do You Have To Start?',lines=[
 ("A cart slides down a ramp into a loop. No friction.",.15),("How high does it have to start to make it around?",2.0),("As high as the loop? It falls off.",1.7),("You need two and a half times the radius.",2.3),("At the top, it has to be moving fast enough to stay pressed to the track.",.5),("Now, would a rolling ball need more height, or less?",.9)],pin='More: 2.7R for a solid ball. Some of its energy goes into spinning.')}
def story(k):
    d=os.path.join(CWD,'work',k); os.makedirs(d,exist_ok=True); p=P[k]; return dict(slug=k,speed=1.12,lines=[dict(say=a,gap=b) for a,b in p['lines']],music=p['music'],music_level=.055),d,p
class V(base.Film):
    def __init__(z,s,d,p):
        import glob
        from PIL import ImageFont
        z.s,z.d,z.p=s,d,p; z.B=json.load(open(d+'/beats.json')); z.L=z.B[-1][1]; z.hit=z.B[p['hit'][0]][p['hit'][1]]
        f=ImageFont.truetype(glob.glob('/usr/share/fonts/**/Montserrat[[]wght[]].ttf',recursive=True)[0],64); f.set_variation_by_axes([850]); z.f=f; z.C=[]
        for (a,b),l in zip(z.B,s['lines']):
            e=b-l['gap']+.1; ch=[];cur=''
            for w in l['say'].split():
                if cur and (len(cur)+len(w)>24 or cur[-1] in '.?!'): ch.append(cur);cur=w
                else: cur=(cur+' '+w).strip()
            ch.append(cur); n=[len(q)+3 for q in ch]; t=a
            for q,m in zip(ch,n): u=t+(e-a)*m/sum(n); z.C.append((t,u,q)); t=u
            z.C[-1]=(z.C[-1][0],min(b,e+.5),z.C[-1][2])
    def frame(z,i):
        from PIL import ImageDraw
        t=i/F; c=C(); z.p['draw'](c,t,z.B); im=c.image(); d=ImageDraw.Draw(im)
        for a,b,q in z.C:
            if a<=t<b: d.text((540,1462),q,font=z.f,fill='white',anchor='mm',stroke_width=5,stroke_fill=(5,6,14))
        return im
def go(k,mode):
    from PIL import Image
    s,d,p=story(k); base.voice(s,d); z=V(s,d,p)
    if mode=='stills':
        T=[x for a,b in z.B for x in(a+(b-a)*.35,a+(b-a)*.9)]; o=Image.new('RGB',(330*6,586*2))
        for i,t in enumerate(T): o.paste(z.frame(int(t*F)).resize((330,586),Image.LANCZOS),(330*(i%6),586*(i//6)))
        o.save(d+'/stills.png'); return
    z.audio(d+'/mix.wav'); os.makedirs(CWD+'/out',exist_ok=True); o=f'{CWD}/out/physics-{k}.mp4'; tmp=d+'/tmp.mp4'
    q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',d+'/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),'-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    for i in range(round(z.L*F)): q.stdin.write(z.frame(i).tobytes())
    q.stdin.close(); assert q.wait()==0; os.rename(tmp,o); print('MADE',o,f'{z.L:.1f}s'); print('HEARD:',base.hear(o))
if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[1] in('stills','render'): go(sys.argv[2],sys.argv[1])
    elif sys.argv[1:]==['setup']: base.setup(); subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages','matplotlib','cairocffi'],check=True)
    else: print(__doc__,list(P))
