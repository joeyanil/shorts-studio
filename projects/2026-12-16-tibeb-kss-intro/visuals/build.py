import json,base64
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
caps=json.load(open('caps.json'))
fonts=''.join(f"@font-face{{font-family:P;font-weight:{w};src:url(data:font/woff2;base64,{b(f'node_modules/@fontsource/poppins/files/poppins-latin-{w}-normal.woff2')})}}" for w in (500,700,800))
I='assets/'
html='''<!doctype html><meta charset=utf-8><style>__FONTS__
*{margin:0;padding:0;box-sizing:border-box;font-family:P}
body{width:1920px;height:1080px;overflow:hidden;background:#071450;color:#fff}
.abs,.st,#world,#dust i{position:absolute}
#bg{position:absolute;inset:0;background:radial-gradient(1300px 900px at 50% 40%,#1A47C9,#0A1D6B 48%,#050E3A)}
#view{position:absolute;inset:0;perspective:1800px}
#world{left:0;top:0;transform-origin:0 0}
.st{width:1600px;height:800px;display:flex;align-items:center;justify-content:center;gap:100px}
h1{font-size:92px;line-height:1.08;font-weight:800;letter-spacing:-2px}h1 b,.g{color:#F5B316}
.k{font-size:32px;font-weight:700;color:#F5B316;margin-bottom:16px}
.card{background:#fff;color:#0B1233;border-radius:40px;padding:50px;width:720px;box-shadow:0 60px 100px #0008}
.row{background:#EEF1FB;border-radius:20px;padding:22px 28px;font-size:32px;font-weight:500;margin-top:16px;border:4px solid transparent}
.bar{height:30px;background:#DCE6FB;border-radius:20px;overflow:hidden}.bar i{display:block;height:100%;background:#F5B316;width:0}
.phone{width:430px;height:760px;border-radius:64px;background:#EEECE5;border:16px solid #050A24;color:#0B1233;padding:36px 28px;box-shadow:0 60px 100px #0009;text-align:center}
#cap{position:absolute;left:0;right:0;bottom:48px;text-align:center}
#cap span{display:inline-block;background:#000c;padding:12px 34px;border-radius:18px;font-size:44px;font-weight:700}
#cap em{font-style:normal;opacity:.45}#cap em.on{opacity:1}#cap em.now{color:#F5B316}
#end{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:110px;opacity:0;background:radial-gradient(900px 700px at 50% 45%,#1A47C9,#071450)}
</style><div id=bg></div><div id=dust></div>
<div id=view><div id=world>
<svg class=abs style="left:0;top:0;overflow:visible" width=1 height=1><path id=path fill=none stroke="#F5B316" stroke-width=10 stroke-linecap=round opacity=.55 /></svg>

<div class=st data-s><div data-a class=abs style="position:relative"><img src="__LOGO__" width=470></div><div><div class=k data-a>Kilinto Secondary School</div><h1 data-a style="font-size:170px">Tibeb <b>KSS</b></h1><div data-a style="font-size:44px;font-weight:500">Practice to mastery</div></div></div>

<div class=st data-s><div><div class=k data-a>For teachers</div><h1 data-a>Upload<br>a <b>lesson</b></h1></div>
<div class=card data-a><img src="__TF__" width=120 style="border-radius:50%"><div class=row id=file style="font-weight:700">📄 Your lesson file</div><div class=bar style="margin-top:36px"><i id=up></i></div><div id=upt style="font-size:32px;font-weight:700;margin-top:18px;color:#14804A">&nbsp;</div></div></div>

<div class=st data-s><div><div class=k data-a>Checked by AI</div><h1 data-a>Clear<br><b>questions</b></h1></div>
<div class=card data-a><div style="font-size:24px;font-weight:700;color:#575E7D">EXAMPLE</div><div style="font-size:38px;font-weight:800">Where does photosynthesis happen?</div><div class=row data-r>Nucleus</div><div class=row data-r id=right>Chloroplast</div><div class=row data-r>Ribosome</div><div class=row data-r>Membrane</div></div></div>

<div class=st data-s><div><div class=k data-a>For students</div><h1 data-a>Practice<br>until you<br><b>master it</b></h1></div>
<div class=phone data-a><img src="__F1__" width=150 style="border-radius:50%"><div style="font-size:34px;font-weight:800;margin-top:8px">My meter</div><svg width=300 height=300 viewBox="0 0 300 300" style="margin-top:14px"><circle cx=150 cy=150 r=125 fill=none stroke="#DCE6FB" stroke-width=30 /><circle id=ring cx=150 cy=150 r=125 fill=none stroke="#F5B316" stroke-width=30 stroke-linecap=round pathLength=100 stroke-dasharray="0 100" transform="rotate(-90 150 150)"/><text id=pct x=150 y=172 text-anchor=middle font-size=68 font-weight=800 fill="#0A1D6B">0%</text></svg><div id=ms style="font-size:36px;font-weight:800;color:#14804A;margin-top:12px">&nbsp;</div></div></div>

<div class=st data-s><div><div class=k data-a>Class insights</div><h1 data-a>See where<br>the class is<br><b>stuck</b></h1></div>
<div class=card data-a><div style="font-size:24px;font-weight:700;color:#575E7D">EXAMPLE · MOST MISSED</div><div id=tops></div></div></div>
</div></div>
<div id=end><img data-e src="__LOGO__" width=380><h1 data-e style="font-size:140px">Tibeb <b>KSS</b></h1><div data-e style="font-size:50px;font-weight:700" class=g>Learn it all.</div><div data-e style="font-size:30px;font-weight:500;margin-top:10px">Kilinto Secondary School</div></div>
<div id=cap><span></span></div>
<script>
const C=__CAPS__,$=s=>document.querySelector(s),S=[...document.querySelectorAll('[data-s]')];
const cl=x=>Math.max(0,Math.min(1,x)),out=x=>1-Math.pow(1-cl(x),3),io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},back=x=>{x=cl(x)-1;return 1+2.2*x*x*x+1.2*x*x};
// station centres in the world, and camera roll at each
const P=[[0,0,0],[2300,500,3],[4500,-200,-3],[6700,550,3],[8900,0,-2]];
S.forEach((s,i)=>{s.style.left=P[i][0]-800+'px';s.style.top=P[i][1]-400+'px'});
$('#path').setAttribute('d','M0 420 '+P.slice(1).map((p,i)=>`C ${P[i][0]+1100} ${P[i][1]+420}, ${p[0]-1100} ${p[1]+420}, ${p[0]} ${p[1]+420}`).join(' '));
const L=$('#path').getTotalLength();$('#path').style.strokeDasharray=L;
$('#tops').innerHTML=[['Photosynthesis',74],['Cell division',48],['The cell',22]].map(([n,v])=>`<div style="font-size:34px;font-weight:700;margin-top:30px">${n}</div><div class=bar><i data-v=${v} style="background:${v>60?'#C23A2B':'#F5B316'}"></i></div>`).join('');
const D=[...Array(46)].map((_,i)=>{const e=document.createElement('i'),r=n=>((Math.sin(i*91.7+n*13.1)*43758.5)%1+1)%1,z=.3+r(3);e.style.cssText=`width:${4+z*9}px;height:${4+z*9}px;border-radius:50%;background:${i%4?'#9FBBFF':'#F5B316'};opacity:${.12+r(4)*.3}`;$('#dust').appendChild(e);return[e,r(1)*2200,r(2)*1200,z]});
const T=[0,...C.slice(1,5).map(c=>c[0]-.1)],END=C[5][0]-.25,M=.75;
window.seek=t=>{
 // camera: fly between stations, pulling back mid flight
 let i=0;while(i<4&&t>=T[i+1]-M/2)i++;
 const m=i?io((t-(T[i]-M/2))/M):1,a=P[Math.max(0,i-1)],c=P[i],hold=cl((t-T[i])/2.2);
 const x=a[0]+(c[0]-a[0])*m,y=a[1]+(c[1]-a[1])*m,roll=a[2]+(c[2]-a[2])*m,lift=Math.sin(Math.PI*m);
 let z=1.14*(1+.07*hold)*(1-.42*lift);if(i==0)z=1.25-.25*out(t/1.4)+.07*cl(t/4);
 $('#world').style.transform=`translate(960px,490px) scale(${z}) rotate(${roll*(1-.5*hold)}deg) translate(${-x}px,${-y}px)`;
 $('#view').firstElementChild.style.opacity=1;
 $('#view').style.transform=`perspective(1800px) rotateY(${Math.sin(t*.9)*2.5+lift*5}deg) rotateX(${Math.cos(t*.7)*1.2}deg)`;
 $('#path').style.strokeDashoffset=L*(1-cl((i-1+m)/4+.03));
 D.forEach(([e,px,py,d])=>{e.style.left=(((px-x*.12*d)%2200)+2200)%2200-140+'px';e.style.top=((py-y*.1*d-t*18*d)%1200+1200)%1200-60+'px'});
 S.forEach((s,k)=>{const u=t-(k?T[k]-.25:0);s.querySelectorAll('[data-a]').forEach((e,j)=>{const p=back((u-j*.12)/.55);e.style.opacity=cl((u-j*.12)/.25);e.style.transform=`translateY(${(1-p)*80}px) scale(${.9+.1*p})`});
  const d=(k<4?T[k+1]:END)-T[k];
  if(k==1){const p=out((u-.45)/(d*.6));$('#up').style.width=p*100+'%';$('#upt').textContent=p>.99?'✓ Uploaded':'\\u00a0'}
  if(k==2){s.querySelectorAll('[data-r]').forEach((e,j)=>{const p=out((u-.35-j*.12)/.35);e.style.opacity=p;e.style.transform=`translateX(${(1-p)*70}px)`});
   const h=u>d*.68,r=$('#right');r.style.background=h?'#E3F5EB':'#EEF1FB';r.style.borderColor=h?'#14804A':'transparent';r.textContent=h?'✓ Chloroplast':'Chloroplast'}
  if(k==3){const v=Math.round(100*io((u-.45)/(d*.65)));$('#ring').setAttribute('stroke-dasharray',v+' 100');$('#pct').textContent=v+'%';$('#ms').textContent=v==100?'★ Mastered!':'\\u00a0'}
  if(k==4)s.querySelectorAll('[data-v]').forEach((e,j)=>e.style.width=e.dataset.v*out((u-.4-j*.18)/.8)+'%')});
 $('#end').style.opacity=out((t-END)/.4);
 document.querySelectorAll('[data-e]').forEach((e,j)=>{const p=back((t-END-.1-j*.14)/.6);e.style.opacity=cl((t-END-.1-j*.14)/.3);e.style.transform=`translateY(${(1-p)*70}px) scale(${(.85+.15*p)*(1+.03*cl((t-END)/3))})`});
 const q=C.find(q=>t>=q[0]-.08&&t<q[1]+.14),sp=$('#cap span');sp.style.display=q?'inline-block':'none';
 if(q){const w=q[2].split(' '),len=w.map(x=>x.length+2),sum=len.reduce((a,b)=>a+b);let acc=0;const f=(t-q[0])/(q[1]-q[0]);
  sp.innerHTML=w.map((x,j)=>{const s0=acc/sum;acc+=len[j];return`<em class="${f>=s0?(f<acc/sum?'on now':'on'):''}">${x}</em>`}).join(' ')}
};
seek(0)</script>'''
import re
R={'FONTS':fonts,'LOGO':'data:image/png;base64,'+b('assets/logo.png'),'TF':'data:image/webp;base64,'+b(I+'av-tf.webp'),'F1':'data:image/webp;base64,'+b(I+'av-f1.webp'),'CAPS':json.dumps(caps)}
html=re.sub('__(FONTS|LOGO|TF|F1|CAPS)__',lambda m:R[m[1]],html)
open('video.html','w').write(html)
