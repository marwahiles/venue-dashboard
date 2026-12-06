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
const H_=EN.holds,hold=n=>H_.find(x=>x.name.startsWith(n));const CJ=hold('Charlene'),CT=hold('Catapult'),BCh=hold('Becca');
const pcl=ed('PCL Holiday'),mm=ed('Maddie Miller');const glenLT=F.nofb.find(n=>n.name.startsWith('Glenfarne')&&n.bucket==='lt');
const av500=AVJ.filter(x=>Math.abs(x.raw-500)<0.01&&(x.status==='Definite'||x.status==='Closed'));const zeroNew=F.zero.filter(z=>!z.name.startsWith('The Chirados'));
const wk={Payton:13,Abt:13,Mishal:13,'Megan King':11,Delaina:7};const wkOf=n=>Object.entries(wk).find(([k])=>n.includes(k))[1];
const cmp=EN.cmp,cmpP=EN.cmp_prior,pc=EN.pace,y27=EN.y2027;const ord=n=>['','first','second','third','fourth','fifth'][n]||n+'th';
const R0=K.prior.roll,R1=K.now.roll,G0=K.prior.goal,G1=K.now.goal;const pct=x=>(x*100).toFixed(1)+'%';
const h=[];h.push(P('Weekly Highlights',{bold:true,size:32,after:40}));h.push(P('November 29 to December 6, 2026',{color:'555555',after:160}));
h.push(P(`Structural change: all twelve months of 2026 are now Forecast actuals, so the rolling average moved (The Astorian ${usd(R0.astorian)} to ${usd(R1.astorian)}, Le Tesserae ${usd(R0.lt)} to ${usd(R1.lt)}). % of goal moved partly for that reason alone: The Astorian ${pct(G0.astorian.pct)} to ${pct(G1.astorian.pct)}, Le Tesserae ${pct(G0.lt.pct)} to ${pct(G1.lt.pct)}.`,{after:120}));
for(const b of ['astorian','lt','aperitivo']){h.push(H(VN[b]));const ys=[2026,2027,2028].map(y=>bullets2(b,y)).filter(Boolean);ys.length?ys.forEach(t=>h.push(B(t))):h.push(B('Nothing moved.'));}
const jm=chose[0];if(jm)h.push(P(`${short(jm.name)} chose Le Tesserae over The Astorian (lost there as "Booking LT"), so it counts as a sent contract, not a loss.`,{before:80}));
h.push(H('Numbers to Know'));
h.push(B(`Confirmed 2027 rose ${usd(y27.net)} to ${usd(y27.now)}: ${usd(y27.signings)} from ${EN.signed.by_year['2027'][0]} signings and ${sgn(y27.edits)} from price edits on signed events (largest Tessa & Max at Le Tesserae, ${sgn(7173.38)}).`.replace(sgn(7173.38),sgn(y27.edit_list.find(x=>x[0].startsWith('Tessa'))[1]))));
h.push(B(`2027 is ${pc.all.cover.toFixed(1)}% of a 2026-sized year against ${pc.all.ly.toFixed(1)}% for 2026 at this date last year, ${pc.all.gap.toFixed(1)} points ahead. Le Tesserae ${pc.lt.cover.toFixed(1)}% against ${pc.lt.ly.toFixed(1)}%; The Astorian ${pc.astorian.cover.toFixed(1)}% against ${pc.astorian.ly.toFixed(1)}%, up from ${pc.astorian.last_week.toFixed(1)}% last week.`));
h.push(B(`2026 (weighted) against full-year 2025: ahead ${usd(cmp.all)}, down ${usd(cmpP.all-cmp.all)} on the week. The Astorian is behind ${usd(-cmp.astorian)}, mostly because PCL Holiday Party (December 12) came down ${usd(-pcl.dv)} when its guest count was cut from 450 to 229. Le Tesserae ahead ${usd(cmp.lt)}, Aperitivo ${usd(cmp.aperitivo)}.`));
h.push(B(`${F.dual.length} clients are quoted at both venues (7 last week), overstating prospect value by ${usd(F.dual_gross)} gross and ${usd(F.dual_wtd)} weighted. New pairs include DMG Events, Jackie Xu and Rachel May.`));
h.push(B(`Closing ratios: nothing moved 3 points. 2027 is ${K.now.close.astorian2027}% at The Astorian and ${K.now.close.lt2027}% at Le Tesserae.`));
h.push(H('Needs Action'));
h.push(B(`New stacked proposal: Charlene & Jeffrey Wedding Reception (The Astorian, signed, 3/13/2027) went from ${usd(CJ.held)} to ${usd(CJ.crm)}, floor ${usd(CJ.fb_held)} to ${usd(CJ.fb_crm)}, same 150 guests. Held at the signed ${usd(CJ.held)}, keeping ${usd(CJ.dv)} out of confirmed 2027.`));
h.push(B(`Still held: Catapult 2027 at ${usd(CT.held)} (Triple Seat ${usd(CT.crm)}, ${usd(CT.dv)} venue kept out, second week) and Becca & Chad's at ${usd(BCh.held)} (Triple Seat ${usd(BCh.crm)}, ${usd(BCh.dv)} kept out, fourth week).`));
h.push(B(`Maddie Miller Wedding (The Astorian, 2/19/2028) moved back from Lost to Prospect at ${usd(mm.gt1)}, floor ${usd(mm.fb0)} to ${usd(mm.fb1)}: possibly a stacked proposal, flagged only.`));
h.push(B(`Glenfarne Gastech Cocktail Party signed at The Astorian; the client's Le Tesserae prospect (${usd(glenLT.gt)}) is still open.`));
h.push(B(`${cancelReal.filter(c=>c.status==='CLOSED').map(c=>short(c.name.replace(/CANCELLED:? ?| CANCELLED/g,''))).join(', ')} are CANCELLED but still Closed at full value, ${usd(sum(cancelClosed,'gt'))} (week ${wk.Payton}). Megan King is CANCELLING but Definite (week ${wk['Megan King']}); Delaina & Nathan is CANCELLING but an open Prospect (week ${wk.Delaina}).`));
h.push(B(`${old.length} events more than a month past their date are still Definite, ${usd(sum(old,'gt'))}. ${F.nofb.length} live proposals over $75,000 have no F&B floor.`));
h.push(B(`Delete TEST - Pulse Fields (new, $35,000 Prospect) and two sample records. At $0: The Chirados Tasting (signed, third week) and ${zeroNew.map(z=>`${z.name} (${z.venue}, ${z.year})`).join(', ')}. Houston MedTech Day 1 and Day 2 still match to the cent.`));
h.push(B(`Premier: ${av500.map(x=>`${short(x.name)} (${x.venue})`).join(' and ')} are signed with an AV line of exactly $500, possibly the buyout fee; the $1,000 of September 18 and October 6 buyout fees is still unrecorded.`));
h.push(H('Bottom Line'));
h.push(P(`${EN.signed.n} contracts signed for ${usd(EN.signed.total)} of venue revenue, ${EN.sent.n} went out for signature, and ${EN.new_prospects.n} new prospects came in worth ${usd(EN.new_prospects.total)}, led by ${short(EN.new_prospects.largest[0])} at ${EN.new_prospects.largest[1]}. Confirmed 2027 is now ${usd(y27.now)} and ${pc.all.gap.toFixed(1)} points ahead of last year's pace.`));
h.push(P(`Against that, PCL Holiday Party came down ${usd(pcl.gt0-pcl.gt1)} six days out when the client cut the guest count from 450 to 229, leaving The Astorian further behind 2025, and a third signed record now carries a stacked proposal.`));
(async()=>{fs.writeFileSync(`${process.env.OUT_DIR}/highlights_${DATE}.docx`,await Packer.toBuffer(doc(h,1440)));console.log('ok')})();
