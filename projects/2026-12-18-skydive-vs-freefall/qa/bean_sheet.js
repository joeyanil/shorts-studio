// QA: draw Bean in every emotion on one sheet (and time the drawing)
const path=require('path'); const V=path.join(__dirname,'../visuals');
const L=require(V+'/lib'), B=require(V+'/bean'); const {createCanvas}=L; const fs=require('fs');
const names=Object.keys(B.EMO), cols=3, rows=Math.ceil(names.length/cols), cw=360, ch=420;
const cv=createCanvas(cols*cw, rows*ch), ctx=cv.getContext('2d'); ctx.fillStyle=L.C.cream; ctx.fillRect(0,0,cv.width,cv.height);
const t0=Date.now();
names.forEach((n,i)=>{ const R=new L.Frame(ctx,1,60+i*7); ctx.save(); ctx.translate((i%cols)*cw, Math.floor(i/cols)*ch); ctx.beginPath(); ctx.rect(0,0,cw,ch); ctx.clip(); ctx.scale(.8,.8);
  L.txt(R,n,220,40,{size:34,font:'Brico'}); const m=i%2?{open:.7,shape:'A'}:{open:0,shape:'A'};
  B.drawBean(R,{x:220,y:500,e:B.EMO[n],mouth:m,look:{x:.6,y:.2},t:2+i*.3,armL:{a:20,b:10},armR:{a:i%2?110:20,b:i%2?-20:10}}); ctx.restore(); });
console.log('drew',names.length,'beans in',Date.now()-t0,'ms');
fs.writeFileSync(__dirname+'/bean_sheet.png', cv.toBuffer('image/png'));
