(() => {
"use strict";
window.__auroraDownloadPage?.destroy?.();
const s=document.createElement("style");s.id="aurora-download-page";
s.textContent=`
.BasicUI .kBw3oxuz7a0-{background:radial-gradient(ellipse at 15% 0%,#77448666 0%,transparent 45%),radial-gradient(ellipse at 100% 60%,#74194e52 0%,transparent 55%),linear-gradient(145deg,#1e112d,#221332 45%,#110e20)!important;color:#fff0fc!important}
.BasicUI .kBw3oxuz7a0- .NO8c6DUrNZo-{background:transparent!important}
.BasicUI .kBw3oxuz7a0- .qydqUDB15Ng-:not(.elEQn8TwE2Q-){border-radius:24px!important;background:linear-gradient(150deg,#7b4c971f,#b74f8a0e)!important;box-shadow:inset 0 0 0 1px #fac4ee1c!important;animation:aurora-download-reveal .24s ease-out both}
.BasicUI .kBw3oxuz7a0- .xtBr-L5Owus-{color:#f9d8f2!important;font-family:Cantarell,"Motiva Sans",sans-serif!important;font-weight:650!important;letter-spacing:.015em!important;border-radius:15px!important}
.BasicUI .kBw3oxuz7a0- ._5WsGYqGq2Qk-{color:#ecabd9!important}
.BasicUI .kBw3oxuz7a0- .bUnE1y97uIw-{background:linear-gradient(120deg,#77488964,#59224c55 70%,#452c6e45)!important;border-radius:18px!important;box-shadow:inset 0 0 0 1px #f4b2e82d,0 4px 12px #08041033!important;transition:background .18s ease,box-shadow .18s ease!important}
.BasicUI .kBw3oxuz7a0- .bUnE1y97uIw-:is(.gpfocus,.gpfocuswithin,:focus-visible){box-shadow:inset 0 0 0 2px #fad4f3,0 5px 18px #b957bc36!important;background:linear-gradient(120deg,#8852a279,#70315d6d 75%,#543b814f)!important}
.BasicUI .kBw3oxuz7a0- .bUnE1y97uIw- img{border-radius:9px!important}
.BasicUI .kBw3oxuz7a0- .uW-1BQoyNPM-{color:#fff1fc!important;font-family:Cantarell,"Motiva Sans",sans-serif!important;font-weight:650!important}
.BasicUI .kBw3oxuz7a0- ._1AOe7sZG5s0-,.BasicUI .kBw3oxuz7a0- .x5WmLt5lMmo-{color:#e0c0df!important}
.BasicUI .kBw3oxuz7a0- ._2sWT7TJmLKQ-{color:#fbc4ea!important}
.BasicUI .kBw3oxuz7a0- .HN4VK7-osJs-{background:#e8afe509!important;border-radius:14px!important;color:#dfbedb!important}
.BasicUI .kBw3oxuz7a0- .RDafB04LWTs-{color:#ead1ef!important}
.BasicUI .kBw3oxuz7a0- .DialogButton{border-radius:12px!important;background:linear-gradient(130deg,#7b4a9b73,#b74c8660)!important;border:1px solid #efb0de33!important;color:#fff3fc!important;transition:background .16s ease,box-shadow .16s ease!important}
.BasicUI .kBw3oxuz7a0- .DialogButton:is(.gpfocus,:focus-visible){background:linear-gradient(130deg,#9965d4,#c25c9e)!important;box-shadow:0 0 0 2px #ffe0f7!important;color:#fff!important}
.BasicUI .kBw3oxuz7a0- [role=progressbar],.BasicUI .kBw3oxuz7a0- progress{border-radius:99px!important;overflow:hidden!important;accent-color:#f58bd3!important}
.BasicUI .kBw3oxuz7a0- progress::-webkit-progress-value,.BasicUI .kBw3oxuz7a0- [role=progressbar]>div{background:linear-gradient(90deg,#a87cff,#f98ed4)!important;border-radius:99px!important}
.BasicUI .kBw3oxuz7a0- progress::-webkit-progress-bar{background:#ffffff20!important}
@keyframes aurora-download-reveal{from{opacity:.35}to{opacity:1}}
@media(prefers-reduced-motion:reduce){.BasicUI .kBw3oxuz7a0- *{animation-duration:0ms!important;transition-duration:0ms!important}}
`;
document.head.append(s);

// Shader progress is distinct from Steam's network downloads.
window.__auroraShaderStatus?.destroy?.();
const shaderStyle=document.createElement("style");shaderStyle.id="aurora-shader-status-style";
shaderStyle.textContent=`
.aurora-shader-card{box-sizing:border-box;color:#fff0fc;border:1px solid #eeb4e85c;background:linear-gradient(130deg,#693a827f,#54226388 55%,#3b285e9c);border-radius:19px;padding:15px 18px;box-shadow:inset 0 1px 0 #ffffff1e,0 5px 16px #09051940;font-family:Cantarell,"Motiva Sans",sans-serif;pointer-events:none}
#aurora-shader-page[data-placement="hero"]{position:absolute;z-index:4;left:50%;top:62%;transform:translate(-50%,-50%);width:min(720px,calc(100% - 64px))}
#aurora-shader-page[data-placement="queue"]{position:relative;margin:8px 14px 12px}
#aurora-shader-preview{margin:6px 0 10px;padding:11px 12px;border-radius:14px}
.aurora-shader-card .as-head{display:flex;justify-content:space-between;align-items:center;gap:10px;color:#eec6eb;font-weight:650;font-size:14px}
.aurora-shader-card .as-percent{font-size:19px;color:#fff0fc;font-weight:750;font-variant-numeric:tabular-nums}
.aurora-shader-card .as-name{font-weight:700;font-size:20px;line-height:1.25;margin:5px 0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.aurora-shader-card .as-meta{font-size:12px;color:#ead3ed;margin-top:5px}
.aurora-shader-card .as-detail{font-size:12px;color:#fff1b8;margin-top:4px;line-height:1.3}.aurora-shader-card .as-detail:empty,.aurora-shader-card .as-health:empty{display:none}.aurora-shader-card .as-health{font-size:12px;color:#d2f5ea;margin-top:4px;line-height:1.25}.aurora-shader-card[data-health="possible_stall"] .as-health{color:#ffd3a6}
.aurora-shader-card .as-track{height:7px;border-radius:99px;overflow:hidden;background:#fff2fe21;margin-top:10px}
.aurora-shader-card .as-fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#a883fd,#f189d8,#ffb9e7);transition:width .45s ease}
#aurora-shader-preview .as-head{font-size:12px}
#aurora-shader-preview .as-name{font-size:14px}
#aurora-shader-preview .as-percent{font-size:15px}
#aurora-shader-preview .as-meta{font-size:11px}
#aurora-shader-preview .as-track{height:5px;margin-top:6px}
@media(prefers-reduced-motion:reduce){.aurora-shader-card .as-fill{transition:none!important}}
`;
document.head.append(shaderStyle);
let fastSample=0;
let shaderPage=null,shaderPreview=null,shaderData=null,shaderBackend=null,shaderRAF=0,shaderDestroyed=false;
const mk=(tag,cl,t)=>{let el=document.createElement(tag);el.className=cl;if(t!==undefined)el.textContent=t;return el};
function makeShaderCard(id){
 const card=mk("section","aurora-shader-card");card.id=id;card.setAttribute("aria-label","Vulkan shader processing");
 const head=mk("div","as-head");head.append(mk("span","","Vulkan shader processing"),mk("span","as-percent",""));
 const track=mk("div","as-track");track.setAttribute("role","progressbar");track.setAttribute("aria-label","Shader compilation");track.setAttribute("aria-valuemin","0");track.setAttribute("aria-valuemax","100");track.append(mk("div","as-fill"));
 card.append(head,mk("div","as-name","Checking Steam…"),track,mk("div","as-meta",""),mk("div","as-detail",""),mk("div","as-health",""));return card;
}
function renderShader(card){
 if(!card)return;
 const d=shaderData||{state:"checking"},active=d.state==="compiling";
 const t=(cl,v)=>{const e=card.querySelector(cl);if(e.textContent!==v)e.textContent=v};
 const pct=active&&Number.isFinite(d.percent)?Math.min(100,Math.max(0,d.percent)):null;
 t(".as-name",active?d.name||"Steam game":d.state==="idle"?"No shaders compiling":d.state==="unavailable"?"Shader status unavailable":"Checking Steam…");
 t(".as-percent",pct===null?"":pct+"%");
 const configured=Number.isFinite(d.configured_workers)?"/"+d.configured_workers:"";
 const workerText=active?(d.workers+configured+" workers"):"";
 const rate=active&&Number.isFinite(d.entries_per_second)?Math.round(d.entries_per_second).toLocaleString()+" entries/s":"";
 const auto=d.accelerator?.enabled?(d.accelerator.mode==="worker-only"?"Aurora · 8-worker mode · stock compiler":"Aurora enabled"):"";
 const replay=active&&Number.isFinite(d.processed)&&Number.isFinite(d.total)?d.processed.toLocaleString()+" / "+d.total.toLocaleString()+" entries":"";
 const jobLabel={new_package:"New shader package",repeat_manifest:"Same cache version replayed",retry:"Retry of same cache version",new_job:"New processing job"}[d.job_kind]||"";
 const phase=active&&d.phase>1?"Replay phase "+d.phase:"";
 const fresh=active&&Number.isFinite(d.log_age)?"Log "+d.log_age+"s ago":"";
 const warning=active?(d.cache_warnings||0):(d.last_job?.warnings||0);
 const healthLabels={working:"Processing",finalizing:"Finalizing cache",busy_no_progress:"CPU active — progress unchanged",possible_stall:"Possible stall · low CPU activity",awaiting_sample:"Waiting for CPU sample",awaiting_log:"Waiting for Steam log"};
 const watch=active?(healthLabels[d.health]||""):"";
 const cpu=active&&Number.isFinite(d.cpu_cores)?d.cpu_cores.toFixed(1)+" CPU cores busy":"";
 const reuse=active&&Number.isFinite(d.transfer?.reuse_percent)?"Latest transfer: "+d.transfer.reuse_percent+"% planned reuse":"";
 const repeat=active&&d.history?.repeat_versions>0?d.history.repeat_versions+" repeated cache version(s) in recent log":"";
 const lowDisk=active&&Number.isFinite(d.disk_free_gib)&&d.disk_free_gib<5?"Low disk space ("+d.disk_free_gib+" GiB free)":"";
 card.dataset.health=active?d.health||"":"";
 t(".as-meta",[workerText,replay,rate,auto].filter(Boolean).join(" · "));
 t(".as-detail",[active?jobLabel:"",phase,fresh,warning?warning+" cache read warning"+(warning===1?"":"s")+" (not confirmed corruption)":"",!active&&d.last_job?.outcome==="completed"?(d.last_name||"Last job")+" completed":d.last_job?.outcome==="interrupted"?"Last job interrupted":""].filter(Boolean).join(" · "));
 t(".as-health",[watch,cpu,reuse,repeat,lowDisk].filter(Boolean).join(" · "));
 const track=card.querySelector(".as-track");track.hidden=!active||pct===null;
 if(pct!==null){track.setAttribute("aria-valuenow",String(pct));card.querySelector(".as-fill").style.width=pct+"%"}else track.removeAttribute("aria-valuenow");
}
function shaderRefresh(){
 if(shaderDestroyed)return;
 const page=document.querySelector(".BasicUI .kBw3oxuz7a0-"),popup=document.querySelector("#aurora-download-card");
 if(page){
  const hero=page.querySelector(".-XITyBpX2sc-"),queue=page.querySelector(".PROq4LY5wsU-");
  const placeholder=hero&&[...hero.children].some(el=>el.classList.contains("elEQn8TwE2Q-"));
  const parent=placeholder?hero:queue,placement=placeholder?"hero":"queue";
  if(parent){
   if(!shaderPage)shaderPage=makeShaderCard("aurora-shader-page");
   if(shaderPage.dataset.placement!==placement)shaderPage.dataset.placement=placement;
   if(shaderPage.parentElement!==parent){if(placeholder)parent.append(shaderPage);else parent.prepend(shaderPage)}
   renderShader(shaderPage)
  }
 }else if(shaderPage){shaderPage.remove();shaderPage=null}
 if(popup){
  const list=popup.querySelector(".ad-list");
  if(list){if(!shaderPreview)shaderPreview=makeShaderCard("aurora-shader-preview");
   if(shaderPreview.parentElement!==popup){popup.insertBefore(shaderPreview,list);window.__auroraHomeDownloads?.relayout?.()}
   renderShader(shaderPreview)
  }
 }else if(shaderPreview){shaderPreview.remove();shaderPreview=null}
}
function shaderSchedule(){if(!shaderDestroyed&&!shaderRAF)shaderRAF=requestAnimationFrame(()=>{shaderRAF=0;shaderRefresh()})}
const shaderObserver=new MutationObserver(records=>{
 if((shaderPage&&!shaderPage.isConnected)||(shaderPreview&&!shaderPreview.isConnected)){shaderSchedule();return}
 const relevant=".kBw3oxuz7a0-,#aurora-download-card";
 if(records.some(r=>{
  const t=r.target;if(t instanceof Element&&t.closest(".aurora-shader-card"))return false;
  if(t instanceof Element&&t.closest(relevant))return true;
  return [...r.addedNodes].some(n=>n instanceof Element&&(n.matches(relevant)||n.querySelector(relevant)));
 }))shaderSchedule();
});shaderObserver.observe(document.body,{subtree:true,childList:true});
window.__auroraShaderStatus={
 verify:()=>({monitor:3,wanted:!document.hidden&&!!(document.querySelector(".BasicUI .kBw3oxuz7a0-")||document.querySelector("#aurora-download-card")),backend:shaderBackend,state:shaderData?.state??null,percent:shaderData?.percent??null,name:shaderData?.name??null,mountedPage:!!shaderPage?.isConnected,mountedPreview:!!shaderPreview?.isConnected}),
 setBackend(source){shaderBackend=source},
 setData(data,source){if(source==="fast")fastSample=Date.now();else if(Date.now()-fastSample<8000)return false;if(shaderDestroyed||!data||typeof data!=="object")return false;if(source)shaderBackend=source;shaderData=data;shaderRefresh();window.__auroraHomeDownloads?.relayout?.();return true},
 destroy(){shaderDestroyed=true;shaderObserver.disconnect();if(shaderRAF)cancelAnimationFrame(shaderRAF);shaderPage?.remove();shaderPreview?.remove();shaderStyle.remove();delete window.__auroraShaderStatus}
};
shaderRefresh();


window.__auroraDownloadPage={verify:()=>({version:3,rules:s.sheet?.cssRules.length??0,visible:!!document.querySelector(".kBw3oxuz7a0-")}),destroy(){window.__auroraShaderStatus?.destroy?.();s.remove();delete window.__auroraDownloadPage}};
return "Aurora downloads page ready";
})();

