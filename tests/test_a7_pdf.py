"""A7 PDF coverage: photo, no-photo, and temporary-ID animals."""
import base64
from pathlib import Path
import os
os.environ.setdefault("APP_SECRET", "test-only-secret-not-for-deployment")
from fastapi.testclient import TestClient
from app.main import app
from app import db

def test_pdf_with_photo_without_photo_and_temporary_id(tmp_path):
    # Run app startup and seed the isolated demo database.
    with TestClient(app) as client:
        farmer=client.post('/login',json={'username':'u-f01','password':'demo123'}).json()['access_token']
        headers={'Authorization':'Bearer '+farmer}
        # Add a tiny valid PNG to an animal event so the PDF thumbnail path is exercised.
        png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/l1sAAAAASUVORK5CYII=')
        photo=tmp_path/'tiny.png'; photo.write_bytes(png)
        db.add_event('TAG001',None,'photo','Simulated test photo',str(photo))
        for animal_id in ('TAG001','TAG002'):
            response=client.get(f'/animals/{animal_id}/claim-pdf',headers=headers)
            assert response.status_code==200
            assert response.content.startswith(b'%PDF')
            assert b'%PDF' in response.content[:20]
        union_token=client.post('/login',json={'username':'u-union','password':'demo123'}).json()['access_token']
        union_headers={'Authorization':'Bearer '+union_token}
        temp_pdf=client.get('/animals/TMP-0008/claim-pdf',headers=union_headers)
        assert temp_pdf.status_code==200 and temp_pdf.content.startswith(b'%PDF')
        history=client.get('/animals/TMP-0008/history',headers=union_headers)
        assert history.status_code==200
        assert history.json()['animal']['id_type']=='temporary'
