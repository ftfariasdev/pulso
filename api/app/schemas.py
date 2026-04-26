from datetime import datetime

from pydantic import BaseModel, Field


# ---------- Voluntario ----------

class VoluntarioCreate(BaseModel):
    nome: str = Field(..., description="Nome completo do voluntario")
    email: str = Field(..., description="Email unico do voluntario")
    telefone: str | None = Field(None, description="Telefone de contato")
    cidade: str = Field(..., description="Cidade onde mora")
    skills: list[str] = Field(..., description="Lista de habilidades (ex: ['logistica','comunicacao'])")
    latitude: float | None = Field(None, description="Latitude da localizacao")
    longitude: float | None = Field(None, description="Longitude da localizacao")
    disponibilidade: str = Field(..., description="imediata | flexivel | semana | fim_semana")
    tem_carro: bool = Field(False, description="Se possui carro para deslocamento")


class VoluntarioUpdate(BaseModel):
    nome: str | None = Field(None, description="Nome completo")
    telefone: str | None = Field(None, description="Telefone de contato")
    cidade: str | None = Field(None, description="Cidade onde mora")
    skills: list[str] | None = Field(None, description="Lista de habilidades")
    latitude: float | None = Field(None, description="Latitude")
    longitude: float | None = Field(None, description="Longitude")
    disponibilidade: str | None = Field(None, description="imediata | flexivel | semana | fim_semana")
    tem_carro: bool | None = Field(None, description="Se possui carro")
    status: str | None = Field(None, description="ativo | inativo")


class VoluntarioOut(BaseModel):
    id: str = Field(..., description="ID unico (V-NNN)")
    nome: str = Field(..., description="Nome completo")
    email: str = Field(..., description="Email")
    telefone: str | None = Field(None, description="Telefone")
    cidade: str = Field(..., description="Cidade")
    skills: list[str] = Field(..., description="Lista de habilidades")
    latitude: float | None = Field(None, description="Latitude")
    longitude: float | None = Field(None, description="Longitude")
    disponibilidade: str = Field(..., description="Disponibilidade")
    tem_carro: bool = Field(..., description="Possui carro")
    status: str = Field(..., description="Status do voluntario")
    criado_em: datetime | None = Field(None, description="Data de cadastro")

    model_config = {"from_attributes": True}


# ---------- Demanda ----------

class DemandaCreate(BaseModel):
    titulo: str = Field(..., description="Titulo da demanda")
    descricao: str | None = Field(None, description="Descricao detalhada")
    instituicao_id: str = Field(..., description="ID da instituicao (I-NNN)")
    urgencia: str = Field(..., description="rotina | urgente | emergencia")
    skills_necessarias: list[str] = Field(..., description="Skills necessarias para atender")
    cidade: str = Field(..., description="Cidade da demanda")
    vagas: int = Field(..., description="Numero de vagas")
    prazo: str | None = Field(None, description="Prazo para atendimento")


class DemandaUpdate(BaseModel):
    titulo: str | None = None
    descricao: str | None = None
    urgencia: str | None = None
    status: str | None = None
    skills_necessarias: list[str] | None = None
    vagas: int | None = None
    prazo: str | None = None


class DemandaOut(BaseModel):
    id: str = Field(..., description="ID unico (D-NNN)")
    titulo: str = Field(..., description="Titulo")
    descricao: str | None = Field(None, description="Descricao")
    instituicao_id: str = Field(..., description="ID da instituicao")
    urgencia: str = Field(..., description="Nivel de urgencia")
    status: str = Field(..., description="Status da demanda")
    skills_necessarias: list[str] = Field(..., description="Skills necessarias")
    cidade: str = Field(..., description="Cidade")
    vagas: int = Field(..., description="Vagas disponiveis")
    prazo: str | None = Field(None, description="Prazo")
    sugestoes: str | None = Field(None, description="IDs de voluntarios sugeridos (;-separated)")
    modo_quando_criada: str = Field(..., description="Modo do sistema quando criada (paz/crise)")
    criada_em: datetime | None = Field(None, description="Data de criacao")

    model_config = {"from_attributes": True}


