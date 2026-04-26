def test_list_all(client):
    resp = client.get("/voluntarios")
    assert resp.status_code == 200
    assert len(resp.json()) == 15


def test_filter_by_cidade(client):
    resp = client.get("/voluntarios?cidade=Cubatao")
    data = resp.json()
    assert len(data) == 2
    ids = {v["id"] for v in data}
    assert ids == {"V-004", "V-013"}


def test_filter_by_skill(client):
    resp = client.get("/voluntarios?skill=primeiros_socorros")
    data = resp.json()
    assert len(data) == 2
    ids = {v["id"] for v in data}
    assert ids == {"V-008", "V-013"}


def test_get_by_id(client):
    resp = client.get("/voluntarios/V-013")
    assert resp.status_code == 200
    assert resp.json()["nome"] == "Mariana Cunha"


def test_get_not_found(client):
    resp = client.get("/voluntarios/V-999")
    assert resp.status_code == 404


def test_create(client):
    payload = {
        "nome": "Novo Vol",
        "email": "novo@email.com",
        "cidade": "Sao Paulo",
        "skills": ["logistica"],
        "disponibilidade": "flexivel",
    }
    resp = client.post("/voluntarios", json=payload)
    assert resp.status_code == 201
    assert resp.json()["id"] == "V-016"


def test_create_duplicate_email(client):
    payload = {
        "nome": "Dup",
        "email": "ana.silva@email.com",
        "cidade": "Sao Paulo",
        "skills": ["logistica"],
        "disponibilidade": "flexivel",
    }
    resp = client.post("/voluntarios", json=payload)
    assert resp.status_code == 409
