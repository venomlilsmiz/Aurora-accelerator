(() => {
"use strict";
const VERSION=9, ROOT="[data-aurora-true-orbit]", SLOT=".ReactVirtualized__Grid__innerScrollContainer > [data-aurora-slot]";
window.__auroraHomeCenter?.destroy?.();
const style=document.createElement("style");
style.id="aurora-home-center-style";
style.textContent=`
#aurora-home-center-hint {position:absolute;bottom:43px;left:50%;transform:translateX(-50%);z-index:9;padding:5px 13px;border:0;border-radius:18px;background:#171622ad;color:#f4ebff;font-size:12px;font-weight:600;cursor:pointer;}
[data-aurora-center-expanded] #aurora-home-center-hint {opacity:0;pointer-events:none;}
/* The same native cards animate into and out of the expanded ring. */
.BasicUI [data-aurora-center-expanded] #aurora-orbit-title {opacity:0!important;transition:opacity 220ms ease!important;}
.BasicUI [data-aurora-center-expanded][data-aurora-center-returning] #aurora-orbit-title{opacity:1!important;transition:opacity 350ms 150ms ease!important;}
.BasicUI [data-aurora-center-expanded]:not([data-aurora-center-handoff]) ._-5HDHEcJvzI- > .bXqaBMkoZYQ-{opacity:0!important;outline:none!important;box-shadow:none!important;}
.BasicUI [data-aurora-center-expanded] .ReactVirtualized__Grid__innerScrollContainer > [data-aurora-expanded-card]{transition:transform 520ms cubic-bezier(.22,.8,.22,1),opacity 420ms ease!important;}
.BasicUI [data-aurora-center-expanded] [data-aurora-expanded-card] .E6FHi-jyiIw-,.BasicUI [data-aurora-center-expanded] [data-aurora-expanded-card] .vBiGF8lDUsk-{transition:transform 520ms cubic-bezier(.22,.8,.22,1),box-shadow 180ms ease!important;}
.BasicUI [data-aurora-center-expanded]:not([data-aurora-center-returning]) .ReactVirtualized__Grid__innerScrollContainer > [data-aurora-expanded-card]{transform:translate3d(var(--center-x),var(--center-y),0)!important;opacity:1!important;z-index:12!important;}
.BasicUI [data-aurora-center-expanded]:not([data-aurora-center-returning]) [data-aurora-expanded-card] .E6FHi-jyiIw-,.BasicUI [data-aurora-center-expanded]:not([data-aurora-center-returning]) [data-aurora-expanded-card] .vBiGF8lDUsk-{transform:rotate(var(--center-angle)) scale(var(--center-scale))!important;}
.BasicUI [data-aurora-center-expanded] .vBiGF8lDUsk-.gpfocus{box-shadow:inset 0 0 0 1px #ffe6fa88,0 8px 18px #1c123b44!important;}
.BasicUI [data-aurora-true-orbit] .vBiGF8lDUsk-{background:linear-gradient(145deg,rgba(89,52,132,.76),rgba(43,24,75,.78))!important;border:1px solid #ffe4fa85!important;backdrop-filter:blur(12px) saturate(125%)!important;box-shadow:inset 0 1px #fff5,0 6px 18px #160c2b55!important;gap:8px!important;}
.BasicUI [data-aurora-true-orbit] .vBiGF8lDUsk-::before{content:""!important;display:block!important;width:38px!important;height:38px!important;background:linear-gradient(#f8d6fa,#e1bafa) 0 0/16px 16px,linear-gradient(#f8d6fa,#e1bafa) 100% 0/16px 16px,linear-gradient(#f8d6fa,#e1bafa) 0 100%/16px 16px,linear-gradient(#f8d6fa,#e1bafa) 100% 100%/16px 16px!important;background-repeat:no-repeat!important;border-radius:5px!important;opacity:.92!important;}
.BasicUI [data-aurora-true-orbit] .vBiGF8lDUsk-::after{content:"Library"!important;color:white!important;font-size:17px!important;font-weight:720!important;text-shadow:0 1px 4px #211334!important;}
.BasicUI [data-aurora-true-orbit] [data-aurora-slot] ._8yMpZzQWXLQ-{background:transparent!important;border-radius:14px!important;box-shadow:0 5px 15px #160c2b55,inset 0 0 0 1px #fff5!important;}
.BasicUI [data-aurora-true-orbit][data-aurora-cover-glass] [data-aurora-slot] ._8yMpZzQWXLQ- img{opacity:.91!important;}
.BasicUI [data-aurora-true-orbit]:not([data-aurora-center-expanded]) .ReactVirtualized__Grid__innerScrollContainer > [data-aurora-slot]{transition:transform 340ms cubic-bezier(.22,.8,.22,1),opacity 220ms ease!important;}
.BasicUI [data-aurora-true-orbit]:not([data-aurora-center-expanded]) .E6FHi-jyiIw-,.BasicUI [data-aurora-true-orbit]:not([data-aurora-center-expanded]) .vBiGF8lDUsk-{transition:transform 340ms cubic-bezier(.22,.8,.22,1),box-shadow 180ms ease!important;}

.BasicUI [data-aurora-true-orbit][data-aurora-motion-off] .ReactVirtualized__Grid__innerScrollContainer > [data-aurora-slot],.BasicUI [data-aurora-true-orbit][data-aurora-motion-off] .E6FHi-jyiIw-,.BasicUI [data-aurora-true-orbit][data-aurora-motion-off] .vBiGF8lDUsk-{transition:none!important;}
#aurora-home-center {position:absolute;inset:48px 0 36px;z-index:30;overflow:hidden;color:#ffeffb;background:transparent!important;}
#aurora-home-center[data-motion-off] .center{animation:none!important;}
#aurora-home-center .center{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:min(36vw,378px);max-height:70%;box-sizing:border-box;padding:14px 15px 12px;border-radius:25px;background:var(--center-glass,linear-gradient(145deg,rgba(255,231,248,.30),rgba(120,63,157,.18) 40%,rgba(36,18,60,.30)));border:1px solid rgba(255,242,250,.56);box-shadow:0 16px 38px rgba(20,5,35,.30),inset 0 1px 1px rgba(255,255,255,.55),inset 0 -1px 1px rgba(255,181,235,.20);backdrop-filter:blur(var(--center-blur,26px)) saturate(145%);display:grid;gap:10px;animation:aurora-center-in 420ms cubic-bezier(.18,.8,.2,1) both;}
@keyframes aurora-center-in{from{opacity:0;transform:translate(-50%,calc(-50% + 18px)) scale(.93)}to{opacity:1;transform:translate(-50%,-50%) scale(1)}}
#aurora-home-center.closing .center {animation:aurora-center-out 360ms ease both;}
@keyframes aurora-center-out{from{opacity:1;transform:translate(-50%,-50%) scale(1)}to{opacity:0;transform:translate(-50%,calc(-50% + 18px)) scale(.93)}}
#aurora-home-center .center h2{margin:0;font-size:24px;font-weight:730;line-height:1.1;color:#fff;letter-spacing:-.035em;text-shadow:0 2px 10px #1b082c66;}
#aurora-home-center .center-header{display:flex;align-items:center;justify-content:space-between;gap:8px;}
#aurora-home-center .subtitle{color:#fff0f8;font-size:11px;text-align:right;font-weight:600;text-shadow:0 1px 6px #24102d99;}
#aurora-home-center .metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:5px;}
#aurora-home-center .metric{background:linear-gradient(145deg,#fff3,#fff1);border:1px solid #fff4;border-radius:14px;padding:8px 5px 7px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:6px;box-shadow:inset 0 1px #fff3;}
#aurora-home-center .metric span{font-size:10px;color:#fff2fb;font-weight:600;text-shadow:0 1px 4px #24102d99;}
#aurora-home-center .metric strong{font-size:17px;white-space:nowrap;font-variant-numeric:tabular-nums;font-weight:700;text-shadow:0 1px 8px #24102d99;}
#aurora-home-center .actions{display:flex;gap:5px;justify-content:center;}
#aurora-home-center button{border:1px solid #fff3;border-radius:20px;padding:7px 7px;background:#ffffff19;color:#fff;font-size:12px;font-weight:650;cursor:pointer;flex:1;transition:background 160ms ease;}
#aurora-home-center button[data-selected],#aurora-home-center button:focus-visible{outline:1px solid #fff5;outline-offset:1px;background:linear-gradient(140deg,#ffb6e68c,#b699ec55);box-shadow:inset 0 1px #fff5,0 0 12px #ef8de935;}
#aurora-home-center .modules{display:grid;grid-template-columns:repeat(3,1fr);gap:4px;}
#aurora-home-center .module{background:#ffffff18;border-radius:10px;padding:7px 3px;font-size:11px;text-align:center;min-width:0;}
#aurora-home-center .settings{display:grid;gap:4px;max-height:180px;overflow-y:auto;scrollbar-width:none;}
#aurora-home-center .statusline{font-size:10px;text-align:center;color:#fff4fa;text-shadow:0 1px 4px #201026;}
#aurora-island-toast{position:absolute;z-index:40;left:50%;top:8px;transform:translateX(-50%);max-width:44%;padding:8px 15px;border-radius:20px;background:#38203bea;border:1px solid #ffd5f5a0;color:white;font-size:12px;box-shadow:0 4px 18px #180b2555;pointer-events:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
#aurora-home-center button.setting{display:flex;justify-content:space-between;align-items:center;text-align:left;border-radius:11px;padding:8px 9px;gap:8px;}
#aurora-home-center .setting strong{white-space:nowrap;color:#fff;font-size:11px;}
#aurora-home-center .note{font-size:11px;line-height:1.4;text-shadow:0 1px 5px #201027;}
#aurora-home-center .warn{color:#ffe18a!important;}
#aurora-home-center .help{font-size:10px;color:#fff2fb;text-align:center;text-shadow:0 1px 6px #25103099;}
/* Floating bubbles: no full rectangular panel or continuous animation. */
#aurora-home-center .center{background:none;border:0;box-shadow:none;backdrop-filter:none;padding:8px 10px;gap:10px;width:min(38vw,390px);}
#aurora-home-center .center-header{justify-content:center;align-items:baseline;gap:8px;width:max-content;max-width:100%;margin:auto;padding:6px 13px;border-radius:999px;background:var(--center-glass);border:1px solid #fff5;box-shadow:0 6px 20px #190b333b,inset 0 1px #fff7;backdrop-filter:blur(var(--center-blur,18px)) saturate(135%);}
#aurora-home-center .center h2{font-size:22px;letter-spacing:-.045em;white-space:nowrap;}
#aurora-home-center .subtitle{font-size:10px;white-space:nowrap;}
#aurora-home-center .metrics{gap:7px;align-items:center;justify-items:center;}
#aurora-home-center .metric{width:100%;max-width:88px;box-sizing:border-box;aspect-ratio:1/1;border-radius:50%;padding:5px;gap:3px;background:radial-gradient(ellipse at 32% 15%,#fff2,transparent 58%),var(--center-glass);border:1px solid #fff8;box-shadow:0 7px 20px #170a2c44,inset 0 1px 2px #ffecfcaa,inset 0 -2px 6px #c5afff22;backdrop-filter:blur(var(--center-blur,18px)) saturate(135%);}
#aurora-home-center .metric strong{font-size:16px;letter-spacing:-.04em;}
#aurora-home-center .metric span{font-size:10px;}
#aurora-home-center .actions{gap:6px;}
#aurora-home-center button{border-radius:999px;background:var(--center-glass);backdrop-filter:blur(var(--center-blur,18px)) saturate(135%);border:1px solid #fff6;box-shadow:0 4px 14px #170a2c44,inset 0 1px #fff5;padding:9px 7px;}
#aurora-home-center .module{border-radius:999px;padding:8px 4px;min-height:30px;}
#aurora-home-center button.setting{border-radius:999px;padding:8px 11px;}
#aurora-home-center .note,#aurora-home-center .statusline,#aurora-home-center .help{background:var(--center-glass);border:1px solid #fff3;border-radius:18px;padding:4px 9px;backdrop-filter:blur(var(--center-blur,18px));}
#aurora-home-center .statusline,#aurora-home-center .help{width:max-content;max-width:100%;margin:auto;}
#aurora-home-center .settings{position:relative;max-height:186px;padding:2px;gap:5px;}
#aurora-home-center button[data-selected],#aurora-home-center button:focus-visible{outline:1px solid #ffebf9;background:linear-gradient(140deg,#f7b5e9b8,#b799ef88);box-shadow:0 0 14px #ed8fde55,inset 0 1px #fff8;}
/* Text remains legible on bright or busy game artwork. */
#aurora-home-center .center h2{font-weight:760;text-shadow:0 1px 3px #140a26;}
#aurora-home-center .subtitle{font-size:12px;font-weight:700;color:#fff;}
#aurora-home-center .metric span{font-size:12px;font-weight:650;color:#fff;text-shadow:0 1px 3px #180c27;}
#aurora-home-center .metric strong{font-size:18px;font-weight:760;color:#fff;text-shadow:0 1px 3px #180c27;}
#aurora-home-center button{font-size:13px;font-weight:720;color:#fff;text-shadow:0 1px 2px #1c102b;border-color:#ffe4fa77;}
#aurora-home-center .module{font-size:13px;font-weight:730;min-height:32px;}
#aurora-home-center .setting strong{font-size:12px;color:#fff;}
#aurora-home-center .note{font-size:12px;line-height:1.36;color:#fff;}
#aurora-home-center .statusline,#aurora-home-center .help{font-size:11px;font-weight:650;color:#fff;}
#aurora-home-center button[data-selected],#aurora-home-center button:focus-visible{background:linear-gradient(145deg,#ffd4ef,#d5b6ff);color:#261334;text-shadow:none;border-color:#fff;}
#aurora-home-center button[data-selected] strong,#aurora-home-center button:focus-visible strong{color:#261334;}
/* Staggered motion when opening the center or changing views. */
#aurora-home-center .center[data-view-enter] > .center-header,
#aurora-home-center .center[data-view-enter] > .note,
#aurora-home-center .center[data-view-enter] > .statusline,
#aurora-home-center .center[data-view-enter] > .help{animation:aurora-bubble-arrive 420ms cubic-bezier(.18,.8,.2,1) both}
#aurora-home-center .center[data-view-enter] > .metrics .metric,
#aurora-home-center .center[data-view-enter] > .modules .module,
#aurora-home-center .center[data-view-enter] > .actions button,
#aurora-home-center .center[data-view-enter] > .settings > *{animation:aurora-bubble-arrive 460ms cubic-bezier(.18,.8,.2,1) both;animation-delay:calc(var(--bubble-index,0) * 45ms)}
@keyframes aurora-bubble-arrive{from{opacity:0;transform:translate3d(0,12px,0) scale(.90)}to{opacity:1;transform:translate3d(0,0,0) scale(1)}}
#aurora-home-center .metric{background:radial-gradient(circle at 30% 14%,#fff6,transparent 47%),var(--center-glass);box-shadow:0 9px 24px #170a2c50,inset 0 1px 2px #fff8,inset 0 -3px 10px #c5afff25}
#aurora-home-center button[data-selected],#aurora-home-center button:focus-visible{box-shadow:0 0 0 2px #ffe6fa8c,0 0 22px #e68add88,inset 0 1px #fff9;transition:background 160ms ease,box-shadow 160ms ease,transform 160ms ease}
#aurora-home-center button:active{transform:scale(.96)}
#aurora-home-center[data-motion-off] .center[data-view-enter] *,#aurora-home-center[data-motion-off] button,#aurora-home-center[data-motion-off] .center{animation:none!important;transition:none!important}
@media(max-height:500px){#aurora-home-center .center{padding:8px;gap:4px;}#aurora-home-center .center h2{font-size:17px;}#aurora-home-center .metric{padding:4px 6px;}}
@media(prefers-reduced-motion:reduce){#aurora-home-center .center[data-view-enter] *,#aurora-home-center button:active{animation:none!important;transition:none!important;transform:none!important;}.BasicUI [data-aurora-true-orbit]:not([data-aurora-center-expanded]) .ReactVirtualized__Grid__innerScrollContainer > [data-aurora-slot],.BasicUI [data-aurora-true-orbit][data-aurora-center-expanded] .ReactVirtualized__Grid__innerScrollContainer > [data-aurora-slot],.BasicUI [data-aurora-true-orbit] .E6FHi-jyiIw-,.BasicUI [data-aurora-true-orbit] .vBiGF8lDUsk-{transition:none!important;}#aurora-home-center .center,#aurora-home-center.closing .center{animation:none!important;}#aurora-home-center button{transition:none;}}

`;
document.head.append(style);
let lastViewKey="";
let root=null,overlay=null,hint=null,expanded=false,view="overview",selected=0,metrics=null,lastTransition=0,disposed=false,observer=null,frame=0,refreshRequested=false,previousFocus=null,sleeping=false,closing=false,closeTimer=0,handoffTimer=0;
const motion=()=>!sleeping&&prefs.motion!=="Off"&&!window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const ease="cubic-bezier(.18,.8,.2,1)";
const modules=["Accelerator","Appearance","Pulse","Frost","Battery","Lighting","Doctor","Boot","AI Advisor"];
const definitions={
 "Accelerator":{note:"Steam background shader workers. Uses the installed Accelerator backend."},
 "Appearance":{note:"Customize Orbit, Glass and the Dynamic Island.",fields:[["Cover size","covers",["Compact","Normal","Large"]],["Game artwork","coverGlass",["Glass","Solid"]],["Animation","motion",["Smooth","Off"]],["Tint","tint",["Aurora","Rose","Violet","Clear"]],["Blur","blur",["Soft","Medium","Strong"]],["Metric text","text",["Normal","Large"]],["Home hint","hint",["Show","Hide"]],["Steam notification island","notifications",["Show","Hide"]],["Gaming Sleep","gamingSleep",["On","Off"]]]},
 "Pulse":{note:"Choose live sensors.",fields:[["Memory","ram",["Show","Hide"]],["Temperature","temps",["Show","Hide"]],["Live updates","live",["On","Paused"]]]},
 "Frost":{note:"Temperature monitoring; fan speed is read-only.",fields:[["Highlight above","heat",["75°C","80°C","85°C","90°C"]]]},
 "Battery":{note:"Battery monitoring; charge limit is read-only.",fields:[["Low battery highlight","battery",["10%","15%","20%","25%"]]]},
 "Lighting":{note:"Supported RGB rings only. Changes are applied directly to the driver."},
 "Doctor":{note:"Check the local connection and sensors. No uploads."},
 "Boot":{note:"Inspect installed boot entries. GRUB editing requires administrator access."},
 "AI Advisor":{note:"Local rule-based recommendations, not a connected AI model."}
};
const defaults={covers:"Normal",coverGlass:"Glass",motion:"Smooth",tint:"Aurora",blur:"Medium",ram:"Show",temps:"Show",live:"On",heat:"80°C",battery:"20%",text:"Normal",hint:"Show",notifications:"Show",gamingSleep:"On"};
let lastData=0,refreshStarted=0,health="Waiting for service",pending=null,resultMessage="",actionTimer=0,refreshTimer=0,toastTimer=0;
function requestRefresh(){refreshRequested=true;refreshStarted=Date.now();health="Checking…";clearTimeout(refreshTimer);refreshTimer=setTimeout(()=>{if(refreshRequested){refreshRequested=false;health="Service did not respond";if(expanded)render();}},7000);if(expanded)render();}
function action(name){if(pending)return;pending={id:Date.now().toString(36)+"-"+Math.random().toString(36).slice(2,9),action:name};resultMessage="Applying…";clearTimeout(actionTimer);actionTimer=setTimeout(()=>{if(pending){pending=null;resultMessage="No confirmation — check status before retrying";if(expanded)render();}},25000);render();}
const healthTimer=setInterval(()=>{if(expanded&&!refreshRequested&&lastData&&Date.now()-lastData>12000&&health!=="Stale · service offline"){health="Stale · service offline";render();}},2000);
function refreshHealth(){const count=["battery_percent","memory_percent","cpu_temp","gpu_temp"].filter(k=>metrics?.[k]!=null).length;return count===4?"OK · 4 sensors connected":count?"Partial · "+count+"/4 sensors":"No sensor readings";}
function showToast(message){if(sleeping||prefs.notifications!=="Show"||!visibleRoot()||typeof message!=="string"||!message.trim())return;let box=document.querySelector("#aurora-island-toast");if(!box){box=el("div");box.id="aurora-island-toast";root.append(box);}box.textContent="Steam · "+message.replace(/\s+/g," ").slice(0,120);clearTimeout(toastTimer);toastTimer=setTimeout(()=>box.remove(),5500);}
let saved={};try{saved=JSON.parse(localStorage.getItem("aurora.home.preferences.v1")||"{}")||{}}catch(_){}
const prefs={...defaults};
for(const page of Object.values(definitions))for(const [,key,values] of page.fields||[])if(values.includes(saved[key]))prefs[key]=saved[key];
const ringSlots=new Set();
let moduleIndex=0,detail=null,navRows=[],lastInput=0,suppressUntil=0,doctorMessage="";
function persist(){try{localStorage.setItem("aurora.home.preferences.v1",JSON.stringify(prefs))}catch(_){}applyPrefs();}
function applyPrefs(){
 if(root){root.toggleAttribute("data-aurora-cover-glass",prefs.coverGlass==="Glass");root.toggleAttribute("data-aurora-motion-off",!motion());}if(prefs.notifications==="Hide")document.querySelector("#aurora-island-toast")?.remove();if(hint)hint.style.display=sleeping||prefs.hint==="Hide"?"none":"";
 if(!overlay)return;
 const tints={Aurora:"linear-gradient(145deg,rgba(82,43,103,.88),rgba(43,23,66,.90))",Rose:"linear-gradient(145deg,rgba(110,47,81,.88),rgba(62,24,55,.90))",Violet:"linear-gradient(145deg,rgba(73,53,128,.88),rgba(37,26,77,.90))",Clear:"linear-gradient(145deg,rgba(55,49,66,.82),rgba(35,30,47,.88))"};
 overlay.toggleAttribute("data-motion-off",prefs.motion==="Off");overlay.style.setProperty("--center-glass",tints[prefs.tint]);overlay.style.setProperty("--center-blur",({Soft:8,Medium:16,Strong:24}[prefs.blur])+"px");
 overlay.querySelectorAll(".metric strong").forEach(n=>{n.style.fontSize=prefs.text==="Large"?"20px":""});
}
function changeField(field,delta){const [,key,values]=field;const i=values.indexOf(prefs[key]);prefs[key]=values[(i+delta+values.length)%values.length];persist();if(key==="covers")ring();render();}

const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n};
const rootNow=()=>document.querySelector(ROOT);
function visibleRoot(){return !!root&&root.isConnected&&rootNow()===root&&root.getBoundingClientRect().width>0&&document.visibilityState!=="hidden";}
function focusInside(e){return visibleRoot()&&!!(e.target instanceof Node&&root.contains(e.target));}
function nativeGridFocus(e){return focusInside(e)&&!!(e.target.closest?.(".ReactVirtualized__Grid__innerScrollContainer")||e.target.closest?.("[data-aurora-slot]")||expanded||(!e.target.getBoundingClientRect?.().width&&!e.target.getBoundingClientRect?.().height));}
function consume(e){e.preventDefault();e.stopImmediatePropagation();}
function navNode(node){
 if(!node)return null;
 let f=node[Object.keys(node).find(k=>k.startsWith("__reactFiber"))];
 for(let i=0;f&&i<8;i++,f=f.return){
  for(const n of [f.memoizedProps?.node,f.memoizedProps?.value])if(n?.m_element===node&&typeof n.ComputeRelativeDirection==="function")return n;
  for(let h=f.memoizedState,j=0;h&&j<35;j++,h=h.next){const n=h.memoizedState?.current;if(n?.m_element===node&&typeof n.ComputeRelativeDirection==="function")return n;}
 }
 return null;
}
function direction(e){
 const d=e.detail;
 for(const raw of [d?.direction,d?.button,d?.buttonCode,d?.key,e.direction,d]){
  if(typeof raw==="string"){const v=raw.toLowerCase();if(v==="up"||v==="arrowup"||v==="dir_up")return "up";if(v==="down"||v==="arrowdown"||v==="dir_down")return "down";if(v==="left"||v==="arrowleft"||v==="dir_left")return "left";if(v==="right"||v==="arrowright"||v==="dir_right")return "right";}
  if(typeof raw==="number"){if(raw===9)return "up";if(raw===10)return "down";let n=navNode(e.target)||navNode(root?.querySelector("._8yMpZzQWXLQ-"));if(n){let v=n.ComputeRelativeDirection(raw,1),h=n.ComputeRelativeDirection(raw,2);if(v===1)return "down";if(v===2)return "up";if(h===1)return "right";if(h===2)return "left";}}
 }
 return null;
}

function flatButtons(){return navRows.flat();}
function selection(){if(!overlay)return;const buttons=flatButtons();selected=Math.max(0,Math.min(selected,buttons.length-1));buttons.forEach((b,i)=>{b.toggleAttribute("data-selected",i===selected);if(i===selected&&b.closest(".settings")){const sc=b.closest(".settings");const br=b.getBoundingClientRect(),sr=sc.getBoundingClientRect();if(br.top<sr.top)sc.scrollTop-=sr.top-br.top;else if(br.bottom>sr.bottom)sc.scrollTop+=br.bottom-sr.bottom;}});}
function back(){if(detail){detail=null;view="modules";selected=moduleIndex;render();}else if(view==="modules"){view="overview";selected=0;render();}else close();}
function handleDirection(dir,e){
 if(sleeping||!nativeGridFocus(e))return;
 if(closing){consume(e);return;}
 if(!expanded){if((dir==="up"||dir==="down")&&Date.now()<suppressUntil){consume(e);return;}if(dir==="down"){consume(e);open();}return;}
 consume(e);
 if(Date.now()-lastTransition<260)return;
 const buttons=flatButtons(),button=buttons[selected],row=navRows.findIndex(r=>r.includes(button)),col=navRows[row]?.indexOf(button)||0;
 if(row<0)return;
 if(view==="overview"&&dir==="up"){close();return;}
 if(dir==="left"||dir==="right"){
  if(button._field){changeField(button._field,dir==="right"?1:-1);return;}
  const items=navRows[row],next=(col+(dir==="right"?1:-1)+items.length)%items.length;selected=buttons.indexOf(items[next]);
 }else if(dir==="up"||dir==="down"){
  if(dir==="up"&&row===0){back();return;}
  const next=navRows[row+(dir==="down"?1:-1)];if(next)selected=buttons.indexOf(next[Math.min(col,next.length-1)]);
 }
 selection();
}
function onDirection(e){const dir=direction(e);if(dir)handleDirection(dir,e);}
function onOK(e){if((expanded||closing)&&focusInside(e)){consume(e);if(closing||Date.now()-lastInput<90)return;lastInput=Date.now();flatButtons()[selected]?.click();}}
function onCancel(e){if((expanded||closing)&&focusInside(e)){consume(e);if(!closing)back();}}
function onKey(e){if(e.ctrlKey||e.altKey||e.metaKey)return;let dir={ArrowUp:"up",ArrowDown:"down",ArrowLeft:"left",ArrowRight:"right"}[e.key];if(dir){handleDirection(dir,e);return;}if((expanded||closing)&&focusInside(e)&&e.key==="Escape"){consume(e);if(!closing)back();}else if((expanded||closing)&&focusInside(e)&&["Enter"," "].includes(e.key))onOK(e);}
function onWheel(e){if(sleeping||!focusInside(e)||Math.abs(e.deltaY)<Math.abs(e.deltaX)||Math.abs(e.deltaY)<8)return;if(expanded||closing||e.deltaY>0||Date.now()<suppressUntil){consume(e);if(closing||Date.now()-lastTransition<430||Date.now()<suppressUntil)return;if(!expanded&&e.deltaY>0)open();else if(expanded&&e.deltaY<0)back();}}
function sourceCard(slot){return slot.querySelector("._8yMpZzQWXLQ-")||slot.querySelector(".vBiGF8lDUsk-")||slot;}
function cleanSlot(slot){slot.removeAttribute("data-aurora-expanded-card");for(const key of ["--center-x","--center-y","--center-angle","--center-scale"])slot.style.removeProperty(key);}
function ring(){
 if(!overlay||!root)return false;
 const slots=[...root.querySelectorAll(SLOT)],bounds=overlay.getBoundingClientRect(),w=overlay.clientWidth,h=overlay.clientHeight;
 if(!w||!h||!slots.length)return false;
 const coverW=Math.round(Math.min(74,w*.073,h*.132)*({Compact:.84,Normal:1,Large:1.12}[prefs.covers])),coverH=Math.round(coverW*1.5);
 const rx=Math.min(w*.37,w/2-coverW*.75),ry=Math.max(40,h/2-coverH*.64), sx=bounds.width/w,sy=bounds.height/h;
 for(const old of ringSlots)if(!slots.includes(old)){cleanSlot(old);ringSlots.delete(old);}
 slots.forEach((slot,i)=>{
  const card=sourceCard(slot),visual=slot.querySelector(".E6FHi-jyiIw-")||card;
  const r=visual.getBoundingClientRect(),sr=slot.getBoundingClientRect(),localScale=sr.width/(slot.offsetWidth||1);
  if(!r.width||!card.offsetWidth||!localScale)return;
  const a=-Math.PI/2+2*Math.PI*i/Math.max(1,slots.length);
  const x=bounds.left+(w/2+Math.cos(a)*rx)*sx,y=bounds.top+(h/2+Math.sin(a)*ry)*sy;
  const matrix=new DOMMatrixReadOnly(getComputedStyle(slot).transform==="none"?undefined:getComputedStyle(slot).transform);
  slot.style.setProperty("--center-x",(matrix.m41+(x-r.left-r.width/2)/localScale).toFixed(3)+"px");
  slot.style.setProperty("--center-y",(matrix.m42+(y-r.top-r.height/2)/localScale).toFixed(3)+"px");
  slot.style.setProperty("--center-angle",Math.round(Math.cos(a)*-8)+"deg");
  slot.style.setProperty("--center-scale",(coverW*sx/(card.offsetWidth*localScale)).toFixed(4));
  slot.setAttribute("data-aurora-expanded-card","");ringSlots.add(slot);
 });
 return ringSlots.size>0;
}

function render(){
 if(!expanded||!overlay)return;
 const center=overlay.querySelector(".center");const viewKey=view+"/"+(detail||"");const animate=motion()&&viewKey!==lastViewKey;lastViewKey=viewKey;center.removeAttribute("data-view-enter");center.replaceChildren();navRows=[];
 const header=el("div","center-header");header.append(el("h2","",detail||"Aurora"),el("div","subtitle",detail?"Settings":view==="overview"?"Control Center":"Modules"));center.append(header);
 function button(parent,label,fn,cls=""){const b=el("button",cls,label);b.type="button";b.addEventListener("pointerdown",e=>e.preventDefault());b.addEventListener("click",e=>{e.stopPropagation();selected=flatButtons().indexOf(b);fn();});parent.append(b);return b;}
 if(view==="overview"){
  const group=el("div","metrics");
  for(const [label,key,unit] of [["Battery","battery_percent","%"],["RAM","memory_percent","%"],["CPU","cpu_temp","°C"],["GPU","gpu_temp","°C"]]){
   if((key==="memory_percent"&&prefs.ram==="Hide")||(key.endsWith("_temp")&&prefs.temps==="Hide"))continue;
   const item=el("div","metric"),value=el("strong");value.dataset.metric=key;value.dataset.unit=unit;item.append(el("span","",label),value);group.append(item);
  }group.style.gridTemplateColumns="repeat("+group.children.length+",minmax(0,1fr))";center.append(group);paintMetrics();
 }else if(!detail){
  const group=el("div","modules");modules.filter(name=>name!=="Lighting"||metrics?.led?.available).forEach((name,i)=>{
   const b=button(group,name,()=>{moduleIndex=i;detail=name;resultMessage="";selected=0;render();},"module");
   if(i%3===0)navRows.push([]);navRows.at(-1).push(b);
  });center.append(group);
 }else{
  const page=definitions[detail],group=el("div","settings");center.append(el("div","note",page.note));
  for(const field of page.fields||[]){const [label,key]=field;const b=button(group,label,()=>changeField(field,1),"setting");b.append(el("strong","","‹ "+prefs[key]+" ›"));b._field=field;navRows.push([b]);}
  const note=text=>group.append(el("div","note",text));
  const control=(label,fn)=>{const b=button(group,label,fn,"setting");navRows.push([b]);return b;};
  if(detail==="Accelerator"){
   const a=metrics?.accelerator;
   note(a?.available?(a.enabled?"Enabled":"Disabled")+" · "+(a.workers??"—")+" workers"+(a.busy?" · shader job running":""):a?.message||"Waiting for user service");
   if(a?.live_control&&!a.busy&&!pending)control(a.enabled?"Disable · restore stock workers":"Enable · eight workers",()=>action(a.enabled?"accel_off":"accel_on"));
   else if(a?.busy)note("Wait for shader processing to finish.");
   else if(a?.message)note(a.message);
  }
  if(detail==="Lighting"){
   const l=metrics?.led;
   note(l?.available?"Joystick rings · brightness "+l.percent+"%":"RGB interface unavailable");
   if(l?.writable&&!pending){
    for(const [label,key] of [["Rose","rose"],["Violet","violet"],["Cyan","cyan"],["White","white"],["Color off","off"]])control(label,()=>action("led_color_"+key));
    for(const level of [0,25,50,75,100])control("Brightness "+level+"%",()=>action("led_level_"+level));
   }else if(!pending)note("Driver not writable by gaming user");
  }
  if(detail==="Frost")note(metrics?.fans?.length?"Fan RPM · "+metrics.fans.join(" / "):"Fan RPM unavailable");
  if(detail==="Battery")note(metrics?.battery_percent==null?"Battery unavailable":"Current charge · "+metrics.battery_percent+"%");
  if(detail==="Doctor"){note(health);for(const b of metrics?.benchmark||[])note("Past shader test · "+b.name+": "+b.compiled+" compiled / "+b.seconds+"s");control("Run connection check",requestRefresh);}
  if(detail==="Boot"){const boot=metrics?.boot;note(boot?.uefi?"UEFI boot detected":"Boot state unavailable");for(const entry of boot?.entries||[])note(entry);note(boot?.timeout==null?"GRUB timeout not readable":"Configured timeout · "+boot.timeout);control("Recheck boot status",requestRefresh);}
  if(detail==="AI Advisor"){
   const p=metrics||{};note(p.battery_percent==null?"Refresh to obtain recommendations.":p.battery_percent<25?"Battery low: consider charging or using a lower-power profile.":"Battery level looks usable.");
   if(p.cpu_temp!=null||p.gpu_temp!=null)note(Math.max(p.cpu_temp||0,p.gpu_temp||0)>=80?"High temperature: check ventilation.":"Temperatures below the 80°C advisory threshold.");
   if(p.memory_percent!=null)note(p.memory_percent>=85?"High memory use: close unused applications.":"Memory pressure appears moderate.");
   control("Recheck recommendations",requestRefresh);
  }
  if(resultMessage&&(detail==="Accelerator"||detail==="Lighting"))note(resultMessage);
center.append(group);
 }
 const actions=el("div","actions");
 if(detail){navRows.push([button(actions,"Back to modules",back)]);}
 else if(view==="modules"){navRows.push([button(actions,"Overview",back),button(actions,"Back to games",close)]);}
 else navRows.push([button(actions,"Modules",()=>{view="modules";selected=0;render()}),button(actions,refreshRequested?"Checking…":"Check status",requestRefresh),button(actions,"Back to games",close)]);
 center.append(actions);if(view==="overview")center.append(el("div","statusline",health));center.append(el("div","help",detail?"D-pad Adjust · A Change · B Back":view==="modules"?"D-pad Select · A Open · B Back":"↑ Games · ← → Select · A Confirm"));applyPrefs();selection();
 if(animate){for(const group of center.querySelectorAll(".metrics,.modules,.actions,.settings"))for(const [i,item] of [...group.children].entries())item.style.setProperty("--bubble-index",i);center.setAttribute("data-view-enter","");}
}
function paintMetrics(){if(!overlay)return;for(const field of overlay.querySelectorAll("[data-metric]")){const k=field.dataset.metric,v=metrics?.[k];field.textContent=v==null?"—":v+field.dataset.unit;field.classList.toggle("warn",v!=null&&((k==="battery_percent"&&v<=parseInt(prefs.battery))||(k.endsWith("_temp")&&v>=parseInt(prefs.heat))));}}
function open(){
 if(sleeping||!visibleRoot()||expanded||closing)return false;
 previousFocus=root.querySelector(".ReactVirtualized__Grid__innerScrollContainer .gpfocus")||root.querySelector(".ReactVirtualized__Grid__innerScrollContainer [data-aurora-slot] ._8yMpZzQWXLQ-");
 expanded=true;lastViewKey="";lastTransition=Date.now();view="overview";detail=null;selected=0;refreshRequested=false;
 overlay=el("section");overlay.id="aurora-home-center";overlay.setAttribute("aria-label","Aurora Control Center");overlay.append(el("div","center"));root.append(overlay);if(!ring()){expanded=false;overlay.remove();overlay=null;return false;}root.getBoundingClientRect();root.setAttribute("data-aurora-center-expanded","");render();requestRefresh();return true;
}
function finishClose(){
 if(closeTimer)clearTimeout(closeTimer);closeTimer=0;if(handoffTimer)clearTimeout(handoffTimer);handoffTimer=0;
 root?.removeAttribute("data-aurora-center-returning");root?.removeAttribute("data-aurora-center-handoff");root?.removeAttribute("data-aurora-center-expanded");
 for(const slot of ringSlots)cleanSlot(slot);ringSlots.clear();
 overlay?.remove();overlay=null;closing=false;previousFocus=null;navRows=[];suppressUntil=Date.now()+250;
}
function close(immediate=false){
 if(!expanded&&!closing)return false;
 expanded=false;lastTransition=Date.now();refreshRequested=false;
 if(immediate===true||!motion()||!overlay){finishClose();return true;}
 if(closing)return false;closing=true;overlay.classList.add("closing");
 // Native cards transition directly back to Orbit's normal transforms. No clone swap.
 root?.setAttribute("data-aurora-center-returning","");
 closeTimer=setTimeout(finishClose,550);return true;
}

function bindRoot(){
 const next=rootNow();if(next===root&&root?.isConnected){if(expanded&&!closing&&[...root.querySelectorAll(SLOT)].some(slot=>!ringSlots.has(slot)))ring();return;}
 close(true);root?.removeAttribute("data-aurora-cover-glass");root?.removeAttribute("data-aurora-motion-off");hint?.remove();hint=null;root=next;if(!root)return;
 hint=el("button","","↓  Control Center");hint.id="aurora-home-center-hint";hint.type="button";hint.addEventListener("click",open);root.append(hint);applyPrefs();
}
function schedule(){if(!disposed&&!sleeping&&!frame)frame=requestAnimationFrame(()=>{frame=0;bindRoot();});}
function resized(){if(expanded)ring();}
observer=new MutationObserver(records=>{if(records.some(r=>r.type==="childList"||r.attributeName==="data-aurora-true-orbit"))schedule()});
observer.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:["data-aurora-true-orbit"]});
document.addEventListener("vgp_ondirection",onDirection,true);document.addEventListener("vgp_onok",onOK,true);document.addEventListener("vgp_oncancel",onCancel,true);document.addEventListener("keydown",onKey,true);document.addEventListener("wheel",onWheel,{capture:true,passive:false});window.addEventListener("resize",resized);
window.__auroraHomeCenter={
 verify(){return {version:VERSION,active:visibleRoot(),expanded,closing,sleeping,coverCount:ringSlots.size,view,detail,selected,selectedLabel:flatButtons()[selected]?.textContent??null,prefs:{...prefs},refreshRequested,pending,health,userBridge:!!metrics?.user_bridge};},
 open,close,
 setSleeping(value){const next=!!value;if(sleeping===next)return;sleeping=next;if(sleeping){close(true);document.querySelector("#aurora-island-toast")?.remove();clearTimeout(refreshTimer);refreshRequested=false;}else bindRoot();applyPrefs();},
 setData(data){if(sleeping||!data||typeof data!=="object")return;
 const requested=refreshRequested, old=metrics, priorHealth=health;
 if(data.user_bridge===true||!metrics?.user_bridge)metrics={...(metrics||{}),...data};
 if(prefs.live==="Paused"&&!requested&&old)for(const k of ["battery_percent","memory_percent","cpu_temp","gpu_temp"])metrics[k]=old[k];
 lastData=Date.now();refreshRequested=false;clearTimeout(refreshTimer);health=refreshHealth();
 if(expanded&&overlay){if(requested||priorHealth!==health||detail==="Accelerator"||detail==="Lighting"||detail==="Doctor"||detail==="Boot"||detail==="AI Advisor"||detail==="Frost"||detail==="Battery"||(!detail&&view==="modules"&&old?.led?.available!==metrics?.led?.available))render();else paintMetrics();}
 },
 actionResult(id,result){if(pending?.id!==id)return;pending=null;clearTimeout(actionTimer);resultMessage=result?.message||"No confirmation";if(result?.data)this.setData(result.data);if(expanded)render();},
 notify:showToast,
 destroy(){disposed=true;clearInterval(healthTimer);clearTimeout(actionTimer);clearTimeout(refreshTimer);clearTimeout(toastTimer);document.querySelector("#aurora-island-toast")?.remove();close(true);root?.removeAttribute("data-aurora-cover-glass");root?.removeAttribute("data-aurora-motion-off");hint?.remove();observer?.disconnect();if(frame)cancelAnimationFrame(frame);for(const [type,fn] of [["vgp_ondirection",onDirection],["vgp_onok",onOK],["vgp_oncancel",onCancel],["keydown",onKey],["wheel",onWheel]])document.removeEventListener(type,fn,true);window.removeEventListener("resize",resized);style.remove();delete window.__auroraHomeCenter;}
};bindRoot();return "Aurora Home Control Center ready";
})();
