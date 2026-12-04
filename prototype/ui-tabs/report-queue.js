'use strict';
const get=id=>document.getElementById(id);
function link(cell,label,href){const a=document.createElement('a');a.textContent=label;a.href=href;cell.append(a);}
async function refreshQueue(){
 get('queue-message').textContent='Loading reports…';
 try{
  const response=await fetch('/records',{cache:'no-store'});if(!response.ok)throw Error('Cannot load reports.');
  const records=await response.json();get('report-rows').replaceChildren();const groups=new Map();
  for(const r of records){const key=r.source_document_id; if(!groups.has(key))groups.set(key,[]);groups.get(key).push(r);}
  if(!groups.size){
   const response=await fetch('/workflow/report-template');if(!response.ok)throw Error('Cannot load mock result.');const result=await response.json();
   const row=get('report-rows').insertRow();for(const value of [result.name,result.specimens.length,'Mock result ready',result.specimens.reduce((n,s)=>n+s.values.length,0)])row.insertCell().textContent=value;
   const details=document.createElement('details'),summary=document.createElement('summary');summary.textContent='View saved result';details.append(summary);
   for(const s of result.specimens){const p=document.createElement('p');p.textContent=`${s.material_code}: ${s.values.map(v=>`${v.name} ${v.value} ${v.unit}`).join(' · ')}`;details.append(p);}row.insertCell().append(details);
  }
  for(const group of groups.values()){
   const row=get('report-rows').insertRow();for(const value of [group[0].filename,group.length,group.every(r=>r.review_status==='APPROVED')?'Approved':'Ready for review',group.reduce((n,r)=>n+r.open_flags,0)])row.insertCell().textContent=value;
   const details=document.createElement('details'),summary=document.createElement('summary');summary.textContent='Review specimens';details.append(summary);
   for(const r of group){const p=document.createElement('p');link(p,`${r.material_code} · ${r.review_status}`,r.review_status==='APPROVED'?`material-detail.html?id=${r.record_id}`:`validation.html?id=${r.record_id}`);details.append(p);}row.insertCell().append(details);
  }
  const uploadsResponse=await fetch('/workflow/queue',{cache:'no-store'});if(!uploadsResponse.ok)throw Error('Cannot load uploads.');
  const uploads=(await uploadsResponse.json()).filter(d=>!d.record_id);get('uploads-panel').hidden=!uploads.length;get('upload-rows').replaceChildren();
  for(const d of uploads){const row=get('upload-rows').insertRow();for(const value of [d.filename,'Test report (mock result)','Not identified',d.state,d.error||'Processing'])row.insertCell().textContent=value;}
  get('queue-message').textContent=groups.size?`${groups.size} report${groups.size===1?'':'s'} · ${records.length} specimen results.`:'One saved mock result will be used for the PDF you upload.';
 }catch(error){get('queue-message').textContent=error.message+' Start the connected mockup and refresh.';}
}
get('refresh-queue').onclick=refreshQueue;refreshQueue();
