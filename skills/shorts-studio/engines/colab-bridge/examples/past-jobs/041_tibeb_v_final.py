import os,subprocess,time,sys
W='/tmp/tibeb';OUT=os.environ['JOB_OUT'];os.makedirs(OUT,exist_ok=True)
def sh(c,**e): subprocess.run(c,shell=True,check=True,cwd=W,env=dict(os.environ,**e))
parts=[f'piece{i}.mp4' for i in range(6)]
assert all(os.path.exists(W+'/'+p) for p in parts),'missing piece'
open(W+'/list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
base='ffmpeg -y -v error -f concat -safe 0 -i list.txt -i public/audio.m4a -c:a copy -pix_fmt yuv420p -movflags +faststart -shortest -b:v 8M -maxrate 10M -bufsize 16M '
try: sh(base+'-c:v h264_nvenc -preset p7 -tune hq full.mp4');enc='GPU nvenc'
except Exception: sh(base+'-c:v libx264 -preset medium full.mp4');enc='CPU'
sh(f'split -b 20M full.mp4 {OUT}/tibeb_1080p.mp4.part_')
rep=['encoder: '+enc]
subprocess.run([sys.executable,'-m','pip','install','-q','openai-whisper'],check=True)
import whisper
for s in whisper.load_model('small.en').transcribe(W+'/full.mp4')['segments']: rep.append(f"{s['start']:.1f}-{s['end']:.1f} {s['text']}")
open(OUT+'/report.txt','w').write('\n'.join(rep));print('\n'.join(rep))
