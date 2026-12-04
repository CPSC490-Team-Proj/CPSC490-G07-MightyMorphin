import json
from uuid import uuid4
from fastapi.testclient import TestClient
from validation.app import create_app
from validation.fixtures import make_pdf


def test_any_uploaded_pdf_gets_preset_results_with_its_own_source(tmp_path, monkeypatch):
    assets=tmp_path/'assets';assets.mkdir()
    (assets/'records.json').write_text(json.dumps({'records':[{
        'material_code':'Synthetic-TEST','lot':'TEST-LOT','date':'2038-04-12','specimen':1,
        'condition':'Test condition','method':'Test method','temperature':'37.0 C','note':'Preset test result',
        'values':[{'name':'Tensile strength','unit':'MPa','value':'1287'},
                  {'name':'Uniform elongation','unit':'%','value':'23.7'},
                  {'name':'Residual elongation','unit':'%','value':'0.17'},
                  {'name':'Area','unit':'mm^2','value':'0.73600'}]}]}))
    monkeypatch.setenv('REPORT_EXAMPLES_DIR',str(assets));folder=tmp_path/'data'
    with TestClient(create_app(folder,connected=True,report_examples=True)) as client:
        assert client.get('/records').json()==[]
        assert len(client.get('/workflow/report-template').json()['specimens'])==1
        ids=[]
        for name in ('first.pdf','second.pdf'):
            pdf=make_pdf(name,['Arbitrary PDF content; not the preset values'],[])
            upload=client.post('/uploads',files={'file':(name,pdf,'application/pdf')},headers={'Idempotency-Key':str(uuid4())}).json()
            endpoint=f"/workflow/uploads/{upload['document_id']}/process"
            response=client.post(endpoint,json={'profile':'ready'});assert response.status_code==200,response.text
            rid=response.json()['record_id'];ids.append(rid)
            assert client.post(endpoint,json={'profile':'ready'}).json()['record_id']==rid
            record=client.get(f'/records/{rid}').json()
            assert record['source']['available']
            assert not record['report_context']['source_pending']
            assert 'not extracted' in record['report_context']['provenance']
            assert record['record']['filename']==name
            assert client.get(f'/records/{rid}/pdf').content==pdf
            values={v['property_name']:v['value'] for v in record['fields']}
            assert values['Area']=='0.73600'
            assert values['Uniform elongation']=='23.7' and values['Residual elongation']=='0.17'
        records=client.get('/records').json()
        assert len(records)==2 and len({r['source_document_id'] for r in records})==2
        first=client.get(f'/records/{ids[0]}').json()
        assert client.put(f'/records/{ids[0]}/draft',json={'values':[{'value_id':v['value_id'],'value':v['value'],'confirm':True} for v in first['fields']]}).status_code==200
        assert client.post(f'/records/{ids[0]}/approve',json={}).status_code==200
        assert client.get(f'/records/{ids[1]}').json()['record']['review_status']=='FLAGGED'
        assert client.get('/analysis-records').json()[0]['properties']['elongation']['raw']=='23.7'
    with TestClient(create_app(folder,connected=True,report_examples=True)) as client:
        assert len(client.get('/records').json())==2
        assert client.get(f'/records/{ids[0]}').json()['record']['review_status']=='APPROVED'
