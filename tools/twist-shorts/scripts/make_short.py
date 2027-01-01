#!/usr/bin/env python3
"""Twist Shorts builder.
  setup                    install voice, transcriber and music
  fetch   STORY            download the clip
  sheet   STORY            contact sheet with timestamps, to choose shots
  voice   STORY            narrate, print line timings
  stills  STORY            one frame per shot, to check framing
  render  STORY            finished mp4 + transcript check
STORY is a slug in stories.json. Work files go in ./work/<slug>/, videos in ./out/."""
import sys,os,json,subprocess,glob
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); CWD=os.getcwd()
CACHE=os.path.join(CWD,'cache'); W,H,F,SR=1080,1920,30,48000
MAXSHOT=1.25  # seconds before a shot must change
MUSIC={ # public domain (CC0); 'drop' = second where the track hits
 'dark-beat':('freemusicarchive.org/HoliznaCC0 - Tension In The Air.mp3',86.01),
 'cinematic':('freepd.com/Epic Blockbuster 2.mp3',66.57),
 'heist':('freepd.com/Patron Saint of Heists.mp3',123.57)}
def sh(*a,**k): return subprocess.run(list(a),check=True,**k)
def load(slug):
    p=os.path.join(CWD,'stories.json'); p=p if os.path.exists(p) else os.path.join(ROOT,'stories.json')
    s=next(x for x in json.load(open(p)) if x['slug']==slug); d=os.path.join(CWD,'work',slug); os.makedirs(d,exist_ok=True); return s,d
def setup():
    os.makedirs(CACHE,exist_ok=True)
    sh(sys.executable,'-m','pip','install','-q','--break-system-packages','kokoro-onnx','soundfile','sherpa-onnx','pillow','numpy')
    b='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
    for f in('kokoro-v1.0.onnx','voices-v1.0.bin'):
        p=f'{CACHE}/{f}'
        if not os.path.exists(p): sh('curl','-fsSL','-o',p+'.part',b+f); os.rename(p+'.part',p)
    if not glob.glob(CACHE+'/sherpa*'):
        sh('bash','-c',f'set -o pipefail; curl -fsSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 | tar xj -C "{CACHE}"')
    r=CACHE+'/music'
    if not os.path.exists(r): sh('git','clone','-q','--depth','1','--filter=blob:none','--no-checkout','https://github.com/SoundSafari/CC0-1.0-Music',r)
    sh('git','-C',r,'--literal-pathspecs','checkout','HEAD','--',*[m[0] for m in MUSIC.values()]); print('ready')
def fetch(s,d):
    p=d+'/clip.webm'
    if not os.path.exists(p):
        saved='https://raw.githubusercontent.com/physicsclipsforall-alt/shorts-factory/clips/'+s['slug']+'.webm'  # saved public-domain copy first
        r=subprocess.run(['curl','-fsSL','-o',p+'.part',saved])
        if r.returncode: r=subprocess.run(['curl','-fsSL','-A','ShortsFactory/1.0 (https://github.com/physicsclipsforall-alt/shorts-factory)','-o',p+'.part',s['clip_url']])
        if r.returncode: sys.exit('DOWNLOAD FAILED. Is the host in allowed domains (upload.wikimedia.org)? Otherwise ask the user to attach the clip and save it as '+p)
        os.rename(p+'.part',p)
    print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height:format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def dims(p):
    o=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:format=duration','-of','json',p],capture_output=True,text=True).stdout
    j=json.loads(o); return j['streams'][0]['width'],j['streams'][0]['height'],float(j['format']['duration'])
def sheet(s,d,n=48):
    _,_,T=dims(d+'/clip.webm'); st=max(1,T/n)
    sh('ffmpeg','-y','-v','error','-i',d+'/clip.webm','-vf',f"fps=1/{st},scale=320:-2,drawtext=text='%{{pts\\:flt}}':fontsize=26:fontcolor=yellow:box=1:boxcolor=black:x=4:y=4,tile=8x6",'-frames:v','1',d+'/sheet.png'); print(d+'/sheet.png')
