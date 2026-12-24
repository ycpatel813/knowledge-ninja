const shipments = [
 {id:"PP-1041",region:"West",status:"Delivered",eta:"09:30"},
 {id:"PP-1042",region:"North",status:"In transit",eta:"12:15"},
 {id:"PP-1043",region:"West",status:"Delayed",eta:"14:00"},
 {id:"PP-1044",region:"South",status:"Delivered",eta:"10:45"},
 {id:"PP-1045",region:"East",status:"In transit",eta:"16:30"},
 {id:"PP-1046",region:"West",status:"Delivered",eta:"11:15"},
 {id:"PP-1047",region:"North",status:"Delayed",eta:"15:00"},
 {id:"PP-1048",region:"South",status:"In transit",eta:"17:20"}
];
const $ = id => document.getElementById(id);
const count = s => shipments.filter(x => x.status===s).length;
$("total").textContent=shipments.length;
$("delivered").textContent=count("Delivered");
$("transit").textContent=count("In transit");
$("delayed").textContent=$("queueCount").textContent=count("Delayed");
const regions=["West","North","South","East"];
for(const region of regions){
 let n=shipments.filter(x=>x.region===region).length;
 let row=document.createElement("div");row.className="bar-row";
 let label=document.createElement("span");label.textContent=region;
 let track=document.createElement("div");track.className="track";track.setAttribute("aria-hidden","true");
 let fill=document.createElement("div");fill.className="fill";fill.style.width=(n/shipments.length*100)+"%";
 track.append(fill);let val=document.createElement("strong");val.textContent=n;
 row.append(label,track,val);$("bars").append(row);
}
function render(){
 const q=$("search").value.toLowerCase().trim(), s=$("status").value;
 let records=shipments.filter(x=>(s==="All"||x.status===s)&&(x.id+" "+x.region).toLowerCase().includes(q));
 $("results").textContent=records.length+" of "+shipments.length+" shipments";
 $("list").replaceChildren();
 for(const x of records){
  const row=document.createElement("article");row.className="shipment";
  const id=document.createElement("strong");id.textContent=x.id;
  const region=document.createElement("span");region.textContent=x.region;
  const badge=document.createElement("span");badge.className="badge "+x.status.toLowerCase().replace(" ","-");badge.textContent=x.status;
  const eta=document.createElement("span");eta.textContent="ETA "+x.eta;
  row.append(id,region,badge,eta);$("list").append(row);
 }
 if(!records.length){const p=document.createElement("p");p.textContent="No shipments match. Try clearing your filters.";$("list").append(p);}
}
$("search").addEventListener("input",render);
$("status").addEventListener("change",render);
$("reset").addEventListener("click",()=>{$("search").value="";$("status").value="All";render();$("search").focus()});
$("show-delayed").addEventListener("click",()=>{$("search").value="";$("status").value="Delayed";render();$("status").focus()});
if(new URLSearchParams(location.search).get("theme")==="before") $("theme").href="before.css";
render();
