import enum
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


# ---------- Enums ----------

class Disponibilidade(str, enum.Enum):
    imediata = "imediata"
    flexivel = "flexivel"
    semana = "semana"
    fim_semana = "fim_semana"


class Urgencia(str, enum.Enum):
    rotina = "rotina"
    urgente = "urgente"
    emergencia = "emergencia"


class StatusDemanda(str, enum.Enum):
    aberta = "aberta"
    em_andamento = "em_andamento"
    concluida = "concluida"
    cancelada = "cancelada"


class ModoSistema(str, enum.Enum):
    paz = "paz"
    crise = "crise"


class TipoInstituicao(str, enum.Enum):
    governo = "governo"
    ong = "ong"
    empresa = "empresa"


class ResultadoLog(str, enum.Enum):
    sucesso = "sucesso"
    falha = "falha"
    parcial = "parcial"


# ---------- Models ----------

class Voluntario(Base):
    __tablename__ = "voluntarios"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    nome: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    telefone: Mapped[str] = mapped_column(String, nullable=True)
    cidade: Mapped[str] = mapped_column(String, nullable=False)
    skills: Mapped[str] = mapped_column(String, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=True)
    longitude: Mapped[float] = mapped_column(Float, nullable=True)
    disponibilidade: Mapped[Disponibilidade] = mapped_column(
        Enum(Disponibilidade), nullable=False
    )
    tem_carro: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String, default="ativo")
    criado_em: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )


class Demanda(Base):
    __tablename__ = "demandas"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    titulo: Mapped[str] = mapped_column(String, nullable=False)
    descricao: Mapped[str] = mapped_column(String, nullable=True)
    instituicao_id: Mapped[str] = mapped_column(
        String, ForeignKey("instituicoes.id"), nullable=False
    )
    urgencia: Mapped[Urgencia] = mapped_column(Enum(Urgencia), nullable=False)
    status: Mapped[StatusDemanda] = mapped_column(
        Enum(StatusDemanda), default=StatusDemanda.aberta
    )
    skills_necessarias: Mapped[str] = mapped_column(String, nullable=False)
    cidade: Mapped[str] = mapped_column(String, nullable=False)
    vagas: Mapped[int] = mapped_column(Integer, nullable=False)
    prazo: Mapped[str | None] = mapped_column(String, nullable=True)
    sugestoes: Mapped[str | None] = mapped_column(String, nullable=True)
    modo_quando_criada: Mapped[ModoSistema] = mapped_column(
        Enum(ModoSistema), nullable=False
    )
    criada_em: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )


class Instituicao(Base):
    __tablename__ = "instituicoes"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    nome: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    tipo: Mapped[TipoInstituicao] = mapped_column(
        Enum(TipoInstituicao), nullable=False
    )
    contato_email: Mapped[str] = mapped_column(String, nullable=False)
    contato_responsavel: Mapped[str] = mapped_column(String, nullable=False)


class Comando(Base):
    __tablename__ = "comando"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    modo_sistema: Mapped[ModoSistema] = mapped_column(
        Enum(ModoSistema), default=ModoSistema.paz
    )
    cidade_incidente: Mapped[str | None] = mapped_column(String, nullable=True)
    tipo_incidente: Mapped[str | None] = mapped_column(String, nullable=True)
    ativado_em: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    ativado_por: Mapped[str | None] = mapped_column(String, nullable=True)
    raio_km: Mapped[int | None] = mapped_column(Integer, nullable=True)
    afetados_estimados: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Log(Base):
    __tablename__ = "logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now()
    )
    agente: Mapped[str] = mapped_column(String, nullable=False)
    acao: Mapped[str] = mapped_column(String, nullable=False)
    demanda_id: Mapped[str | None] = mapped_column(String, nullable=True)
    voluntario_id: Mapped[str | None] = mapped_column(String, nullable=True)
    resultado: Mapped[ResultadoLog] = mapped_column(
        Enum(ResultadoLog), default=ResultadoLog.sucesso
    )
    detalhes: Mapped[str | None] = mapped_column(String, nullable=True)