def voice(s,d):
    import soundfile as sf; from kokoro_onnx import Kokoro
    k=Kokoro(CACHE+'/kokoro-v1.0.onnx',CACHE+'/voices-v1.0.bin'); parts=[np.zeros(1200,'f4')]; T=[]
    for l in s['lines']:
        x,_=k.create(l['say'],voice=s.get('voice','am_michael'),speed=s.get('speed',1.15),lang='en-us')
        i=np.where(np.abs(x)>.012)[0]; x=x[max(0,i[0]-500):i[-1]+1500].astype('f4')
        parts+=[x,np.zeros(int(l.get('gap',.18)*24000),'f4')]; T.append(sum(map(len,parts))/24000)
    sf.write(d+'/vo24.wav',np.concatenate(parts),24000)
    sh('ffmpeg','-y','-v','error','-i',d+'/vo24.wav','-af','highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2','-ar',str(SR),'-ac','1',d+'/vo.wav')
    beats=[[0 if i==0 else T[i-1],T[i]] for i in range(len(T))]; json.dump(beats,open(d+'/beats.json','w'))
    for (a,b),l in zip(beats,s['lines']): print(f'{a:5.2f}-{b:5.2f}  {l["say"]}')
    return beats
def pcm(p,extra=()): return np.frombuffer(subprocess.run(['ffmpeg','-v','error',*extra,'-i',p,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'<f4')
class Film:
    def __init__(z,s,d):
        from PIL import ImageFont
        z.s,z.d=s,d; z.B=json.load(open(d+'/beats.json')); z.L=z.B[-1][1]; z.clip=d+'/clip.webm'; z.w,z.h,z.T=dims(z.clip)
        f=glob.glob('/usr/share/fonts/**/Montserrat[[]wght[]].ttf',recursive=True)
        def font(n,w=900):
            if f: x=ImageFont.truetype(f[0],n); x.set_variation_by_axes([w]); return x
            g=[p for k in('Poppins-Bold','Inter-ExtraBold','DejaVuSans-Bold') for p in glob.glob(f'/usr/share/fonts/**/{k}.*',recursive=True)]
            return ImageFont.truetype(g[0],n)
        z.font=font; z.C=[]
        for (a,b),l in zip(z.B,s['lines']):
            n=[len(c.replace('*',''))+4 for c in l['caps']]; t=a
            for c,m in zip(l['caps'],n): e=t+(b-a)*m/sum(n); z.C.append((t,e,z.cap(c))); t=e
        z.S=[]
        for i,(a,b) in enumerate(z.B):
            g=[x for x in s['shots'] if x['line']==i]; assert g,f'no shot for line {i}'; t=a; tot=sum(x.get('share',1) for x in g)
            for x in g:
                e=t+(b-a)*x.get('share',1)/tot; q=dict(x,t0=t,t1=e); q['src']=[q['src'],q['src']+(e-t)] if not isinstance(q['src'],list) else q['src']
                assert 0<=min(q['src']) and max(q['src'])<=z.T+.1,f'shot outside clip: {x}'; z.S.append(q); t=e
        hit=s.get('hit'); z.hit=None; whole=list(z.S)
        if hit:
            q=next(x for x in whole if x['line']==hit['line']); a,b=q['src']; z.hit=q['t0']+(q['t1']-q['t0'])*((hit['src']-a)/(b-a) if b!=a and 'src' in hit else 0)
        # long shots become two: a punch-in on sharp clips, a pull-back on soft ones
        z.S=[]
        for q in whole:
            d=q['t1']-q['t0']
            if d<=MAXSHOT or q.get('hold'): z.S.append(q); continue
            n=int(np.ceil(d/MAXSHOT)); a,b=q['src']; u0,u1=q.get('zoom',[1,1.06])
            for j in range(n):
                k=(1.25 if z.h>=720 else 1/1.25) if j%2 else 1
                z.S.append(dict(q,t0=q['t0']+d*j/n,t1=q['t0']+d*(j+1)/n,src=[a+(b-a)*j/n,a+(b-a)*(j+1)/n],zoom=[max(1,u0*k),max(1,u1*k)]))
        if z.h<720: print(f'WARNING: soft clip ({z.w}x{z.h}). Prefer 720p or better.')
        print(f'{len(z.S)} shots, {z.L/len(z.S):.2f}s each')
        z.key=None; z.cr=font(30,700)
    def cap(z,txt):
        from PIL import Image,ImageDraw
        tk=[];on=False
        for w in txt.split():
            if w.startswith('*'): on=True
            tk.append((w.strip('*'),on))
            if w.endswith('*'): on=False
        n=124
        while True:
            f=z.font(n); sp=f.getlength(' '); R=[[]];x=0
            for w,h in tk:
                l=f.getlength(w)
                if R[-1] and x+l>900: R.append([]);x=0
                R[-1].append((w,h,l)); x+=l+sp
            if (max(l for r in R for*_,l in r)<=900 and len(R)<=2) or n<60: break
            n-=6
        lh=int(n*1.12); im=Image.new('RGBA',(1040,lh*len(R)+70)); d=ImageDraw.Draw(im)
        for i,r in enumerate(R):
            x=(1040-sum(l for*_,l in r)-sp*(len(r)-1))/2
            for w,h,l in r:
                d.text((x+5,29+i*lh),w,font=f,fill='black',stroke_width=12,stroke_fill='black'); d.text((x,20+i*lh),w,font=f,fill=(255,221,0) if h else 'white',stroke_width=12,stroke_fill='black'); x+=l+sp
        return im
    def frame(z,i):
        from PIL import Image,ImageDraw,ImageFilter
        t=i/F; k=max(j for j,q in enumerate(z.S) if q['t0']<=t+1e-6); q=z.S[k]; a,b=q['src']; lo,hi=min(a,b),max(a,b)
        if z.key!=k:
            r=subprocess.run(['ffmpeg','-v','error','-ss',str(lo),'-i',z.clip,'-t',f'{hi-lo+.1:.3f}','-an','-vf',f'fps={F}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
            z.fr=np.frombuffer(r,'u1').reshape(-1,z.h,z.w,3); z.key=k
        u=min(1,max(0,(t-q['t0'])/(q['t1']-q['t0']))); im=Image.fromarray(z.fr[min(len(z.fr)-1,round((a+(b-a)*u-lo)*F))])
        for (x,y,w,h) in q.get('blur',[]):
            bx=tuple(int(v) for v in(x*z.w,y*z.h,(x+w)*z.w,(y+h)*z.h)); im.paste(im.crop(bx).filter(ImageFilter.GaussianBlur(22)),bx)
        z0,z1=q.get('zoom',[1,1.06]); m=z0+(z1-z0)*u; x0,x1=[v*z.w for v in q.get('bars',[0,1])]
        ch=z.h/m; cw=ch*W/H
        if cw>x1-x0: cw=x1-x0; ch=cw*H/W
        x=min(max(q.get('cx',.5)*z.w-cw/2,x0),x1-cw); y=min(max(q.get('cy',.5)*z.h-ch/2,0),z.h-ch)
        im=im.resize((W,H),Image.LANCZOS,box=(x,y,x+cw,y+ch)).filter(ImageFilter.UnsharpMask(3,60,3)); d=ImageDraw.Draw(im); d.text((48,150),z.s['credit'],font=z.cr,fill='white',stroke_width=3,stroke_fill='black')
        c0,_,ci=z.C[max(j for j,c in enumerate(z.C) if c[0]<=t+1e-6)]; n=round((t-c0)*F); sc=[.62,.95,1.14,1.08,1.03][n] if 0<=n<5 else 1+.02*min(1,t-c0)
        o=ci.resize((int(ci.width*sc),int(ci.height*sc)),Image.BICUBIC); im.paste(o,((W-o.width)//2,(470 if q.get('caption')=='high' else z.s.get('cap_y',1330))-o.height//2),o)
        v=t-z.hit if z.hit is not None else -1
        if 0<=v<.5:
            r=np.random.default_rng(i); dx,dy=r.uniform(-1,1,2)*24*(1-v/.5); im=im.transform((W,H),Image.AFFINE,(.95,0,27+dx,0,.95,48+dy),Image.BILINEAR)
            if v<.13: im=Image.blend(im,Image.new('RGB',(W,H),'white'),.3*(1-v/.13))
        return im
    def audio(z,p):
        import soundfile as sf
        N=int(z.L*SR); vo=pcm(z.d+'/vo.wav'); v=np.zeros(N); n=min(N,len(vo)); v[:n]=vo[:n]; v*=.17/np.sqrt((v[np.abs(v)>.01]**2).mean())
        e=np.convolve(np.abs(v)[:N//240*240].reshape(-1,240).max(1),np.ones(60)/60,'same'); g=np.clip(np.interp(np.arange(N),np.arange(len(e))*240,e)/.12,0,1)
        f,drop=MUSIC[z.s.get('music','dark-beat')]; st=drop-(z.hit if z.hit is not None else 0)
        m=pcm(CACHE+'/music/'+f,('-ss',f'{st:.3f}','-t',f'{z.L:.3f}')).copy()[:N]; m=np.pad(m,(0,N-len(m))); k=int(.05*SR); m[:k]*=np.linspace(0,1,k); m[-k:]*=np.linspace(1,0,k)
        kn=z.s.get('knocks')   # {line, back: seconds before that line ends, n}: metal knocks with the music pulled out
        if kn:
            e0=z.B[kn['line']][1]; t0=e0-kn['back']; i0,i1=int((t0-.25)*SR),int(e0*SR); m[i0:i1]*=np.minimum(1,np.maximum(.03,1-np.arange(i1-i0)/SR/.25))
        out=v+m/np.sqrt((m**2).mean())*z.s.get('music_level',.085)*(1-.45*g)
        am=z.s.get('ambience')  # [start,end] of natural sound in the clip; never use sections with speech or music
        if am:
            x=pcm(z.clip,('-ss',str(am[0]),'-t',str(am[1]-am[0])))
            if len(x) and np.abs(x).max()>.003: x=np.resize(np.concatenate([x,x[::-1]]),N); out+=x/np.sqrt((x**2).mean())*.06*(1-.6*g)
        if kn:
            q=np.arange(int(.55*SR))/SR; k=sum(a*np.sin(2*np.pi*f*q)*np.exp(-q*c) for f,a,c in((96,.9,16),(233,.8,13),(527,.5,18),(911,.35,24),(1480,.2,34)))
            for i in range(kn['n']):
                j=int((t0+i*kn.get('every',.27))*SR); n=min(len(k),N-j); out[j:j+n]+=k[:n]*.42
        sf.write(p,np.tanh(out*1.05)*.9,SR)
def hear(p):
    import sherpa_onnx,soundfile as sf
    m=glob.glob(CACHE+'/sherpa*/')[0]; g=lambda x:glob.glob(m+x)[0]
    r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=g('*encoder.int8.onnx'),decoder=g('*decoder.int8.onnx'),tokens=g('*tokens.txt'))
    q=f'/tmp/hear{os.getpid()}.wav'; sh('ffmpeg','-y','-v','error','-i',p,'-ar','16000','-ac','1',q); x,sr=sf.read(q,dtype='float32'); o=r.create_stream(); o.accept_waveform(sr,x); r.decode_stream(o); return o.result.text
def stills(s,d):
    from PIL import Image
    z=Film(s,d); im=Image.new('RGB',(270*len(z.S),480))
    for i,q in enumerate(z.S): im.paste(z.frame(int((q['t0']+q['t1'])/2*F)).resize((270,480)),(270*i,0))
    im.save(d+'/stills.png'); print(d+'/stills.png')
def render(s,d):
    z=Film(s,d); z.audio(d+'/mix.wav'); os.makedirs(CWD+'/out',exist_ok=True); o=f"{CWD}/out/{s['slug']}.mp4"; tmp=d+'/tmp.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',d+'/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),'-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    for i in range(round(z.L*F)): p.stdin.write(z.frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,o); print(o,f'{z.L:.1f}s'); print('HEARD:',hear(o))
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else ''
    if c=='setup': setup()
    elif c in('fetch','sheet','voice','stills','render') and len(sys.argv)>2: globals()[c](*load(sys.argv[2]))
    else: print(__doc__)
