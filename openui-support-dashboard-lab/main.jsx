import React,{useState,useEffect} from "react";
import {createRoot} from "react-dom/client";
import {Renderer} from "@openuidev/react-lang";
import {library,response} from "./library.jsx";
import "./style.css";

const text="Five tickets: three open, two resolved. High priority tickets include login reset and sync delay.";
function App(){
 const [mode,setMode]=useState("ui"),[program,setProgram]=useState(response),[errors,setErrors]=useState([]),[streaming,setStreaming]=useState(false);
 useEffect(()=>{window.__OPENUI_ERRORS__=errors;},[errors]);
 function replay(){
   setMode("ui");setStreaming(true);setProgram("");
   const lines=response.split("\n");let i=0;
   const timer=setInterval(()=>{i++;setProgram(lines.slice(0,i).join("\n"));if(i===lines.length){clearInterval(timer);setStreaming(false)}},350);
 }
 return <main>
 <header><div><span className="eyebrow">KNOWLEDGE NINJA · GENERATIVE UI LAB</span><h1>From text to interactive UI</h1><p>Local OpenUI renderer · synthetic support queue · no model API call</p></div><span className="badge">LIVE LOCAL DEMO</span></header>
 <div className="switch"><button onClick={()=>setMode("text")} className={mode==="text"?"active":""}>Plain text</button><button onClick={()=>{setProgram(response);setMode("ui")}} className={mode==="ui"?"active":""}>OpenUI render</button><button onClick={replay} disabled={streaming}>Replay stream</button><button onClick={()=>{setMode("ui");setProgram('root = UnknownWidget("Not allowed")')}} disabled={streaming}>Unknown component test</button></div>
 <div className="layout"><section className="code"><h3>OpenUI Lang fixture</h3><pre>{program}</pre><p>Hand-authored response used to test the real renderer. Streaming is simulated one line at a time.</p><p data-testid="error-codes">{errors.length?"Diagnostics: "+errors.map(e=>e.code).join(", "):"No parser diagnostics"}</p></section>
 <section className="output">{mode==="text"?<div className="plain"><h2>Assistant response</h2><p>{text}</p></div>:<Renderer library={library} response={program} isStreaming={streaming} onError={setErrors}/>}</section></div>
 </main>;
}
createRoot(document.getElementById("root")).render(<App/>);
