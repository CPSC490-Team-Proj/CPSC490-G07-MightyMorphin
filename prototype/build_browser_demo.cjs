/* Build: node prototype/build_browser_demo.cjs [prototype-source] [output-folder] */
const fs=require('node:fs'),path=require('node:path');
const source=path.resolve(process.argv[2]||__dirname),out=path.resolve(process.argv[3]||path.join(source,'browser-demo'));
if(out===source||source.startsWith(out+path.sep))throw Error('Output must not contain the prototype source.');
fs.mkdirSync(path.join(out,'ui-tabs','shared'),{recursive:true});
const pages=['upload','review-queue','validation','search-view','material-detail','analysis'];
for(const name of pages){
 let html=fs.readFileSync(path.join(source,'ui-tabs',name+'.html'),'utf8');
 html=html.replace('<head>','<head>\n<script src="../demo-data.js"></script>\n<script src="../browser-api.js"></script>');
 html=html.replace('report examples are manually transcribed and sign-in is simulated','values are invented and sign-in is simulated');
 html=html.replace('<label><input type="checkbox" id="fail"> Simulate service failure</label>','<label hidden><input type="checkbox" id="fail"> Simulate service failure</label>');
 html=html.replace(/PDFs and review edits are stored locally\. AWS, Snowflake, OCR and company sign-in are not connected\./g,'PDFs and review edits stay in this browser. No Python, backend, OCR or sign-in is required.');
 html=html.replace(/Local upload service ready\. Originals and job references are stored locally\./g,'Browser storage is ready. PDFs stay in this browser.');
 fs.writeFileSync(path.join(out,'ui-tabs',name+'.html'),html);
}
const assets=['upload.js','upload.css','report-queue.js','validation.js','materials.js','material-detail.js','analysis.js','shared/navigation.js','shared/theme.css'];
for(const name of assets){
 let text=fs.readFileSync(path.join(source,'ui-tabs',name),'utf8');
 text=text.replace('Local upload service ready. Originals and job references are stored locally.','Browser storage ready. PDFs and review changes stay in this browser.');
 text=text.replaceAll('Reconnect to the backend','Reload the page').replaceAll('The backend is not reachable.','Browser storage is unavailable.');
 text=text.replace('S3 object key','Browser storage key');
 fs.writeFileSync(path.join(out,'ui-tabs',name),text);
}
for(const name of ['browser-api.js','demo-data.js'])fs.copyFileSync(path.join(source,'browser-only',name),path.join(out,name));
fs.copyFileSync(path.join(source,'logo.jpeg'),path.join(out,'logo.jpeg'));
fs.writeFileSync(path.join(out,'index.html'),'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=ui-tabs/upload.html"><title>Materials browser demo</title></head><body><a href="ui-tabs/upload.html">Open Materials browser demo</a></body></html>');
fs.writeFileSync(path.join(out,'README.txt'),`MATERIALS BROWSER DEMO\n\nExtract the entire folder. Open index.html in Edge or Chrome. No Python or installation is required. If your VM blocks local-file browser storage, host this folder on an approved static web host and open its HTTPS URL.\n\nUpload one or more PDFs (up to 25,000 KB / 25,600,000 bytes each; no application batch-count cap), open Review Queue, expand the report, check two values on the first specimen, and click Approve. Other specimens need no corrections. Approve another specimen to compare them in Materials / Analysis. Correction notes are optional.\n\nPDFs and edits are stored in this browser profile only. No files are sent to a backend. Uploaded PDFs receive invented preset values, not OCR extraction. This is a presentation demo without accounts or shared storage. Changing browser, URL, profile or clearing site data starts a separate demo. Reset browser demo removes this demo's local records and PDFs.\n\nNo source screenshots, real report values, credentials or database files are included.\n`);
console.log('Browser-only demo built: '+out);
