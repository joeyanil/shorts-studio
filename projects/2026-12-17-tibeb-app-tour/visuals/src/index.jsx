import React from 'react';
import {registerRoot,Composition,AbsoluteFill,Img,Audio,staticFile,useCurrentFrame,interpolate,spring,Easing} from 'remotion';
import '@fontsource/poppins/latin-500.css';import '@fontsource/poppins/latin-700.css';import '@fontsource/poppins/latin-800.css';
import J from './t.json';
const FPS=30,GOLD='#F5B316',SC=J.sc,S=SC.map(s=>s.start);
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),lerp=(a,b,m)=>a+(b-a)*m;
const io=Easing.bezier(.76,0,.24,1),oe=Easing.out(Easing.exp);
const ease=(t,a,d,e=oe)=>e(cl((t-a)/d));
const sp=(t,a,damp=13)=>spring({frame:(t-a)*FPS,fps:FPS,config:{damping:damp,stiffness:120,mass:.8}});
const src=n=>staticFile(n+'.jpg');
// pose: x,y (screen point), scale, rotY, rotX, rotZ, focusX, focusY (point of the 400x860 screen)
const P=[null,
 [[1380,560,.86,-34,12,5,200,430],[1360,540,1.02,-14,4,1,200,430]],
 [[560,540,1.05,28,6,-4,200,430],[600,540,1.6,8,0,0,200,570]],
 [[1400,640,.95,-30,30,12,200,430],[1320,540,1.45,-9,4,0,200,260]],
 [[560,540,1.7,20,-4,-2,200,620],[600,540,1.04,10,3,0,200,430]],
 [[1340,540,1.04,-20,4,2,200,430],[1320,540,1.35,-6,0,0,200,300]],
 [[620,540,1.18,18,2,0,200,400],[660,540,1.42,5,0,0,200,520]],
 [[1330,540,1.55,-22,0,-3,200,280],[1290,520,1.3,-8,0,0,200,400]],
 [[580,540,1.5,24,8,3,200,220],[620,540,1.12,9,2,0,200,330]],
 [[1400,540,1.0,-32,8,4,200,430],[1310,540,1.4,-10,2,0,200,230]]];
const SCREENS=[[],[['s_welcome',0]],[['s_setup',0]],[['t_new',0]],[['t_gen',0],['t_review',.52]],[['s_home',0],['s_topic',.5]],[['s_question',0],['s_picked',.38],['s_right',.66]],[['s_wrong',0]],[['s_result0',0],['s_after',.55]],[['t_insights',0]]];
const TXT=[null,['Practice to mastery','From your|*teacher’s notes*',0],['Getting started','Name. Grade.|*Section.*',1],['For teachers','Upload|*a lesson*',0],['Checked first','AI writes.|*Teacher checks.*',1],['For students','Open a topic.|*Start.*',0],['Practice','Pick.|*Check.*',1],['Wrong answer?','See *why.*|Try again.',0],['Every round','Your meter|*climbs*',1],['For teachers','See who|*needs help*',0]];
// pieces of the real screen that lift out: scene, screen, crop x,y,w,h (of 1200x2580), place x,y,width, delay
const POP=[[1,'s_welcome',60,1095,1080,420,120,630,760,.45],[6,'s_right',90,535,1020,210,1110,660,740,.72],[7,'s_wrong',54,1542,1092,390,120,660,740,.4],[8,'s_result0',54,66,1092,912,1130,560,440,.2],[9,'t_insights',54,519,1092,702,150,580,520,.35]];
const pose=(i,t)=>{const s=SC[i],m=io(cl((t-s.start)/s.dur))*.55+cl((t-s.start)/s.dur)*.45;return P[i][0].map((a,k)=>lerp(a,P[i][1][k],m))};
const camAt=t=>{let i=1;while(i<9&&t>=S[i+1])i++;let v=pose(i,t);if(i>1){const m=io(cl((t-S[i]+.28)/.66));const p=pose(i-1,S[i]);v=v.map((x,k)=>lerp(p[k],x,m));const a=Math.sin(Math.PI*m);v[2]*=1-.3*a;v[3]+=a*(TXT[i][2]?70:-70)}
 if(i<9&&t>S[i+1]-.28){const m=io(cl((t-S[i+1]+.28)/.66));const n=pose(i+1,S[i+1]);v=v.map((x,k)=>lerp(x,n[k],m));const a=Math.sin(Math.PI*m);v[2]*=1-.3*a;v[3]+=a*(TXT[i+1][2]?70:-70)}
 if(i===1){const m=sp(t,S[1]-.2);v[1]+=(1-m)*900;v[3]-=(1-m)*60}return[i,v]};
