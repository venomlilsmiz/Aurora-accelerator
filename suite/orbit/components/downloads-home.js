(() => {
"use strict";
window.__auroraHomeDownloads?.destroy?.();
const selector='#aurora-home-download', bc=new BroadcastChannel("aurora-downloads-v1");
const style=document.createElement("style");style.id="aurora-download-menu-style";
style.textContent=`
#aurora-home-download{display:flex!important;align-items:center;justify-content:center;color:#fff1fb!important;cursor:pointer;position:relative;flex-shrink:0!important}
#aurora-home-download:is(:focus,:focus-visible,:hover,.gpfocus,[aria-expanded="true"]){color:#fff5fd!important;background:linear-gradient(145deg,rgba(186,60,144,.9),rgba(125,55,136,.91))!important;box-shadow:inset 0 0 0 2px #fdc9e9,0 0 13px rgba(250,99,196,.32)!important;outline:none!important}
#aurora-home-download .aurora-download-glyph{font-size:26px;font-weight:650;line-height:1;position:relative;top:-2px;width:22px;text-align:center}
#aurora-home-download .aurora-download-glyph:after{content:"";position:absolute;left:2px;right:2px;bottom:-3px;border-bottom:2px solid currentColor;border-radius:2px}
#aurora-home-download[data-aurora-count]:after{content:attr(data-aurora-count);position:absolute;right:-2px;top:-3px;font-size:10px;font-weight:700;background:#c761b1;color:white;border:1px solid #ffd4f3;border-radius:20px;padding:1px 4px}

#aurora-download-card{position:fixed;z-index:2147483000;width:clamp(260px,32vw,370px);max-width:calc(100vw - 30px);max-height:calc(100vh - 24px);overflow:auto;box-sizing:border-box;padding:16px;border-radius:22px;color:#fff3fc;background:linear-gradient(145deg,rgba(67,26,77,.97),rgba(31,14,49,.98));border:1px solid #eea9e860;box-shadow:0 15px 36px #11091b80,inset 0 1px 0 #ffffff23;font-family:Cantarell,"Motiva Sans",sans-serif;animation:aurora-download-drop .20s cubic-bezier(.2,.8,.2,1) both;pointer-events:auto}
@keyframes aurora-download-drop{from{opacity:0;transform:translateY(-9px) scale(.98)}to{opacity:1;transform:translateY(0) scale(1)}}
#aurora-download-card .ad-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 0 12px;font-size:19px;font-weight:700}
#aurora-download-card .ad-count{font-size:12px;font-weight:500;color:#e3bddc}
#aurora-download-card .ad-row{padding:10px 11px;background:#ffffff0b;border:1px solid #f8c5ea1c;border-radius:13px;margin:7px 0}
#aurora-download-card .ad-name{font-size:14px;font-weight:650;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#aurora-download-card .ad-meta{display:flex;justify-content:space-between;gap:6px;margin-top:3px;font-size:11px;color:#eec7e8}
#aurora-download-card .ad-progress{height:5px;border-radius:6px;overflow:hidden;margin-top:8px;background:#ffffff20}
#aurora-download-card .ad-fill{height:100%;border-radius:6px;background:linear-gradient(90deg,#a981fb,#f983d3,#ffb7e4);transition:width .4s ease}
#aurora-download-card .ad-empty{font-size:14px;line-height:1.45;padding:11px 5px 17px;color:#e8cce6}
#aurora-download-card .ad-open{width:100%;border:1px solid #f5b7e05c;border-radius:13px;background:linear-gradient(115deg,#7748b2,#b44b9c);padding:11px 10px;color:#fff;font:650 14px Cantarell,"Motiva Sans",sans-serif;text-align:center;cursor:pointer;transition:background .15s,box-shadow .15s}
#aurora-download-card .ad-open:focus-visible,#aurora-download-card .ad-open:hover{box-shadow:0 0 0 2px #fbd5f1;background:linear-gradient(115deg,#9568d3,#ce66b1)}
#aurora-download-card .ad-hint{font-size:11px;text-align:center;color:#dfbbd9;margin-top:8px}
@media(prefers-reduced-motion:reduce){#aurora-download-card,#aurora-download-card *{animation:none!important;transition:none!important}}
`;
document.head.append(style);
let panel=null,row=null,heartbeat=0,expandedOld=null,rows=new Map(),lastCount=0,button=null,header=null,homeRoot=null,node=null,unregister=null,raf=0,disposed=false;
function nav(e){if(!e)return;let f=e[Object.keys(e).find(k=>k.startsWith('__reactFiber'))];for(let i=0;f&&i<8;i++,f=f.return){for(let n of [f.memoizedProps?.node,f.memoizedProps?.value])if(n?.m_element===e&&n.SetProperties)return n;for(let s=f.memoizedState,j=0;s&&j<35;j++,s=s.next)if(s.memoizedState?.current?.m_element===e&&s.memoizedState.current.SetProperties)return s.memoizedState.current}}
function unmount(){close();try{unregister?.()}catch(_){}unregister=null;node=null;button?.remove();button=null;header=null;homeRoot=null;}
function mount(){
 if(disposed)return;
 const root=document.querySelector('.BasicUI .TDMpZDgcBTU-'),h=document.querySelector('#header');
 if(!root||!h){if(button)unmount();return}
 if(button?.isConnected&&header===h&&node?.m_bMounted)return;
 if(button)unmount();
 const parent=nav(h);if(!parent?.m_Tree?.CreateNode||!parent.m_bMounted)return;
 const el=document.createElement("div");el.id="aurora-home-download";el.className="b2KPbm3TAf0- Panel Focusable";el.setAttribute("role","button");el.setAttribute("aria-label","Downloads");el.setAttribute("title","Downloads");el.tabIndex=0;el.append(make("span","aurora-download-glyph","↓"));
 h.insertBefore(el,h.querySelector(".xoD0HmS4Uks-")||h.firstChild);
 try{const n=parent.m_Tree.CreateNode(parent,parent.m_FocusRing);n.SetProperties({focusable:true,autoFocus:false,preferredFocus:false,noFocusRing:true,actionDescriptionMap:{1:"Downloads"}});unregister=parent.m_Tree.RegisterNavigationItem(n,el);node=n;header=h;homeRoot=root;button=el;parent.EnsureChildrenSorted(true)}catch(e){el.remove();console.warn("Aurora Downloads navigation unavailable",e)}
 if(!button)return;

}
function schedule(){if(!disposed&&!raf)raf=requestAnimationFrame(()=>{raf=0;mount()})}
const ob=new MutationObserver(()=>{if(button){if(!button.isConnected||!homeRoot?.isConnected||!header?.isConnected)schedule()}else if(document.querySelector('.BasicUI .TDMpZDgcBTU-'))schedule()});
ob.observe(document.body,{childList:true,subtree:true});
const make=(tag,cl,text)=>{const e=document.createElement(tag);e.className=cl;if(text!==undefined)e.textContent=text;return e};
const bytes=n=>n>=1073741824?(n/1073741824).toFixed(1)+" GB":n>=1048576?(n/1048576).toFixed(1)+" MB":Math.round(n/1024)+" KB";
function pos(){if(!panel||!row)return;const r=row.getBoundingClientRect(),w=panel.offsetWidth,h=panel.offsetHeight;panel.style.left=Math.max(12,Math.min(innerWidth-w-12,r.right-w/2))+"px";panel.style.top=Math.max(12,Math.min(innerHeight-h-12,r.bottom+12))+"px"}
function close(){if(!panel)return;bc.postMessage({type:"close"});clearInterval(heartbeat);heartbeat=0;panel.remove();panel=null;rows.clear();button?.removeAttribute("data-aurora-count");if(row){if(expandedOld===null)row.removeAttribute("aria-expanded");else row.setAttribute("aria-expanded",expandedOld)}row=null;}
function go(){if(!row)return;close();bc.postMessage({type:"navigate"})}
function open(r){
 if(panel)return;row=r;expandedOld=r.getAttribute("aria-expanded");r.setAttribute("aria-expanded","true");
 panel=make("section","");panel.id="aurora-download-card";panel.setAttribute("aria-label","Download preview");
 const header=make("div","ad-head");header.append(make("span","","Downloads"),make("span","ad-count",""));panel.append(header,make("div","ad-list"));
 panel.querySelector(".ad-list").append(make("div","ad-empty","Checking Steam…"));
 const button=make("button","ad-open","Open full Downloads  →");button.type="button";button.addEventListener("click",ev=>{ev.stopPropagation();go()});panel.append(button,make("div","ad-hint","Press A again to open the full page"));
 document.body.append(panel);pos();
 bc.postMessage({type:"open"});heartbeat=setInterval(()=>{if(document.hidden||!row?.isConnected){close();return}bc.postMessage({type:"open"})},8000)
}
function draw(data){
 if(!panel)return;const list=panel.querySelector(".ad-list");
 if(data.type==="unavailable"){rows.clear();list.replaceChildren(make("div","ad-empty","Live progress unavailable. Open Downloads to view it."));pos();return}
 if(data.type!=="snapshot"||!Array.isArray(data.rows))return;
 panel.querySelector(".ad-count").textContent=data.count?data.count+" pending":"";lastCount=data.count;if(button){if(data.count)button.setAttribute("data-aurora-count",String(data.count));else button.removeAttribute("data-aurora-count")}
 if(!data.rows.length){rows.clear();if(list.textContent!=="No downloads in progress")list.replaceChildren(make("div","ad-empty","No downloads in progress"));pos();return}
 if(list.querySelector(".ad-empty"))list.replaceChildren();
 const wanted=new Set(data.rows.map(d=>d.id));for(const [id,e] of rows)if(!wanted.has(id)){e.remove();rows.delete(id)}
 for(const d of data.rows){
  let el=rows.get(d.id);
  if(!el){el=make("div","ad-row");const meta=make("div","ad-meta");meta.append(make("span","ad-status"),make("span","ad-percent"));const track=make("div","ad-progress");track.append(make("div","ad-fill"));el.append(make("div","ad-name"),meta,track,make("div","ad-meta ad-bytes"));rows.set(d.id,el);list.append(el)}
  const update=(cl,t)=>{const e=el.querySelector(cl);if(e.textContent!==t)e.textContent=t};
  update(".ad-name",d.name);update(".ad-status",d.status);update(".ad-percent",d.percent==null?"—":Math.round(d.percent)+"%");
  const fill=el.querySelector(".ad-fill");fill.style.width=Math.max(0,Math.min(100,Number(d.percent)||0))+"%";
  update(".ad-bytes",d.total?bytes(d.done)+" / "+bytes(d.total)+(d.speed?" · "+bytes(d.speed)+"/s":""):"");
 }
 const extra=list.querySelector(".ad-extra");if(extra)extra.remove();if(data.count>data.rows.length)list.append(make("div","ad-meta ad-extra","+"+(data.count-data.rows.length)+" more on full page"));pos()
}
function activation(e){
 const item=e.target instanceof Element?e.target.closest(selector):null;
 if(!item)return;
 e.preventDefault();e.stopImmediatePropagation();if(panel&&row===item){go();return}open(item)
}
function focus(e){if(panel&&e.target instanceof Element&&!row?.contains(e.target)&&!panel.contains(e.target))close()}
function cancel(e){if(panel){e.preventDefault();e.stopImmediatePropagation();close()}}
function outside(e){if(panel&&!panel.contains(e.target)&&!row?.contains(e.target))close()}
function visibility(){if(document.hidden)close()}
document.addEventListener("click",activation,true);document.addEventListener("vgp_onok",activation,true);
document.addEventListener("vgp_oncancel",cancel,true);document.addEventListener("focusin",focus,true);document.addEventListener("vgp_onfocus",focus,true);document.addEventListener("pointerdown",outside,true);document.addEventListener("visibilitychange",visibility);window.addEventListener("resize",pos);
bc.onmessage=e=>draw(e.data);
window.__auroraHomeDownloads={relayout:pos,verify:()=>({version:2,open:!!panel,count:lastCount,mounted:!!button?.isConnected,native:!!node?.m_bMounted,rect:button?[button.offsetWidth,button.offsetHeight]:null,text:panel?.innerText?.slice(0,250)??null}),destroy(){disposed=true;ob.disconnect();if(raf)cancelAnimationFrame(raf);unmount();bc.close();style.remove();document.removeEventListener("vgp_oncancel",cancel,true);document.removeEventListener("click",activation,true);document.removeEventListener("vgp_onok",activation,true);document.removeEventListener("focusin",focus,true);document.removeEventListener("vgp_onfocus",focus,true);document.removeEventListener("pointerdown",outside,true);document.removeEventListener("visibilitychange",visibility);window.removeEventListener("resize",pos);delete window.__auroraHomeDownloads}};
mount();return "Aurora Home downloads ready";
})();
