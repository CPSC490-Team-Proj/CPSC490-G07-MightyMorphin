'use strict';
const tableBody=document.querySelector('.table-body'), selectAll=document.getElementById('select-all'), compareBtn=document.getElementById('compare-btn'), selectedCount=document.getElementById('selected-count'), materialsForm=document.getElementById('materials-form');
let requestNumber=0;
function getSelectedMaterialIds(){return [...tableBody.querySelectorAll('.row-checkbox:checked')].map(c=>c.value);}
function updateSelection(){const selected=getSelectedMaterialIds(), boxes=[...tableBody.querySelectorAll('.row-checkbox')];selectedCount.textContent=`${selected.length} materials selected`;compareBtn.textContent=`Compare Selected (${selected.length})`;compareBtn.disabled=selected.length<2;selectAll.checked=boxes.length>0&&selected.length===boxes.length;selectAll.indeterminate=selected.length>0&&selected.length<boxes.length;}
async function loadMaterials(){
 const request=++requestNumber;tableBody.replaceChildren();updateSelection();document.getElementById('materials-feedback').textContent='Loading approved records…';
 const values=Object.fromEntries(new FormData(materialsForm)),params=new URLSearchParams({q:values.material_lot||'',vendor:values.vendor||'',source_type:values.source_type||''});
 try{const response=await fetch('/materials?'+params);if(!response.ok)throw Error();const records=await response.json();if(request!==requestNumber)return;
  for(const m of records){const row=tableBody.insertRow(),box=document.createElement('input');box.type='checkbox';box.className='row-checkbox';box.value=m.record_id;box.setAttribute('aria-label',`Select ${m.material_code}`);box.onchange=updateSelection;row.insertCell().append(box);
   for(const v of [`${m.material_code} / ${m.lot_number||'no lot'}`,m.source.vendor||'Not recorded',m.source.doc_type==='COC'?'Certificate of Conformance':'Material test report'])row.insertCell().textContent=v;
   const link=document.createElement('a');link.textContent='View';link.className='view-btn';link.href='material-detail.html?id='+m.record_id;row.insertCell().append(link);
  }
  document.getElementById('materials-feedback').textContent=records.length?`${records.length} approved record(s). Pending and flagged candidates are excluded.`:'No approved records match. Approve a candidate or change the filters.';updateSelection();
 }catch{if(request!==requestNumber)return;tableBody.replaceChildren();updateSelection();document.getElementById('materials-feedback').textContent='Approved records could not be loaded. Reconnect to the backend and try again.';}
}
selectAll.onchange=()=>{tableBody.querySelectorAll('.row-checkbox').forEach(c=>c.checked=selectAll.checked);updateSelection();};
compareBtn.onclick=()=>{location.href='analysis.html?ids='+encodeURIComponent(getSelectedMaterialIds().join(','));};
materialsForm.onsubmit=e=>{e.preventDefault();loadMaterials();};materialsForm.onreset=()=>setTimeout(loadMaterials,0);
document.getElementById('refresh-materials').onclick=loadMaterials;
loadMaterials();
