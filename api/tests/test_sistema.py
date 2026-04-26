def test_status_default(client):
    resp = client.get("/sistema/status")
    assert resp.status_code == 200
    assert resp.json()["modo"] == "paz"


def test_ativar_incidente(client):
    payload = {
        "tipo": "enchente",
        "cidade": "Cubatao",
        "raio_km": 15,
        "afetados_estimados": 200,
        "ativado_por": "Defesa Civil",
    }
    resp = client.post("/sistema/incidente/ativar", json=payload)
    assert resp.status_code == 200
    assert resp.json()["modo"] == "crise"

    status = client.get("/sistema/status").json()
    assert status["modo"] == "crise"
    assert status["cidade_incidente"] == "Cubatao"


def test_desativar_incidente(client):
    payload = {
        "tipo": "enchente",
        "cidade": "Cubatao",
        "raio_km": 15,
        "afetados_estimados": 200,
        "ativado_por": "Defesa Civil",
    }
    client.post("/sistema/incidente/ativar", json=payload)
    resp = client.post("/sistema/incidente/desativar")
    assert resp.status_code == 200
    assert resp.json()["modo"] == "paz"
    assert resp.json()["cidade_incidente"] is None


def test_ativar_loga(client):
    payload = {
        "tipo": "enchente",
        "cidade": "Cubatao",
        "raio_km": 15,
        "afetados_estimados": 200,
        "ativado_por": "Defesa Civil",
    }
    client.post("/sistema/incidente/ativar", json=payload)
    logs = client.get("/logs?limit=5").json()
    acoes = [l["acao"] for l in logs]
    assert "ativou_incidente" in acoes
