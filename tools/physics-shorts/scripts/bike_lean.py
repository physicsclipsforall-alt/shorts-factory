#!/usr/bin/env python3
"""Lean a bike by its seat: the front wheel turns into the lean. 60 fps.  bike_lean.py stills | render
3D bike, 72 degree head angle, 6 cm trail. Steering is a damped pendulum about the tilted steering axis, driven by lean and by wheel flop."""
import sys,os,math,json,subprocess
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import base
from base import W,H,F,SR,CWD
from duck_loop import D,font,ease,hx,INK
SLUG='bike-lean'; RW=.34; BETA=math.radians(18); TRAIL=.06; AX=np.array([-math.sin(BETA),0,math.cos(BETA)]); FX=.55; RX=-.52; A0=np.array([FX+TRAIL,0,0.])   # steering axis meets the ground TRAIL ahead of the contact
LINES=[("Nobody is touching these handlebars.",.1,['*NOBODY*','IS TOUCHING THESE','*HANDLEBARS*']),
 ("Lean the bike left. Does the front wheel turn left, right, or stay straight?",.3,['LEAN THE BIKE *LEFT*','DOES THE','*FRONT WHEEL*','TURN *LEFT,*','*RIGHT,*','OR STAY *STRAIGHT?*']),
 ("Left. All by itself.",.75,['*LEFT!*','ALL BY *ITSELF*']),
 ("The tire touches the ground behind its hinge, so the lean swings it around.",.3,['THE TIRE TOUCHES','THE GROUND','*BEHIND*','ITS *HINGE*','SO THE *LEAN*','SWINGS IT AROUND']),
 ("So can a bike stay up with no rider?",.4,['SO CAN A BIKE','*STAY UP*','WITH *NO RIDER?*'])]
def steer(lean,T,d0=0.):
    """steer angle over time for lean(t)"""
    d=d0; w=0; out=[]; dt=1/960
    for i in range(int(T*960)+2):
        p=lean(i*dt); w+=(26*(math.sin(p)*math.cos(d)+.30*math.cos(p)*math.sin(BETA)*math.sin(d))-5.5*w)*dt; d+=w*dt
        if abs(d)>.80: d=math.copysign(.80,d); w*=-.25
        out.append(d)
    return out
S=steer(lambda t:math.radians(20)*ease(t/.45),3.0); assert S[-1]>.5 and steer(lambda t:-math.radians(20)*ease(t/.45),3.0)[-1]<-.5      # turns toward the lean, both ways
def rot(P,k,a): P=np.asarray(P,float); return P*math.cos(a)+np.cross(k,P)*math.sin(a)+np.outer(P@k,k)*(1-math.cos(a))
class Cam:
    def __init__(z,az,el,dist,tgt,fov=34,roll=0):
        a,e=math.radians(az),math.radians(el); z.p=np.array(tgt)+dist*np.array([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)]); f=np.array(tgt)-z.p; z.f=f/np.linalg.norm(f); r=np.cross(z.f,[0,0,1]); z.r=r/np.linalg.norm(r); z.u=np.cross(z.r,z.f)
        c,s=math.cos(roll),math.sin(roll); z.r,z.u=z.r*c+z.u*s,z.u*c-z.r*s; z.k=W/2/math.tan(math.radians(fov/2))
    def __call__(z,P): Q=np.atleast_2d(P)-z.p; d=np.maximum(Q@z.f,.05); return np.c_[540+z.k*(Q@z.r)/d,850-z.k*(Q@z.u)/d,d]
