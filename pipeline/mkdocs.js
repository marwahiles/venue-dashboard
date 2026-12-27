const fs=require('fs');const {Document,Packer,Paragraph,TextRun,Table,TableRow,TableCell,WidthType,ShadingType,AlignmentType,LevelFormat}=require('docx');
const F=JSON.parse(fs.readFileSync('facts.json'));const K=JSON.parse(fs.readFileSync('kpis.json')),KP=K.prior,KN=K.now;const DATE=process.env.DATE_TAG;
const usd=x=>'$'+Math.round(x).toLocaleString('en-US');const sgn=x=>(x>=0?'+':'−')+usd(Math.abs(x));const M=F.moves;
const VN={astorian:'The Astorian',lt:'Le Tesserae',aperitivo:'Aperitivo'};const norm=k=>k==='new_definite'?'signed':k==='new_tentative'?'sent':k;
const pick=(b,y,k)=>M.filter(m=>m.bucket===b&&m.year===y&&norm(m.kind)===k);const sum=(a,f='vr')=>a.reduce((s,m)=>s+m[f],0);const top=a=>a.slice().sort((x,y)=>y.vr-x.vr)[0];
const FONT='Arial';const run=(t,o={})=>new TextRun({text:t,font:FONT,size:o.size||21,bold:o.bold,italics:o.italics,color:o.color});
const P=(t,o={})=>new Paragraph({spacing:{before:o.before??0,after:o.after??100},children:[run(t,o)]});
const H=t=>new Paragraph({spacing:{before:220,after:80},keepNext:true,children:[run(t,{bold:true,size:24})]});
const B=t=>new Paragraph({numbering:{reference:'b',level:0},spacing:{after:70},children:[run(t)]});
const numbering={config:[{reference:'b',levels:[{level:0,format:LevelFormat.BULLET,text:'•',alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:360,hanging:260}}}}]}]};
const short=n=>n.replace(/ - PO NUMBER.*$| PO:.*$/,'').replace(/ (Wedding|Ceremony|Reception|C&R|Holiday Party|Private Event).*$/,'').replace(/ - Aperitivo.*/,'');
function bulletsFor(b,y){const parts=[];const one=(a,v,named)=>{if(!a.length)return;const t=top(a);parts.push(`${v} ${a.length}, ${usd(sum(a))}${named?(a.length>1?`, largest ${short(t.name)} at ${usd(t.vr)}`:` (${short(t.name)})`):''}`)};
 one(pick(b,y,'signed'),'Signed',true);one(pick(b,y,'completed'),'Completed');one(pick(b,y,'sent'),'Sent');one(pick(b,y,'new_prospect'),'New prospects');one(pick(b,y,'lost'),'Lost');return parts.length?`${y}: ${parts.join('. ')}.`:null;}
function table(widths,head,rows,totals){const cell=(t,w,fill,bold,right)=>new TableCell({width:{size:w,type:WidthType.DXA},shading:fill?{type:ShadingType.CLEAR,color:'auto',fill}:undefined,margins:{top:50,bottom:50,left:90,right:90},children:[new Paragraph({alignment:right?AlignmentType.RIGHT:AlignmentType.LEFT,children:[run(String(t),{size:17,bold})]})]});
 const isNum=t=>/^[−+\-]?\$[\d,]+$|^\d+$/.test(String(t));const tr=[new TableRow({tableHeader:true,children:head.map((h,i)=>cell(h,widths[i],'D9E2F3',true))})];
 rows.forEach((r,j)=>tr.push(new TableRow({cantSplit:true,children:r.map((c,i)=>cell(c,widths[i],j%2?'F2F2F2':null,false,i>0&&isNum(c)))})));
 if(totals)tr.push(new TableRow({children:totals.map((c,i)=>cell(c,widths[i],'FFF2CC',true,i>0&&isNum(c)))}));return new Table({width:{size:widths.reduce((a,b)=>a+b,0),type:WidthType.DXA},columnWidths:widths,rows:tr});}