const Phone=({t})=>{const[,v]=camAt(t),[,w]=camAt(t-1/FPS);const[x,y,z,ry,rx,rz,fx,fy]=v;const speed=Math.hypot(x-w[0],y-w[1])+Math.abs(z-w[2])*400;
 let i=1;while(i<9&&t>=S[i+1])i++;const s=SC[i],f=(t-s.start)/s.dur;let n=0;const L=SCREENS[i];while(n<L.length-1&&f>=L[n+1][1])n++;
 const prev=n?L[n-1][0]:(i>1?SCREENS[i-1].at(-1)[0]:L[0][0]),at=n?s.start+L[n][1]*s.dur:s.start-.05,m=ease(t,at,.45);
 const shake=i===7?Math.sin((t-s.start)*46)*22*Math.exp(-(t-s.start-.3)*6)*(t>s.start+.3):0;
 const sheen=((t-s.start-.5)/.9)*900-250;
 return <div style={{position:'absolute',left:0,top:0,width:428,height:888,transformOrigin:`${fx+14}px ${fy+14}px`,filter:speed>14?`blur(${cl((speed-14)/9,0,9)}px)`:'none',
  transform:`translate(${x-fx-14+shake}px,${y-fy-14+Math.sin(t*1.3)*6}px) perspective(2200px) rotateY(${ry+Math.sin(t*.8)*1.5}deg) rotateX(${rx}deg) rotateZ(${rz}deg) scale(${z})`,
  background:'linear-gradient(135deg,#46589e,#050A24 30%,#050A24 75%,#8a7433)',borderRadius:68,padding:14,boxShadow:'0 70px 130px #000b'}}>
  <div style={{width:400,height:860,borderRadius:54,overflow:'hidden',position:'relative',background:'#eef'}}>
   <Img src={src(prev)} style={{position:'absolute',width:400,transform:`scale(${1-.08*m})`,filter:`brightness(${1-.4*m})`}}/>
   <Img src={src(L[n][0])} style={{position:'absolute',width:400,clipPath:`circle(${m*130}% at 50% ${n?70:50}%)`,transform:`scale(${1.12-.12*m})`}}/>
   {i===4&&n===0&&<div style={{position:'absolute',left:0,right:0,height:120,top:((t-s.start)*700)%1000-120,background:'linear-gradient(transparent,#F5B31677,transparent)'}}/>}
   <div style={{position:'absolute',top:-100,bottom:-100,width:110,left:sheen,transform:'rotate(18deg)',background:'linear-gradient(90deg,transparent,#fff5,transparent)'}}/>
  </div></div>};
const Words=({text,t,at,size})=>{let k=0;return text.split('|').map((line,l)=><div key={l} style={{display:'flex',gap:size*.26,flexWrap:'wrap'}}>{line.replace(/\*(.+?)\*/g,(_,a)=>a.split(' ').map(w=>'~'+w).join(' ')).split(' ').map((w,j)=>{const m=sp(t,at+(k++)*.09,12);const g=w[0]==='~';
 return <span key={j} style={{overflow:'hidden',display:'inline-block',padding:'0 4px 8px'}}><span style={{display:'inline-block',color:g?GOLD:'#fff',transform:`translateY(${(1-m)*115}%) rotate(${(1-m)*9}deg)`,fontSize:size,fontWeight:800,letterSpacing:-3,lineHeight:1.08}}>{w.replace('~','')}</span></span>})}</div>)};
const Flame=({t})=>{const at=k=>[[960,520],[1760,170],[180,200],[1780,900],[150,880],[1740,160],[190,160],[1760,880],[170,220],[1750,200],[960,330]][k];
 const p=u=>{let i=0;while(i<10&&u>=S[i+1])i++;const a=at(i),b=at(Math.min(10,i+1)),m=io(cl((u-(i<10?S[i+1]-.7:u))/.9));return[lerp(a[0],b[0],m),lerp(a[1],b[1],m)-Math.sin(m*Math.PI)*260+Math.sin(u*3)*14]};
 return <>{Array.from({length:26},(_,k)=>{const[x,y]=p(t-k*.022),r=26*(1-k/28);return <div key={k} style={{position:'absolute',left:x-r/2,top:y-r/2,width:r,height:r,borderRadius:r,background:k?GOLD:'#fff6d0',opacity:(1-k/26)*.9,boxShadow:k?'none':`0 0 50px 22px ${GOLD}88`}}/>})}</>};
