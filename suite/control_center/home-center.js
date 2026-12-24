(() => {
"use strict";
const VERSION=3, ROOT="[data-aurora-true-orbit]", SLOT=".ReactVirtualized__Grid__innerScrollContainer > [data-aurora-slot]";
window.__auroraHomeCenter?.destroy?.();
const style=document.createElement("style");
style.id="aurora-home-center-style";
style.textContent=`
#aurora-home-center-hint {position:absolute;bottom:43px;left:50%;transform:translateX(-50%);z-index:9;padding:5px 13px;border:0;border-radius:18px;background:#171622ad;color:#f4ebff;font-size:12px;font-weight:600;cursor:pointer;}
[data-aurora-center-expanded] #aurora-home-center-hint {opacity:0;pointer-events:none;}
.BasicUI [data-aurora-center-expanded] .ReactVirtualized__Grid__innerScrollContainer > [data-aurora-slot],.BasicUI [data-aurora-center-expanded] #aurora-orbit-title {opacity:0!important;transition:none!important;}
.BasicUI [data-aurora-center-expanded][data-aurora-center-handoff] .ReactVirtualized__Grid__innerScrollContainer > [data-aurora-slot]{opacity:var(--aurora-visibility,1)!important;transition:opacity 105ms linear!important;}
.BasicUI [data-aurora-center-expanded][data-aurora-center-handoff] #aurora-orbit-title{opacity:1!important;transition:opacity 105ms linear!important;}

#aurora-home-center {position:absolute;inset:48px 0 36px;z-index:30;overflow:hidden;color:#ffeffb;background:transparent!important;}
#aurora-home-center .ring {position:absolute;inset:0;pointer-events:none;}
#aurora-home-center .orbit-cover {position:absolute;display:flex;align-items:center;justify-content:center;box-sizing:border-box;width:var(--cover-w);height:var(--cover-h);border-radius:9px;overflow:hidden;box-shadow:0 8px 20px #0805108c,0 0 0 1px #ffffff27;background:#282238;transform:translate(-50%,-50%) rotate(var(--rot));will-change:transform,opacity;}
#aurora-home-center .orbit-cover img{display:block;width:100%;height:100%;object-fit:cover;}
#aurora-home-center .orbit-cover.library{font-size:12px;font-weight:700;}
#aurora-home-center .center{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:min(36vw,378px);max-height:70%;box-sizing:border-box;padding:14px 15px 12px;border-radius:25px;background:linear-gradient(145deg,rgba(255,231,248,.30),rgba(120,63,157,.18) 40%,rgba(36,18,60,.30));border:1px solid rgba(255,242,250,.56);box-shadow:0 16px 38px rgba(20,5,35,.30),inset 0 1px 1px rgba(255,255,255,.55),inset 0 -1px 1px rgba(255,181,235,.20);backdrop-filter:blur(26px) saturate(145%);display:grid;gap:10px;animation:aurora-center-in 420ms cubic-bezier(.18,.8,.2,1) both;}
@keyframes aurora-center-in{from{opacity:0;transform:translate(-50%,calc(-50% + 18px)) scale(.93)}to{opacity:1;transform:translate(-50%,-50%) scale(1)}}
#aurora-home-center.closing .center {animation:aurora-center-out 260ms ease both;}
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
#aurora-home-center .module{background:#ffffff09;border-radius:6px;padding:4px;font-size:10px;text-align:center;}
#aurora-home-center .help{font-size:10px;color:#fff2fb;text-align:center;text-shadow:0 1px 6px #25103099;}
@media(max-height:500px){#aurora-home-center .center{padding:8px;gap:4px;}#aurora-home-center .center h2{font-size:17px;}#aurora-home-center .metric{padding:4px 6px;}}
@media(prefers-reduced-motion:reduce){#aurora-home-center .center,#aurora-home-center.closing .center{animation:none!important;}#aurora-home-center button{transition:none;}}

`;
document.head.append(style);
let root=null,overlay=null,hint=null,expanded=false,view="overview",selected=0,metrics=null,lastTransition=0,disposed=false,observer=null,frame=0,refreshRequested=false,previousFocus=null,closing=false,closeTimer=0,handoffTimer=0;
const motion=()=>!window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const ease="cubic-bezier(.18,.8,.2,1)";
const modules=["Accelerator","Orbit","Glass","Pulse","Frost","Battery","Doctor","Benchmark","Vision","Dynamic Island","Boot","AI"];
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
  if(typeof raw==="number"){let n=navNode(e.target)||navNode(root?.querySelector("._8yMpZzQWXLQ-"));if(n){let v=n.ComputeRelativeDirection(raw,1),h=n.ComputeRelativeDirection(raw,2);if(v===1)return "down";if(v===2)return "up";if(h===1)return "right";if(h===2)return "left";}}
 }
 return null;
}
function selection(){if(!overlay)return;const buttons=[...overlay.querySelectorAll(".actions button")];selected=Math.min(Math.max(selected,0),buttons.length-1);buttons.forEach((b,i)=>{if(i===selected)b.setAttribute("data-selected","");else b.removeAttribute("data-selected");});}
function handleDirection(dir,e){
 if(!nativeGridFocus(e))return;
 if(closing){consume(e);return;}
 if(!expanded&&dir==="down"){consume(e);open();return;}
 if(!expanded)return;
 if(dir==="up"){consume(e);if(Date.now()-lastTransition>430)close();return;}
 if(dir==="down"){consume(e);return;}
 if(dir==="left"||dir==="right"){consume(e);const n=overlay.querySelectorAll(".actions button").length;selected=(selected+(dir==="right"?1:-1)+n)%n;selection();}
}
function onDirection(e){const dir=direction(e);if(dir)handleDirection(dir,e);}
function onOK(e){if((expanded||closing)&&focusInside(e)){consume(e);if(closing)return;overlay.querySelectorAll(".actions button")[selected]?.click();}}
function onCancel(e){if(expanded&&focusInside(e)){consume(e);close();}}
function onKey(e){if(e.ctrlKey||e.altKey||e.metaKey)return;let dir={ArrowUp:"up",ArrowDown:"down",ArrowLeft:"left",ArrowRight:"right"}[e.key];if(dir){handleDirection(dir,e);return;}if(expanded&&focusInside(e)&&e.key==="Escape"){consume(e);close();}else if(expanded&&focusInside(e)&&["Enter"," "].includes(e.key)&&!e.target.closest?.("button"))onOK(e);}
function onWheel(e){if(!focusInside(e)||Math.abs(e.deltaY)<Math.abs(e.deltaX)||Math.abs(e.deltaY)<8)return;if(expanded||closing||e.deltaY>0){consume(e);if(closing||Date.now()-lastTransition<430)return;if(e.deltaY>0){if(!expanded)open();}else if(expanded)close();}}
function sourceCard(slot){return slot.querySelector("._8yMpZzQWXLQ-")||slot.querySelector(".vBiGF8lDUsk-")||slot;}
function frameTransform(card,source){
 const r=source.getBoundingClientRect(),v=card.getBoundingClientRect();
 const dx=r.left+r.width/2-(v.left+v.width/2),dy=r.top+r.height/2-(v.top+v.height/2);
 const slot=card._auroraSlot,rotation=Number.parseFloat(slot?.style.getPropertyValue("--aurora-angle"))||0;const size=Number.parseFloat(slot?.style.getPropertyValue("--aurora-size"))||1;
 const scale=Math.max(.3,Math.min(3,((source.offsetWidth||r.width)*size)/card.offsetWidth));
 return "translate(calc(-50% + "+dx+"px),calc(-50% + "+dy+"px)) rotate("+rotation+"deg) scale("+scale+")";
}
function ring(animateEntry=false){
 const r=overlay?.querySelector(".ring");if(!r||!root)return;
 const slots=[...root.querySelectorAll(SLOT)],w=overlay.clientWidth,h=overlay.clientHeight;if(!w||!h)return;
 const coverW=Math.round(Math.min(74,w*.073,h*.132)),coverH=Math.round(coverW*1.5);
 const rx=Math.min(w*.37,w/2-coverW*.75),ry=Math.max(40,h/2-coverH*.64);
 r.style.setProperty("--cover-w",coverW+"px");r.style.setProperty("--cover-h",coverH+"px");
 r.replaceChildren();
 slots.forEach((slot,i)=>{
  const a=-Math.PI/2+2*Math.PI*i/Math.max(1,slots.length),card=el("div","orbit-cover");
  card.style.left=(w/2+Math.cos(a)*rx)+"px";card.style.top=(h/2+Math.sin(a)*ry)+"px";
  const rot=Math.round(Math.cos(a)*-8)+"deg";card.style.setProperty("--rot",rot);
  const source=sourceCard(slot);card._auroraSource=source;card._auroraSlot=slot;
  card._auroraStartOpacity=Number(getComputedStyle(slot).opacity)||0;
  const img=[...slot.querySelectorAll("img")].find(n=>n.complete&&n.naturalHeight>=n.naturalWidth&&n.currentSrc&&n.naturalWidth>0);
  const name=slot.querySelector(".mD402PM9LNI-")?.textContent?.trim()||"Game";
  if(img){const clone=el("img");clone.src=img.currentSrc;clone.alt=name;card.append(clone);}
  else if(slot.querySelector(".vBiGF8lDUsk-")){card.classList.add("library");card.textContent="Library";}
  else card.textContent=name;
  r.append(card);
 });
 if(animateEntry&&motion()){for(const card of r.children){const end="translate(-50%,-50%) rotate("+card.style.getPropertyValue("--rot")+")";const initial=frameTransform(card,card._auroraSource);card.animate([{transform:initial,opacity:card._auroraStartOpacity},{transform:end,opacity:1}],{duration:425,easing:ease});}}
}