def scene(c,cam,lean,st,roll,drop,xoff,hand,why=0,arrows=None,t=0):
    k=c.c; hor=cam(cam.p+np.array([cam.f[0],cam.f[1],0])*1e4)[0][1]; k.rectangle(0,0,W,H); c.fill(hx('#35c9f0'))
    for i,(x,y,s) in enumerate(((140,-330,1.2),(700,-470,1.6),(1000,-250,1),(420,-620,1.1))):
        X=(x+t*14)%1400-150; Y=hor+y
        for dx,dy,r in((0,0,58),(62,-24,72),(135,0,56),(62,20,60)): k.new_path(); k.arc(X+dx*s,Y+dy*s,r*s,0,7); c.fill((1,1,1))
    for i in range(-6,18): k.new_path(); k.arc((i*150-(xoff*60)%150),hor+18,105+22*(i%3),0,7); c.fill(hx(('#ff5d8f','#ff8fb0','#ff74a0')[i%3]))
    k.rectangle(0,hor,W,H-hor); c.fill(hx('#ffb02e'))
    def gl(a,b,col,w):
        n=40; L=np.linspace(0,1,n)[:,None]; P=np.array(a)*(1-L)+np.array(b)*L; Q=(P-cam.p)@cam.f; P=P[Q>.15]
        if len(P)<2: return
        q=cam(P); k.new_path(); [k.line_to(x,y) for x,y,_ in q]; k.set_source_rgba(*col,1); k.set_line_width(max(1,w*cam.k/q[:,2].mean())); k.stroke()
    o=-(xoff%.8)
    for i in range(-14,16): gl((i*.8+o,-9,0),(i*.8+o,9,0),hx('#ffc65c'),.02)
    for i in range(-11,12): gl((-9,i*.8,0),(11,i*.8,0),hx('#ffc65c'),.02)
    gl((-9,-.55,0),(14,-.55,0),(1,1,1),.05); gl((-9,.95,0),(14,.95,0),(1,1,1),.05)
    front=lambda P:rot(np.atleast_2d(P)-A0,AX,st)+A0
    world=lambda P:rot(np.atleast_2d(P),np.array([1,0,0.]),-lean)+np.array([0,0,drop])   # lean>0 tips the top toward +y, the rider's left
    J=[]
    def tube(P,col,w,tf=lambda P:P,ink=1): Q=cam(world(tf(P))); J.append((Q[:,2].mean(),Q,col,w*cam.k/Q[:,2].mean(),ink))
    sh=world([[0,0,0]])*0; 
    a=np.linspace(0,2*np.pi,61)
    # shadow
    k.new_path(); [k.line_to(x,y) for x,y,_ in cam(np.c_[.02+.95*np.cos(a),-.06+.13*np.sin(a)+.25*math.sin(lean),a*0])]; k.close_path(); c.fill((.75,.40,.05),.45*max(.3,1-drop*3))
    def wheel(cx,tf):
        P=np.c_[cx+RW*np.cos(a),a*0,RW+RW*np.sin(a)]; Q=cam(world(tf(P))); d=Q[:,2].mean(); s=cam.k/d; sp=[]
        for i in range(9): b=roll+i*2*np.pi/9; sp.append(cam(world(tf([[cx,0,RW],[cx+RW*math.cos(b),0,RW+RW*math.sin(b)]]))))
        J.append((d,('w',Q,sp),None,s,1))
    idt=lambda P:np.atleast_2d(P); wheel(RX,idt); wheel(FX,front)
    BB=[-.08,0,.28]; ST=[-.24,0,.78]; HT=A0+AX*.90; HB=A0+AX*.76; TEAL=hx('#7a3ff2')
    tube([BB,HB],TEAL,.05); tube([ST,HT-AX*.03],TEAL,.045); tube([BB,ST],TEAL,.045)
    for y in(-.06,.06): tube([[RX,y,RW],[-.10,y*.5,.28]],TEAL,.024); tube([[RX,y,RW],[-.235,y*.4,.72]],TEAL,.024)
    tube([ST,[-.275,0,.90]],hx('#d9dbe6'),.035); tube([[-.40,0,.935],[-.30,0,.94],[-.16,0,.92]],hx('#3a2a66'),.085)
    for y in(-.055,.055): tube([[FX,y,RW],A0+AX*.60+[.0,y*.9,0],A0+AX*.70+[0,y*.4,0]],hx('#ff2f7d'),.032,front)
    tube([HB-AX*.03,HT+AX*.03],hx('#ff2f7d'),.062,front); tube([HT,HT+AX*.10],hx('#d9dbe6'),.036,front); top=HT+AX*.10+[.03,0,0]
    tube([top+[-.10,-.31,.03],top+[.02,-.24,.02],top,top+[.02,.24,.02],top+[-.10,.31,.03]],hx('#d9dbe6'),.032,front)
    for s in(-1,1): tube([top+[-.15,s*.315,.03],top+[-.05,s*.30,.03]],hx('#ffe11a'),.055,front)
    cr=roll; tube([[-.08,-.07,.28],[-.08+.16*math.cos(cr),-.07,.28+.16*math.sin(cr)]],hx('#d9dbe6'),.026); tube([[-.08,.07,.28],[-.08-.16*math.cos(cr),.07,.28-.16*math.sin(cr)]],hx('#d9dbe6'),.026)
    for d,Q,col,w,ink in sorted(J,key=lambda q:-q[0]):
        if isinstance(Q,tuple):
            _,P,sp=Q
            for q in sp: k.new_path(); [k.line_to(x,y) for x,y,_ in q]; k.set_source_rgb(.93,.94,.98); k.set_line_width(max(1.5,.010*w)); k.stroke()
            for ww,cc in((.085,INK),(.052,hx('#3d2f63')),(.014,hx('#a79bd0'))): k.new_path(); [k.line_to(x,y) for x,y,_ in P]; k.close_path(); k.set_source_rgb(*cc); k.set_line_width(ww*w); k.stroke()
            x,y,_=sp[0][0]; k.new_path(); k.arc(x,y,.035*w,0,7); c.both(hx('#ffe11a'),.014*w)
        else:
            for ww,cc in((w+max(5,.022*cam.k/d),INK),(w,col)): k.new_path(); [k.line_to(x,y) for x,y,_ in Q]; k.set_source_rgb(*cc); k.set_line_width(ww); k.stroke()
    if hand:                                                            # cartoon glove on the back of the seat
        q=cam(world([[-.44,0,.96]]))[0]; s=cam.k/q[2]; k.save(); k.translate(q[0],q[1]); k.scale(s,s)
        k.move_to(-.02,0); k.line_to(-.20,-.34); k.set_source_rgb(*INK); k.set_line_width(.17); k.stroke(); k.move_to(-.02,0); k.line_to(-.20,-.34); k.set_source_rgb(*hx('#12b5a5')); k.set_line_width(.13); k.stroke()
        k.new_path(); k.arc(0,-.01,.085,0,7); c.both((1,1,1),.02)
        for i in range(4): k.move_to(-.06+i*.04,.0); k.line_to(-.055+i*.045,.085); k.set_source_rgb(*INK); k.set_line_width(.058); k.stroke()
        for i in range(4): k.move_to(-.06+i*.04,.0); k.line_to(-.055+i*.045,.085); k.set_source_rgb(1,1,1); k.set_line_width(.036); k.stroke()
        k.restore()
    def arr(a,b,col,w=18):
        p,q=cam([a])[0][:2],cam([b])[0][:2]; v=math.atan2(q[1]-p[1],q[0]-p[0])
        for ww,cc in((w+14,INK),(w,col)): k.move_to(*p); k.line_to(*q); k.set_source_rgb(*cc); k.set_line_width(ww); k.stroke()
        k.new_path(); k.move_to(q[0]+w*2.4*math.cos(v),q[1]+w*2.4*math.sin(v)); [k.line_to(q[0]+w*1.9*math.cos(v+s),q[1]+w*1.9*math.sin(v+s)) for s in(1.57,-1.57)]; k.close_path(); c.both(col,7)
    if why:
        P=cam(world([A0+AX*1.15,A0+AX*.02])); 
        for ww,cc in((20,(1,1,1)),(10,hx('#e8213f'))): k.set_dash([26,22]); k.move_to(*P[0][:2]); k.line_to(*P[1][:2]); k.set_source_rgb(*cc); k.set_line_width(ww); k.stroke(); k.set_dash([])
        for p,col in((A0,hx('#e8213f')),(front([[FX,0,0]])[0],hx('#1c7cff'))): x,y,d=cam(world([p]))[0]; k.new_path(); k.arc(x,y,24,0,7); c.both(col,8); k.new_path(); k.arc(x,y,32,0,7); k.set_source_rgb(1,1,1); k.set_line_width(5); k.stroke()
        return [tuple(cam(world([p]))[0][:2]) for p in(A0,front([[FX,0,0]])[0])]
