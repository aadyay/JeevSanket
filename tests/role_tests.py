"""A3 access-control regression tests."""
import os
os.environ.setdefault("APP_SECRET", "test-only-secret-not-for-deployment")
from fastapi.testclient import TestClient
from app.main import app
import pytest
@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client
def token(client, username):
    r=client.post('/login',json={'username':username,'password':'demo123'}); assert r.status_code==200; return r.json()['access_token']
def test_no_token_is_401(client): assert client.get('/me').status_code==401
def test_wrong_password_is_401(client): assert client.post('/login',json={'username':'u-f01','password':'wrong'}).status_code==401
def test_farmer_cannot_open_union_cases(client):
    h={'Authorization':'Bearer '+token(client,'u-f01')}; assert client.get('/union/cases',headers=h).status_code==403
def test_paravet_cannot_read_other_area_case(client):
    h={'Authorization':'Bearer '+token(client,'u-p01')}; assert client.get('/cases/C-004',headers=h).status_code==403
