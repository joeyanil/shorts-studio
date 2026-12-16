import base64
h=base64.b64encode(open('video.html','rb').read()).decode();a=base64.b64encode(open('audio.m4a','rb').read()).decode()
job='''import base64,os,subprocess,sys,time
from multiprocessing import Process
OUT=os.environ.get('JOB_OUT','out');N=int(os.environ.get('FRAMES','450'));os.makedirs(OUT,exist_ok=True);os.makedirs('/tmp/tk/f',exist_ok=True)
open('/tmp/tk/v.html','wb').write(base64.b64decode("@H"));open('/tmp/tk/a.m4a','wb').write(base64.b64decode("@A"))
def sh(*c): subprocess.run(c,check=True)
try: import playwright
except ImportError: sh(sys.executable,'-m','pip','install','-q','playwright')
if not os.environ.get('LOCAL'): sh(sys.executable,'-m','playwright','install','--with-deps','chromium')
def work(k,w):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        g=p.chromium.launch().new_page(viewport={'width':1920,'height':1080},device_scale_factor=2)
        err=[];g.on('pageerror',lambda e:err.append(str(e)));g.goto('file:///tmp/tk/v.html');g.evaluate('document.fonts.ready.then(()=>1)')
        for i in range(k,N,w):
            g.evaluate(f'seek({i/30})');g.screenshot(path=f'/tmp/tk/f/{i:04d}.jpg',type='jpeg',quality=95)
        assert not err,err
t=time.time();P=[Process(target=work,args=(k,2)) for k in range(2)]
[p.start() for p in P];[p.join() for p in P]
assert all(p.exitcode==0 for p in P);print('frames',len(os.listdir('/tmp/tk/f')),round(time.time()-t),'s')
base=['ffmpeg','-y','-v','error','-framerate','30','-i','/tmp/tk/f/%04d.jpg','-i','/tmp/tk/a.m4a']
tail=['-pix_fmt','yuv420p','-b:v','10M','-maxrate','11M','-bufsize','20M','-c:a','copy','-movflags','+faststart','-shortest',OUT+'/tibeb_kss_intro_4k.mp4']
try: sh(*base,'-c:v','h264_nvenc','-preset','p7',*tail);print('encoder: GPU nvenc')
except Exception: sh(*base,'-c:v','libx264','-preset','medium',*tail);print('encoder: CPU x264')
sh('ffprobe','-v','error','-show_entries','stream=codec_name,width,height:format=duration,size','-of','compact',OUT+'/tibeb_kss_intro_4k.mp4')
'''.replace('@H',h).replace('@A',a)
open('tibeb_render.py','w').write(job)
