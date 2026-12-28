(function(DFL, React) {
"use strict";
const e = React.createElement;
const modules = [
 ["Accelerator","Shader processing"],["Orbit","Steam home layout"],["Glass","Interface styling"],
 ["Pulse","Adaptive power"],["Frost","Cooling"],["Battery","Power efficiency"],
 ["Doctor","Diagnostics"],["Benchmark","Performance comparisons"],["Vision","Upscaling"],
 ["Dynamic Island","System notifications"],["Boot","Startup customization"],["AI","Optional assistant"]
];
const card = {borderRadius:18,padding:14,background:"linear-gradient(145deg,#4e1c45,#230920)",boxShadow:"inset 0 0 0 1px #ee9bfc50",color:"#ffeffb"};
const button = (label,fn,disabled=false) => e(DFL.ButtonItem,{layout:"below",onClick:fn,disabled},label);
const metric = (label,value,unit="%") => e("div",{style:{...card,padding:11,flex:1}},e("div",{style:{fontSize:12,color:"#d7a8cc"}},label),e("div",{style:{fontSize:21,fontWeight:700,marginTop:4}},value == null ? "—" : value+unit));
function Expanded({serverApi,closeModal}) {
 return e(DFL.ModalRoot,{onCancel:()=>closeModal?.()},e("div",{style:{width:"min(620px,70vw)",maxHeight:"70vh",overflowY:"auto"}},button("Close Control Center",()=>closeModal?.()),e(Panel,{serverApi,expanded:true})));
}
function Panel({serverApi,expanded=false}) {
 const [data,setData]=React.useState(null),[view,setView]=React.useState("home"),[error,setError]=React.useState(""),[busy,setBusy]=React.useState(false);
 const [source,setSource]=React.useState("choose"),[gesture,setGesture]=React.useState("hold");
 const request=React.useCallback(async(method,args={})=>{
  setBusy(true);setError("");
  try {
   const result=await serverApi.callPluginMethod(method,args);
   if(!result?.success) throw Error("Aurora backend unavailable");
   if(method==="status") setData(result.result);
   else if(method==="plan_shortcut") setData(prev=>({...prev,shortcut:result.result}));
  } catch(_) {setError("Could not complete request. No system changes were made.");}
  finally {setBusy(false);}
 },[serverApi]);
 React.useEffect(()=>{request("status");},[request]);
 const ally=data?.hardware?.family==="rog_ally", xbox=data?.hardware?.family==="rog_xbox_ally";
 const modalAvailable=typeof DFL.showModal==="function" && !!DFL.ModalRoot;
 const choices=[...(ally?[["armoury_crate","Armoury Crate button"]]:[]),...(xbox?[["library","Library button"]]:[]),["custom_button","Choose a controller button"],["button_chord","Choose a button combination"],["keyboard","Choose keyboard shortcut"],["decky_only","Decky only"]];
 return e("div",{style:{display:"flex",flexDirection:"column",gap:10,padding:10,color:"#ffeffb"}},
 e("div",{style:{...card,background:"linear-gradient(125deg,#4e1c45,#230920 65%,#381544)"}},
  e("div",{style:{fontSize:24,fontWeight:750,color:"#ee9bfc"}},"Aurora"),
  e("div",{style:{fontSize:12,marginTop:5,color:"#d7a8cc"}},"Control Center · Preview"),
  e("div",{style:{fontSize:14,marginTop:9}},data?.hardware?.label||"Detecting device…")),
 error&&e("div",{role:"alert",style:{...card,color:"#ffd0e6"}},error),
 view==="home"&&e(React.Fragment,null,
 e("div",{style:{display:"flex",gap:8}},metric("Battery",data?.battery_percent),metric("System RAM used",data?.memory_percent)),
 e("div",{style:{display:"flex",gap:8}},metric("CPU temp",data?.cpu_temp,"°C"),metric("GPU temp",data?.gpu_temp,"°C")),
 button("Refresh dashboard",()=>request("status"),busy),
 !expanded&&modalAvailable&&button("Open full Control Center",()=>DFL.showModal(e(Expanded,{serverApi}))),
 button("View all modules",()=>setView("modules")),
 button("Configure menu shortcut",()=>setView("shortcut")),
 e("div",{style:{fontSize:12,color:"#d7a8cc",lineHeight:1.5}},"Read-only preview. Power controls and hardware shortcuts are not active.")),
 view==="modules"&&e(React.Fragment,null,button("Back to dashboard",()=>setView("home")),
 ...modules.map(([name,description],i)=>e("div",{key:name,style:card},
 e("div",{style:{fontWeight:700,color:"#ee9bfc"}},name),
 e("div",{style:{marginTop:4,fontSize:12}},description),
 e("div",{style:{fontSize:11,color:"#d7a8cc",marginTop:7}},i<3?"Existing separate component · integration planned":"Planned · not enabled")))),
 view==="shortcut"&&e(React.Fragment,null,button("Back to dashboard",()=>setView("home")),
 e("div",{style:card},e("strong",null,"Open Aurora your way"),e("div",{style:{fontSize:12,marginTop:7,lineHeight:1.5}},ally?"Armoury Crate is suggested for this device. Your existing mapping stays intact.":xbox?"The Xbox Ally uses the Library shortcut by default. Existing mappings stay intact.":"Choose a shortcut type or keep Decky access. Physical button selection is not connected yet.")),
 ...choices.map(([key,label])=>e("div",{key},button((source===key?"✓  ":"")+label,()=>setSource(key),busy))),
 source!=="decky_only"&&e(React.Fragment,null,e("div",{style:{color:"#d7a8cc",fontSize:12}},"Gesture"),...["press","hold","double_press"].map(key=>e("div",{key},button((gesture===key?"✓  ":"")+key.replace("_"," "),()=>setGesture(key),busy)))),
 button("Preview shortcut plan",()=>request("plan_shortcut",{source,gesture}),busy||source==="choose"||!data),
 data?.shortcut&&e("div",{style:card},e("strong",null,"Plan only"),e("div",{style:{fontSize:12,marginTop:6}},data.shortcut.source==="decky_only"?"No hardware binding requested.":"Input validation and conflict check required. Existing mapping unchanged.")),
 e("div",{style:{fontSize:11,color:"#d7a8cc"}},"Plans are session-only. No device events are captured or remapped.")));
}
return DFL.definePlugin(serverApi=>({title:e("div",null,"Aurora Control Center"),icon:e("span",null,"✦"),content:e(Panel,{serverApi})}));
})(DFL,typeof SP_REACT !== 'undefined' ? SP_REACT : globalThis.React);
