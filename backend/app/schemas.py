from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

CategoriaFrente = Literal[
    "graduacao", "empresa_junior", "pesquisa", "extensao",
    "liga", "monitoria", "estagio", "pessoal",
]
Cor = Literal["lilac", "butter", "rose", "mint", "peach", "sky"]
Status = Literal["a_fazer", "fazendo", "feito"]
Prioridade = Literal["baixa", "media", "alta"]
CategoriaOportunidade = Literal[
    "estagio", "bolsa", "evento", "curso", "monitoria", "extensao", "liga", "outro"
]
StatusOportunidade = Literal["avaliar", "vou_me_inscrever", "inscrita", "participando", "descartada"]


# ---------- Frente ----------

class FrenteCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=80)
    categoria: CategoriaFrente
    cor: Cor = "lilac"


class FrenteOut(FrenteCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Atividade ----------

class AtividadeCreate(BaseModel):
    titulo: str = Field(min_length=3, max_length=150)
    descricao: str | None = Field(default=None, max_length=500)
    status: Status = "a_fazer"
    prioridade: Prioridade = "media"
    prazo: date | None = None
    frente_id: int


class AtividadeUpdate(BaseModel):
    titulo: str | None = Field(default=None, min_length=3, max_length=150)
    descricao: str | None = Field(default=None, max_length=500)
    status: Status | None = None
    prioridade: Prioridade | None = None
    prazo: date | None = None
    frente_id: int | None = None


class AtividadeOut(AtividadeCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    frente: FrenteOut


# ---------- Oportunidade ----------

class OportunidadeCreate(BaseModel):
    titulo: str = Field(min_length=3, max_length=150)
    organizacao: str | None = Field(default=None, max_length=100)
    categoria: CategoriaOportunidade
    prazo_inscricao: date | None = None
    link: HttpUrl | None = None
    status: StatusOportunidade = "avaliar"


class OportunidadeUpdate(BaseModel):
    titulo: str | None = Field(default=None, min_length=3, max_length=150)
    organizacao: str | None = Field(default=None, max_length=100)
    categoria: CategoriaOportunidade | None = None
    prazo_inscricao: date | None = None
    link: HttpUrl | None = None
    status: StatusOportunidade | None = None


class OportunidadeOut(OportunidadeCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    link: str | None = None
