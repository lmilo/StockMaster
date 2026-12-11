from concurrent.futures import ThreadPoolExecutor

from conftest import make_client


def sell(c, pid, qty):
    return c.post("/api/sales/", json={"items": [{"product_id": pid, "quantity": qty}], "payment_method": "Efectivo"})


def stock_of(c, pid):
    return next(p["stock"] for p in c.get("/api/inventory/").json() if p["id"] == pid)


def test_requires_auth():
    from fastapi.testclient import TestClient
    from main import app
    assert TestClient(app).get("/api/inventory/").status_code == 401


def test_login_wrong_password():
    c = make_client()
    r = c.post("/api/auth/login", json={"email": "a@test.co", "password": "otra"})
    assert r.status_code == 401


def test_product_crud(client, product):
    pid = product["id"]
    assert client.put(f"/api/inventory/{pid}", json={"name": "Nuevo"}).json()["name"] == "Nuevo"
    assert client.delete(f"/api/inventory/{pid}").status_code == 200
    assert client.get("/api/inventory/").json() == []


def test_negative_stock_rejected(client, product):
    assert client.put(f"/api/inventory/{product['id']}", json={"stock": -1}).status_code == 422
    r = client.post("/api/inventory/", json={
        "barcode": "1", "name": "x", "cost_price": 1, "sale_price": 1, "stock": -5, "category": "c"})
    assert r.status_code == 422


def test_sale_decrements_stock_and_totals(client, product):
    r = sell(client, product["id"], 3)
    assert r.status_code == 200 and r.json()["total"] == 4500
    assert stock_of(client, product["id"]) == 7


def test_sale_over_stock_fails_and_changes_nothing(client, product):
    assert sell(client, product["id"], 11).status_code == 400
    assert stock_of(client, product["id"]) == 10
    assert client.get("/api/sales/history").json() == []


def test_sale_rejects_zero_or_negative_quantity(client, product):
    assert sell(client, product["id"], 0).status_code == 400
    assert sell(client, product["id"], -2).status_code == 400
    assert stock_of(client, product["id"]) == 10


def test_repeated_lines_are_summed_against_stock(client, product):
    body = {"items": [{"product_id": product["id"], "quantity": 6}, {"product_id": product["id"], "quantity": 6}],
            "payment_method": "Efectivo"}
    assert client.post("/api/sales/", json=body).status_code == 400
    assert stock_of(client, product["id"]) == 10


def test_multi_item_sale_is_atomic(client, product):
    r = client.post("/api/inventory/", json={
        "barcode": "2", "name": "Escaso", "cost_price": 1, "sale_price": 2, "stock": 1, "category": "c"})
    scarce = r.json()["id"]
    body = {"items": [{"product_id": product["id"], "quantity": 2}, {"product_id": scarce, "quantity": 5}],
            "payment_method": "Efectivo"}
    assert client.post("/api/sales/", json=body).status_code == 400
    assert stock_of(client, product["id"]) == 10  # la primera línea no queda descontada


def test_concurrent_sales_never_oversell(client, product):
    # stock 10, 20 ventas de 1 unidad en paralelo: exactamente 10 deben pasar
    with ThreadPoolExecutor(max_workers=8) as ex:
        codes = list(ex.map(lambda _: sell(client, product["id"], 1).status_code, range(20)))
    assert codes.count(200) == 10
    assert stock_of(client, product["id"]) == 0


def test_cannot_touch_other_users_products(client, product):
    other = make_client("b@test.co")
    assert sell(other, product["id"], 1).status_code == 404
    assert other.put(f"/api/inventory/{product['id']}", json={"name": "x"}).status_code == 404
    assert other.delete(f"/api/inventory/{product['id']}").status_code == 404
    assert other.get("/api/inventory/").json() == []


def test_csv_import(client):
    csv = "barcode,name,cost_price,sale_price,stock,category\n7701,A,100,150,5,X\n7702,B,200,300,8,Y\n"
    r = client.post("/api/inventory/import", files={"file": ("i.csv", csv, "text/csv")})
    assert r.status_code == 200
    assert len(client.get("/api/inventory/").json()) == 2


def test_csv_import_missing_column(client):
    r = client.post("/api/inventory/import", files={"file": ("i.csv", "barcode,name\n1,a\n", "text/csv")})
    assert r.status_code == 400


def test_invoice_pdf_and_history(client, product):
    inv = sell(client, product["id"], 1).json()["invoice_id"]
    assert len(client.get("/api/sales/history").json()) == 1
    r = client.get(f"/api/sales/{inv}/pdf")
    assert r.status_code == 200 and r.headers["content-type"] == "application/pdf"
