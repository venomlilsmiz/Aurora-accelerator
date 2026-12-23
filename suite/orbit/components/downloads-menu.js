(() => {
"use strict";
window.__auroraDownloadMenu?.destroy?.();
const bc=new BroadcastChannel("aurora-downloads-v1"), labels=["Library","Store","Friends & Chat","Media","Downloads"], selectors='[role="menuitem"]';
const style=document.createElement("style");style.id="aurora-grouped-side-menu";
style.textContent=`
[data-aurora-menu-group] > [data-aurora-group-order]{order:var(--aurora-order)!important}
[data-aurora-menu-group="collapsed"] > [data-aurora-group-child]{display:none!important}
[data-aurora-menu-group="expanded"] > [data-aurora-group-child] > [role=menuitem]{margin-left:12px!important;width:calc(100% - 25px)!important;border-radius:12px!important;background:linear-gradient(100deg,#ffffff09,#f0a8e00f)!important;font-size:13px!important}
[data-aurora-menu-group="expanded"] > [data-aurora-group-child] > [role=menuitem].gpfocus{background:linear-gradient(130deg,#a255c4a8,#c75eaa88)!important;box-shadow:inset 0 0 0 1px #f8c8eb!important}
[data-aurora-menu-group="expanded"] > [data-aurora-group-child]{animation:aurora-group-show .18s ease-out both}
[data-aurora-menu-settings]{position:relative!important}
[data-aurora-menu-settings]::after{content:"⌄";font-size:19px;line-height:1;position:absolute;right:14px;top:15px;color:#f5c8ed;transition:transform .18s ease}
[data-aurora-menu-group="expanded"] [data-aurora-menu-settings]::after{transform:rotate(180deg)}
@keyframes aurora-group-show{from{opacity:0;transform:translateY(-5px)}to{opacity:1;transform:translateY(0)}}
@media(prefers-reduced-motion:reduce){[data-aurora-menu-group] *{animation-duration:0s!important;transition-duration:0s!important}}
`;document.head.append(style);
let drawer=null,settings=null,expanded=false,patch=null,tracked=new Map(),raf=0,disposed=false;
const label=e=>e?.getAttribute("aria-label");
function nav(e){if(!e)return;let f=e[Object.keys(e).find(k=>k.startsWith('__reactFiber'))];for(let i=0;f&&i<8;i++,f=f.return){for(let n of [f.memoizedProps?.node,f.memoizedProps?.value])if(n?.m_element===e&&n.SetProperties)return n;for(let s=f.memoizedState,j=0;s&&j<35;j++,s=s.next)if(s.memoizedState?.current?.m_element===e&&s.memoizedState.current.SetProperties)return s.memoizedState.current}}
function restoreNode(n,old){if(n?.m_element?.isConnected&&n.m_Properties?.focusable!==old)try{n.SetProperties({...n.m_Properties,focusable:old})}catch(_){}}
function undo(){
 for(const [e,v] of tracked){e.removeAttribute("data-aurora-group-order");e.removeAttribute("data-aurora-group-child");e.style.removeProperty("--aurora-order");restoreNode(v.n,v.old)}tracked.clear();
 if(settings){settings.removeAttribute("data-aurora-menu-settings");settings.removeAttribute("aria-expanded")}
 drawer?.removeAttribute("data-aurora-menu-group");settings=null;drawer=null;
 if(patch){if(patch.n.FindNextFocusableChildInDirection===patch.fn){if(patch.own)Object.defineProperty(patch.n,"FindNextFocusableChildInDirection",patch.own);else delete patch.n.FindNextFocusableChildInDirection}patch=null}
}
function patchNav(d){
 const n=nav(d);if(!n||patch?.n===n)return;
 const own=Object.getOwnPropertyDescriptor(n,"FindNextFocusableChildInDirection"),orig=n.FindNextFocusableChildInDirection;
 const fn=function(index,dir,rect){const c=this.m_rgChildren||[],el=c[index]?.m_element;if(!d.isConnected||!el||(dir!==1&&dir!==2))return orig.call(this,index,dir,rect);
 const r=el.getBoundingClientRect(),y=r.y+r.height/2;if(!r.height)return orig.call(this,index,dir,rect);
 const possible=[];for(const a of c){if(a===c[index])continue;const b=a.m_element?.getBoundingClientRect();if(!b?.height||!b.width)continue;const dst=(b.y+b.height/2-y)*(dir===1?1:-1);const focus=a.FindFocusableNode(rect);if(dst>2&&focus?.m_element?.isConnected)possible.push({dst,focus})}
 possible.sort((a,b)=>a.dst-b.dst);return possible[0]?.focus??null};
 n.FindNextFocusableChildInDirection=fn;patch={n,own,fn};
}
function apply(){
 if(disposed)return;const d=document.querySelector(".cTzdmBsj0u8-");if(!d){if(drawer)undo();return}if(drawer&&drawer!==d)undo();drawer=d;
 let found=[...d.children].map(w=>({w,e:w.querySelector(selectors)}));settings=found.find(x=>label(x.e)==="Settings")?.e;
 if(!settings||!found.some(x=>label(x.e)==="Power")||!found.some(x=>label(x.e)==="Downloads")){if(tracked.size)undo();return}
 drawer.setAttribute("data-aurora-menu-group",expanded?"expanded":"collapsed");settings.setAttribute("data-aurora-menu-settings","");settings.setAttribute("aria-expanded",String(expanded));
 for(let i=0;i<found.length;i++){
 const {w,e}=found[i],name=label(e),groupIndex=labels.indexOf(name),grouped=groupIndex>=0;
 const order=grouped?11+groupIndex:name==="Settings"?10:name==="Power"?20:!name&&i>5?30:i;
 let v=tracked.get(w);const n=nav(e);
 if(!v){v={n,old:n?.m_Properties?.focusable};tracked.set(w,v)}
 else if(v.n!==n){restoreNode(v.n,v.old);v.n=n;v.old=n?.m_Properties?.focusable}
 w.setAttribute("data-aurora-group-order","");w.style.setProperty("--aurora-order",String(order));
 if(grouped){w.setAttribute("data-aurora-group-child","");const next=expanded?v.old:false;if(n&&n.m_Properties?.focusable!==next)n.SetProperties({...n.m_Properties,focusable:next})}
 }
 for(const [w,v] of tracked)if(!w.isConnected){restoreNode(v.n,v.old);tracked.delete(w)}
 patchNav(d)
}
function schedule(){if(!disposed&&!raf)raf=requestAnimationFrame(()=>{raf=0;apply()})}
function action(e){const item=e.target instanceof Element?e.target.closest(selectors):null;if(label(item)!=="Settings"||!drawer?.contains(item))return;
 if(expanded)return;e.preventDefault();e.stopImmediatePropagation();expanded=true;apply()}
function visible(){if(document.hidden){expanded=false;apply()}else schedule()}
function focus(e){if(!expanded&&labels.includes(label(e.target?.closest?.(selectors)))&&settings){const n=nav(settings);try{n?.BTakeFocus?.()}catch(_){settings.focus()}}}
document.addEventListener("click",action,true);document.addEventListener("vgp_onok",action,true);document.addEventListener("focusin",focus,true);document.addEventListener("visibilitychange",visible);
const ob=new MutationObserver(schedule);ob.observe(document.body,{subtree:true,childList:true});
bc.onmessage=e=>{if(e.data?.type==="navigate"){const r=document.querySelector('[role="menuitem"][aria-label="Downloads"]');r?.click()}};
window.__auroraDownloadMenu={verify:()=>({version:2,expanded,drawer:!!drawer,children:[...tracked.keys()].filter(w=>w.hasAttribute("data-aurora-group-child")).map(w=>({name:label(w.querySelector(selectors)),visible:getComputedStyle(w).display!=="none",focus:nav(w.querySelector(selectors))?.m_Properties?.focusable})),patched:!!patch}),destroy(){disposed=true;ob.disconnect();if(raf)cancelAnimationFrame(raf);undo();bc.close();style.remove();document.removeEventListener("click",action,true);document.removeEventListener("vgp_onok",action,true);document.removeEventListener("focusin",focus,true);document.removeEventListener("visibilitychange",visible);delete window.__auroraDownloadMenu}};
apply();return "Aurora grouped Steam menu ready";
})();
