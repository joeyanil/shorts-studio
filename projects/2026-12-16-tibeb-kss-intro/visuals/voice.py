import os,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
C=os.path.expanduser('~/.cache/shorts-studio/kokoro');k=Kokoro(C+'/kokoro.onnx',C+'/voices.bin')
L=["This is Tibeb K.S.S., Kilinto Secondary School's practice platform.",
"Teachers upload a lesson.",
"AI turns it into checked questions.",
"Students practice until they master it.",
"Teachers see where the class is stuck.",
"Tibeb. Learn it all!"]
S=["This is Tibeb KSS, Kilinto Secondary School’s practice platform.","Teachers upload a lesson.","AI turns it into checked questions.","Students practice until they master it.","Teachers see where the class is stuck.","Tibeb. Learn it all!"]
for speed in (1.02,1.08,1.14,1.2):
    Y=[]
    for s in L:
        y,sr=k.create(s.replace('Tibeb','Tibbeb'),voice='af_heart',speed=speed,lang='en-us')
        i=np.flatnonzero(np.abs(y)>.01);Y.append(y[max(0,i[0]-500):i[-1]+1500])
    total=.5+sum(len(y)/sr for y in Y)+.22*5
    if total<=13.9:break
a=np.zeros(15*sr,np.float32);t=.5;caps=[]
for y,c in zip(Y,S):
    a[int(t*sr):int(t*sr)+len(y)]+=y;caps.append([round(t,2),round(t+len(y)/sr,2),c]);t+=len(y)/sr+.22
sf.write('voice.wav',a,sr);json.dump(caps,open('caps.json','w'));print(speed,caps)
