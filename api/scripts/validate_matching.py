"""Smoke test do algoritmo de matching contra cenarios conhecidos."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from app.database import Base, SessionLocal, engine
from app.seed import seed_database
from app.main import app

# Init DB and seed before using TestClient
Base.metadata.create_all(bind=engine)
db = SessionLocal()
seed_database(db)
db.close()

client = TestClient(app)
failures = 0


def check(name, condition, detail=""):
    global failures
    if condition:
        print(f"  OK  {name}")
    else:
        print(f"  FAIL {name} — {detail}")
        failures += 1


print("Cenario A: D-001 modo paz")
resp = client.post("/matching/rank", json={"demanda_id": "D-001", "modo": "paz"})
data = resp.json()
ranking = data["ranking"]
check("ranking nao vazio", len(ranking) > 0, f"len={len(ranking)}")
if ranking:
    check("V-005 em 1o", ranking[0]["voluntario_id"] == "V-005",
          f"got {ranking[0]['voluntario_id']}")
    check("score ~1.0", abs(ranking[0]["score"] - 1.0) < 0.01,
          f"got {ranking[0]['score']}")

print("\nCenario B: D-006 modo crise")
resp = client.post("/matching/rank", json={"demanda_id": "D-006", "modo": "crise"})
data = resp.json()
ranking = data["ranking"]
check("ranking nao vazio", len(ranking) > 0, f"len={len(ranking)}")
if len(ranking) >= 2:
    check("V-013 em 1o", ranking[0]["voluntario_id"] == "V-013",
          f"got {ranking[0]['voluntario_id']}")
    check("score ~1.0", abs(ranking[0]["score"] - 1.0) < 0.01,
          f"got {ranking[0]['score']}")
    check("V-008 em 2o", ranking[1]["voluntario_id"] == "V-008",
          f"got {ranking[1]['voluntario_id']}")

print("\nCenario C: D-006 paz vs crise — ordens diferentes")
resp_paz = client.post("/matching/rank", json={"demanda_id": "D-006", "modo": "paz"})
resp_crise = client.post("/matching/rank", json={"demanda_id": "D-006", "modo": "crise"})
ids_paz = [r["voluntario_id"] for r in resp_paz.json()["ranking"]]
ids_crise = [r["voluntario_id"] for r in resp_crise.json()["ranking"]]
check("ordens diferentes", ids_paz != ids_crise,
      f"paz={ids_paz} crise={ids_crise}")

print(f"\n{'='*40}")
if failures:
    print(f"RESULTADO: {failures} falha(s)")
    sys.exit(1)
else:
    print("RESULTADO: todos os cenarios OK")
    sys.exit(0)
