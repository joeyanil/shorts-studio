import json,subprocess
D=json.load(open('src/t.json'))['dur']
f=("[0]aresample=48000,asplit[v][k];[1]aresample=48000,volume=0.36[m];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=40:release=600[d];"
   f"[v][d]amix=inputs=2:normalize=0:duration=longest,atrim=0:{D},afade=t=in:d=0.4,afade=t=out:st={D-2}:d=2,loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.3dB,aresample=48000")
subprocess.run(['ffmpeg','-y','-v','error','-i','voice.wav','-i','music.wav','-filter_complex',f,'-ac','2','-c:a','aac','-b:a','192k','public/audio.m4a'],check=True)