function render(){
 if(!expanded||!overlay)return;
 const center=overlay.querySelector(".center");center.replaceChildren();
 const header=el("div","center-header");header.append(el("h2","","Aurora"),el("div","subtitle",view==="overview"?"Control Center": "Modules · preview"));center.append(header);
 if(view==="overview"){
  let group=el("div","metrics");
  for(const [label,key,unit] of [["Battery","battery_percent","%"],["RAM","memory_percent","%"],["CPU","cpu_temp","°C"],["GPU","gpu_temp","°C"]]){
   let item=el("div","metric");const value=el("strong","",metrics?.[key]==null?"—":metrics[key]+unit);value.dataset.metric=key;value.dataset.unit=unit;item.append(el("span","",label),value);group.append(item);
  }center.append(group);
 }else{const group=el("div","modules");modules.forEach((name,i)=>{let item=el("div","module",name);item.title=i<3?"Existing separate component":"Planned, not enabled";group.append(item);});center.append(group);}
 const actions=el("div","actions");
 function button(label,fn){const b=el("button","",label);b.type="button";b.addEventListener("click",fn);actions.append(b)}
 button(view==="overview"?"Modules":"Overview",()=>{view=view==="overview"?"modules":"overview";selected=0;render()});
 button("Refresh",()=>{refreshRequested=true;});
 button("Back to games",close);center.append(actions,el("div","help","↑ Games · ← → Select · A Confirm"));selection();
}
function open(){
 if(!visibleRoot()||expanded||closing)return false;
 previousFocus=root.querySelector(".ReactVirtualized__Grid__innerScrollContainer .gpfocus")||root.querySelector(".ReactVirtualized__Grid__innerScrollContainer [data-aurora-slot] ._8yMpZzQWXLQ-");
 expanded=true;lastTransition=Date.now();view="overview";selected=0;refreshRequested=true;
 overlay=el("section");overlay.id="aurora-home-center";overlay.setAttribute("aria-label","Aurora Control Center");overlay.append(el("div","ring"),el("div","center"));root.append(overlay);ring(true);root.setAttribute("data-aurora-center-expanded","");render();return true;
}
function finishClose(){
 if(closeTimer)clearTimeout(closeTimer);closeTimer=0;if(handoffTimer)clearTimeout(handoffTimer);handoffTimer=0;
 root?.removeAttribute("data-aurora-center-handoff");root?.removeAttribute("data-aurora-center-expanded");overlay?.remove();overlay=null;closing=false;
 if(previousFocus?.isConnected){const focus=document.activeElement;if(!root?.contains(focus)||!focus?.getBoundingClientRect?.().width)previousFocus.focus({preventScroll:true});}previousFocus=null;
}
function close(immediate=false){
 if(!expanded&&!closing)return false;
 expanded=false;lastTransition=Date.now();refreshRequested=false;
 if(immediate===true||!motion()||!overlay){finishClose();return true;}
 if(closing)return false;closing=true;overlay.classList.add("closing");
 for(const card of overlay.querySelectorAll(".orbit-cover"))if(card._auroraSource?.isConnected){
  const current="translate(-50%,-50%) rotate("+card.style.getPropertyValue("--rot")+")";
  const target=frameTransform(card,card._auroraSource);
  card.animate([{transform:current,opacity:1,offset:0,easing:ease},{transform:target,opacity:card._auroraStartOpacity,offset:.73,easing:"linear"},{transform:target,opacity:0,offset:1}],{duration:440,easing:"linear",fill:"forwards"});
 }
 handoffTimer=setTimeout(()=>{if(closing)root?.setAttribute("data-aurora-center-handoff","");},320);
 closeTimer=setTimeout(finishClose,445);return true;
}