const doc=(c,mg)=>new Document({numbering,styles:{default:{document:{run:{font:FONT,size:21}}}},sections:[{properties:{page:{size:{width:12240,height:15840},margin:{top:mg,bottom:mg,left:mg,right:mg}}},children:c}]});
const DF=JSON.parse(fs.readFileSync('diff.json'));const ed=n=>DF.edits.find(x=>x.name.startsWith(n));const ch=n=>{const x=ed(n);return `${usd(x.gt0)} to ${usd(x.gt1)}`};const fl=n=>{const x=ed(n);return `${usd(x.fb0)} to ${usd(x.fb1)}`};
const plain=DF.edits.filter(x=>!x.moved);
const cf=(v,y)=>KN[v][y].conf-KP[v][y].conf;
const allS=M.filter(m=>norm(m.kind)==='signed'),allN=M.filter(m=>m.kind==='new_prospect'),allL=M.filter(m=>m.kind==='lost').sort((a,b)=>b.gt-a.gt),allT=M.filter(m=>norm(m.kind)==='sent'),comp=M.filter(m=>m.kind==='completed');
const recS=F.recon.SALES,rv=(b,y,m,t,K='SALES')=>{const r=F.recon[K].find(x=>x[0]===b&&x[1]===y&&x[2]===m&&x[3]===t);return r?r[6]:0;};
const S27=allS.filter(m=>m.year===2027);const pace=F.pace;const p1=x=>(x*100).toFixed(1)+'%';
const edit27=cf('astorian','2027')+cf('lt','2027')+cf('aperitivo','2027')-sum(S27);


const cancelReal=F.cancel.filter(c=>!/Viana|Nicole & Alec/.test(c.name));const cancelClosed=cancelReal.filter(c=>c.status==='CLOSED');
const noR=allL.filter(m=>m.lost_reason==='No response'&&!/^Booking/.test(m.lost_reason));const dual=F.dual;const sib=F.siblings[0];const nofb=F.nofb.slice().sort((a,b)=>b.gt-a.gt);

const signedCat=sum(allS,'cat'),signedAV=sum(allS,'av');
const mean=x=>(x).toFixed(1)+'%';
// HIGHLIGHTS (Dec 27 2026 refresh). Event changes document retired Nov 30 2026; highlights only.
const EN=JSON.parse(fs.readFileSync('email_numbers.json'));const AVJ=JSON.parse(fs.readFileSync('av.json'));
const REF=new Date(DATE+'T12:00:00');const monthAgo=new Date(REF);monthAgo.setMonth(monthAgo.getMonth()-1);
const old=F.pastdef.filter(e=>new Date(e.ed)<monthAgo);
const chose=M.filter(m=>m.kind==='lost'&&/^Booking (LT|AST)/.test(m.lost_reason.trim()));
const realLost=M.filter(m=>m.kind==='lost'&&!chose.includes(m)&&m.gt>0);
const pickL=(b,y)=>realLost.filter(m=>m.bucket===b&&m.year===y);
const notTest=m=>!/TEST/i.test(m.name);
function bullets2(b,y){const parts=[];const one=(a,v,named)=>{if(!a.length)return;const t=top(a);parts.push(`${v} ${a.length}, ${usd(sum(a))}${named?(a.length>1?`, largest ${short(t.name)} at ${usd(t.vr)}`:` (${short(t.name)})`):''}`)};
 one(pick(b,y,'signed'),'Signed',true);one(pick(b,y,'completed').filter(m=>!/Megan King/.test(m.name)),'Completed');one(pick(b,y,'sent'),'Sent',true);one(pick(b,y,'new_prospect').filter(notTest),'New prospects',true);one(pickL(b,y),'Lost');return parts.length?`${y}: ${parts.join('. ')}.`:null;}
