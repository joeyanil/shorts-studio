import os,json,math,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
C=os.path.expanduser('~/.cache/shorts-studio/kokoro');k=Kokoro(C+'/kokoro.onnx',C+'/voices.bin')
L=["This is Tibeb.","Practice questions, made from your own teacher's notes.","Add your name, grade and section. You're in.",
"Teachers upload a lesson. A PDF, Word, slides, or text.","AI writes the questions. The teacher checks them.","Students open a topic, and start.",
"Pick an answer. Check it.","Got it wrong? See why. It comes back later.","Round by round, your meter climbs.","And teachers see who needs help.","Tibeb. Learn it all."]
BEAT=.6;t=0;sc=[];Y=[];pad=[2,1,2,1,2,2,3,2,2,3,5]
for i,s in enumerate(L):
    y,sr=k.create(s.replace('Tibeb','Tibbeb'),voice='af_heart',speed=1.0,lang='en-us')
    j=np.flatnonzero(np.abs(y)>.01);y=y[max(0,j[0]-500):j[-1]+1500];d=len(y)/sr
    beats=max(4,math.ceil((d+.35)/BEAT)+pad[i]-1)
    at=t+(.9 if i==0 else .25);Y.append((at,y));sc.append({'start':round(t,3),'dur':round(beats*BEAT,3),'v0':round(at,2),'v1':round(at+d,2),'text':s});t+=beats*BEAT
a=np.zeros(int(t*sr)+sr,np.float32)
for s,y in Y:a[int(s*sr):int(s*sr)+len(y)]+=y
sf.write('voice.wav',a[:int(t*sr)],sr);json.dump({'sc':sc,'dur':round(t,3)},open('src/t.json','w'));print(round(t,1),[s['dur'] for s in sc])
