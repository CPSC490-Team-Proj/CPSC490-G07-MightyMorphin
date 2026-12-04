from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from validation.app import create_app, DataDirNotSafe
from validation.fixtures import make_pdf


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / 'connected', connected=True)) as client:
        yield client


def upload(client, filename='connected.pdf'):
    data=make_pdf('Connected synthetic demo', ['Tensile strength: 850 MPa', 'Elongation: 18 %'], ['Not sponsor data'])
    r=client.post('/uploads', files={'file':(filename,data,'application/pdf')},
                  data={'document_type':'COC','vendor':'Connected Demo Vendor'},headers={'Idempotency-Key':str(uuid4())})
    assert r.status_code==201, r.text
    return r.json(), data


def process(client, document, profile='flagged'):
    return client.post(f"/workflow/uploads/{document['document_id']}/process",json={'profile':profile})


def approve(client, record_id):
    record=client.get(f'/records/{record_id}').json()
    values=[{'value_id':p['value_id'],'value':'18' if p['property_name']=='Elongation' else p['value'],'confirm':True} for p in record['fields']]
    draft=client.put(f'/records/{record_id}/draft',json={'values':values,'note':'Checked synthetic example values'})
    assert draft.status_code==200, draft.text
    assert not draft.json()['open_flags']
    response=client.post(f'/records/{record_id}/approve',json={})
    assert response.status_code==200, response.text


def test_complete_workflow_uses_same_record_and_original_pdf(client):
    before=client.get('/materials').json()
    document,pdf=upload(client)
    assert client.get('/workflow/queue').json()[0]['state']=='QUEUED'
    assert client.get('/materials').json()==before
    processed=process(client,document);assert processed.status_code==200, processed.text
    record_id=processed.json()['record_id']
    assert processed.json()['review_status']=='FLAGGED'
    assert client.get(f'/records/{record_id}/pdf').content==pdf
    assert client.get(f'/materials/{record_id}').status_code==404
    assert str(record_id) not in {r['id'] for r in client.get('/analysis-records').json()}
    assert client.post(f'/records/{record_id}/approve',json={}).status_code==409
    approve(client,record_id)
    queue=client.get('/workflow/queue').json()[0]
    assert queue['document_id']==document['document_id'] and queue['review_status']=='APPROVED'
    materials=client.get('/materials',params={'q':'DEMO-','vendor':'connected demo','source_type':'Certificate of Conformance'}).json()
    assert record_id in {r['record_id'] for r in materials}
    assert client.get('/materials',params={'q':'NOT-A-MATERIAL'}).json()==[]
    detail=client.get(f'/materials/{record_id}').json()
    assert detail['source']['checksum']==document['checksum']
    assert client.get(detail['source']['pdf_url']).content==pdf
    analysis=next(r for r in client.get('/analysis-records').json() if r['id']==str(record_id))
    assert analysis['properties']['strength']=={'value':850.0,'raw':'850','unit':'MPa'}
    assert analysis['properties']['elongation']['value']==18


def test_processing_failure_then_retry_does_not_create_partial_candidate(client):
    document,_=upload(client)
    before=client.get('/records').json()
    assert process(client,document,'failed').status_code==503
    assert client.get('/records').json()==before
    assert client.get('/workflow/queue').json()[0]['state']=='FAILED'
    response=process(client,document,'ready')
    assert response.status_code==200 and response.json()['review_status']=='PENDING'
    assert len(client.get('/records').json())==len(before)+1


def test_failed_candidate_write_rolls_back_and_retry_succeeds(client):
    document,_=upload(client);before=client.get('/records').json()
    client.post('/demo/fail-next-write',json={})
    assert process(client,document).status_code==503
    assert client.get('/records').json()==before
    assert process(client,document).status_code==200
    assert len(client.get('/records').json())==len(before)+1


def test_repeated_or_concurrent_processing_is_idempotent_and_preserves_approval(client):
    document,_=upload(client)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda _:process(client,document).json(),range(2)))
    assert results[0]['record_id']==results[1]['record_id']
    record_id=results[0]['record_id'];approve(client,record_id)
    again=process(client,document,'failed')
    assert again.status_code==200 and again.json()['review_status']=='APPROVED'


def test_tampered_upload_never_creates_candidate(client):
    document,_=upload(client)
    (client.app.state.uploads.objects/document['object_key']).write_bytes(b'changed')
    before=client.get('/records').json()
    assert process(client,document).status_code==503
    assert client.get('/records').json()==before


def test_connected_corrections_approvals_and_source_survive_restart(tmp_path):
    folder=tmp_path/'persistent'
    with TestClient(create_app(folder,connected=True)) as client:
        document,pdf=upload(client);record_id=process(client,document).json()['record_id'];approve(client,record_id)
        assert client.post('/demo/reset',json={}).status_code==409
    with TestClient(create_app(folder,connected=True)) as client:
        assert client.get('/workflow/queue').json()[0]['record_id']==record_id
        assert client.get('/workflow/queue').json()[0]['review_status']=='APPROVED'
        assert client.get(f'/records/{record_id}/pdf').content==pdf
        assert record_id in {r['record_id'] for r in client.get('/materials').json()}
    with pytest.raises(DataDirNotSafe):
        create_app(folder,connected=False)


def test_profile_and_request_validation(client):
    document,_=upload(client)
    assert process(client,document,'approved').status_code==422
    assert client.post('/workflow/uploads/not-found/process',json={'profile':'ready'}).status_code==404
    assert client.post(f"/workflow/uploads/{document['document_id']}/process",content='profile=ready',headers={'Content-Type':'application/x-www-form-urlencoded'}).status_code==415


def test_missing_persistent_database_never_resets_remaining_source_files(tmp_path):
    folder=tmp_path/'missing-db';folder.mkdir()
    (folder/'.connected-workflow').write_text('connected demo')
    (folder/'.page3-prototype-data').write_text('prototype marker')
    source=folder/'s3';source.mkdir();pdf=source/'kept.pdf';pdf.write_bytes(b'preserve me')
    with pytest.raises(DataDirNotSafe):
        create_app(folder,connected=True)
    assert pdf.read_bytes()==b'preserve me'


def test_pdf_only_upload_detects_metadata_and_keeps_vendor_through_approval(client):
    pdf = make_pdf('Certificate of Conformance', ['Vendor: Automatic Demo Supplier', 'Tensile strength: 850 MPa'], [])
    response = client.post('/uploads', files={'file': ('auto.pdf', pdf, 'application/pdf')}, headers={'Idempotency-Key': str(uuid4())})
    assert response.status_code == 201, response.text
    document = response.json()
    assert document['document_type'] == 'COC'
    assert document['vendor'] == 'Automatic Demo Supplier'
    record_id = process(client, document, 'ready').json()['record_id']
    approve(client, record_id)
    assert record_id in {r['record_id'] for r in client.get('/materials', params={'vendor': 'Automatic Demo Supplier'}).json()}


def test_unknown_pdf_metadata_is_not_invented_or_misclassified(client):
    pdf = make_pdf('Unidentified document', ['No identifying metadata'], [])
    response = client.post('/uploads', files={'file': ('certificate.pdf', pdf, 'application/pdf')}, headers={'Idempotency-Key': str(uuid4())})
    assert response.status_code == 201
    document = response.json()
    assert document['document_type'] == 'AUTO' and document['vendor'] == ''
    before = client.get('/records').json()
    assert process(client, document).status_code == 503
    assert client.get('/records').json() == before
