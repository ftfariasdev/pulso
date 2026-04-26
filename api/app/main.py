from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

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


def custom_openapi():
    """
    Força OpenAPI 3.0.3 (em vez de 3.1.0 que FastAPI 0.115 gera por padrão).
    watsonx Orchestrate suporta apenas 3.0.x. Esta função também declara o
    bloco `servers` para que o wxO saiba pra qual URL apontar as tools.
    """
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
        servers=[
            {
                "url": "https://pulso-api-jkof.onrender.com",
                "description": "Production (Render)",
            }
        ],
    )
    # Downgrade para 3.0.3 (wxO compatibility)
    openapi_schema["openapi"] = "3.0.3"

    # Converte schemas estilo 3.1 (anyOf com null) para 3.0 (nullable: true)
    _downgrade_nullable(openapi_schema)

    app.openapi_schema = openapi_schema
    return app.openapi_schema


def _downgrade_nullable(node):
    """
    Caminha recursivamente pelo schema e converte:
      {"anyOf": [{"type": "string"}, {"type": "null"}]}
    em:
      {"type": "string", "nullable": true}

    Necessário porque OpenAPI 3.0 não suporta type:"null" em anyOf.
    """
    if isinstance(node, dict):
        if "anyOf" in node and isinstance(node["anyOf"], list):
            non_null_types = [s for s in node["anyOf"] if s.get("type") != "null"]
            has_null = any(s.get("type") == "null" for s in node["anyOf"])
            if has_null and len(non_null_types) == 1:
                # Substitui anyOf por o tipo único + nullable
                merged = dict(non_null_types[0])
                merged["nullable"] = True
                # Remove anyOf e mescla
                node.pop("anyOf")
                for k, v in merged.items():
                    node[k] = v
        for value in node.values():
            _downgrade_nullable(value)
    elif isinstance(node, list):
        for item in node:
            _downgrade_nullable(item)


app.openapi = custom_openapi