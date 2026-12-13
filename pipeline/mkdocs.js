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
const noR=allL.filter(m=>m.lost_reason==='No response');const dual=F.dual;const sib=F.siblings[0];const nofb=F.nofb.slice().sort((a,b)=>b.gt-a.gt);

const signedCat=sum(allS,'cat'),signedAV=sum(allS,'av');
const mean=x=>(x).toFixed(1)+'%';
// HIGHLIGHTS (Dec 6 2026 refresh). Event changes document retired Nov 30 2026; highlights only.
const EN=JSON.parse(fs.readFileSync('email_numbers.json'));const AVJ=JSON.parse(fs.readFileSync('av.json'));
const REF=new Date(DATE+'T12:00:00');const monthAgo=new Date(REF);monthAgo.setMonth(monthAgo.getMonth()-1);
const old=F.pastdef.filter(e=>new Date(e.ed)<monthAgo);
const chose=M.filter(m=>m.kind==='lost'&&/^Booking (LT|AST)/.test(m.lost_reason.trim()));
const realLost=M.filter(m=>m.kind==='lost'&&!chose.includes(m));
const pickL=(b,y)=>realLost.filter(m=>m.bucket===b&&m.year===y);
const notTest=m=>!/TEST/i.test(m.name);
function bullets2(b,y){const parts=[];const one=(a,v,named)=>{if(!a.length)return;const t=top(a);parts.push(`${v} ${a.length}, ${usd(sum(a))}${named?(a.length>1?`, largest ${short(t.name)} at ${usd(t.vr)}`:` (${short(t.name)})`):''}`)};
 one(pick(b,y,'signed'),'Signed',true);one(pick(b,y,'completed'),'Completed');one(pick(b,y,'sent'),'Sent',true);one(pick(b,y,'new_prospect').filter(notTest),'New prospects',true);one(pickL(b,y),'Lost');return parts.length?`${y}: ${parts.join('. ')}.`:null;}