const Back=({t})=>{const[,v]=camAt(Math.max(t,S[1]));const names=['s_home','t_lessons','s_progress','t_insights','s_topic','s_welcome','t_review','s_result0','s_note','s_tests'];
 return <AbsoluteFill style={{background:'radial-gradient(1400px 1000px at 50% 40%,#1b4bd0,#0A1D6B 48%,#040a2c)'}}>
  <AbsoluteFill style={{perspective:1400}}><div style={{position:'absolute',left:-700,right:-700,bottom:-520,height:1100,transform:'rotateX(74deg)',backgroundImage:'linear-gradient(#6f8fff33 2px,transparent 2px),linear-gradient(90deg,#6f8fff33 2px,transparent 2px)',backgroundSize:'120px 120px',backgroundPosition:`${-v[0]*.3}px ${t*70}px`,maskImage:'linear-gradient(transparent,#000 55%)'}}/></AbsoluteFill>
  {names.filter(n=>n!=='s_note').map((n,k)=>{const d=.35+(k%3)*.3;return <Img key={n} src={src(n)} style={{position:'absolute',width:150+d*150,borderRadius:30,opacity:.07+d*.08,filter:`blur(${(1-d)*7+1}px)`,left:((k*330-v[0]*d*.5-t*34*d)%2700+2700)%2700-380,top:(k%2?-200:600)+Math.sin(t*.6+k)*36,transform:`rotate(${k%2?9:-9}deg)`}}/>})}
  {Array.from({length:60},(_,k)=>{const r=q=>((Math.sin(k*91.7+q*13.1)*43758.5)%1+1)%1,d=.3+r(3);return <div key={k} style={{position:'absolute',left:((r(1)*2100-v[0]*d*.2)%2100+2100)%2100-90,top:((r(2)*1200-t*30*d)%1200+1200)%1200-60,width:3+d*7,height:3+d*7,borderRadius:9,background:k%4?'#9fbbff':GOLD,opacity:.12+r(4)*.35}}/>})}
 </AbsoluteFill>};
const Intro=({t})=>{if(t>S[1]+.4)return null;const burst=sp(t,.55,11),out=io(cl((t-S[1]+.25)/.55));
 return <AbsoluteFill style={{alignItems:'center',justifyContent:'center',transform:`scale(${1+out*2.4})`,opacity:1-out,filter:`blur(${out*18}px)`}}>
  {[0,1,2].map(k=>{const m=ease(t,.5+k*.14,1.1);return <div key={k} style={{position:'absolute',width:200+m*1500,height:200+m*1500,borderRadius:'50%',border:`${5-k}px solid ${GOLD}`,opacity:(1-m)*.8}}/>})}
  <div style={{display:'flex',alignItems:'center',gap:50}}><Img src={staticFile('logo.png')} style={{width:430,transform:`scale(${burst}) rotate(${(1-burst)*-120}deg)`}}/>
  <div><Words text="Tibeb" t={t} at={.85} size={230}/><div style={{color:GOLD,fontSize:42,fontWeight:700,letterSpacing:lerp(30,3,ease(t,1.2,.9)),opacity:ease(t,1.2,.5)}}>Practice to mastery</div></div></div></AbsoluteFill>};
const Text=({t})=>{let i=0;while(i<10&&t>=S[i+1]-.1)i++;if(i<1||i>9)return null;const[k,h,side]=TXT[i],s=SC[i],gone=io(cl((t-s.start-s.dur+.4)/.3));
 return <div style={{position:'absolute',top:250,left:side?1110:120,width:760,opacity:1-gone,transform:`translateY(${-gone*70}px)`}}>
  <div style={{display:'flex',alignItems:'center',gap:18,marginBottom:14}}><div style={{width:70*sp(t,s.start),height:7,background:GOLD,borderRadius:7}}/><div style={{color:GOLD,fontSize:34,fontWeight:700,opacity:ease(t,s.start,.4)}}>{k}</div></div>
  <Words text={h} t={t} at={s.start+.08} size={92}/></div>};
