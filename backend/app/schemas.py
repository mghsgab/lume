from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

CategoriaFrente = Literal[
    "graduacao", "empresa_junior", "pesquisa", "extensao",
    "liga", "monitoria", "estagio", "pessoal",
]
Cor = Literal[
    "lilac", "butter", "rose", "mint", "peach", "sky",
    "coral", "sage", "aqua", "sand", "lime", "orchid",
]
Status = Literal["a_fazer", "fazendo", "feito"]
Prioridade = Literal["baixa", "media", "alta"]
Categoria = Field(min_length=1, max_length=40)
StatusOportunidade = Literal["avaliar", "vou_me_inscrever", "inscrita", "participando", "descartada"]


# ---------- Frente ----------

class FrenteCreate(BaseModel):
    # sem nome, o LUME usa o nome da agenda do Google ligada à frente
    nome: str | None = Field(default=None, min_length=2, max_length=80)
    categoria: CategoriaFrente
    cor: Cor = "lilac"
    ical_url: HttpUrl | None = None


class FrenteUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=80)
    categoria: CategoriaFrente | None = None
    cor: Cor | None = None
    ical_url: HttpUrl | None = None


class FrenteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    categoria: CategoriaFrente
    cor: Cor
    agenda_conectada: bool = False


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
    categoria: str = Categoria
    prazo_inscricao: date | None = None
    link: HttpUrl | None = None
    status: StatusOportunidade = "avaliar"


class OportunidadeUpdate(BaseModel):
    titulo: str | None = Field(default=None, min_length=3, max_length=150)
    organizacao: str | None = Field(default=None, max_length=100)
    categoria: str | None = Field(default=None, min_length=1, max_length=40)
    prazo_inscricao: date | None = None
    link: HttpUrl | None = None
    status: StatusOportunidade | None = None


class OportunidadeOut(OportunidadeCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    link: str | None = None


# ---------- Desenvolvimento e Biblioteca ----------

StatusObjetivo = Literal["ativo", "pausado", "concluido"]
StatusMaterial = Literal["quero", "fazendo", "concluido"]


class ObjetivoCreate(BaseModel):
    titulo: str = Field(min_length=3, max_length=150)
    descricao: str | None = Field(default=None, max_length=500)
    status: StatusObjetivo = "ativo"


class ObjetivoUpdate(BaseModel):
    titulo: str | None = Field(default=None, min_length=3, max_length=150)
    descricao: str | None = Field(default=None, max_length=500)
    status: StatusObjetivo | None = None


class MaterialCreate(BaseModel):
    titulo: str = Field(min_length=2, max_length=150)
    tipo: str = Categoria
    link: HttpUrl | None = None
    status: StatusMaterial = "quero"
    objetivo_id: int | None = None


class MaterialUpdate(BaseModel):
    titulo: str | None = Field(default=None, min_length=2, max_length=150)
    tipo: str | None = Field(default=None, min_length=1, max_length=40)
    link: HttpUrl | None = None
    status: StatusMaterial | None = None
    objetivo_id: int | None = None


class MaterialResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    titulo: str
    tipo: str
    status: StatusMaterial


class ObjetivoOut(ObjetivoCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    materiais: list[MaterialResumo] = []


class ObjetivoResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    titulo: str


class MaterialOut(MaterialCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    link: str | None = None
    objetivo: ObjetivoResumo | None = None


# ---------- Categorias editáveis ----------

AreaCategoria = Literal["oportunidade", "material"]


class CategoriaCreate(BaseModel):
    area: AreaCategoria
    nome: str = Field(min_length=1, max_length=40)


class CategoriaUpdate(BaseModel):
    nome: str = Field(min_length=1, max_length=40)


class CategoriaOut(CategoriaCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
