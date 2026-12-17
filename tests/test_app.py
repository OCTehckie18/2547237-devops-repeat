import app as chai


def test_index():
    client = chai.app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.get_json()["app"] == "Chai Stall"


def test_create_order_validation():
    client = chai.app.test_client()
    resp = client.post("/orders", json={"customer": "", "menu_id": 1})
    assert resp.status_code == 400
