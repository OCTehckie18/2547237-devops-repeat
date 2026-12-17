import app as chai


def test_index():
    client = chai.app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.get_json()["app"] == "Chai Stall"
