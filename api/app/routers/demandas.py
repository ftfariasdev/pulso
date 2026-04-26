from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Comando, Demanda, Log, ResultadoLog
from app.schemas import DemandaCreate, DemandaOut

router = APIRouter(prefix="/demandas", tags=["demandas"])


def _to_out(d: Demanda) -> dict:
    data = {c.name: getattr(d, c.name) for c in d.__table__.columns}
    data["skills_necessarias"] = data["skills_necessarias"].split(";") if data["skills_necessarias"] else []
    return data


@router.get(
    "",
    response_model=list[DemandaOut],
    operation_id="list_demandas",
    summary="Lista demandas",
    description="Retorna lista de demandas com filtros opcionais por status, urgencia, cidade e instituicao_id.",
)
def list_demandas(
    status: str | None = Query(None, description="Filtrar por status"),
    urgencia: str | None = Query(None, description="Filtrar por urgencia"),
    cidade: str | None = Query(None, description="Filtrar por cidade"),
    instituicao_id: str | None = Query(None, description="Filtrar por instituicao"),
    db: Session = Depends(get_db),
):
    q = db.query(Demanda)
    if status:
        q = q.filter(Demanda.status == status)
    if urgencia:
        q = q.filter(Demanda.urgencia == urgencia)
    if cidade:
        q = q.filter(Demanda.cidade == cidade)
    if instituicao_id:
        q = q.filter(Demanda.instituicao_id == instituicao_id)
    return [_to_out(d) for d in q.all()]


@router.post(
    "",
    response_model=DemandaOut,
    status_code=201,
    operation_id="create_demanda",
    summary="Cria uma nova demanda",
    description="Cadastra uma nova demanda. Gera ID sequencial D-NNN. Auto-preenche modo_quando_criada com modo atual do sistema.",
)
def create_demanda(payload: DemandaCreate, db: Session = Depends(get_db)):
    last = db.query(Demanda.id).order_by(Demanda.id.desc()).first()
    if last:
        num = int(last[0].split("-")[1]) + 1
    else:
        num = 1
    new_id = f"D-{num:03d}"

    cmd = db.get(Comando, 1)
    modo = cmd.modo_sistema if cmd else "paz"

    demanda = Demanda(
        id=new_id,
        titulo=payload.titulo,
        descricao=payload.descricao,
        instituicao_id=payload.instituicao_id,
        urgencia=payload.urgencia,
        skills_necessarias=";".join(payload.skills_necessarias),
        cidade=payload.cidade,
        vagas=payload.vagas,
        prazo=payload.prazo,
        modo_quando_criada=modo,
    )
    db.add(demanda)
    db.add(Log(
        agente="api",
        acao="cadastrou_demanda",
        demanda_id=new_id,
        resultado=ResultadoLog.sucesso,
    ))
    db.commit()
    db.refresh(demanda)
    return _to_out(demanda)


@router.get(
    "/{demanda_id}",
    response_model=DemandaOut,
    operation_id="get_demanda_by_id",
    summary="Busca demanda por ID",
    description="Retorna uma demanda pelo seu ID (D-NNN). Retorna 404 se nao encontrada.",
)
def get_demanda_by_id(demanda_id: str, db: Session = Depends(get_db)):
    d = db.get(Demanda, demanda_id)
    if not d:
        raise HTTPException(404, detail="Demanda nao encontrada")
    return _to_out(d)
