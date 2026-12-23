(function(DFL,React) {
"use strict";
const e=React.createElement;
function Panel({serverApi}) {
  const [status,setStatus]=React.useState(null),[busy,setBusy]=React.useState(false),[error,setError]=React.useState("");
  const request=React.useCallback(async(method)=>{
    setBusy(true);setError("");
    try{
      const r=await serverApi.callPluginMethod(method,{});
      if(!r?.success || r.result===false)throw Error("Steam interface unavailable");
      if(method==="shader_status")setStatus(r.result);
    }catch(err){setError(String(err?.message||err));}
    finally{setBusy(false);}
  },[serverApi]);
  React.useEffect(()=>{request("shader_status")},[request]);
  const label=status?.state==="compiling"?"Compiling · "+(status.name||"Steam game")+(status.percent==null?"":" · "+status.percent+"%"):status?.state==="idle"?"No active shader replay":"Shader status unavailable";
  const accelerator=status?.accelerator?.enabled?"Accelerator enabled":status?.accelerator?.installed?"Accelerator disabled":"Accelerator optional";
  return e("div",{style:{display:"flex",flexDirection:"column",gap:"12px",padding:"12px",color:"#fff1fb"}},
    e("div",{style:{borderRadius:"18px",padding:"14px",background:"linear-gradient(145deg,#4d214e,#281730)",boxShadow:"inset 0 0 0 1px #ffb5e544"}},e("div",{style:{fontWeight:700,fontSize:"16px"}},"Shader activity"),e("div",{style:{fontSize:"13px",marginTop:"8px"}},label),e("div",{style:{fontSize:"12px",color:"#f4bddf",marginTop:"5px"}},accelerator),
      e(DFL.ButtonItem,{layout:"below",disabled:busy,onClick:()=>request("shader_status")},"Refresh status")),
    error&&e("div",{role:"alert",style:{fontSize:"12px",color:"#ffd0e6"}},error),
    e("div",{style:{fontWeight:650}},"Home layout"),
    e(DFL.ButtonItem,{layout:"below",disabled:busy,onClick:()=>request("enable")},"Enable Orbit"),
    e(DFL.ButtonItem,{layout:"below",disabled:busy,onClick:()=>request("disable")},"Restore native layout"),
    e("div",{style:{fontSize:"12px",lineHeight:1.5,color:"#e4c1db"}},"Glass and Accelerator are optional. Shader settings are managed separately from this read-only panel."));
}
return DFL.definePlugin(serverApi=>({title:e("div",null,"Aurora Orbit"),icon:e("span",null,"◉"),content:e(Panel,{serverApi})}));
})(DFL,React);
