(() => {
"use strict";
window.__auroraDownloadProvider?.destroy?.();
const bc=new BroadcastChannel("aurora-downloads-v1");
let items=new Map(), names=new Map(), details=new Map(), overview=null, handles=[], lease=0, timer=0, listening=false, lastSent=0;
const stopHandle=h=>{try{h?.unregister?.()}catch(_){}};
function stop(){listening=false;handles.forEach(stopHandle);handles=[];details.forEach(stopHandle);details.clear();items.clear();names.clear();overview=null;clearTimeout(timer);clearTimeout(lease);timer=lease=0;}
function trackName(id){
 if(names.has(id)||details.has(id))return;
 details.set(id,null);
 try{const h=SteamClient.Apps.RegisterForAppDetails(id,a=>{
   if(!listening)return;
   if(a?.strDisplayName)names.set(id,String(a.strDisplayName));
   queueMicrotask(()=>{stopHandle(details.get(id));details.delete(id);});
   publish();
 });details.set(id,h)}catch(_){details.delete(id)}
}
function publish(){
 if(!listening||timer)return;
 timer=setTimeout(()=>{
  timer=0;lastSent=Date.now();
  const rows=[...items.values()].filter(i=>!i.completed&&(i.active||i.paused||i.queue_index>=0||i.update_type_info?.some(t=>t.has_update&&!t.completed)))
   .sort((a,b)=>Number(b.active)-Number(a.active)||a.queue_index-b.queue_index);
  const packed=rows.slice(0,5).map(i=>{
   trackName(i.appid);
   const live=overview?.update_appid===i.appid?overview:null;
   const info=i.update_type_info?.find(t=>t.has_update&&!t.completed);
   let progress=live?.progress?.[2]??info?.progress?.[2];
   let raw=live?.overall_percent_complete??info?.overall_percent_complete;
   let percent=Number.isFinite(raw)&&raw>=0?Math.max(0,Math.min(100,raw)):null;
   if(percent===null&&progress?.bytes_total>0)percent=Math.min(100,100*progress.bytes_in_progress/progress.bytes_total);
   return {id:i.appid,name:names.get(i.appid)||"Game "+i.appid,status:i.paused?"Paused":i.active?(live?.update_is_shader?"Shader update":"Downloading / installing"):"Queued",percent,done:Math.max(0,Number(progress?.bytes_in_progress)||0),total:Math.max(0,Number(progress?.bytes_total)||0),speed:Math.max(0,Number(live?.update_network_bytes_per_second)||0)};
  });
  bc.postMessage({type:"snapshot",rows:packed,count:rows.length});
 },Math.max(0,500-(Date.now()-lastSent)));
}
function begin(){
 if(listening){publish();return}
 listening=true;
 try{
  handles.push(SteamClient.Downloads.RegisterForDownloadItems((full,groups)=>{
   if(!listening||!Array.isArray(groups))return;
   if(full)items.clear();
   for(const group of groups)if(String(group.remote_client_id)==="0")for(const i of group.item_data||[])items.set(i.appid,i);
   publish();
  }));
  handles.push(SteamClient.Downloads.RegisterForDownloadOverview(o=>{if(listening&&String(o?.remote_client_id)==="0"){overview=o;publish()}}));
  publish();
 }catch(_){stop();bc.postMessage({type:"unavailable"})}
}
bc.onmessage=e=>{
 if(e.data?.type==="open"){begin();clearTimeout(lease);lease=setTimeout(stop,22000)}
 else if(e.data?.type==="close")stop();
};
window.__auroraDownloadProvider={verify:()=>({version:2,listening,items:items.size}),destroy(){stop();bc.close();delete window.__auroraDownloadProvider}};
return "Aurora provider ready";
})();
