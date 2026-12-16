from fastapi.testclient import TestClient
from connectors.push_api import app
client = TestClient(app)

def test_rejects_empty_product():
   r = client.post("/orders", json={"product": "", "quantity": 1, "price": 10})
   assert r.status_code == 422

def test_rejects_negative_quantity():
   r = client.post("/orders", json={"product": "Milk", "quantity": -1, "price": 10})
   assert r.status_code == 422

def test_rejects_zero_price():
   r = client.post("/orders", json={"product": "Milk", "quantity": 1, "price": 0})
   assert r.status_code == 422
