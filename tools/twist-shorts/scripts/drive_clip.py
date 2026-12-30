"""List or download clips from a shared Google Drive folder ("Anyone with the link").
  drive_clip.py FOLDER_ID                      list the videos, with the matching story lead
  drive_clip.py FOLDER_ID "part of name" OUT   download one (OUT e.g. work/<slug>/clip.webm)
Needs drive.google.com and drive.usercontent.google.com in allowed domains."""
import sys,os,re,html,json,subprocess
H=os.path.dirname(os.path.abspath(__file__))+'/../'
def get(u,out=None):
    r=subprocess.run(['curl','-fsSL','--max-time','300']+(['-o',out] if out else [])+[u],capture_output=True)
    if r.returncode: sys.exit('DRIVE FAILED: '+r.stderr.decode()[:300]+'\nAre drive.google.com and drive.usercontent.google.com allowed, and is the folder shared by link?')
    return r.stdout.decode('utf8','replace')
def norm(t): return re.sub(r'\W|_|webm$|ogv$|mp4$','',re.sub(r' ?\(\d\)(?=\.\w+$)','',t.replace('File:','')).lower())
def files(folder):
    s=get('https://drive.google.com/embeddedfolderview?id='+folder)
    return list(zip(re.findall(r'id="entry-([\w-]+)"',s),map(html.unescape,re.findall(r'flip-entry-title">(.*?)<',s))))
F=files(sys.argv[1])
if not F: sys.exit('Folder is empty or not shared by link')
if len(sys.argv)<4:
    W={norm(x['title']):x for x in json.load(open(H+'wikimedia-list.json'))}
    for i,n in F:
        x=W.get(norm(n)); print(n,'|',(x['slug']+' | '+x['page']) if x else 'match by DOD_ name in clip-list.json, or look it up')
else:
    m=[f for f in F if sys.argv[2].lower() in f[1].lower()]
    if len(m)!=1: sys.exit(f'{len(m)} files match')
    out=sys.argv[3]; os.makedirs(os.path.dirname(out) or '.',exist_ok=True)
    get(f'https://drive.usercontent.google.com/download?id={m[0][0]}&export=download&confirm=t',out)
    if open(out,'rb').read(15).lower().startswith((b'<!doctype',b'<html')): os.remove(out); sys.exit('Drive sent a web page, not the video')
    print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height:format=duration','-of','csv=p=0',out],capture_output=True,text=True).stdout)
