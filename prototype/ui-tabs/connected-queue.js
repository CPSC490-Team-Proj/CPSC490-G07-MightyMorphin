/* One queue for uploaded PDFs and their persisted review candidates. */
(() => {
  const section = document.getElementById('uploaded-intake'), message = document.getElementById('uploaded-feedback');
  let connected = false, busy = false;
  const make = (tag, value) => {const e=document.createElement(tag);e.textContent=value;return e;};
  async function refresh() {
    try {
      const response=await fetch(connected?'/workflow/queue':'/uploads');if(!response.ok)throw Error();
      const docs=await response.json(), body=document.getElementById('uploaded-rows');body.replaceChildren();
      section.hidden=!connected&&!docs.length;
      for(const d of docs) {
        const row=body.insertRow();
        for(const value of [d.filename,d.document_type==='COC'?'CoC':d.document_type==='TEST_REPORT'?'Test report':'Detection pending',d.vendor||'—', connected?(d.review_status||d.state):`${d.status} / ${d.job_status}`,d.document_id,d.job_id])row.insertCell().textContent=value;
        const action=row.insertCell();
        if(connected&&d.record_id) {
          const link=make('a',d.review_status==='APPROVED'?'View approved record':'Review extracted values');link.href=(d.review_status==='APPROVED'?'material-detail.html?id=':'validation.html?id=')+d.record_id;action.append(link);
        } else if(connected) {
          const select=document.createElement('select');select.setAttribute('aria-label',`Simulation profile for ${d.filename}`);
          for(const [value,label]of [['flagged','Flagged values'],['ready','Ready for review'],['failed','Simulate processing failure']])select.add(new Option(label,value));
          const button=make('button',d.state==='FAILED'?'Retry simulated extraction':'Simulate extraction');button.type='button';button.disabled=busy;
          button.onclick=async()=>{if(busy)return;busy=true;button.disabled=true;try{
            const response=await fetch(`/workflow/uploads/${d.document_id}/process`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({profile:select.value})});
            const data=await response.json();if(!response.ok)throw Error(data.detail||'Processing failed');
            message.textContent='Synthetic candidate saved. Open Review extracted values; it is not approved.';
          }catch(error){message.textContent=error.message;}finally{busy=false;await loadRows();}};
          action.append(select,button);
          if(d.error)action.append(make('small',d.error));
        }else action.textContent='Start connected mode to simulate extraction.';
      }
      document.getElementById('uploaded-title').textContent=connected?'Connected document workflow':'Uploaded documents';
    }catch{section.hidden=false;message.textContent='Cannot load the local upload service. Reconnect to FastAPI and refresh.';}
  }
  async function loadRows(){await refresh();}
  document.getElementById('refresh-uploads').onclick=()=>{if(!busy)refresh();};
  (async()=>{try{const r=await fetch('/demo/mode');if(!r.ok)throw Error();connected=(await r.json()).connected;
    if(connected){const old=document.querySelector('section[aria-labelledby="page-title"]');old.hidden=true;message.textContent='Explicit simulation only: upload → extraction → review → approval. No real OCR is performed.';}
    await refresh();}catch{section.hidden=false;message.textContent='Backend unavailable. Start the local FastAPI demo.';}})();
})();
