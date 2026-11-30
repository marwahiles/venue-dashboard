const fs=require('fs');const h=fs.readFileSync(process.argv[2],'utf8');
const s=h.slice(h.indexOf('<script>\n')+9,h.lastIndexOf('</script>'));
const els={};const bad=[];
const el=id=>els[id]||(els[id]={id,_h:'',set innerHTML(v){this._h=v;if(/NaN|undefined|Infinity/.test(v))bad.push(id+':'+v.match(/.{0,40}(NaN|undefined|Infinity).{0,20}/)[0]);},get innerHTML(){return this._h},textContent:'',style:{},classList:{add(){},remove(){}},parentNode:{querySelectorAll:()=>[]}});
const document={getElementById:el,querySelectorAll:()=>[]};
function Chart(){this.destroy=()=>{}}
const btn={classList:{add(){},remove(){}}};
const run=new Function('document','Chart','btn',s+`
const out=[];
for(const v of ['astorian','lt','aperitivo','all']) for(const p of [['2025','2024'],['2026','2025'],['2027','2026'],['2028','2027']]){setSalesVenue(v,btn);setSalesYr(p[0],p[1],btn);out.push('s'+v+p[0]);}
for(const v of ['astorian','lt']){setForecastVenue(v,btn);}
for(const v of ['astorian','lt','both']) for(const y of [2024,2025,2026,2027,2028]){setTeamVenue(v,btn);setTeamYr(y,btn);}
for(const v of ['astorian','lt','aperitivo','all']) for(const y of ['2024','2025','2026','2027','2028']){setCatVenue(v,btn);setCatYr(y,btn);setAvVenue(v,btn);setAvYr(y,btn);}
for(const v of ['both','astorian','lt']){setTulenVenue(v,btn); for(const y of ['2024','2025','2026']){setQVenue(v,btn);setQYr(y,btn);}}
return out.length;`);
try{const n=run(document,Chart,btn);console.log('render combos ok',n,'bad',bad.length,bad.slice(0,5));}catch(e){console.log('THROW',e.stack);process.exit(1)}
if(bad.length)process.exit(1);
