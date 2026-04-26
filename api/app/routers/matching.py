import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.matching import score_voluntario, skills_to_set
from app.models import Comando, Demanda, Log, ResultadoLog, Voluntario
from app.schemas import MatchingRequest, MatchingResponse

router = APIRouter(prefix="/matching", tags=["matching"])


@router.post(
    "/rank",
    response_model=MatchingResponse,
    operation_id="rank_volunteers",
    summary="Rankeia voluntarios para uma demanda",
    description="Use SEMPRE este endpoint quando precisar ranquear ou recomendar voluntarios para uma demanda. Retorna ranking ordenado com score e justificativa.",
)
def rank_volunteers(payload: MatchingRequest, db: Session = Depends(get_db)):
    demanda = db.get(Demanda, payload.demanda_id)
    if not demanda:
        raise HTTPException(404, detail="Demanda nao encontrada")

    if payload.modo:
        modo = payload.modo
    else:
        cmd = db.get(Comando, 1)
        modo = cmd.modo_sistema.value if cmd else "paz"

    top_n = payload.top_n or (5 if modo == "paz" else 10)

    voluntarios = db.query(Voluntario).filter(Voluntario.status == "ativo").all()

    skills_dem = skills_to_set(demanda.skills_necessarias)

    dem_dict = {
        "skills_necessarias": demanda.skills_necessarias,
        "cidade": demanda.cidade,
        "urgencia": demanda.urgencia.value if hasattr(demanda.urgencia, "value") else demanda.urgencia,
    }

    resultados = []
    for vol in voluntarios:
        skills_vol = skills_to_set(vol.skills)
        if not payload.incluir_inelegiveis and len(skills_vol & skills_dem) == 0:
            continue

        vol_dict = {
            "id": vol.id,
            "nome": vol.nome,
            "skills": vol.skills,
            "cidade": vol.cidade,
            "disponibilidade": vol.disponibilidade.value if hasattr(vol.disponibilidade, "value") else vol.disponibilidade,
        }
        result = score_voluntario(vol_dict, dem_dict, modo)
        resultados.append(result)

    resultados.sort(key=lambda x: x["score"], reverse=True)
    ranking = resultados[:top_n]

    sugestoes = ";".join(r["voluntario_id"] for r in ranking)
    demanda.sugestoes = sugestoes

    top_summary = [{"id": r["voluntario_id"], "score": r["score"]} for r in ranking[:5]]
    db.add(Log(
        agente="matchmaker",
        acao="ranqueou_demanda",
        demanda_id=payload.demanda_id,
        resultado=ResultadoLog.sucesso,
        detalhes=json.dumps(top_summary),
    ))
    db.commit()

    return MatchingResponse(
        demanda_id=payload.demanda_id,
        modo_aplicado=modo,
        total_elegiveis=len(resultados),
        ranking=ranking,
    )
