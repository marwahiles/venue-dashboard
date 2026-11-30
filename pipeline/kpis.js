const fs=require('fs');
function k(file){const h=fs.readFileSync(file,'utf8');const s=h.slice(h.indexOf('<script>\n')+9,h.lastIndexOf('</script>'));
const doc={getElementById:()=>({innerHTML:'',textContent:'',classList:{add(){},remove(){}}}),querySelectorAll:()=>[]};
return new Function('document','Chart',s.replace(/^render\w+\(\);$/mg,'')+`;
const o={};
for(const v of ['astorian','lt','aperitivo','all']){o[v]={};for(const y of ['2025','2026','2027','2028']){const d=getSalesData(v,y);
 o[v][y]={conf:d.reduce((s,r)=>s+confRev(r),0),tot:d.reduce((s,r)=>s+totWtd(r),0),pipe:d.reduce((s,r)=>s+wtdPipe(r),0),booked:d.reduce((s,r)=>s+activeEv(r),0)};}}
o.roll={astorian:rollingAvgRev('astorian',11),lt:rollingAvgRev('lt',11)};
o.goal={};for(const v of ['astorian','lt']){const d=SALES[v]['2026'],t=TARGETS[v],a=o.roll[v];let act=0,fc=0;d.forEach((r,i)=>{act+=confRev(r)+wtdTent(r)+wtdPros(r);fc+=t[i]*a;});o.goal[v]={pct:act/fc,act,fc};}
o.close={};for(const v of ['astorian','lt','both'])for(const y of [2025,2026,2027]){const p=v==='both'?mergeTeam(y):TEAM[v][y];const c=p.filter(x=>CORE.includes(x.name));
 const t=c.reduce((s,x)=>s+x.total,0),cl=c.reduce((s,x)=>s+x.closed+x.definite,0);o.close[v+y]=+(100*cl/t).toFixed(1);}
return o;`)(doc,function(){});}
const a=k(process.argv[2]),b=k(process.argv[3]);fs.writeFileSync('kpis.json',JSON.stringify({prior:a,now:b}));
for(const v of ['astorian','lt','aperitivo','all'])for(const y of ['2026','2027','2028'])console.log(v,y,'conf',Math.round(a[v][y].conf),'->',Math.round(b[v][y].conf),'tot',Math.round(a[v][y].tot),'->',Math.round(b[v][y].tot),'booked',a[v][y].booked,'->',b[v][y].booked);
console.log('roll',a.roll,b.roll);console.log('goal',a.goal,b.goal);console.log('close',a.close,'\n',b.close);
