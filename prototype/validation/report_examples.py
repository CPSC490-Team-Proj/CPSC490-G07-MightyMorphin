"""Preset report results applied to uploaded PDFs in the local mock only."""
import json
import os
from pathlib import Path
from .fixtures import DEMO_REVIEWER_ID, PROPERTY_TYPES


def template():
    folder=Path(os.environ.get('REPORT_EXAMPLES_DIR') or Path(__file__).resolve().parent.parent/'.report-examples')
    return json.loads((folder/'records.json').read_text())['records']


def load(store, documents):
    store.create_schema()
    role=store.execute("INSERT INTO ROLE(name) VALUES ('R_AND_D')")
    store.execute('INSERT INTO APP_USER(user_id,role_id,email,display_name) VALUES (?,?,?,?)', (DEMO_REVIEWER_ID,role,'demo.reviewer@example.com','Demo Reviewer'))
    for name,unit in dict(PROPERTY_TYPES+[(v['name'],v['unit']) for r in template() for v in r['values']]).items():
        store.execute('INSERT INTO PROPERTY_TYPE(name,standard_unit) VALUES (?,?)',(name,unit))
    store.execute('CREATE TABLE REPORT_CONTEXT(record_id INTEGER PRIMARY KEY REFERENCES MATERIAL_RECORD(record_id), context TEXT NOT NULL)')


def context(store, record_id):
    rows=store._query('SELECT context FROM REPORT_CONTEXT WHERE record_id=?',(record_id,))
    return json.loads(rows[0]['context']) if rows else None


def ingest(store,upload,object_key):
    """One immutable uploaded source and all specimen results commit together."""
    records=template()
    with store._lock:
        db=store._conn
        try:
            db.execute('BEGIN IMMEDIATE')
            old=db.execute('SELECT record_id FROM MOCK_JOB WHERE upload_id=?',(upload['document_id'],)).fetchone()
            if old and old['record_id']:
                db.execute('COMMIT');return old['record_id']
            source_id=db.execute("""INSERT INTO SOURCE_DOCUMENT(vendor_id,uploaded_by,filename,doc_type,input_type,s3_object_key,checksum,status,uploaded_at)
                VALUES(NULL,?,?, 'TEST_REPORT','DIGITAL',?,?,'DONE',?)""",(DEMO_REVIEWER_ID,upload['filename'],object_key,upload['checksum'],upload['created_at'])).lastrowid
            first=None
            for index,record in enumerate(records):
                material_id=store._material_id(db,record['material_code'])
                lot_id=store._lot_id(db,material_id,None,record['lot'])
                rid=db.execute("INSERT INTO MATERIAL_RECORD(document_id,material_id,lot_id,review_status,extracted_at) VALUES(?,?,?,?,?)",(source_id,material_id,lot_id,'FLAGGED' if index==0 else 'PENDING',record['date']+'T00:00:00Z')).lastrowid
                first=first or rid
                for v in record['values']:
                    prop=db.execute('SELECT property_type_id FROM PROPERTY_TYPE WHERE name=?',(v['name'],)).fetchone()[0]
                    db.execute('INSERT INTO PROPERTY_VALUE(record_id,property_type_id,value,unit_as_printed,confidence,flag_reason) VALUES(?,?,?,?,0,?)',(rid,prop,v['value'],v['unit'],'Check this demo value' if index==0 and v['name'] in ('Tensile strength','Uniform elongation') else None))
                ctx={k:v for k,v in record.items() if k not in ('values','source_pages')}
                ctx.update(source_pending=False,upload_id=upload['document_id'],provenance='Synthetic demonstration data; not extracted from the uploaded PDF.')
                db.execute('INSERT INTO REPORT_CONTEXT(record_id,context) VALUES(?,?)',(rid,json.dumps(ctx)))
            db.execute("INSERT INTO MOCK_JOB(upload_id,state,record_id,attempts) VALUES(?,'PROCESSED',?,1) ON CONFLICT(upload_id) DO UPDATE SET state='PROCESSED',record_id=excluded.record_id,error=NULL",(upload['document_id'],first))
            store._audit(db,DEMO_REVIEWER_ID,'MOCK_REPORT_RESULT','SOURCE_DOCUMENT',source_id,note='Synthetic specimen values applied to uploaded PDF; not OCR.')
            store._maybe_fail();db.execute('COMMIT');return first
        except BaseException:
            store._rollback();raise
