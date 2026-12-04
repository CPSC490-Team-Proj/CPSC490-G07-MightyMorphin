/* Browser-only demo adapter. No request to an application server is made.
 * IndexedDB holds PDF Blobs and review state. One read/write transaction per
 * operation serializes updates across tabs. This is a demonstration, not auth.
 */
(() => {
 'use strict';
 const template=window.BrowserDemoTemplate;
 const originalFetch=window.fetch.bind(window), urls=new Map();
 const reply=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json'}});
 const problem=(message,status=422,code='invalid_request',extra={})=>reply({message,detail:message,code,...extra},status);
 const blank=()=>({uploads:[],records:[],nextRecord:1,nextValue:1,events:[]});
 const database=new Promise((resolve,reject)=>{
  const open=indexedDB.open('materials-browser-demo-v1',1);
  open.onupgradeneeded=()=>open.result.createObjectStore('data');
  open.onsuccess=()=>resolve(open.result);
  open.onerror=()=>reject(open.error);
 });
 async function transaction(action){
  const db=await database;
  return new Promise((resolve,reject)=>{
   const tx=db.transaction('data','readwrite'),store=tx.objectStore('data'),read=store.get('state');let response;
   read.onsuccess=()=>{try{const state=read.result||blank();response=action(state);store.put(state,'state');}catch(error){tx.abort();reject(error);}};
   tx.oncomplete=()=>resolve(response);tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error||Error('Browser storage transaction aborted.'));
  });
 }
 const flags=r=>r.fields.filter(v=>v.flag_reason).map(v=>({value_id:v.value_id,property_name:v.property_name,flag_reason:v.flag_reason}));
 function source(s,r){
  const u=s.uploads.find(u=>u.document_id===r.uploadId);
  let url=null;if(u?.pdf){if(!urls.has(u.document_id))urls.set(u.document_id,URL.createObjectURL(u.pdf));url=urls.get(u.document_id);}
  return {document_id:u?.document_id,filename:u?.filename,doc_type:'TEST_REPORT',input_type:'DIGITAL',
   s3_object_key:'Browser storage / '+(u?.document_id||''),checksum:u?.checksum,vendor:null,
   category:'Material test report',copy_check:u?.pdf?'ok':'missing',pdf_url:url,available:!!url,problem:url?'':'PDF missing from browser storage'};
 }
 function recordResponse(s,r){return {record:{record_id:r.record_id,review_status:r.review_status,material_code:r.material_code,
  lot_number:r.lot_number,filename:source(s,r).filename,doc_type:'TEST_REPORT',input_type:'DIGITAL',vendor:null,
  extracted_at:r.extracted_at,approved_by:r.approved_by,approved_at:r.approved_at},fields:r.fields,
  open_flags:flags(r),read_only:r.review_status==='APPROVED',source:source(s,r),
  stored_copy:{s3_object_key:'Browser storage / '+r.uploadId,doc_type:'TEST_REPORT'},report_context:r.context};}
 function summary(s,r){return {record_id:r.record_id,material_code:r.material_code,filename:source(s,r).filename,
  review_status:r.review_status,open_flags:flags(r).length,source_document_id:r.uploadId};}
 function material(s,r){return {record_id:r.record_id,material_code:r.material_code,lot_number:r.lot_number,
  material_name:r.material_code,vendor:null,source:source(s,r),approved_by:r.approved_by,approved_at:r.approved_at,
  approval:{approved_by:r.approved_by,approved_at:r.approved_at,extracted_at:r.extracted_at},
  properties:r.fields.filter(v=>v.value!==null).map(v=>({property_name:v.property_name,value:v.value,unit:v.standard_unit}))};}
 function publicUpload(u){const {pdf,...data}=u;return data;}
 function route(s,path,method,body,prepared,params,headers){
  if(path==='/demo/mode')return reply({connected:true,report_examples:true,browser_only:true});
  if(path==='/demo/state')return reply({fail_next_write:false});
  if(path==='/demo/reset'&&method==='POST'){Object.assign(s,blank());for(const url of urls.values())URL.revokeObjectURL(url);urls.clear();return reply({message:'Browser demo reset'});}
  if(path==='/uploads/config')return reply({max_bytes:25000*1024,max_files:null,document_types:{TEST_REPORT:'Material test report'},user:'Demo reviewer',processing:'Browser-only preset results'});
  if(path==='/workflow/report-template')return reply({name:'Synthetic tensile report',specimens:template});
  if(path==='/uploads'&&method==='POST'){
   const key=headers.get('Idempotency-Key');if(!key)return problem('Upload retry reference is missing.');
   const old=s.uploads.find(u=>u.requestKey===key);
   if(old){if(old.checksum!==prepared.checksum||old.filename!==prepared.filename)return problem('Retry reference already used for a different file.',409);return reply({...publicUpload(old),replayed:true});}
   const id=crypto.randomUUID(),u={document_id:id,job_id:crypto.randomUUID(),filename:prepared.filename,checksum:prepared.checksum,
    pdf:prepared.pdf,requestKey:key,document_type:'TEST_REPORT',vendor:'',state:'QUEUED',status:'PROCESSING',job_status:'QUEUED',created_at:new Date().toISOString(),record_id:null};
   s.uploads.push(u);return reply({...publicUpload(u),replayed:false},201);
  }
  if(path==='/uploads'||path==='/workflow/queue')return reply(s.uploads.map(publicUpload));
  let match=path.match(/^\/workflow\/uploads\/([^/]+)\/process$/);
  if(match&&method==='POST'){
   const u=s.uploads.find(u=>u.document_id===match[1]);if(!u)return problem('Upload not found.',404);
   if(u.record_id)return reply(publicUpload(u));
   if(!u.pdf)return problem('Uploaded PDF is missing.',409);
   template.forEach((preset,index)=>{
    const rid=s.nextRecord++;u.record_id=u.record_id||rid;
    s.records.push({record_id:rid,uploadId:u.document_id,material_code:preset.material_code,lot_number:preset.lot,
     review_status:index===0?'FLAGGED':'PENDING',extracted_at:preset.date+'T00:00:00Z',approved_by:null,approved_at:null,
     context:{...preset,values:undefined,source_pending:false,provenance:'Synthetic preset result; not extracted from the uploaded PDF.'},
     fields:preset.values.map(v=>({value_id:s.nextValue++,property_name:v.name,value:v.value,standard_unit:v.unit,unit_as_printed:v.unit,confidence:0,
      flag_reason:index===0&&['Tensile strength','Uniform elongation'].includes(v.name)?'Check this demo value':null}))});
   });u.state='PROCESSED';u.job_status='DONE';return reply(publicUpload(u));
  }
  if(path==='/records')return reply(s.records.map(r=>summary(s,r)));
  match=path.match(/^\/records\/(\d+)(?:\/(draft|approve|audit|pdf))?$/);
  if(match){
   const r=s.records.find(r=>r.record_id===Number(match[1]));if(!r)return problem('Record not found.',404);
   const action=match[2];
   if(!action)return reply(recordResponse(s,r));
   if(action==='pdf'){const u=s.uploads.find(u=>u.document_id===r.uploadId);return u?.pdf?new Response(u.pdf,{headers:{'Content-Type':'application/pdf'}}):problem('PDF missing.',409);}
   if(action==='audit')return reply(s.events.filter(e=>e.entity_id===r.record_id));
   if(r.review_status==='APPROVED')return problem('Record is already approved.',409,'already_decided');
   if(action==='draft'&&method==='PUT'){
    const errors={},byId=new Map(r.fields.map(v=>[v.value_id,v])),seen=new Set();
    if(body.material_code!==undefined&&(!String(body.material_code).trim()||String(body.material_code).length>40))errors.material_code='Material ID is required, up to 40 characters.';
    if(body.lot_number!==undefined&&String(body.lot_number||'').length>40)errors.lot_number='Lot number is too long.';
    if(!Array.isArray(body.values)||body.values.length>50)return problem('Invalid field values.');
    for(const v of body.values){const field=byId.get(v.value_id),key='value:'+v.value_id;
     if(!field||seen.has(v.value_id)){errors[key]='Unknown or duplicate field.';continue;}seen.add(v.value_id);
     const text=String(v.value??'').trim();
     if(text&&!/^\d{1,10}(\.\d{1,6})?$/.test(text))errors[key]='Enter a plain non-negative number.';
     if(v.unit!==undefined&&v.unit!==field.standard_unit)errors[key]='Unit must be '+field.standard_unit;
     const range={'Tensile strength':[50,3000],'Yield strength':[20,3000],'Elongation':[0,100]}[field.property_name];
     if(text&&range&&(Number(text)<range[0]||Number(text)>range[1]))errors[key]='Value is outside the demo sanity range.';
    }
    if(Object.keys(errors).length)return problem('Fix the highlighted fields; nothing was saved.',422,'check_failed',{errors});
    if(String(body.note||'').length>500)return problem('Note must be at most 500 characters.');
    const wasFlagged=r.review_status==='FLAGGED';let changes=0;
    if(body.material_code!==undefined)r.material_code=String(body.material_code).trim();
    if(body.lot_number!==undefined)r.lot_number=String(body.lot_number||'').trim()||null;
    for(const v of body.values){const f=byId.get(v.value_id),next=String(v.value??'').trim()||null,changed=next!==f.value;
     if(changed||v.confirm){s.events.push({entity_id:r.record_id,field_name:f.property_name,old_value:f.value,new_value:next,note:body.note||null,created_at:new Date().toISOString()});changes++;}
     f.value=next;if(next===null)f.flag_reason='Missing value';else if(changed||v.confirm)f.flag_reason=null;
    }
    if(flags(r).length)r.review_status='FLAGGED';else r.review_status=wasFlagged?'FLAGGED':'PENDING';
    return reply({open_flags:flags(r),events_recorded:changes,review_status:r.review_status});
   }
   if(action==='approve'&&method==='POST'){
    if(!source(s,r).available)return problem('Source PDF is missing.',409,'source_unavailable');
    if(flags(r).length)return problem('Check the required values first.',409,'flags_open',{open_flags:flags(r)});
    r.review_status='APPROVED';r.approved_by='Demo reviewer';r.approved_at=new Date().toISOString();return reply({approved_by:r.approved_by,approved_at:r.approved_at});
   }
  }
  const approved=s.records.filter(r=>r.review_status==='APPROVED');
  if(path==='/materials'){
   const q=(params.get('q')||'').toLowerCase(),vendor=params.get('vendor')||'',type=params.get('source_type')||'';
   return reply(approved.filter(r=>(r.material_code+' '+r.lot_number+' '+source(s,r).filename).toLowerCase().includes(q)&&!vendor&&(!type||/test report/i.test(type))).map(r=>material(s,r)));
  }
  match=path.match(/^\/materials\/(\d+)$/);
  if(match){const r=approved.find(r=>r.record_id===Number(match[1]));return r?reply(material(s,r)):problem('Approved material not found.',404);}
  if(path==='/analysis-records')return reply(approved.map(r=>{
   const properties={};for(const f of r.fields){const key={'Tensile strength':'strength','Uniform elongation':'elongation'}[f.property_name];if(key&&f.value!==null)properties[key]={value:Number(f.value),raw:f.value,unit:f.standard_unit};}
   return {id:String(r.record_id),name:r.material_code+' / '+(r.lot_number||'no lot'),date:r.extracted_at.slice(0,10),status:'Approved',properties};
  }));
  return problem('This operation is not available in the browser demo.',404);
 }
 window.fetch=async(input,options={})=>{
  const raw=typeof input==='string'?input:input.url||String(input),url=new URL(raw,location.href),path=url.protocol==='file:'?url.pathname.replace(/^\/[a-z]:/i,''):url.pathname;
  if(!/^\/(demo|uploads|records|materials|analysis-records|workflow)(\/|$)/.test(path))return originalFetch(input,options);
  try{
   const method=(options.method||'GET').toUpperCase(),headers=new Headers(options.headers||{});let body={},prepared;
   if(path==='/uploads'&&method==='POST'){
    const file=options.body?.get('file');
    if(!(file instanceof Blob)||!file.size||!String(file.name).toLowerCase().endsWith('.pdf'))return problem('Choose a non-empty PDF up to 25,000 KB (25,600,000 bytes).');
    if(file.size>25000*1024)return problem('PDF exceeds 25,000 KB (25,600,000 bytes).',413);
    const bytes=await file.arrayBuffer(),signature=new TextDecoder().decode(bytes.slice(0,5));
    if(signature!=='%PDF-')return problem('This file does not have a PDF header.');
    const digest=await crypto.subtle.digest('SHA-256',bytes);
    prepared={filename:file.name,pdf:new Blob([bytes],{type:'application/pdf'}),checksum:'sha256:'+Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,'0')).join('')};
   }else if(options.body)body=JSON.parse(options.body);
   return await transaction(s=>route(s,path,method,body,prepared,url.searchParams,headers));
  }catch(error){return problem('Browser storage is unavailable or full. Allow site storage and try again.',503,'storage_unavailable');}
 };
 document.addEventListener('DOMContentLoaded',()=>{
  const nav=document.querySelector('[data-app-navigation]');
  const reset=document.createElement('button');reset.type='button';reset.textContent='Reset browser demo';reset.style.cssText='margin:10px 0;padding:8px 12px;color:#800020;background:white;border:1px solid #800020;cursor:pointer';
  reset.onclick=async()=>{if(!confirm('Clear this browser demo’s uploaded PDFs and review changes?'))return;const r=await fetch('/demo/reset',{method:'POST'});if(r.ok)location.href='upload.html';else alert('Reset failed. Try clearing this site’s browser storage.');};
  nav?.after(reset);
 });
})();