const Pops=({t})=>POP.map(([i,n,cx,cy,cw,ch,x,y,w,d],k)=>{const s=SC[i],a=s.start+d*s.dur,end=s.start+s.dur-.3;if(t<a||t>end+.3)return null;const m=sp(t,a,12),g=io(cl((t-end)/.3)),q=w/cw;
 return <div key={k} style={{position:'absolute',left:x,top:y-(n==='s_right'?0:0),width:w,height:ch*q,overflow:'hidden',borderRadius:30,boxShadow:`0 40px 90px #000b,0 0 0 5px ${GOLD}`,opacity:cl(m*2)*(1-g),
  transform:`perspective(1600px) translateY(${(1-m)*130+Math.sin(t*2)*6}px) rotateY(${(x<900?1:-1)*(8+(1-m)*40)}deg) scale(${.6+.4*m})`}}><Img src={src(n)} style={{position:'absolute',width:1200*q,left:-cx*q,top:-cy*q}}/></div>});
const End=({t})=>{const a=S[10];if(t<a-.3)return null;const o=io(cl((t-a+.3)/.7));
 const wall=['s_welcome','s_setup','t_new','t_review','s_home','s_topic','s_right','s_wrong','s_result0','s_after','t_insights','s_progress','t_lessons','s_question'];
 const z=lerp(2.1,1,ease(t,a-.1,2.2)),dim=io(cl((t-a-.9)/.8));
 return <AbsoluteFill style={{opacity:o,background:'#06113f'}}>
  <AbsoluteFill style={{transform:`perspective(1800px) rotateX(${lerp(24,10,dim)}deg) rotateZ(-8deg) scale(${z})`,opacity:1-dim*.86,filter:`blur(${dim*5}px)`}}>{wall.map((n,k)=>{const col=k%7,row=Math.floor(k/7),m=sp(t,a-.15+col*.05+row*.12);return <Img key={n} src={src(n)} style={{position:'absolute',width:270,borderRadius:34,left:-60+col*300,top:-40+row*620+(col%2)*90+(row?-1:1)*(t-a)*40+(1-m)*700,boxShadow:'0 30px 60px #000a'}}/>})}</AbsoluteFill>
  <AbsoluteFill style={{alignItems:'center',justifyContent:'center',paddingBottom:90}}>
   <Img src={staticFile('logo.png')} style={{width:380,transform:`scale(${sp(t,a+1,11)})`}}/><Words text="Tibeb" t={t} at={a+1.2} size={190}/>
   <div style={{color:GOLD,fontSize:60,fontWeight:700,opacity:ease(t,a+1.6,.5),transform:`translateY(${(1-ease(t,a+1.6,.6))*40}px)`}}>Learn it all.</div>
   <div style={{color:'#fff',fontSize:32,fontWeight:500,marginTop:12,opacity:ease(t,a+2,.5)}}>Kilinto Secondary School</div></AbsoluteFill></AbsoluteFill>};
const Cap=({t})=>{const s=SC.find(s=>t>=s.v0-.1&&t<s.v1+.25);if(!s)return null;const w=s.text.split(' '),tot=w.reduce((a,x)=>a+x.length+2,0);let acc=0;const f=(t-s.v0)/(s.v1-s.v0);
 return <div style={{position:'absolute',bottom:34,left:0,right:0,display:'flex',justifyContent:'center'}}><div style={{background:'#000d',padding:'10px 30px',borderRadius:18,fontSize:40,fontWeight:700,color:'#fff',display:'flex',gap:12}}>
  {w.map((x,j)=>{const a=acc/tot;acc+=x.length+2;return <span key={j} style={{opacity:f>=a?1:.4,color:f>=a&&f<acc/tot?GOLD:'#fff'}}>{x}</span>})}</div></div>};
const Film=()=>{const t=useCurrentFrame()/FPS;const flash=S.slice(1).reduce((a,s)=>Math.max(a,t>=s&&t<s+.25?(1-(t-s)/.25)*.16:0),0);
 return <AbsoluteFill style={{fontFamily:'Poppins',overflow:'hidden'}}>
  <Back t={t}/>{t>=S[1]-.3&&t<S[10]+.4&&<Phone t={t}/>}<Text t={t}/><Pops t={t}/><Intro t={t}/><End t={t}/><Flame t={t}/>
  <AbsoluteFill style={{background:'radial-gradient(ellipse at center,transparent 55%,#000a)'}}/><AbsoluteFill style={{background:'#ffe9a8',opacity:flash,mixBlendMode:'screen'}}/>
  <Cap t={t}/><Audio src={staticFile('audio.m4a')}/></AbsoluteFill>};
registerRoot(()=><Composition id="tibeb" component={Film} width={1920} height={1080} fps={FPS} durationInFrames={Math.round(J.dur*FPS)}/>);
