// Runs as the gaming user. No listener, arbitrary shell, root escalation or outbound network.
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
import {execFile} from "node:child_process";
import {promisify} from "node:util";
import {scanGaming,sleepDecision} from "./gaming-sleep.mjs";
const run=promisify(execFile), dir=path.dirname(fileURLToPath(import.meta.url)), version=6;
if(process.getuid()===0)throw Error("Must run as gaming user");
const source=fs.readFileSync(path.join(dir,"home-center.js"),"utf8");
const allowed=new Set(["accel_on","accel_off",...["rose","violet","cyan","white","off"].map(x=>"led_color_"+x),...["0","25","50","75","100"].map(x=>"led_level_"+x)]);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function evaluate(expression,target="home"){
 const tabs=await(await fetch("http://127.0.0.1:8080/json/list",{redirect:"error",signal:AbortSignal.timeout(2000)})).json();
 const matches=tabs.filter(t=>t.type==="page"&&(target==="home"?t.title==="Steam Big Picture Mode":/^notificationtoasts_uid[0-9]+$/.test(t.title))&&/^ws:\/\/127\.0\.0\.1:8080\/devtools\/page\/[a-zA-Z0-9_-]+$/.test(t.webSocketDebuggerUrl));
 if(matches.length!==1)return null;
 const ws=new WebSocket(matches[0].webSocketDebuggerUrl);
 try{
  await new Promise((res,rej)=>{const t=setTimeout(()=>rej(Error("Connection timeout")),2500);ws.onopen=()=>{clearTimeout(t);res()};ws.onerror=()=>{clearTimeout(t);rej(Error("Connection failed"))}});
  return await new Promise((res,rej)=>{const t=setTimeout(()=>rej(Error("Response timeout")),3000);ws.onmessage=e=>{try{const m=JSON.parse(e.data);if(m.id!==1)return;clearTimeout(t);m.error||m.result?.exceptionDetails?rej(Error("Evaluation failed")):res(m.result?.result?.value)}catch(err){clearTimeout(t);rej(err)}};ws.send(JSON.stringify({id:1,method:"Runtime.evaluate",params:{expression,returnByValue:true}}))});
 }finally{ws.close()}
}
async function backend(action){
 try{const {stdout}=await run("/usr/bin/python3",[path.join(dir,"user_controls.py"),action],{timeout:18000,maxBuffer:32768});return JSON.parse(stdout)}
 catch(e){try{return JSON.parse(e.stdout)}catch{return {ok:false,message:"Backend timed out or became unavailable"}}}
}
let lastId="", lastToast="", sleepEnabled=true, sleeping=false, initialized=false, lastSensor=0, lastGameCheck=0, gameSignal=false, lastToastCheck=0;
while(true){
 let delay=2300;
 try{
  const now=Date.now();
  if(!initialized){const start=await evaluate("window.__auroraHomeCenter?.verify?.()??null").catch(()=>null);if(start?.prefs)sleepEnabled=start.prefs.gamingSleep!=="Off";initialized=true;}
  if(now-lastGameCheck>=3000){gameSignal=scanGaming();lastGameCheck=now;}
  const shouldSleep=sleepDecision(sleepEnabled,gameSignal,sleeping);
  if(shouldSleep){
   if(!sleeping){
    // One final home message; no per-game polling or sensor subprocesses.
    await evaluate("window.__auroraHomeCenter?.setSleeping?.(true);true").catch(()=>null);
    sleeping=true;lastToast="";lastSensor=0;
   }
   await sleep(3500);continue;
  }
  if(sleeping){sleeping=false;lastSensor=0;await evaluate("window.__auroraHomeCenter?.setSleeping?.(false);true").catch(()=>null);}

  const s=await evaluate("({orbit:!!document.querySelector('[data-aurora-true-orbit]'), center:window.__auroraHomeCenter?.verify?.()??null})");
  if(s?.orbit){
   if(s.center?.version!==version){await evaluate(source);lastId="";lastSensor=0;}
   else {
    sleepEnabled=s.center.prefs?.gamingSleep!=="Off";
    if(s.center.sleeping)await evaluate("window.__auroraHomeCenter?.setSleeping?.(false);true");
    if(s.center.active&&s.center.prefs?.notifications==="Show"&&now-lastToastCheck>=2000){
     lastToastCheck=now;
     const msg=await evaluate("(()=>{const e=document.querySelector('#browserview_target [role=alert]');if(!e||!e.children.length)return '';return Array.from(e.children).filter(n=>n.getBoundingClientRect().width>0&&n.getBoundingClientRect().height>0&&getComputedStyle(n).visibility!=='hidden').map(n=>n.innerText).join(' ').trim().slice(0,120)})()","toast").catch(()=>null);
     if(msg&&msg!==lastToast)await evaluate("window.__auroraHomeCenter?.notify?.("+JSON.stringify(msg)+");true");
     if(typeof msg==="string")lastToast=msg;
    }else if(!s.center.active||s.center.prefs?.notifications!=="Show")lastToast="";
    if(s.center.expanded){
    const p=s.center.pending;
    if(p&&typeof p.id==="string"&&/^[a-z0-9-]{1,64}$/.test(p.id)&&p.id!==lastId&&allowed.has(p.action)){
     lastId=p.id;
     const r=await backend(p.action);
     await evaluate("window.__auroraHomeCenter?.actionResult?.("+JSON.stringify(p.id)+","+JSON.stringify(r)+");true");
    }
    const poll=s.center.refreshRequested||now-lastSensor>=4500;
    if(poll){
     lastSensor=Date.now();
     const data=await backend("status");
     if(data.user_bridge===true)await evaluate("window.__auroraHomeCenter?.setData?.("+JSON.stringify(data)+");true");
    }
    }
   }
   if(!s.center?.expanded&&s.center?.prefs?.notifications==="Hide")delay=4200;
  }else delay=4200;
 }catch{}
 await sleep(delay);
}
