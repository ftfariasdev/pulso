from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import SessionLocal, engine
from app.models import Base, Comando
from app.routers import demandas, instituicoes, matching, sistema, voluntarios
from app.seed import seed_database


@asynccontextmanager
async def lifespan(application: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        result = seed_database(db)
        v, d, i = result["voluntarios"], result["demandas"], result["instituicoes"]
        print(f"Seed: criados {v} voluntarios, {d} demandas, {i} instituicoes")
        cmd = db.get(Comando, 1)
        modo = cmd.modo_sistema.value if cmd else "paz"
        print(f"[Pulso API v0.1.0] startup completo. Modo: {modo}")
    finally:
        db.close()
    yield


app = FastAPI(
    title="Pulso API",
    description="Backend para os agentes do watsonx Orchestrate (Camada 2 do Pulso)",
    version="0.1.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(voluntarios.router)
app.include_router(demandas.router)
app.include_router(instituicoes.router)
app.include_router(sistema.router)
app.include_router(matching.router)


@app.get("/healthz", operation_id="healthcheck", tags=["sistema"])
def healthz():
    return {"status": "ok", "service": "pulso-api"}