function bindRoot(){
 const next=rootNow();if(next===root&&root?.isConnected)return;
 close(true);hint?.remove();hint=null;root=next;if(!root)return;
 hint=el("button","","↓  Control Center");hint.id="aurora-home-center-hint";hint.type="button";hint.addEventListener("click",open);root.append(hint);
}
function schedule(){if(!disposed&&!frame)frame=requestAnimationFrame(()=>{frame=0;bindRoot();});}
function resized(){if(expanded)ring();}
observer=new MutationObserver(records=>{if(records.some(r=>r.type==="childList"||r.attributeName==="data-aurora-true-orbit"))schedule()});
observer.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:["data-aurora-true-orbit"]});
document.addEventListener("vgp_ondirection",onDirection,true);document.addEventListener("vgp_onok",onOK,true);document.addEventListener("vgp_oncancel",onCancel,true);document.addEventListener("keydown",onKey,true);document.addEventListener("wheel",onWheel,{capture:true,passive:false});window.addEventListener("resize",resized);
window.__auroraHomeCenter={
 verify(){return {version:VERSION,active:visibleRoot(),expanded,closing,coverCount:overlay?.querySelectorAll(".orbit-cover").length??0,view,refreshRequested};},
 open,close,
 setData(data){metrics=data&&typeof data==="object"?data:null;refreshRequested=false;if(expanded&&overlay){for(const field of overlay.querySelectorAll("[data-metric]")){const v=metrics?.[field.dataset.metric];field.textContent=v==null?"—":v+field.dataset.unit;}}},
 destroy(){disposed=true;close(true);hint?.remove();observer?.disconnect();if(frame)cancelAnimationFrame(frame);for(const [type,fn] of [["vgp_ondirection",onDirection],["vgp_onok",onOK],["vgp_oncancel",onCancel],["keydown",onKey],["wheel",onWheel]])document.removeEventListener(type,fn,true);window.removeEventListener("resize",resized);style.remove();delete window.__auroraHomeCenter;}
};bindRoot();return "Aurora Home Control Center ready";
})();
