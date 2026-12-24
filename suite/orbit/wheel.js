(() => {
  "use strict";
  if (window.__auroraTrueOrbit?.destroy) window.__auroraTrueOrbit.destroy();
  for (const name of ["__auroraHeaderUndo","__auroraWrapUndo","__auroraFocusUndo","__auroraListUndo"]) {
    try { window[name]?.(); } catch (_) {}
  }
  const ROOT = ".BasicUI .TDMpZDgcBTU-";
  const GRID = ".eOVDqb2TKgI-";
  const INNER = ".ReactVirtualized__Grid__innerScrollContainer";
  const CARD = "._8yMpZzQWXLQ-";
  const LIBRARY = ".vBiGF8lDUsk-";
  const HEADER = ".BasicUI .fWRX0yh9hj0-";
  const style = document.createElement("style");
  style.id = "aurora-true-orbit-runtime";
  style.textContent = `
/* Aurora Orbit: hide the native Recent Games divider exposed by the wheel. */
.BasicUI [data-aurora-true-orbit] .ReactVirtualized__Grid__innerScrollContainer > [role="listitem"] > .raCwrRi6010-:empty {
 background:none !important;
}
[data-aurora-true-orbit], .BasicUI:has([data-aurora-true-orbit]) {--aurora-ease:cubic-bezier(.18,.78,.22,1);}
/* Aurora Glass — game-only immersive home shelf. Accessible store/social pages remain in Steam's menu. */
.BasicUI [data-aurora-true-orbit] .zlF-Nsad4p4- {
 display:none !important;
}
.BasicUI [data-aurora-true-orbit] .Q6pMVWlnU08- {
 min-height:100vh !important;
 overflow:hidden !important;
}
.BasicUI [data-aurora-true-orbit] .l3JGrIrMK00- {
 display:flex !important;
 flex-direction:column !important;
 justify-content:flex-end !important;
 box-sizing:border-box !important;
 height:calc(100vh - 48px) !important;
 min-height:calc(100vh - 48px) !important;
 padding-top:0 !important;
 padding-bottom:13px !important;
}
.BasicUI [data-aurora-true-orbit] .Ii-H-52Dzjw- {
 height:100% !important;
 -webkit-mask-image:linear-gradient(#000 0%,#000 63%,#000c 79%,#0000 100%) !important;
}
.BasicUI [data-aurora-true-orbit] .PNqI-7IfIqw- {
 -webkit-mask-image:none !important;
}
.BasicUI [data-aurora-true-orbit] .PNqI-7IfIqw- .UEe4OXX8XVo- {
 animation:none !important;
}
.BasicUI [data-aurora-true-orbit] ._--wf8MurgEk- {
 /* Native animation controls opacity, including fading the outgoing hero. */
 filter:brightness(.85) saturate(1.05) !important;
 transition-duration:.38s !important;
}
.BasicUI [data-aurora-true-orbit] ._4Lb5ZR7PF1g- {
 transform-origin:0 100% !important;
 width:101.0101% !important;
 transform:scale(.99) !important;
}
.BasicUI [data-aurora-true-orbit] ._4Lb5ZR7PF1g-::before {
 content:"";
 position:absolute;
 inset:34% 14px 6px;
 z-index:-1;
 background:linear-gradient(180deg,rgba(73,30,64,.12),rgba(36,9,32,.27) 70%,rgba(26,7,24,.43));
 border:1px solid rgba(253,176,231,.13);
 border-radius:28px;
 box-shadow:0 12px 26px rgba(0,0,0,.22),inset 0 1px 0 rgba(254,211,242,.09);
 pointer-events:none;
}
.BasicUI [data-aurora-true-orbit] ._8yMpZzQWXLQ- {
 filter:none !important;
 scale:.96;
 translate:0 4px;
 box-shadow:0 6px 15px rgba(0,0,0,.44) !important;
 transition:scale 220ms var(--aurora-ease),translate 220ms var(--aurora-ease),transform 220ms var(--aurora-ease),box-shadow 220ms var(--aurora-ease) !important;
}
.BasicUI [data-aurora-true-orbit] ._8yMpZzQWXLQ-.gpfocus {
 scale:1.025;
 translate:0 -5px;
 box-shadow:0 0 0 2px rgba(254,217,239,.98),0 0 16px rgba(251,118,202,.42),0 12px 22px rgba(0,0,0,.50) !important;
}
.BasicUI [data-aurora-true-orbit] .t6zEpkXPr10- {
 text-shadow:0 2px 7px rgba(0,0,0,.9) !important;
}
@media (prefers-reduced-motion:reduce){
 .BasicUI [data-aurora-true-orbit] ._--wf8MurgEk- {transition:none !important;}
 .BasicUI [data-aurora-true-orbit] ._8yMpZzQWXLQ- {transition:none !important;}
}


/* Glass shelf: add real viewport headroom, retain normal horizontal scrolling. */
.BasicUI [data-aurora-true-orbit] .eOVDqb2TKgI- {
 padding-top:26px !important;
}
.BasicUI [data-aurora-true-orbit] ._8yMpZzQWXLQ- .pkvzFzigwfA- {
 opacity:.72 !important;
 transition:opacity 220ms var(--aurora-ease) !important;
}
.BasicUI [data-aurora-true-orbit] ._8yMpZzQWXLQ-.gpfocus .pkvzFzigwfA- {
 opacity:.96 !important;
}
/* Auto-revealing home status bubbles. Keep actual search/focus hit areas intact. */
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- {
 top:9px !important;
 height:48px !important;
 min-height:48px !important;
 max-height:48px !important;
 gap:7px !important;
}
/* Orbit owns the independent status bubbles; suppress the obsolete group backplate. */
.BasicUI:has([data-aurora-true-orbit]) #header.fWRX0yh9hj0-::before,
.BasicUI:has([data-aurora-true-orbit]) #header.fWRX0yh9hj0-.gpfocuswithin::before {
 content:none !important;
 opacity:0 !important;
 backdrop-filter:none !important;
 pointer-events:none !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > :is(.xoD0HmS4Uks-,.b2KPbm3TAf0-) {
 opacity:0 !important;
 translate:0 -7px;
 transition:opacity 200ms var(--aurora-ease),translate 220ms var(--aurora-ease),background-color 150ms ease,box-shadow 150ms ease !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0-:is(.gpfocuswithin,:focus-within,:hover) > :is(.xoD0HmS4Uks-,.b2KPbm3TAf0-) {
 opacity:1 !important;
 translate:0 0;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .b2KPbm3TAf0- {
 box-sizing:border-box !important;
 flex:0 0 48px !important;
 width:48px !important;
 height:48px !important;
 padding:0 !important;
 justify-content:center !important;
 border-radius:50% !important;
 background:linear-gradient(145deg,rgba(110,47,96,.76),rgba(50,16,46,.83)) !important;
 box-shadow:inset 0 0 0 1px rgba(253,203,236,.35),inset 0 2px 0 rgba(255,255,255,.08),0 4px 12px rgba(0,0,0,.3) !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .b2KPbm3TAf0-.gpfocus {
 color:#fedaef !important;
 background:linear-gradient(145deg,rgba(186,60,144,.9),rgba(125,55,136,.91)) !important;
 box-shadow:inset 0 0 0 2px #fdc9e9,0 0 13px rgba(250,99,196,.32) !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .lzrLstz9Y6E- {
 flex-direction:column !important;
 gap:0 !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- .lzrLstz9Y6E- .ytN3BtUbtkk- {
 font-size:13px !important;
 line-height:15px !important;
 height:auto !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- .lzrLstz9Y6E- .bRa1DJzFJ-0- {
 scale:.78;
 height:20px !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .JB0I-4VGcik- {
 font-size:11px !important;
 white-space:nowrap !important;
 font-variant-numeric:tabular-nums;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- #header_profile ._1sxQzJMAGQg- {
 border-radius:50% !important;
 overflow:hidden !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .xoD0HmS4Uks-::after {
 content:"";
 position:absolute;
 right:0;
 top:0;
 width:48px;
 height:48px;
 border-radius:50%;
 pointer-events:none;
 background:linear-gradient(145deg,rgba(110,47,96,.76),rgba(50,16,46,.83));
 box-shadow:inset 0 0 0 1px rgba(253,203,236,.35),inset 0 2px 0 rgba(255,255,255,.08);
 z-index:-1;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .xoD0HmS4Uks- {
 isolation:isolate;
 border-radius:24px !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .xoD0HmS4Uks- ._2oGxKi-LGu4- {
 right:15px !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .xoD0HmS4Uks-:is(.gpfocuswithin,:focus-within,.NmQANejKHEI-,:hover)::after {
 opacity:0;
}
@media(prefers-reduced-motion:reduce) {
 .BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > :is(.xoD0HmS4Uks-,.b2KPbm3TAf0-),
 .BasicUI [data-aurora-true-orbit] ._8yMpZzQWXLQ- .pkvzFzigwfA- {transition:none !important;}
}


/* Aurora Orbit — curvature follows Steam's real horizontal scroll position.
   Only the card's inner holder is animated: native game links and scroll cells remain. */
.BasicUI [data-aurora-true-orbit] .l3JGrIrMK00- {
 height:calc(100vh - 5px) !important;
 min-height:calc(100vh - 5px) !important;
 padding-bottom:0 !important;
}
.BasicUI [data-aurora-true-orbit] .eOVDqb2TKgI- {
 height:366px !important;
 padding-top:32px !important;
}
.BasicUI [data-aurora-true-orbit] ._4Lb5ZR7PF1g-::before {
 inset:auto -13% -490px !important;
 height:680px !important;
 border-radius:50% !important;
 background:radial-gradient(ellipse at 50% 0%,rgba(124,54,108,.22),rgba(31,7,28,.30) 44%,rgba(31,7,28,.40) 100%) !important;
 border:1px solid rgba(253,179,228,.18) !important;
 box-shadow:inset 0 1px 0 rgba(254,223,244,.08),0 -5px 30px rgba(0,0,0,.12) !important;
}
.BasicUI:has([data-aurora-true-orbit]) ._7byyHZsSfW4- {
 display:none !important;
}
/* Avatar stays on-screen, centred above the wheel for directional navigation.
   Native animated avatar/frame images stay visible; a small halo supplies motion. */
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > #header_profile {
 position:absolute !important;
 left:50% !important;
 top:0 !important;
 transform:translateX(-50%) !important;
 opacity:1 !important;
 translate:0 0 !important;
 z-index:2 !important;
 overflow:visible !important;
 background:linear-gradient(145deg,rgba(85,36,74,.87),rgba(49,22,52,.84)) !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- #header_profile ._1sxQzJMAGQg-,
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- #header_profile .avatarHolder,
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- #header_profile .avatarFrame {
 overflow:visible !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- #header_profile .avatar {
 border-radius:50% !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- #header_profile::before {
 content:"";
 position:absolute;
 inset:1px;
 border-radius:50%;
 border:1.5px solid rgba(252,147,217,.8);
 box-shadow:0 0 10px rgba(251,118,209,.42),inset 0 0 4px rgba(254,209,238,.27);
 pointer-events:none;
 animation:none;
}
@keyframes aurora-profile-pulse {
 0%,100% {opacity:.53; transform:scale(1);}
 50% {opacity:1;transform:scale(1.085);}
}
/* Search is compact when idle, so Up chooses the centred avatar rather than
   the former screen-wide search hit area. Search expands only when in use. */
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .xoD0HmS4Uks- {
 flex:0 0 48px !important;
 width:48px !important;
 min-width:48px !important;
 padding:0 !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .xoD0HmS4Uks-:is(.gpfocuswithin,:focus-within,.NmQANejKHEI-,:hover) {
 flex:0 1 min(26vw,300px) !important;
 width:min(26vw,300px) !important;
 padding:0 8px 0 40px !important;
}
@media(prefers-reduced-motion:reduce) {
 .BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- #header_profile::before {animation:none !important;}
 .BasicUI [data-aurora-true-orbit] .ReactVirtualized__Grid__innerScrollContainer .E6FHi-jyiIw- {animation:none !important;}
}

.BasicUI [data-aurora-true-orbit] ._8yMpZzQWXLQ-:focus .pkvzFzigwfA- {opacity:.96 !important;}

/* No lower bar/backing, only the orbit of covers. */
.BasicUI [data-aurora-true-orbit] ._4Lb5ZR7PF1g-::before {display:none !important;}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .xoD0HmS4Uks- {box-sizing:border-box !important;}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .xoD0HmS4Uks-:is(.gpfocuswithin,:focus-within,.NmQANejKHEI-,:hover) {
 flex:0 1 min(22vw,260px) !important;
 width:min(22vw,260px) !important;
}
.BasicUI [data-aurora-true-orbit] .y9ShD0nWsSA-.X0jj5aqEB2M- {opacity:0 !important;}

.BasicUI:has([data-aurora-true-orbit]) #header_profile ._1sxQzJMAGQg- {margin:0!important;}
.BasicUI:has([data-aurora-true-orbit]) #header_profile .avatarFrame {top:50%!important;left:50%!important;right:auto!important;bottom:auto!important;width:38.4px!important;height:38.4px!important;transform:translate(-50%,-50%)!important;}

/* Aurora battery: native charge value centered inside its native gauge */
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .lzrLstz9Y6E- {
 position:relative!important; flex-direction:row!important; align-items:center!important; justify-content:center!important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .lzrLstz9Y6E- > .bRa1DJzFJ-0- {
 position:absolute!important; left:calc(50% + 2.75px)!important; top:50%!important; width:44px!important;height:33px!important;scale:none!important;transform:translate(-50%,-50%)!important;display:grid!important;place-items:center!important; margin:0!important; padding:0!important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .lzrLstz9Y6E- > .bRa1DJzFJ-0- > .Wd2zx-4R42w- {width:100%!important;height:100%!important;display:grid!important;place-items:center!important;}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .lzrLstz9Y6E- > .bRa1DJzFJ-0- > .Wd2zx-4R42w- > svg {width:44px!important;height:33px!important;display:block!important; flex:none!important;}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .lzrLstz9Y6E- > .ytN3BtUbtkk- {position:absolute!important; left:calc(50% - 1.4px)!important;top:50%!important; transform:translate(-50%,-50%)!important; font-size:10px!important; line-height:1!important; height:auto!important; width:max-content!important; z-index:2; font-weight:750!important;color:#fff1fb!important;text-shadow:0 1px 2px #230920,0 -1px 2px #230920!important;pointer-events:none!important; margin:0!important; white-space:nowrap!important;}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .lzrLstz9Y6E- .Wd2zx-4R42w- > svg > g > svg > rect {opacity:.42;}

/* Aurora battery: soft capsule */
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .lzrLstz9Y6E- .Wd2zx-4R42w- > svg > g > path[d^="M39 6H0V30H39"] {
 d:path("M9 6H30Q39 6 39 14H40Q43 14 43 17V19Q43 22 40 22H39Q39 30 30 30H9Q0 30 0 21V15Q0 6 9 6ZM9 8.5H30Q36.5 8.5 36.5 15V21Q36.5 27.5 30 27.5H9Q2.5 27.5 2.5 21V15Q2.5 8.5 9 8.5Z") !important;
}
.BasicUI:has([data-aurora-true-orbit]) .fWRX0yh9hj0- > .lzrLstz9Y6E- .Wd2zx-4R42w- > svg > g > svg > rect {
 rx:5px!important;ry:5px!important;opacity:.65!important;
}

@media(prefers-reduced-motion:reduce){.BasicUI [data-aurora-true-orbit] *{scroll-behavior:auto!important;}}

.BasicUI:has([data-aurora-true-orbit]) #header_profile ._1sxQzJMAGQg- {margin:0!important;}
.BasicUI:has([data-aurora-true-orbit]) #header_profile .avatarFrame {top:50%!important;left:50%!important;right:auto!important;bottom:auto!important;width:38.4px!important;height:38.4px!important;transform:translate(-50%,-50%)!important;}
[data-aurora-true-orbit] .eOVDqb2TKgI- {overflow:visible!important; height:420px!important; padding:0!important; scroll-behavior:auto!important;}
[data-aurora-true-orbit] .ReactVirtualized__Grid__innerScrollContainer {overflow:visible!important;}
[data-aurora-true-orbit] .ReactVirtualized__Grid__innerScrollContainer > [data-aurora-slot] {
 transform:translate3d(var(--aurora-x,0px),var(--aurora-y,0px),0)!important;
 transition:transform 300ms cubic-bezier(.18,.78,.22,1),opacity 170ms ease!important;
 z-index:var(--aurora-z,1)!important;
 opacity:var(--aurora-visibility,1)!important;
}
[data-aurora-true-orbit] .ReactVirtualized__Grid__innerScrollContainer .E6FHi-jyiIw- {
 animation:none!important;
 transform:rotate(var(--aurora-angle,0deg)) scale(var(--aurora-size,1))!important;
 transform-origin:50% 50%!important;
 transition:transform 300ms cubic-bezier(.18,.78,.22,1)!important;
}
[data-aurora-true-orbit] .ReactVirtualized__Grid__innerScrollContainer .t6zEpkXPr10- {
 visibility:hidden!important;
}
[data-aurora-true-orbit] .vBiGF8lDUsk- {
 position:relative!important; box-sizing:border-box!important;
 width:134px!important; height:201px!important;
 color:#feedf9!important; font-size:0!important; border-radius:14px!important;
 display:flex!important; align-items:center!important; justify-content:center!important;
 flex-direction:column!important; gap:12px!important;
 background:linear-gradient(145deg,rgba(116,41,97,.88),rgba(54,18,52,.88))!important;
 box-shadow:inset 0 0 0 1px rgba(254,217,241,.25),0 6px 16px rgba(0,0,0,.4)!important;
 transform:rotate(var(--aurora-angle,0deg)) scale(var(--aurora-size,1))!important;
 transition:transform 300ms cubic-bezier(.18,.78,.22,1),box-shadow 180ms ease!important;
}
[data-aurora-true-orbit] .vBiGF8lDUsk-::before {
 content:""; width:45px;height:45px;
 background:linear-gradient(#fdc9e9,#f28ade) 0 0/19px 19px,linear-gradient(#fdc9e9,#f28ade) 100% 0/19px 19px,linear-gradient(#fdc9e9,#f28ade) 0 100%/19px 19px,linear-gradient(#fdc9e9,#f28ade) 100% 100%/19px 19px;
 background-repeat:no-repeat;
 border-radius:5px; opacity:.95;
}
[data-aurora-true-orbit] .vBiGF8lDUsk-::after {content:"Library";font-size:17px;font-weight:650;letter-spacing:.025em;}
[data-aurora-true-orbit] .vBiGF8lDUsk-.gpfocus {box-shadow:0 0 0 2px #fedef1,0 0 16px rgba(251,118,202,.42),0 12px 22px #0008!important;}
[data-aurora-true-orbit] ._4Lb5ZR7PF1g-::before {display:none!important;}
.BasicUI:has([data-aurora-true-orbit]) ._7byyHZsSfW4- {display:none!important;}
[data-aurora-true-orbit] #aurora-orbit-title {position:absolute; z-index:8;left:50%; top:var(--aurora-title-y,190px); transform:translateX(-50%); width:min(76vw,760px); text-align:center; pointer-events:none; color:#fff4fb;text-shadow:0 2px 10px #000,0 1px 3px #000; font-family:Cantarell,"Motiva Sans",sans-serif; }
[data-aurora-true-orbit] #aurora-orbit-title .name {font-weight:700;font-size:21px;line-height:1.18; display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;}
[data-aurora-true-orbit] #aurora-orbit-title .meta {font-size:12px;line-height:1.4;margin-top:5px;opacity:.83;font-weight:500;letter-spacing:.025em;}
@media(prefers-reduced-motion:reduce) {[data-aurora-true-orbit] [data-aurora-slot], [data-aurora-true-orbit] .E6FHi-jyiIw-,[data-aurora-true-orbit] .vBiGF8lDUsk- {transition:none!important;}}
`;
  document.head.append(style);
  let raf = 0, disposed = false, state = null, rowPatch = null, headerPatch = null, focusPatches = new Map(), last = 0, rootRef = null, activeGrid = null, seenId = null, applied = 0;
  const set = (el,k,v) => { if(el.style.getPropertyValue(k)!==v) el.style.setProperty(k,v); };
  function navNode(el) {
    if(!el)return;
    let f=el[Object.keys(el).find(k=>k.startsWith("__reactFiber"))];
    for(let i=0;f&&i<8;i++,f=f.return) {
      for(const n of [f.memoizedProps?.node,f.memoizedProps?.value])
        if(n?.m_element===el&&typeof n.SetProperties==="function"&&typeof n.FindNextFocusableChildInDirection==="function")return n;
      for(let h=f.memoizedState,j=0;h&&j<35;j++,h=h.next) {
        const n=h.memoizedState?.current;
        if(n?.m_element===el&&typeof n.SetProperties==="function"&&typeof n.FindNextFocusableChildInDirection==="function")return n;
      }
    }
  }
  function findList(grid) {
    let f=grid[Object.keys(grid).find(k=>k.startsWith("__reactFiber"))], games;
    for(let i=0;f&&i<30;i++,f=f.return){
      if(Array.isArray(f.memoizedProps?.games)&&f.memoizedProps.games.every(Number.isInteger))games=f.memoizedProps.games;
      if(games&&typeof f.memoizedState?.queue?.dispatch==="function"){
        for(let h=f.memoizedState,j=0;h&&j<28;j++,h=h.next){
          if(Array.isArray(h.memoizedState)&&h.memoizedState[0]===games)return {games,parent:f,dispatch:f.memoizedState.queue.dispatch};
        }
      }
    }
  }
  function restoreRow() {
    if(rowPatch){
      // Steam may have replaced the navigation handler since our patch.
      if(rowPatch.n.FindNextFocusableChildInDirection===rowPatch.fn){
        if(rowPatch.own)Object.defineProperty(rowPatch.n,"FindNextFocusableChildInDirection",rowPatch.own);
        else delete rowPatch.n.FindNextFocusableChildInDirection;
      }
      rowPatch=null;
    }
  }
  function setPreferred(el,value) {
    const n=navNode(el); if(!n)return;
    if(!focusPatches.has(n))focusPatches.set(n,n.m_Properties?.preferredFocus);
    if(n.m_Properties?.preferredFocus!==value)n.SetProperties({...n.m_Properties,preferredFocus:value});
  }
  function restoreFocus() {
    for(const [n,original] of focusPatches)try{n.SetProperties({...n.m_Properties,preferredFocus:original});}catch(_){}
    focusPatches.clear();
  }
  function prepareList(grid) {
    const found=findList(grid); if(!found)return false;
    if(!state||state.games!==found.games){
      state={...found,original:found.games.slice(),selected:found.parent.memoizedState.memoizedState};
      const desired=[0,...state.original.filter((x,i,a)=>x>0&&x<2147483648&&a.indexOf(x)===i).slice(0,10)];
      if(desired.length<2)return false;
      if(desired.join(",")!==found.games.join(",")){
        found.games.splice(0,found.games.length,...desired);
        const prev=found.parent.memoizedState.memoizedState;
        found.dispatch(desired.find(x=>x&&x!==prev)||desired[1]);
        schedule();
        return false;
      }
    }
    return true;
  }
  function restoreHeader(){
    if(!headerPatch)return;
    if(headerPatch.n.FindNextFocusableChildInDirection===headerPatch.fn){
      if(headerPatch.own)Object.defineProperty(headerPatch.n,"FindNextFocusableChildInDirection",headerPatch.own);
      else delete headerPatch.n.FindNextFocusableChildInDirection;
    }
    headerPatch=null;
  }
  function patchHeader(header){
    const n=navNode(header);
    if(!n)return;
    if(headerPatch?.n===n&&n.FindNextFocusableChildInDirection===headerPatch.fn)return;
    restoreHeader();
    const own=Object.getOwnPropertyDescriptor(n,"FindNextFocusableChildInDirection"),orig=n.FindNextFocusableChildInDirection;
    n.FindNextFocusableChildInDirection=function(index,d,r){
      const children=this.m_rgChildren||[];
      if(!header.isConnected||!document.querySelector(ROOT)||(d!==1&&d!==2)||!children[index])return orig.call(this,index,d,r);
      const rr=children[index].m_element?.getBoundingClientRect();
      if(!rr||rr.width<=0)return orig.call(this,index,d,r);
      const x=rr.x+rr.width/2;
      const candidates=[];
      children.forEach((c,i)=>{
        if(i===index)return;
        const b=c.m_element?.getBoundingClientRect(),t=c.FindFocusableNode(r);
        if(!b||!b.width||!b.height||!t||!t.m_element?.isConnected)return;
        const dist=(b.x+b.width/2-x)*(d===1?1:-1);
        if(dist>2)candidates.push({dist,t});
      });
      candidates.sort((a,b)=>a.dist-b.dist);
      return candidates[0]?.t||null;
    };
    headerPatch={n,own,fn:n.FindNextFocusableChildInDirection};
  }
  function patchWrap(grid, card) {
    let n=navNode(card);
    while(n&&!(n.GetLayout?.()===2&&n.m_element?.contains(grid)))n=n.m_Parent;
    if(!n)return;
    if(rowPatch?.n===n&&n.FindNextFocusableChildInDirection===rowPatch.fn)return;
    restoreRow();
    const own=Object.getOwnPropertyDescriptor(n,"FindNextFocusableChildInDirection"), orig=n.FindNextFocusableChildInDirection;
    n.FindNextFocusableChildInDirection=function(i,d,r){
      const found=orig.call(this,i,d,r);
      if(found||!grid.isConnected||(d!==1&&d!==2))return found;
      const children=this.m_rgChildren||[],ordered=d===1?children:[...children].reverse();
      for(const c of ordered){
        const t=c.FindFocusableNode(r);
        if(t&&t.m_element?.isConnected&&grid.contains(t.m_element)&&getComputedStyle(t.m_element).display!=="none")return t;
      }
      return null;
    };
    rowPatch={n,own,fn:n.FindNextFocusableChildInDirection};
  }
  function titleFor(root,cell,library,y) {
    let title=root.querySelector("#aurora-orbit-title");
    if(!title){title=document.createElement("div");title.id="aurora-orbit-title";title.setAttribute("aria-hidden","true");title.innerHTML='<div class="name"></div><div class="meta"></div>';root.append(title);}
    const name=library?"Library":cell.querySelector(".mD402PM9LNI-")?.textContent?.trim()||"";
    const meta=library?"View all your games":cell.querySelector(".U3VfpnP1blU- > div:last-child")?.textContent?.trim()||"";
    if(title.querySelector(".name").textContent!==name)title.querySelector(".name").textContent=name;
    if(title.querySelector(".meta").textContent!==meta)title.querySelector(".meta").textContent=meta;
    set(root,"--aurora-title-y",Math.round(y-64)+"px");
  }
  function clearVisual(){
    if(rootRef){rootRef.removeAttribute("data-aurora-true-orbit");rootRef.querySelector("#aurora-orbit-title")?.remove();}
    if(activeGrid){for(const e of activeGrid.querySelectorAll("[data-aurora-slot]")){
      e.removeAttribute("data-aurora-slot");
      for(const k of ["--aurora-x","--aurora-y","--aurora-z","--aurora-angle","--aurora-size","--aurora-visibility"]) e.style.removeProperty(k);
    }}
    rootRef=null;activeGrid=null;restoreRow();restoreHeader();restoreFocus();
  }
  function update(){
    if(disposed)return;
    const root=document.querySelector(ROOT), grid=root?.querySelector(GRID), inner=grid?.querySelector(INNER);
    if(!root||!grid||!inner){if(rootRef)clearVisual();return;}
    if(rootRef&&(rootRef!==root||activeGrid!==grid))clearVisual();
    rootRef=root;activeGrid=grid;
    // Avoid holding navigation objects from detached Steam header trees.
    for(const n of focusPatches.keys())if(!n.m_element?.isConnected)focusPatches.delete(n);
    const h=document.querySelector(HEADER);
    setPreferred(h?.querySelector("input"),false);setPreferred(h?.querySelector("#header_profile"),true);patchHeader(h);
    if(!prepareList(grid))return;
    if(!root.hasAttribute("data-aurora-true-orbit"))root.setAttribute("data-aurora-true-orbit","");
    const cells=[...inner.children].map(e=>({e,card:e.querySelector(CARD)||e.querySelector(LIBRARY)})).filter(v=>v.card);
    if(!cells.length)return;
    const focused=cells.findIndex(v=>v.card.classList.contains("gpfocus")||v.card.contains(document.activeElement));
    if(focused>=0)last=focused;
    else if(last>=cells.length)last=0;
    const rect=grid.getBoundingClientRect(), ir=inner.getBoundingClientRect();
    const sc=ir.width/inner.offsetWidth||1, w=rect.width, cx=rect.left+w/2;
    const centerTop=Math.min(innerHeight*.43,innerHeight-260);
    const radius=Math.min(w*.365,420),step=22*Math.PI/180,n=cells.length;
    cells.forEach((v,i)=>{
      let j=(i-last+n)%n;if(j>n/2)j-=n;
      const angle=j*step,dx=radius*Math.sin(angle),dy=radius*(1-Math.cos(angle));
      const width=v.card.offsetWidth||134;
      const left=parseFloat(v.e.style.left)||0;
      const x=(cx+dx-ir.left)/sc-left-width/2;
      const y=(centerTop+dy-ir.top)/sc;
      if(!v.e.hasAttribute("data-aurora-slot"))v.e.setAttribute("data-aurora-slot","");
      set(v.e,"--aurora-x",x.toFixed(2)+"px");set(v.e,"--aurora-y",y.toFixed(2)+"px");
      set(v.e,"--aurora-angle",(j*22).toFixed(1)+"deg");set(v.e,"--aurora-size",Math.max(.87,1-Math.abs(j)*.026).toFixed(3));
      set(v.e,"--aurora-z",String(20-Math.abs(j)));set(v.e,"--aurora-visibility",Math.abs(j)>3?"0":"1");
    });
    const selected=cells[last];
    titleFor(root,selected.e,selected.card.classList.contains("vBiGF8lDUsk-"),centerTop);
    patchWrap(grid,cells.find(v=>v.card.matches(CARD))?.card);
    applied++;
  }
  function schedule(){if(!disposed&&!raf)raf=requestAnimationFrame(()=>{raf=0;try{update();}catch(e){console.warn("Aurora Orbit preview:",e);}});}
  function relevantNode(target, root, header){
    if(!target)return false;
    return !!(root?.contains(target)||header?.contains(target)
      ||(target.nodeType===1&&(target.contains(root)|| (header&&target.contains(header)))));
  }
  const ob=new MutationObserver(records=>{
    if(!rootRef){
      if(document.querySelector(ROOT))schedule();
      return;
    }
    if(!rootRef.isConnected||!activeGrid?.isConnected){schedule();return;}
    const header=document.querySelector(HEADER);
    // React also changes classes in Quick Access, overlays and unrelated pages.
    // Only the Home grid/header (or an ancestor being rebuilt) needs relayout.
    if(records.some(r=>relevantNode(r.target,rootRef,header)))schedule();
  });
  function focusChanged(event){
    if(!rootRef){if(document.querySelector(ROOT))schedule();return;}
    if(relevantNode(event.target,rootRef,document.querySelector(HEADER)))schedule();
  }
  function scrolled(event){
    if(rootRef&&event.target instanceof Node&&activeGrid?.contains(event.target))schedule();
  }
  function resized(){if(rootRef||document.querySelector(ROOT))schedule();}
  ob.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:["class"]});
  document.addEventListener("focusin",focusChanged,true);
  document.addEventListener("scroll",scrolled,true);
  window.addEventListener("resize",resized);
  window.__auroraTrueOrbit={
    destroy(){
      disposed=true;ob.disconnect();if(raf)cancelAnimationFrame(raf);
      document.removeEventListener("focusin",focusChanged,true);document.removeEventListener("scroll",scrolled,true);window.removeEventListener("resize",resized);
      clearVisual();style.remove();
      if(state?.games&&state.original){state.games.splice(0,state.games.length,...state.original);try{state.dispatch(state.original.find(x=>x&&x!==state.selected)||state.original[0]);}catch(_){}}
      delete window.__auroraTrueOrbit;
    },
    verify(){return {active:!!rootRef,items:activeGrid?.querySelectorAll("[data-aurora-slot]").length,selected:last,list:state?.games?.slice(),applied,wrap:!!rowPatch,header:!!headerPatch,version:6};},
    refresh:schedule
  };
  schedule();
  return "Aurora true orbit staged";
})();
