import json,subprocess
c=json.load(open('caps.json'));T=[x[0]-.1 for x in c[1:5]]
ev=[('swoosh_up',t-.4,.45) for t in T]+[('pop',t+.2,.35) for t in T]+[('ding',c[2][0]+1.35,.3),('ding',c[3][0]+1.6,.3),('boom',c[5][0]-.25,.5)]
i=['-i','voice.wav','-i','music.wav'];f="[0]aresample=48000,asplit[v][k];[1]aresample=48000,volume=0.35[m];[m][k]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=300[d];"
lab="[v][d]"
for n,(s,t,g) in enumerate(ev):
    i+=['-i',s+'.wav'];f+=f"[{n+2}]aresample=48000,volume={g},adelay={int(max(0,t)*1000)}:all=1[e{n}];";lab+=f"[e{n}]"
f+=f"{lab}amix=inputs={len(ev)+2}:normalize=0:duration=longest,atrim=0:15,afade=t=out:st=14.4:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000"
subprocess.run(['ffmpeg','-y','-v','error',*i,'-filter_complex',f,'-ac','2','-c:a','aac','-b:a','192k','audio.m4a'],check=True)
