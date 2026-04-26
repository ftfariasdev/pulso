def test_paz_d001(client):
    resp = client.post("/matching/rank", json={"demanda_id": "D-001", "modo": "paz"})
    assert resp.status_code == 200
    ranking = resp.json()["ranking"]
    assert ranking[0]["voluntario_id"] == "V-005"
    assert abs(ranking[0]["score"] - 1.0) < 0.01


def test_crise_d006(client):
    resp = client.post("/matching/rank", json={"demanda_id": "D-006", "modo": "crise"})
    assert resp.status_code == 200
    ranking = resp.json()["ranking"]
    assert ranking[0]["voluntario_id"] == "V-013"
    assert abs(ranking[0]["score"] - 1.0) < 0.01


def test_modo_muda_ordem(client):
    resp_paz = client.post("/matching/rank", json={"demanda_id": "D-006", "modo": "paz"})
    resp_crise = client.post("/matching/rank", json={"demanda_id": "D-006", "modo": "crise"})
    ids_paz = [r["voluntario_id"] for r in resp_paz.json()["ranking"]]
    ids_crise = [r["voluntario_id"] for r in resp_crise.json()["ranking"]]
    assert ids_paz != ids_crise


def test_inexistente(client):
    resp = client.post("/matching/rank", json={"demanda_id": "D-999", "modo": "paz"})
    assert resp.status_code == 404


def test_atualiza_sugestoes(client):
    client.post("/matching/rank", json={"demanda_id": "D-006", "modo": "crise"})
    resp = client.get("/demandas/D-006")
    assert resp.json()["sugestoes"] is not None
    assert "V-013" in resp.json()["sugestoes"]
