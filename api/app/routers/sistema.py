import json
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Comando, Log, ModoSistema, ResultadoLog
from app.schemas import ComandoOut, IncidenteAtivarRequest, LogOut

router = APIRouter(tags=["sistema"])


def _comando_to_out(cmd: Comando) -> ComandoOut:
    return ComandoOut(
        modo=cmd.modo_sistema.value if cmd else "paz",
        cidade_incidente=cmd.cidade_incidente if cmd else None,
        tipo_incidente=cmd.tipo_incidente if cmd else None,
        ativado_em=cmd.ativado_em if cmd else None,
        ativado_por=cmd.ativado_por if cmd else None,
        raio_km=cmd.raio_km if cmd else None,
        afetados_estimados=cmd.afetados_estimados if cmd else None,
    )


@router.get(
    "/sistema/status",
    response_model=ComandoOut,
    operation_id="get_sistema_status",
    summary="Status do sistema",
    description="Retorna o modo atual do sistema (paz/crise) e detalhes do incidente ativo, se houver.",
)
def get_sistema_status(db: Session = Depends(get_db)):
    cmd = db.get(Comando, 1)
    return _comando_to_out(cmd)


@router.post(
    "/sistema/incidente/ativar",
    response_model=ComandoOut,
    operation_id="ativar_incidente",
    summary="Ativa modo de crise",
    description="Muda o sistema para modo crise com dados do incidente. Use quando houver emergencia real.",
)
def ativar_incidente(payload: IncidenteAtivarRequest, db: Session = Depends(get_db)):
    cmd = db.get(Comando, 1)
    cmd.modo_sistema = ModoSistema.crise
    cmd.tipo_incidente = payload.tipo
    cmd.cidade_incidente = payload.cidade
    cmd.raio_km = payload.raio_km
    cmd.afetados_estimados = payload.afetados_estimados
    cmd.ativado_por = payload.ativado_por
    cmd.ativado_em = datetime.now()

    db.add(Log(
        agente="api",
        acao="ativou_incidente",
        resultado=ResultadoLog.sucesso,
        detalhes=json.dumps(payload.model_dump(), ensure_ascii=False),
    ))
    db.commit()
    db.refresh(cmd)
    return _comando_to_out(cmd)


@router.post(
    "/sistema/incidente/desativar",
    response_model=ComandoOut,
    operation_id="desativar_incidente",
    summary="Desativa modo de crise",
    description="Volta o sistema para modo paz, limpando dados do incidente.",
)
def desativar_incidente(db: Session = Depends(get_db)):
    cmd = db.get(Comando, 1)
    cmd.modo_sistema = ModoSistema.paz
    cmd.cidade_incidente = None
    cmd.tipo_incidente = None
    cmd.ativado_em = None
    cmd.ativado_por = None
    cmd.raio_km = None
    cmd.afetados_estimados = None

    db.add(Log(
        agente="api",
        acao="desativou_incidente",
        resultado=ResultadoLog.sucesso,
    ))
    db.commit()
    db.refresh(cmd)
    return _comando_to_out(cmd)


@router.get(
    "/logs",
    response_model=list[LogOut],
    operation_id="list_logs",
    summary="Lista logs do sistema",
    description="Retorna logs de acoes do sistema ordenados por timestamp decrescente.",
)
def list_logs(
    since: datetime | None = Query(None, description="Filtrar logs a partir desta data ISO"),
    limit: int = Query(50, ge=1, le=500, description="Numero maximo de logs (default 50, max 500)"),
    db: Session = Depends(get_db),
):
    q = db.query(Log)
    if since:
        q = q.filter(Log.timestamp >= since)
    return q.order_by(Log.timestamp.desc()).limit(limit).all()
