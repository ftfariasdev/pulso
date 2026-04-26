import unicodedata

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Log, ResultadoLog, Voluntario
from app.schemas import VoluntarioCreate, VoluntarioOut

router = APIRouter(prefix="/voluntarios", tags=["voluntarios"])


def _normalize(s: str) -> str:
    """Remove acentos e lowercase. 'Cubatão' -> 'cubatao'."""
    if not s:
        return ""
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower().strip()


def _to_out(v: Voluntario) -> dict:
    d = {c.name: getattr(v, c.name) for c in v.__table__.columns}
    d["skills"] = d["skills"].split(";") if d["skills"] else []
    return d


@router.get(
    "",
    response_model=list[VoluntarioOut],
    operation_id="list_voluntarios",
    summary="Lista voluntarios",
    description="Retorna lista de voluntarios com filtros opcionais por skill, cidade, disponibilidade, status e tem_carro. Filtros de cidade e skill sao tolerantes a acentos e case.",
)
def list_voluntarios(
    skill: str | None = Query(None, description="Filtrar por skill (contém, sem acento, case-insensitive)"),
    cidade: str | None = Query(None, description="Filtrar por cidade (sem acento, case-insensitive)"),
    disponibilidade: str | None = Query(None, description="Filtrar por disponibilidade"),
    status: str = Query("ativo", description="Filtrar por status (default: ativo)"),
    tem_carro: bool | None = Query(None, description="Filtrar por tem_carro"),
    db: Session = Depends(get_db),
):
    q = db.query(Voluntario).filter(Voluntario.status == status)

    if disponibilidade:
        q = q.filter(Voluntario.disponibilidade == disponibilidade)
    if tem_carro is not None:
        q = q.filter(Voluntario.tem_carro == tem_carro)

    # Skill e cidade: normaliza em Python (mais seguro que SQL pra acentos)
    results = q.all()

    if skill:
        skill_norm = _normalize(skill)
        results = [v for v in results if skill_norm in _normalize(v.skills or "")]

    if cidade:
        cidade_norm = _normalize(cidade)
        results = [v for v in results if _normalize(v.cidade) == cidade_norm]

    return [_to_out(v) for v in results]


@router.post(
    "",
    response_model=VoluntarioOut,
    status_code=201,
    operation_id="create_voluntario",
    summary="Cria um novo voluntario",
    description="Cadastra um novo voluntario. Gera ID sequencial V-NNN. Email deve ser unico (409 se duplicado).",
)
def create_voluntario(payload: VoluntarioCreate, db: Session = Depends(get_db)):
    existing = db.query(Voluntario).filter(Voluntario.email == payload.email).first()
    if existing:
        raise HTTPException(409, detail="Email ja cadastrado")

    last = db.query(Voluntario.id).order_by(Voluntario.id.desc()).first()
    if last:
        num = int(last[0].split("-")[1]) + 1
    else:
        num = 1
    new_id = f"V-{num:03d}"

    vol = Voluntario(
        id=new_id,
        nome=payload.nome,
        email=payload.email,
        telefone=payload.telefone,
        cidade=payload.cidade,
        skills=";".join(payload.skills),
        latitude=payload.latitude,
        longitude=payload.longitude,
        disponibilidade=payload.disponibilidade,
        tem_carro=payload.tem_carro,
    )
    db.add(vol)
    db.add(Log(
        agente="api",
        acao="cadastrou_voluntario",
        voluntario_id=new_id,
        resultado=ResultadoLog.sucesso,
    ))
    db.commit()
    db.refresh(vol)
    return _to_out(vol)


@router.get(
    "/{voluntario_id}",
    response_model=VoluntarioOut,
    operation_id="get_voluntario_by_id",
    summary="Busca voluntario por ID",
    description="Retorna um voluntario pelo seu ID (V-NNN). Retorna 404 se nao encontrado.",
)
def get_voluntario_by_id(voluntario_id: str, db: Session = Depends(get_db)):
    v = db.get(Voluntario, voluntario_id)
    if not v:
        raise HTTPException(404, detail="Voluntario nao encontrado")
    return _to_out(v)