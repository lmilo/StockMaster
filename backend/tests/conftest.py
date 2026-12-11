import os
import sys
import tempfile
from pathlib import Path

# La BD y la clave se fijan antes de importar la app
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["SECRET_KEY"] = "test-secret"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

from database import Base, engine
from main import app


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def make_client(email="a@test.co", password="clave-segura-1"):
    c = TestClient(app)
    c.post("/api/auth/register", json={"store_name": "Tienda", "email": email, "password": password})
    r = c.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200
    return c


@pytest.fixture
def client():
    return make_client()


@pytest.fixture
def product(client):
    r = client.post("/api/inventory/", json={
        "barcode": "7700000000017", "name": "Producto prueba",
        "cost_price": 1000, "sale_price": 1500, "stock": 10, "category": "Abarrotes",
    })
    assert r.status_code == 200
    return r.json()