class Show:
    def __init__(z,B):
        z.B=B; z.L=B[-1][1]; b0,b1,b2,b3,b4=z.b=[b[0] for b in B]; d0,d1,d2,d3,d4=b1-b0,b2-b1,b3-b2,b4-b3,z.L-b4; z.hit=b2+.42
        # start, (azimuth, elevation, distance, target) -> same ; azimuth 180 = straight behind
        C=(0,0,.5); HB=(.3,0,.95); FW=(.55,0,.4)
        z.cam=[(0,(128,16,2.7,(.1,0,.55)),(140,20,2.5,(.1,0,.55))),(b0+d0*.5,(28,20,1.9,HB),(48,24,1.6,HB)),
          (b1,(180,20,3.5,(0,0,.45)),(180,20,3.2,(0,0,.45))),(b1+d1*.20,(205,12,2.1,(-.2,0,.75)),(198,14,1.9,(-.2,0,.75))),(b1+d1*.42,(152,16,1.9,FW),(160,18,1.7,FW)),(b1+d1*.62,(180,32,3.3,(.1,0,.4)),(180,32,3.0,(.1,0,.4))),(b1+d1*.82,(138,16,2.1,(.45,0,.45)),(144,18,1.8,(.45,0,.45))),
          (b2,(180,26,2.9,(.1,0,.4)),(180,26,2.7,(.1,0,.4))),(b2+d2*.42,(128,26,2.1,(.45,.05,.45)),(120,30,1.8,(.45,.05,.45))),(b2+d2*.74,(184,55,3.0,(.1,0,.3)),(182,62,2.9,(.1,0,.3))),
          (b3,(100,6,1.45,(.57,0,.26)),(94,5,1.2,(.58,0,.20))),(b3+d3*.28,(90,5,1.0,(.58,0,.16)),(90,5,.92,(.58,0,.15))),(b3+d3*.52,(150,14,1.8,(.55,0,.35)),(158,16,1.7,(.55,0,.35))),(b3+d3*.76,(178,22,2.5,(.3,0,.4)),(178,22,2.3,(.3,0,.4))),
          (b4,(212,14,3.3,(0,0,.5)),(196,14,3.1,(0,0,.5))),(b4+d4*.38,(150,9,2.3,(.2,0,.5)),(138,9,2.2,(.2,0,.5))),(b4+d4*.72,(180,24,3.6,(.1,0,.45)),(180,22,3.3,(.1,0,.45)))]
        z.C=[]
        for (a,b),(say,gap,caps) in zip(B,LINES):
            e=b-gap+.12 if gap>.5 else b; n=[len(q.replace('*',''))+4 for q in caps]; t=a
            for q,k in zip(caps,n): u=t+(e-a)*k/sum(n); z.C.append([t,u,q]); t=u
            z.C[-1][1]=b
    def frame(z,i):
        t=i/F; b0,b1,b2,b3,b4=z.b; c=D(); j=max(n for n,q in enumerate(z.cam) if q[0]<=t+1e-6); s,p,q=z.cam[j]; e=z.cam[j+1][0] if j+1<len(z.cam) else z.L; u=(t-s)/(e-s); u=.5*u+.5*ease(u)
        az,el,di=[a+(b-a)*u for a,b in zip(p[:3],q[:3])]; tg=np.array(p[3])*(1-u)+np.array(q[3])*u
        if t-s<.10 and j: di*=.9+.1*(t-s)/.10
        drop=lean=st=roll=xoff=0; hand=1; why=0
        if t<b1:
            g_=9.81; h0=.30; T=math.sqrt(2*h0/g_)*1.4; drop=max(0,h0*(1-(t/T)**2)) if t<T else .045*abs(math.sin((t-T)*13))*math.exp(-(t-T)*7); hand=0 if t<.0 else 1; lean=.035*math.sin(t*9)*math.exp(-t*1.6)
        elif t<b2: lean=.03*ease((t-b1)/.3)+.008*math.sin(t*7)
        elif t<b3: v=t-b2; lean=.03+math.radians(20)*ease(v/.45); st=S[min(len(S)-1,int(v*960))]
        elif t<b4:
            v=(t-b3)/(b4-b3); why=1; w=max(0,(v-.52)*(b4-b3)); lean=.03*(v<.52)+(math.radians(20)*ease(w/.45) if v>=.52 else 0); st=S[min(len(S)-1,int(w*960))] if v>=.52 else 0
        else: v=t-b4; hand=0; xoff=v*2.6; roll=-xoff/RW; lean=.13*math.sin(v*4.2); st=.20*math.sin(v*4.2-.35)
        dots=scene(c,Cam(az,el,di,tg,roll=.03*math.sin(j*2.1)),lean,st,roll,drop,xoff,hand,why,t=t)
        im=Image.frombuffer('RGB',(W,H),bytes(c.s.get_data()),'raw','BGRX',c.s.get_stride(),1).copy(); d=ImageDraw.Draw(im)
        def tag(x,y,tx,col,n=58,v=1):
            f=font(int(n*(1+.25*max(0,1-v/.12)))); w=f.getlength(tx)+n*.9; q=n*.85; d.rounded_rectangle((x-w/2,y-q,x+w/2,y+q),n*.45,fill=col,outline=(43,26,74),width=6); d.text((x,y),tx,font=f,fill='white',anchor='mm')
        if b1+(b2-b1)*.42<=t<b2:
            for n,(x,tx,col) in enumerate(((190,'LEFT',(28,160,80)),(540,'STRAIGHT',(122,63,242)),(890,'RIGHT',(232,33,63)))):
                v=t-b1-(b2-b1)*.42-n*.1
                if v>0: tag(x,300,tx,col,58,v)
        if z.hit-.1<=t<b3: tag(540,300,'INTO THE LEAN!',(28,160,80),70,t-z.hit+.1)
        if dots and (t-b3)/(b4-b3)<.52:
            (hx_,hy),(tx_,ty)=dots
            if abs(hx_-tx_)>90: tag(hx_+(150 if hx_>tx_ else -150),hy+110,'HINGE',(232,33,63),48); tag(tx_-(150 if hx_>tx_ else -150),ty+110,'TIRE',(28,124,255),48)
        d.text((540,1800),'simulated, simplified',font=font(28,700),fill='white',anchor='mm',stroke_width=3,stroke_fill=(43,26,74))
        for a,b,cp in z.C:
            if a<=t<b:
                v=t-a; f=font(int(104*(.72+.28*min(1,v/.07)+.07*math.sin(min(1,v/.16)*math.pi)))); on=False; parts=[]
                for w_ in cp.split('*'): w_ and parts.append((w_,on)); on=not on
                W_=sum(f.getlength(w_) for w_,_ in parts)
                if W_>1000: f=font(int(f.size*1000/W_)); W_=sum(f.getlength(w_) for w_,_ in parts)
                for dy,sd in((10,1),(0,0)):
                    x=540-W_/2
                    for w_,o in parts: d.text((x,1500+dy),w_,font=f,fill=(43,26,74) if sd else ((120,255,150) if o else 'white'),anchor='lm',stroke_width=15 if sd else 3,stroke_fill=(43,26,74)); x+=f.getlength(w_)
        return im
