// Local process signals only; never send or store process environment contents.
import fs from "node:fs";
const positive=v=>typeof v==="string"&&/^[1-9][0-9]{0,19}$/.test(v);
const ignored=/^(steam(?:webhelper|service)?|fossilize(?:_repla.*)?|pressure-vessel(?:.*)?|pv-bwrap|bwrap|gamescope(?:.*)?|wineserver(?:64)?|wine(?:64)?-preloader|steam-runtime(?:.*)?)$/i;
export function isGameEnvironment(comm, env){
 if(typeof comm!=="string"||ignored.test(comm.trim())||typeof env!=="string")return false;
 const items=env.split("\0");
 const value=key=>items.find(entry=>entry.startsWith(key+"="))?.slice(key.length+1);
 return positive(value("SteamGameId"))&&(positive(value("SteamAppId"))||positive(value("STEAM_COMPAT_APP_ID")));
}
export function scanGaming(proc="/proc",uid=process.getuid()){
 let entries;try{entries=fs.readdirSync(proc,{withFileTypes:true});}catch{return null;}
 for(const entry of entries){
  if(!entry.isDirectory()||!/^[1-9][0-9]*$/.test(entry.name))continue;
  const base=proc+"/"+entry.name;
  try{
   if(fs.statSync(base).uid!==uid)continue;
   const name=fs.readFileSync(base+"/comm","utf8").trim();
   if(ignored.test(name))continue;
   // Only Steam's IDs are used, no environment values are retained or reported.
   if(isGameEnvironment(name,fs.readFileSync(base+"/environ","utf8")))return true;
  }catch{}
 }
 return false;
}
export function sleepDecision(enabled, signal, previous=false){
 return enabled&&(signal===true||(signal===null&&previous));
}
