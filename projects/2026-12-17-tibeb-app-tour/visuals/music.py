import json,mido,random
J=json.load(open('src/t.json'));D=J['dur'];B=.6;random.seed(5);ev=[]
def n(c,p,t,d,v): ev.append((t,1,mido.Message('note_on',channel=c,note=p,velocity=v)));ev.append((min(t+d,D),0,mido.Message('note_off',channel=c,note=p)))
for c,pg in [(0,0),(1,48),(2,33),(3,11),(4,89)]: ev.append((0,0,mido.Message('program_change',channel=c,program=pg)))
CH=[(48,[60,64,67,71]),(43,[59,62,67,69]),(45,[60,64,69,72]),(41,[60,65,69,72])]
end=J['sc'][-1]['start'];beats=int(round(D/B))
for b in range(beats):
    t=b*B;root,tri=CH[(b//4)%4]
    if t>=end-.01: break
    if b%4==0:
        for p in tri[:3]: n(1,p,t,4*B,44 if b>7 else 34); n(4,p-12,t,4*B,30)
    if b>=4 and b%2==0: n(2,root-12,t,B*1.6,72)
    for h in range(2): n(0,tri[(b*2+h)%4]+(12 if b>=28 and h else 0),t+h*B/2,B*.6,50+random.randint(-5,7))
    if b>=8:
        n(9,42,t,.1,42);n(9,42,t+B/2,.1,28);n(9,36,t,.2,70 if b%2==0 else 40)
        if b%2: n(9,39,t,.2,48)
    if b>=20 and b%2==0: n(3,[79,76,81,77,83,79][(b//2)%6],t,B*1.8,46)
for s in J['sc'][1:]:
    t=s['start']
    for i,p in enumerate([72,76,79,84]): n(3,p,t-.24+i*.06,.5,34)
    n(9,49,t,1.2,34)
for i,p in enumerate([48,55,60,64,67,72,76]): n(0,p,end+i*.07,D-end,72); n(1,p,end,D-end,30)
n(9,49,end,2,60);n(9,36,end,.3,90)
ev.sort(key=lambda e:(e[0],e[1]));m=mido.MidiFile();tr=mido.MidiTrack();m.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=600000));prev=0
for t,_,msg in ev:
    k=int(round(max(0,t)/B*480));tr.append(msg.copy(time=k-prev));prev=k
m.save('song.mid')
