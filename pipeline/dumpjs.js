// dump const data blocks from an HTML dashboard to JSON
const fs=require('fs');const h=fs.readFileSync(process.argv[2],'utf8');
const s=h.slice(h.indexOf('<script>\n')+9,h.lastIndexOf('</script>'));
const names=['SALES','LEADS','TEAM','CATERING','AVREV','QUOTES','TULEN','TARGETS','ACTUAL_MONTHS_2026','ROLLING_AVG_EXCLUSIONS','REAL_COUNTS'];
const doc={getElementById:()=>({innerHTML:'',textContent:'',classList:{add(){},remove(){}}}),querySelectorAll:()=>[]};
const f=new Function('document','Chart',s.replace(/^render\w+\(\);$/mg,'')+';return {'+names.join(',')+'};');
const o=f(doc,function(){});fs.writeFileSync(process.argv[3],JSON.stringify(o));