# ---------- Instituicao ----------

class InstituicaoCreate(BaseModel):
    nome: str = Field(..., description="Nome da instituicao")
    tipo: str = Field(..., description="governo | ong | empresa")
    contato_email: str = Field(..., description="Email de contato")
    contato_responsavel: str = Field(..., description="Nome do responsavel")


class InstituicaoOut(BaseModel):
    id: str = Field(..., description="ID unico (I-NNN)")
    nome: str = Field(..., description="Nome")
    tipo: str = Field(..., description="Tipo")
    contato_email: str = Field(..., description="Email de contato")
    contato_responsavel: str = Field(..., description="Responsavel")

    model_config = {"from_attributes": True}


# ---------- Comando / Sistema ----------

class ComandoOut(BaseModel):
    modo: str = Field(..., description="Modo atual do sistema: paz ou crise")
    cidade_incidente: str | None = Field(None, description="Cidade do incidente ativo")
    tipo_incidente: str | None = Field(None, description="Tipo do incidente (enchente, terremoto, etc)")
    ativado_em: datetime | None = Field(None, description="Quando o modo crise foi ativado")
    ativado_por: str | None = Field(None, description="Quem ativou o modo crise")
    raio_km: int | None = Field(None, description="Raio de atuacao em km")
    afetados_estimados: int | None = Field(None, description="Numero estimado de afetados")


class IncidenteAtivarRequest(BaseModel):
    tipo: str = Field(..., description="Tipo do incidente (ex: enchente, deslizamento)")
    cidade: str = Field(..., description="Cidade afetada")
    raio_km: int = Field(..., description="Raio de atuacao em km")
    afetados_estimados: int = Field(..., description="Numero estimado de afetados")
    ativado_por: str = Field(..., description="Quem esta ativando (pessoa/orgao)")


# ---------- Log ----------

class LogOut(BaseModel):
    id: int = Field(..., description="ID do log")
    timestamp: datetime | None = Field(None, description="Data/hora")
    agente: str = Field(..., description="Agente que executou a acao")
    acao: str = Field(..., description="Acao executada")
    demanda_id: str | None = Field(None, description="Demanda relacionada")
    voluntario_id: str | None = Field(None, description="Voluntario relacionado")
    resultado: str = Field(..., description="sucesso | falha | parcial")
    detalhes: str | None = Field(None, description="Detalhes adicionais")

    model_config = {"from_attributes": True}


# ---------- Matching ----------

class MatchingRequest(BaseModel):
    demanda_id: str = Field(..., description="ID da demanda para rankear voluntarios")
    modo: str | None = Field(None, description="paz ou crise. Se null, usa modo atual do sistema")
    top_n: int | None = Field(None, description="Quantos voluntarios retornar. Default: 5 (paz) ou 10 (crise)")
    incluir_inelegiveis: bool = Field(False, description="Se true, inclui voluntarios sem skills compatíveis")


class MatchingComponentes(BaseModel):
    match_skill: float = Field(..., description="Score de compatibilidade de skills (0-1)")
    score_prox: float = Field(..., description="Score de proximidade geografica (0-1)")
    match_disp: float = Field(..., description="Score de disponibilidade (0-1)")


class MatchingVoluntario(BaseModel):
    voluntario_id: str = Field(..., description="ID do voluntario")
    nome: str = Field(..., description="Nome do voluntario")
    score: float = Field(..., description="Score final ponderado (0-1)")
    componentes: MatchingComponentes = Field(..., description="Scores individuais")
    justificativa: str = Field(..., description="Explicacao textual do score")


class MatchingResponse(BaseModel):
    demanda_id: str = Field(..., description="ID da demanda rankeada")
    modo_aplicado: str = Field(..., description="Modo usado para o ranking (paz/crise)")
    total_elegiveis: int = Field(..., description="Total de voluntarios elegiveis encontrados")
    ranking: list[MatchingVoluntario] = Field(..., description="Ranking ordenado por score")
