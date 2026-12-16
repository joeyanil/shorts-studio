#!/usr/bin/env python3
"""polish_audio.py IN.wav OUT.wav [--fade 0.01] [--trim-db -60] [--brighten 3] [--declick]
Fixes the three known problems of our synthesised instrumentals:
  clicks   -> short fade at start/end (+ optional --declick: removes single-sample spikes)
  silence  -> trims trailing (and leading) silence below --trim-db, keeps a 0.15 s tail
  dull     -> high-shelf boost of --brighten dB above 6 kHz
Needs numpy + soundfile OR the stdlib wave module (16-bit PCM). Prints a before/after report."""
import sys, wave, array, math
def load(p):
    w=wave.open(p,'rb'); n=w.getnframes(); ch=w.getnchannels(); sr=w.getframerate(); sw=w.getsampwidth()
    if sw!=2: sys.exit('need 16-bit PCM wav (convert: ffmpeg -i in -ar 44100 -c:a pcm_s16le out.wav)')
    a=array.array('h'); a.frombytes(w.readframes(n)); w.close(); return [x/32768 for x in a],ch,sr
def save(p,x,ch,sr):
    a=array.array('h',[max(-32768,min(32767,int(round(v*32767)))) for v in x]); w=wave.open(p,'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes()); w.close()
def lvl(x): return 20*math.log10(max(1e-9,max(abs(v) for v in x))) if x else -99
def main():
    a=sys.argv[1:]; opt={'--fade':0.01,'--trim-db':-60.0,'--brighten':0.0}; flags=set()
    pos=[]; i=0
    while i<len(a):
        if a[i] in opt: opt[a[i]]=float(a[i+1]); i+=2
        elif a[i]=='--declick': flags.add('declick'); i+=1
        else: pos.append(a[i]); i+=1
    src,dst=pos[:2]; x,ch,sr=load(src); n0=len(x)//ch
    # trim silence (per frame max across channels)
    th=10**(opt['--trim-db']/20); fr=[max(abs(x[k*ch+c]) for c in range(ch)) for k in range(n0)]
    first=next((k for k,v in enumerate(fr) if v>th),0); last=next((k for k in range(n0-1,-1,-1) if fr[k]>th),n0-1)
    tail=int(0.15*sr); first=max(0,first-int(0.005*sr)); last=min(n0-1,last+tail)
    x=x[first*ch:(last+1)*ch]; n=len(x)//ch
    if 'declick' in flags:
        for c in range(ch):
            for k in range(2,n-2):
                v=x[k*ch+c]; nb=(x[(k-1)*ch+c]+x[(k+1)*ch+c])/2
                if abs(v-nb)>0.25 and abs(x[(k-1)*ch+c]-x[(k+1)*ch+c])<0.05: x[k*ch+c]=nb
    if opt['--brighten']:
        g=10**(opt['--brighten']/20); fc=6000.0; al=math.exp(-2*math.pi*fc/sr)   # one-pole low-pass; high part boosted
        for c in range(ch):
            lp=0.0
            for k in range(n):
                v=x[k*ch+c]; lp=(1-al)*v+al*lp; x[k*ch+c]=lp+(v-lp)*g
    f=max(1,int(opt['--fade']*sr))
    for k in range(min(f,n)):
        m=k/f
        for c in range(ch): x[k*ch+c]*=m; x[(n-1-k)*ch+c]*=m
    pk=max(abs(v) for v in x)
    if pk>0.97: x=[v*0.97/pk for v in x]
    save(dst,x,ch,sr)
    print(f'polished: {n0/sr:.2f}s -> {n/sr:.2f}s, peak {lvl(x):.1f} dBFS, trimmed lead {first/sr:.2f}s, tail kept 0.15s')
main()
