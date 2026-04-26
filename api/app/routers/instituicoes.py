from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Instituicao
from app.schemas import InstituicaoCreate, InstituicaoOut

router = APIRouter(prefix="/instituicoes", tags=["instituicoes"])


@router.get(
    "",
    response_model=list[InstituicaoOut],
    operation_id="list_instituicoes",
    summary="Lista instituicoes",
    description="Retorna todas as instituicoes cadastradas.",
)
def list_instituicoes(db: Session = Depends(get_db)):
    return db.query(Instituicao).all()


@router.post(
    "",
    response_model=InstituicaoOut,
    status_code=201,
    operation_id="create_instituicao",
    summary="Cria uma nova instituicao",
    description="Cadastra uma nova instituicao. Nome deve ser unico (409 se duplicado).",
)
def create_instituicao(payload: InstituicaoCreate, db: Session = Depends(get_db)):
    existing = db.query(Instituicao).filter(Instituicao.nome == payload.nome).first()
    if existing:
        raise HTTPException(409, detail="Instituicao com este nome ja existe")

    last = db.query(Instituicao.id).order_by(Instituicao.id.desc()).first()
    if last:
        num = int(last[0].split("-")[1]) + 1
    else:
        num = 1
    new_id = f"I-{num:03d}"

    inst = Instituicao(
        id=new_id,
        nome=payload.nome,
        tipo=payload.tipo,
        contato_email=payload.contato_email,
        contato_responsavel=payload.contato_responsavel,
    )
    db.add(inst)
    db.commit()
    db.refresh(inst)
    return inst


@router.get(
    "/{instituicao_id}",
    response_model=InstituicaoOut,
    operation_id="get_instituicao_by_id",
    summary="Busca instituicao por ID",
    description="Retorna uma instituicao pelo seu ID (I-NNN). Retorna 404 se nao encontrada.",
)
def get_instituicao_by_id(instituicao_id: str, db: Session = Depends(get_db)):
    inst = db.get(Instituicao, instituicao_id)
    if not inst:
        raise HTTPException(404, detail="Instituicao nao encontrada")
    return inst
