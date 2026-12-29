// Browser integration runner using Chromium's DevTools protocol and Node built-ins.
// Start a local server first. Optional: CV_BASE_URL, CHROME_BIN.
import { spawn } from 'node:child_process';
import { mkdtempSync, mkdirSync, readFileSync, existsSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
const root = fileURLToPath(new URL('../',import.meta.url));
const base = process.env.CV_BASE_URL || 'http://127.0.0.1:8765/';
const browser = process.env.CHROME_BIN || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
mkdirSync(resolve(root,'tmp'),{recursive:true});
const session = mkdtempSync(resolve(root,'tmp/cv-browser-'));
const downloads = resolve(session,'downloads');mkdirSync(downloads);
const child=spawn(browser,['--headless','--no-sandbox','--disable-gpu','--no-first-run','--remote-debugging-port=0',`--user-data-dir=${session}`,'about:blank'],{windowsHide:true,stdio:'ignore'});
const delay = ms=>new Promise(r=>setTimeout(r,ms));
async function waitFor(fn,label,timeout=30000){
  const end=Date.now()+timeout;
  while(Date.now()<end){const result=await fn();if(result)return result;await delay(100);}
  throw Error('Timed out: '+label);
}
let socket;let nextId=0;const pending=new Map();
function send(method,params={},sessionId){
  return new Promise((resolve,reject)=>{
    const id=++nextId;pending.set(id,{resolve,reject});
    socket.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));
  });
}

try {
 const portFile=resolve(session,'DevToolsActivePort');
 await waitFor(()=>existsSync(portFile),'startup');
 const [port,path]=readFileSync(portFile,'utf8').trim().split(/\r?\n/);
 socket=new WebSocket(`ws://127.0.0.1:${port}${path}`);
 await new Promise((r,j)=>{socket.onopen=r;socket.onerror=j;});
 socket.onmessage=e=>{const d=JSON.parse(e.data),p=pending.get(d.id);if(p){pending.delete(d.id);d.error?p.reject(Error(JSON.stringify(d.error))):p.resolve(d.result);}};
 const {targetId}=await send('Target.createTarget',{url:'about:blank'});
 const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
 const evaluate=async expression=>(await send('Runtime.evaluate',{expression,returnByValue:true},sessionId)).result.value;
 for(const width of [1440,390]) {
  await send('Emulation.setDeviceMetricsOverride',{width,height:1000,deviceScaleFactor:1,mobile:false},sessionId);
  await send('Page.navigate',{url:new URL('../index.html',import.meta.url).href},sessionId);
  await waitFor(()=>evaluate('document.readyState === "complete" && document.documentElement.classList.contains("js-enabled")'),'load');
  await waitFor(()=>evaluate('Boolean(window.CVI18n)'),'language controls');
  for (const [language, heading, month] of [['es-AR','OBJETIVO PROFESIONAL','junio/2026'],['en','CAREER OBJECTIVE','June/2026'],['pt-BR','OBJETIVO PROFISSIONAL','junho/2026']]) {
   await evaluate('document.querySelector("#language-toggle").click()');
   if(!await evaluate('!document.querySelector("#language-options").hidden'))throw Error('Language menu');
   await evaluate(`document.querySelector('[data-language="${language}"]').click()`);
   const result=await evaluate(`({lang:document.documentElement.lang, heading:document.querySelector('#objetivo-title').textContent, text:document.querySelector('main').textContent, pdf:document.querySelector('.download-button').getAttribute('href'), hidden:document.querySelector('#language-options').hidden, overflow:document.documentElement.scrollWidth>innerWidth})`);
   if(result.lang!==language || result.heading!==heading || !result.text.includes(month))throw Error('Current translation '+language);
   if(/44\s*9(?:\s*\d){8}/.test(result.text) || result.pdf!==`assets/cv/Richard_Marlon_Balestrim_CV_${{'pt-BR':'PT','es-AR':'ES',en:'EN'}[language]}.pdf`)throw Error('Privacy/download '+language);
   if(!result.hidden || result.overflow)throw Error('Language layout '+width+' '+language);
   console.log('PASS current translation, dates, privacy, download: '+width+' '+language);
  }
  if(await evaluate('document.documentElement.scrollWidth > innerWidth'))throw Error('Horizontal overflow '+width);
  if(width===390) {
   await evaluate('document.querySelector(".menu-toggle").click()');
   if(!await evaluate('document.querySelector("#navigation").classList.contains("is-open")'))throw Error('Menu');
   await evaluate('document.querySelector(".menu-toggle").click()');
  }
  await delay(500);
  const shot=await send('Page.captureScreenshot',{format:'png'},sessionId);
  writeFileSync(resolve(root,`tmp/updated-${width}.png`),Buffer.from(shot.data,'base64'));
  await evaluate('document.querySelector(".theme-toggle").click()');
  if(!await evaluate('document.documentElement.dataset.theme === "minimalista"'))throw Error('Theme');
  console.log('PASS viewport, menu/theme: '+width);
 }
} finally { socket?.close(); child.kill(); }