def main(mode):
    d=f'{CWD}/work/{SLUG}'; os.makedirs(d,exist_ok=True); os.makedirs(CWD+'/out',exist_ok=True)
    s=dict(slug=SLUG,speed=1.18,voice='am_michael',lines=[dict(say=a,gap=b) for a,b,_ in LINES],music='cinematic',music_level=.06); B=base.voice(s,d); z=Show(B)
    if mode=='stills':
        T=[x for j,q in enumerate(z.cam) for e in[(z.cam[j+1][0] if j+1<len(z.cam) else z.L)] for x in(q[0]+(e-q[0])*.15,q[0]+(e-q[0])*.85)]; o=Image.new('RGB',(200*12,356*3))
        for i,t in enumerate(T): o.paste(z.frame(int(t*F)).resize((200,356),Image.LANCZOS),(200*(i%12),356*(i//12)))
        o.save(d+'/stills.png'); print(len(z.cam),'shots',round(z.L,1),'s, answer at',round(z.b[2],2)); return
    class M(base.Film):
        def __init__(m): m.s=s; m.d=d; m.B=B; m.L=z.L; m.hit=z.hit
    M().audio(d+'/mix.wav'); o=f'{CWD}/out/physics-{SLUG}.mp4'
    q=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',d+'/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),'-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',o],stdin=subprocess.PIPE)
    for i in range(round(z.L*F)): q.stdin.write(z.frame(i).tobytes())
    q.stdin.close(); assert q.wait()==0; print('MADE',o,round(z.L,1)); print('HEARD:',base.hear(o))
if __name__=='__main__': main(sys.argv[1])