const H_=EN.holds,hold=n=>H_.find(x=>x.name.startsWith(n));const SS=hold('Sanji'),CJ=hold('Charlene'),CT=hold('Catapult'),BCh=hold('Becca');
const av500=AVJ.filter(x=>Math.abs(x.raw-500)<0.01&&(x.status==='Definite'||x.status==='Closed'));const zeroNew=F.zero;
const newAV=AVJ.filter(x=>allS.some(m=>m.name===x.name));
// consecutive weeks flagged, as of this refresh (Dec 27 2026). Payton and Koby confirmed retained Dec 6; Megan King set to Closed this week, so neither is flagged.
const wk={Abt:16,Mishal:16,Delaina:10};
const cmp=EN.cmp,cmpP=EN.cmp_prior,pc=EN.pace,y27=EN.y2027;
const retained=/Viana|Nicole & Alec|Payton and Koby|Megan King/;const cxClosed=F.cancel.filter(c=>!retained.test(c.name)&&c.status==='CLOSED');
const nd=DF.status?null:null;const ndRec=F.pastdef.concat([]).length;
const town=F.nofb.find(n=>/Townsen Memorial Halloween/.test(n.name));const abd=ed('Abdallah');
const tests=F.tests.filter(t=>t.status!=='LOST');
const h=[];h.push(P('Weekly Highlights',{bold:true,size:32,after:40}));h.push(P('December 20 to December 27, 2026',{color:'555555',after:160}));
for(const b of ['astorian','lt','aperitivo']){h.push(H(VN[b]));const ys=[2026,2027,2028,2029].map(y=>bullets2(b,y)).filter(Boolean);ys.length?ys.forEach(t=>h.push(B(t))):h.push(B('Nothing moved.'));}
h.push(P(`Abdallah and Farida's engagement party went out for signature at ${usd(abd.gt1)}, down from ${usd(abd.gt0)} quoted: the extra proposal came off when the contract was sent.`,{before:80}));
h.push(H('Numbers to Know'));
h.push(B(`Confirmed 2027 rose ${usd(y27.net)} to ${usd(y27.now)}: ${usd(y27.signings)} from ${EN.signed.by_year['2027'][0]} signings and ${sgn(y27.edits)} from a price edit (CCI Holiday Party).`));
h.push(B(`2027 is ${pc.all.cover.toFixed(1)}% of a 2026-sized year against ${pc.all.ly.toFixed(1)}% for 2026 at this date last year, ${pc.all.gap.toFixed(1)} points ahead. The Astorian moved from ${pc.astorian.last_week.toFixed(1)}% to ${pc.astorian.cover.toFixed(1)}%, now ahead of last year's ${pc.astorian.ly.toFixed(1)}%; Le Tesserae ${pc.lt.cover.toFixed(1)}% against ${pc.lt.ly.toFixed(1)}%.`));
h.push(B(`2026 (weighted) against full-year 2025: ahead ${usd(cmp.all)}, unchanged on the week, since no December final counts were entered over the holiday. The Astorian is behind ${usd(-cmp.astorian)}; Le Tesserae ahead ${usd(cmp.lt)}, Aperitivo ${usd(cmp.aperitivo)}.`));
h.push(B(`${F.dual.length} clients are quoted at both venues (unchanged), overstating prospect value by ${usd(F.dual_gross)} gross and ${usd(F.dual_wtd)} weighted.`));
h.push(B(`Closing ratios: nothing moved 3 points. 2027 is ${K.now.close.astorian2027}% at The Astorian (${K.prior.close.astorian2027}% last week) and ${K.now.close.lt2027}% at Le Tesserae.`));
h.push(H('Needs Action'));
h.push(B(`No new stacked proposals. Still held: Sanji Suresh (third week), Charlene & Jeffrey (fourth), Catapult 2027 (fifth) and Becca & Chad's (seventh), together keeping ${usd(SS.dv+CJ.dv+CT.dv+BCh.dv)} of venue revenue out of confirmed 2027.`));
h.push(B(`Next Decade Holiday Party 2026 (The Astorian, December 11, $37,605) moved backward from Closed to Definite. Worth asking why: a reopened balance or refund would change the number.`));
h.push(B(`${cxClosed.map(c=>short(c.name.replace(/CANCELLED:? ?| CANCELLED/g,''))).join(' and ')} are CANCELLED but still Closed at full value, ${usd(sum(cxClosed,'gt'))} (week ${wk.Abt}). Delaina & Nathan is CANCELLING but an open Prospect (week ${wk.Delaina}). Megan King is now Closed at the retained $16,750, so that flag is cleared.`));
h.push(B(`${old.length} events more than a month past their date are still Definite, ${usd(sum(old,'gt'))}. ${F.nofb.length} live proposals over $75,000 have no F&B floor, including the new Townsen Memorial Halloween Party (${usd(town.gt)}).`));
h.push(B(`${tests.length?`Delete ${tests.map(t=>t.name).join(', ')}. `:''}At $0: ${zeroNew.map(z=>`${z.name} (${VN[z.bucket]}, ${z.year})`).join(', ')}.`));
h.push(B(`Premier: ${newAV.length} newly signed events carry AV, ${usd(sum(newAV,'billed'))} billed, led by Twin Eagle Holiday Party 2027. ${av500.map(x=>short(x.name)).join(', ')} carry a $500 AV line, possibly the buyout fee; the $1,000 of September and October buyout fees is still unrecorded.`));
h.push(H('Bottom Line'));
h.push(P(`${EN.signed.n} contracts signed for ${usd(EN.signed.total)} of venue revenue, all for 2027, ${EN.sent.n} went out for signature worth ${usd(EN.sent.total)}, and ${EN.new_prospects.n} new prospects came in worth ${usd(EN.new_prospects.total)}, led by ${short(EN.new_prospects.largest[0])} at ${EN.new_prospects.largest[1]}. Confirmed 2027 is now ${usd(y27.now)} and ${pc.all.gap.toFixed(1)} points ahead of last year's pace.`));
h.push(P(`A strong Christmas week for The Astorian: four of the five signings, lifting its 2027 coverage ${(pc.astorian.cover-pc.astorian.last_week).toFixed(1)} points and past last year's pace. ${realLost.length} prospects were lost (${usd(sum(realLost))} of venue value).`));
(async()=>{fs.writeFileSync(`${process.env.OUT_DIR}/highlights_${DATE}.docx`,await Packer.toBuffer(doc(h,1440)));console.log('ok')})();
