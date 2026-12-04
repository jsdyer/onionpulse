"use strict";
const $=id=>document.getElementById(id);
const places=new Intl.DisplayNames(["en-CA"],{type:"region",fallback:"code"});
const fmt=n=>n.toLocaleString("en-CA");
const el=(tag,text)=>{const node=document.createElement(tag);node.textContent=text;return node;};
const params=new URLSearchParams(location.search);
let months,refreshed,limit=15;

function options(){
  const current=$("month").value || params.get("month");
  const keys=Object.keys(months).filter(m=>months[m][$("metric").value]).sort().reverse();
  $("month").replaceChildren(...keys.map(m=>new Option(m,m)));
  if(keys.includes(current)) $("month").value=current;
}
function render(){
  const metric=$("metric").value, month=$("month").value, order=$("order").value;
  const prior=(Number(month.slice(0,4))-1)+month.slice(4);
  const filter=$("find").value.toLowerCase().trim();
  const current=months[month][metric], before=months[prior]?.[metric] || {};
  const rows=Object.entries(current).map(([code,[value,days]])=>{
    const label=places.of(code.toUpperCase())+" ("+code.toUpperCase()+")";
    const old=before[code]?.[0], delta=old===undefined?null:value-old;
    return {code,label,value,days,old,delta};
  }).filter(r=>r.label.toLowerCase().includes(filter) &&
    (order==="level" || (order==="rise"?r.delta>0:r.delta<0)));
  const magnitude=r=>order==="level"?r.value:Math.abs(r.delta);
  rows.sort((a,b)=>magnitude(b)-magnitude(a)||a.label.localeCompare(b.label));
  const end=m=>new Date(Date.UTC(Number(m.slice(0,4)),Number(m.slice(5)),0)).toISOString().slice(0,10);
  $("status").textContent=rows.length+" matching places · "+Object.keys(current).length+" with sufficient coverage in "+month+" · Snapshot "+refreshed;
  $("warning").hidden=metric!=="relay" || ![month,prior].some(m=>["2026-10","2026-11"].includes(m));
  $("heading").textContent=month+" · "+(metric==="relay"?"Direct relay":"Bridge")+" clients";
  $("legend").textContent=(order==="level"?"Bars show the median daily estimate.":"Bars show the size of the "+(order==="rise"?"increase":"decrease")+".")+" All start at zero. Changes compare with "+prior+".";
  $("ranked").replaceChildren(...rows.slice(0,limit).map(r=>{
    const item=el("article","");
    const a=el("a",r.label);
    a.href="../?"+new URLSearchParams({metric,country:r.code,from:month+"-01",to:end(month)});
    const change=r.delta===null?"No comparison":(r.delta>0?"+":"")+fmt(r.delta);
    const main=el("strong",order==="level"?fmt(r.value):change);
    const bar=el("div",""),fill=el("span","");
    bar.className="rank-bar";
    fill.style.width=100*magnitude(r)/(magnitude(rows[0])||1)+"%";
    if(order==="fall") fill.style.background="var(--compare)";
    bar.append(fill);
    item.append(a,main,bar,el("small",fmt(r.value)+" median across "+r.days+" reported days"));
    if(r.delta!==null){
      const previous=el("a",prior+" median "+fmt(r.old)+" across "+before[r.code][1]+" days");
      previous.href="../?"+new URLSearchParams({metric,country:r.code,from:prior+"-01",to:end(prior)});
      const detail=el("small","Change "+change+" · ");
      detail.append(previous);item.append(detail);
    } else item.append(el("small","No qualifying comparison for "+prior));
    return item;
  }));
  if(!rows.length) $("ranked").append(el("p","No places match. Clear the filter, try a later month or choose Highest median."));
  $("more").hidden=rows.length<=limit;
  $("source").href="https://metrics.torproject.org/userstats-"+metric+"-country.csv?start="+month+"-01&end="+end(month);
  $("source").textContent=month+" source rows (CSV)";
  const query=new URLSearchParams({metric,month,order});
  if(filter) query.set("q",filter);
  history.replaceState(null,"","?"+query);
}
async function start(){
  const res=await fetch("../data/months.json");
  if(!res.ok) throw Error("Missing snapshot");
  ({months,refreshed}=await res.json());
  for(const id of ["metric","order"]) if([...$(id).options].some(o=>o.value===params.get(id))) $(id).value=params.get(id);
  $("find").value=params.get("q")||"";
  options();render();
  for(const id of ["metric","month","order","find"]) $(id).addEventListener(id==="find"?"input":"change",()=>{
    if(id==="metric") options();
    limit=15;render();
  });
  $("more").onclick=()=>{limit+=30;render();};
}
start().catch(()=>{$("status").textContent="The monthly comparison could not load. Try the daily charts or Tor source data below.";});
