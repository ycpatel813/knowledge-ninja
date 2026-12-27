import React, {useState} from "react";
import { createLibrary, defineComponent } from "@openuidev/react-lang";
import { z } from "zod/v4";

export const tickets=[
 {id:"T-101",subject:"Login reset",priority:"High",state:"Open"},
 {id:"T-102",subject:"Invoice question",priority:"Low",state:"Resolved"},
 {id:"T-103",subject:"Sync delay",priority:"High",state:"Open"},
 {id:"T-104",subject:"Profile update",priority:"Low",state:"Resolved"},
 {id:"T-105",subject:"Export request",priority:"Medium",state:"Open"}
];
const Metric=defineComponent({
 name:"Metric",description:"Show a verified support metric",
 props:z.object({label:z.string(),value:z.number()}),
 component:({props})=><div className="metric"><span>{props.label}</span><strong>{props.value}</strong></div>
});
const QueueChart=defineComponent({
 name:"QueueChart",description:"Compare open and resolved ticket counts",
 props:z.object({open:z.number().nonnegative(),resolved:z.number().nonnegative()}),
 component:({props})=>{
  const total=props.open+props.resolved||1;
  return <section className="chart"><h3>Queue by status</h3>{[["Open",props.open,"cyan"],["Resolved",props.resolved,"green"]].map(([label,value,color])=><div className="barrow" key={label}><span>{label}</span><div className="track"><i className={color} style={{width:(value/total*100)+"%"}} /></div><b>{value}</b></div>)}</section>
 }
});
function InteractiveTickets({title}){
 const [filter,setFilter]=useState("All");
 const rows=tickets.filter(t=>filter==="All"||t.priority===filter);
 return <section className="ticketlist"><div className="rowhead"><h3>{title}</h3><label>Priority <select aria-label="Filter tickets by priority" value={filter} onChange={e=>setFilter(e.target.value)}><option>All</option><option>High</option><option>Medium</option><option>Low</option></select></label></div>
 <p className="count" data-testid="ticket-count">{rows.length} tickets shown</p><table><thead><tr><th>ID</th><th>Subject</th><th>Priority</th><th>Status</th></tr></thead><tbody>{rows.map(t=><tr key={t.id}><td>{t.id}</td><td>{t.subject}</td><td><span className={"pill "+t.priority.toLowerCase()}>{t.priority}</span></td><td>{t.state}</td></tr>)}</tbody></table></section>;
}
const TicketTable=defineComponent({
 name:"TicketTable",description:"Display and filter the local fictional support tickets",
 props:z.object({title:z.string()}),
 component:({props})=><InteractiveTickets title={props.title}/>
});
const Dashboard=defineComponent({
 name:"Dashboard",description:"Render a support dashboard from approved UI components",
 props:z.object({title:z.string(),items:z.array(z.union([Metric.ref,QueueChart.ref,TicketTable.ref]))}),
 component:({props,renderNode})=><article className="dashboard"><h2>{props.title}</h2><div className="grid">{renderNode(props.items)}</div></article>
});
export const library=createLibrary({root:"Dashboard",components:[Dashboard,Metric,QueueChart,TicketTable]});
export const prompt=library.prompt({preamble:"Use only the approved components. Report only the supplied support-ticket data."});
export const response=`root = Dashboard("Support queue", [a,b,c,chart,table])
a = Metric("Total tickets", 5)
b = Metric("Open tickets", 3)
c = Metric("Resolved tickets", 2)
chart = QueueChart(3, 2)
table = TicketTable("Fictional ticket list")`;