const H_=EN.holds,hold=n=>H_.find(x=>x.name.startsWith(n));const SS=hold('Sanji'),CJ=hold('Charlene'),CT=hold('Catapult'),BCh=hold('Becca');
const chib=ed('Chibuzo'),kirk=ed('Kirkland');const left=DF.left||[];
const av500=AVJ.filter(x=>Math.abs(x.raw-500)<0.01&&(x.status==='Definite'||x.status==='Closed'));const zeroNew=F.zero.filter(z=>!z.name.startsWith('The Chirados'));
// consecutive weeks flagged, as of this refresh (Dec 13 2026). Payton and Koby is a confirmed retained cancellation since Dec 6 and is no longer flagged.
const wk={Abt:14,Mishal:14,Delaina:8,Chirados:4};
const cmp=EN.cmp,cmpP=EN.cmp_prior,pc=EN.pace,y27=EN.y2027;
const retained=/Viana|Nicole & Alec|Payton and Koby|Megan King/;const cxClosed=F.cancel.filter(c=>!retained.test(c.name)&&c.status==='CLOSED');const meg=F.cancel.find(c=>/Megan King/.test(c.name));const del=F.cancel.find(c=>/Delaina/.test(c.name));
const ltPrev=KP.lt['2027'].conf/KP.lt['2026'].conf*100;const lostAll=realLost;const biggestEdit=y27.edit_list.slice().sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]))[0];
const h=[];h.push(P('Weekly Highlights',{bold:true,size:32,after:40}));h.push(P('December 6 to December 13, 2026',{color:'555555',after:160}));
for(const b of ['astorian','lt','aperitivo']){h.push(H(VN[b]));const ys=[2026,2027,2028].map(y=>bullets2(b,y)).filter(Boolean);ys.length?ys.forEach(t=>h.push(B(t))):h.push(B('Nothing moved.'));}
for(const jm of chose){const other=/Booking AST/.test(jm.lost_reason)?'The Astorian':'Le Tesserae';h.push(P(`${jm.contact} chose ${other} (lost at ${VN[jm.bucket]} as "${jm.lost_reason.trim()}"), so it is a client staying with us, not a loss.`,{before:80}));}
h.push(H('Numbers to Know'));
h.push(B(`Confirmed 2027 rose ${usd(y27.net)} to ${usd(y27.now)}: ${usd(y27.signings)} from ${EN.signed.by_year['2027'][0]} signing and ${sgn(y27.edits)} from price edits on signed events (largest ${short(biggestEdit[0])} at Le Tesserae, ${sgn(biggestEdit[1])}).`));
h.push(B(`2027 is ${pc.all.cover.toFixed(1)}% of a 2026-sized year against ${pc.all.ly.toFixed(1)}% for 2026 at this date last year, ${pc.all.gap.toFixed(1)} points ahead. Le Tesserae ${pc.lt.cover.toFixed(1)}% against ${pc.lt.ly.toFixed(1)}% (${ltPrev.toFixed(1)}% last week); The Astorian ${pc.astorian.cover.toFixed(1)}% against ${pc.astorian.ly.toFixed(1)}%, up from ${pc.astorian.last_week.toFixed(1)}% last week.`));
h.push(B(`2026 (weighted) against full-year 2025: ahead ${usd(cmp.all)}, up ${usd(cmp.all-cmpP.all)} on the week, mostly final counts on December events (largest Kirkland & Ellis Holiday Party, ${sgn(kirk.dv)}). The Astorian is behind ${usd(-cmp.astorian)}; Le Tesserae ahead ${usd(cmp.lt)}, Aperitivo ${usd(cmp.aperitivo)}.`));
h.push(B(`${F.dual.length} clients are quoted at both venues (10 last week), overstating prospect value by ${usd(F.dual_gross)} gross and ${usd(F.dual_wtd)} weighted. Rachel May chose The Astorian; NextDecade was lost at both venues.`));
h.push(B(`Closing ratios: nothing moved 3 points. 2027 is ${K.now.close.astorian2027}% at The Astorian and ${K.now.close.lt2027}% at Le Tesserae.`));
h.push(H('Needs Action'));
h.push(B(`New stacked proposal: Sanji Suresh Wedding Reception (Le Tesserae, signed, 3/27/2027) went from ${usd(SS.held)} to ${usd(SS.crm)}, floor ${usd(SS.fb_held)} to ${usd(SS.fb_crm)} (venue rental, deposit and AV also doubled, same 300 guests). Held at the signed ${usd(SS.held)}, keeping ${usd(SS.dv)} out of confirmed 2027. Marwah to confirm.`));
h.push(B(`Still held: Charlene & Jeffrey at ${usd(CJ.held)} (Triple Seat ${usd(CJ.crm)}, ${usd(CJ.dv)} kept out, second week), Catapult 2027 at ${usd(CT.held)} (Triple Seat ${usd(CT.crm)}, ${usd(CT.dv)} kept out, third week) and Becca & Chad's at ${usd(BCh.held)} (Triple Seat ${usd(BCh.crm)}, ${usd(BCh.dv)} kept out, fifth week).`));
h.push(B(`Floor test, flagged only: Chibuzo Onwuzurukie Wedding (Le Tesserae prospect, 9/4/2027) went from ${usd(chib.gt0)} to ${usd(chib.gt1)} with the floor ${usd(chib.fb0)} to ${usd(chib.fb1)} at the same 250 guests; not a clean doubling, so possibly scope.`));
h.push(B(`${cxClosed.map(c=>short(c.name.replace(/CANCELLED:? ?| CANCELLED/g,''))).join(' and ')} are CANCELLED but still Closed at full value, ${usd(sum(cxClosed,'gt'))} (week ${wk.Abt}). Megan King's retained ${usd(meg.gt)} should be set to Closed in Triple Seat. Delaina & Nathan is CANCELLING but an open Prospect (week ${wk.Delaina}).`));
h.push(B(`${old.length} events more than a month past their date are still Definite, ${usd(sum(old,'gt'))}. ${F.nofb.length} live proposals over $75,000 have no F&B floor.`));
if(left.length)h.push(B(`Left the export: ${left.map(x=>`${short(x.name)} (${VN[x.venue]||x.venue}, ${x.ed}, ${x.status.toLowerCase()}, ${usd(x.gt)})`).join('; ')}, possibly deleted rather than marked Lost.`));
h.push(B(`Delete TEST - Pulse Fields and two sample records. At $0: The Chirados Tasting (signed, week ${wk.Chirados}) and ${zeroNew.map(z=>`${z.name} (${VN[z.bucket]}, ${z.year})`).join(', ')}.`));
h.push(B(`Premier: ${av500.map(x=>`${short(x.name)} (${x.venue})`).join(' and ')} are signed with an AV line of exactly $500, possibly the buyout fee; the $1,000 of September 18 and October 6 buyout fees is still unrecorded.`));
h.push(H('Bottom Line'));
h.push(P(`${EN.signed.n} contracts signed for ${usd(EN.signed.total)} of venue revenue, ${EN.sent.n} went out for signature worth ${usd(EN.sent.total)}, and ${EN.new_prospects.n} new prospects came in worth ${usd(EN.new_prospects.total)}, led by ${short(EN.new_prospects.largest[0])} at ${EN.new_prospects.largest[1]}. Confirmed 2027 is now ${usd(y27.now)} and ${pc.all.gap.toFixed(1)} points ahead of last year's pace.`));
h.push(P(`It was a pipeline-building week more than a signing week: new prospect value was ${Math.round(EN.new_prospects.total/EN.signed.total)} times the value signed. ${lostAll.length} prospects were lost (${usd(sum(lostAll))} of venue value), and a ${['','first','second','third','fourth','fifth','sixth'][H_.length]} signed record now carries a stacked proposal, Sanji Suresh at Le Tesserae.`));
(async()=>{fs.writeFileSync(`${process.env.OUT_DIR}/highlights_${DATE}.docx`,await Packer.toBuffer(doc(h,1440)));console.log('ok')})();
