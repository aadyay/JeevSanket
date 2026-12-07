"""Compact golden-path smoke test against the in-process FastAPI app."""
import os
os.environ.setdefault("APP_SECRET", "test-only-secret-not-for-deployment")
from fastapi.testclient import TestClient
from app.main import app
import pytest
from io import BytesIO
from PIL import Image
@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client
def login(client, username):
    r=client.post('/login',json={'username':username,'password':'demo123'}); assert r.status_code==200, r.text
    return {'Authorization':'Bearer '+r.json()['access_token']}
def test_golden_path_core(client):
    farmer=login(client,'u-f01'); paravet=login(client,'u-p01'); union=login(client,'u-union')
    r=client.post('/intake',headers=farmer,json={'text':'cow not eating since yesterday, milk is low','animal_id':'TAG001','language':'en'}); assert r.status_code==200,r.text
    case_id=r.json()['case_id']; assert r.json()['confirmed'] is False
    r=client.post(f'/cases/{case_id}/confirm',headers=farmer,json={'symptoms':['not_eating','milk_drop_or_blood'],'modifiers':[]}); assert r.status_code==200,r.text
    assert r.json()['level']=='amber'

    # Verify authenticated case photo upload and retrieval.
    image_buffer = BytesIO()
    Image.new('RGB', (20, 20), color='green').save(
        image_buffer, format='JPEG'
    )
    photo_bytes = image_buffer.getvalue()
    upload = client.post(
        f'/cases/{case_id}/photo',
        headers=paravet,
        files={'file': ('test.jpg', photo_bytes, 'image/jpeg')}
    )
    assert upload.status_code == 200, upload.text

    retrieved_photo = client.get(
        f'/cases/{case_id}/photo',
        headers=paravet
    )
    assert retrieved_photo.status_code == 200, retrieved_photo.text
    assert retrieved_photo.content == photo_bytes
    assert retrieved_photo.headers['content-type'].startswith('image/jpeg')

    unauthenticated_photo = client.get(f'/cases/{case_id}/photo')
    assert unauthenticated_photo.status_code == 401

    assert client.post(f'/cases/{case_id}/acknowledge',headers=paravet).status_code==200
    visit = client.post(f'/cases/{case_id}/visit-done',headers=paravet)
    assert visit.status_code == 200, visit.text

    # Verify that the farmer receives the visit confirmation notification.
    notifications = client.get('/notifications',headers=farmer)
    assert notifications.status_code == 200, notifications.text

    visit_notification = next(
        (
            n for n in notifications.json()['items']
            if n.get('case_id') == case_id
            and 'visit' in n.get('message', '').lower()
            and n.get('status') != 'acknowledged'
        ),
        None
    )
    assert visit_notification is not None, notifications.json()
    assert visit_notification['notification_id']

    confirmation = client.post(
        f'/cases/{case_id}/family-confirm',
        headers=farmer,
        json={'visited': True}
    )
    assert confirmation.status_code == 200, confirmation.text

    acknowledged = client.post(
        f"/notifications/{visit_notification['notification_id']}/ack",
        headers=farmer
    )
    assert acknowledged.status_code == 200, acknowledged.text
    # Step 8: union approves the simulated payout.
    payouts=client.get('/union/payouts',headers=union); assert payouts.status_code==200
    pending=next(p for p in payouts.json()['items'] if p['case_id']==case_id)
    assert client.post(f"/union/payouts/{pending['payout_id']}/approve",headers=union).status_code==200
    # Step 9: one-day fast-forward and farmer reminder check.
    assert client.post('/demo/fastforward',headers=union,json={'days':1}).status_code==200
    assert client.get('/me/reminders',headers=farmer).status_code==200
    # Step 10: seed the clearly labelled simulated outbreak.
    assert client.post('/demo/seed-outbreak',headers=union).status_code==200
    # Step 11: open the animal record and download the claim-ready health record.
    assert client.get('/animals/TAG001/history',headers=farmer).status_code==200
    pdf=client.get('/animals/TAG001/claim-pdf',headers=farmer); assert pdf.status_code==200 and pdf.headers['content-type']=='application/pdf'
