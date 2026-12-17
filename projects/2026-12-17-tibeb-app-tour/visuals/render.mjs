import {bundle} from '@remotion/bundler';import {selectComposition,renderStill,renderMedia} from '@remotion/renderer';import fs from 'fs';import os from 'os';
const browserExecutable=process.env.BROWSER||null,chromeMode=process.env.MODE||'headless-shell';
const serveUrl=await bundle({entryPoint:'src/index.jsx',publicDir:'public'});
const chromiumOptions=process.env.GL?{gl:process.env.GL}:{};
const composition=await selectComposition({serveUrl,id:'tibeb',browserExecutable,chromeMode,chromiumOptions});
if(process.argv[2]==='stills'){for(const [i,s] of process.argv.slice(3).entries())await renderStill({composition,serveUrl,browserExecutable,chromeMode,frame:Math.round(s*30),output:`still/${String(i).padStart(2,'0')}.jpg`,imageFormat:'jpeg',scale:.4});}
else{let last=0;await renderMedia({composition,serveUrl,browserExecutable,chromeMode,codec:'h264',muted:true,chromiumOptions,frameRange:process.env.RANGE?process.env.RANGE.split('-').map(Number):null,outputLocation:process.argv[3],scale:+(process.env.SCALE||2),concurrency:+(process.env.CONC||Math.min(2,os.cpus().length)),jpegQuality:95,crf:18,hardwareAcceleration:'if-possible',onProgress:({progress})=>{if(progress-last>.1){last=progress;console.log(Math.round(progress*100)+'%')}}});}
