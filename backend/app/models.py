from datetime import date, datetime

from sqlalchemy import ForeignKey, LargeBinary, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Frente(Base):
    __tablename__ = "frentes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(80))
    categoria: Mapped[str] = mapped_column(String(30))
    cor: Mapped[str] = mapped_column(String(20))
    ical_url: Mapped[str | None] = mapped_column(String(500))

    atividades: Mapped[list["Atividade"]] = relationship(
        back_populates="frente", cascade="all, delete-orphan"
    )

    @property
    def agenda_conectada(self) -> bool:
        return bool(self.ical_url)


class Atividade(Base):
    __tablename__ = "atividades"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(150))
    descricao: Mapped[str | None] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(20), default="a_fazer")
    prioridade: Mapped[str] = mapped_column(String(10), default="media")
    prazo: Mapped[date | None]
    frente_id: Mapped[int] = mapped_column(ForeignKey("frentes.id"))

    frente: Mapped[Frente] = relationship(back_populates="atividades")


class Oportunidade(Base):
    __tablename__ = "oportunidades"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(150))
    organizacao: Mapped[str | None] = mapped_column(String(100))
    categoria: Mapped[str] = mapped_column(String(30))
    prazo_inscricao: Mapped[date | None]
    link: Mapped[str | None] = mapped_column(String(300))
    status: Mapped[str] = mapped_column(String(30), default="avaliar")


class Objetivo(Base):
    __tablename__ = "objetivos"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(150))
    descricao: Mapped[str | None] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(20), default="ativo")

    materiais: Mapped[list["Material"]] = relationship(back_populates="objetivo")


class Material(Base):
    __tablename__ = "materiais"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(150))
    tipo: Mapped[str] = mapped_column(String(20))
    link: Mapped[str | None] = mapped_column(String(300))
    status: Mapped[str] = mapped_column(String(20), default="quero")
    objetivo_id: Mapped[int | None] = mapped_column(ForeignKey("objetivos.id"))

    objetivo: Mapped[Objetivo | None] = relationship(back_populates="materiais")


class Categoria(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(primary_key=True)
    area: Mapped[str] = mapped_column(String(20))
    nome: Mapped[str] = mapped_column(String(40))


# ---------- Assistente: matérias, conversas e fontes ----------

class Materia(Base):
    __tablename__ = "materias"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(80))
    diagnostico: Mapped[str] = mapped_column(Text, default="{}")
    plano: Mapped[str | None] = mapped_column(Text)
    criada_em: Mapped[datetime] = mapped_column(default=datetime.now)

    conversas: Mapped[list["Conversa"]] = relationship(back_populates="materia", cascade="all, delete-orphan")
    fontes: Mapped[list["Fonte"]] = relationship(back_populates="materia", cascade="all, delete-orphan")


class Conversa(Base):
    __tablename__ = "conversas"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(80), default="Nova conversa")
    materia_id: Mapped[int | None] = mapped_column(ForeignKey("materias.id"))
    atualizada_em: Mapped[datetime] = mapped_column(default=datetime.now)

    materia: Mapped[Materia | None] = relationship(back_populates="conversas")
    mensagens: Mapped[list["MensagemChat"]] = relationship(
        back_populates="conversa", cascade="all, delete-orphan", order_by="MensagemChat.id"
    )


class MensagemChat(Base):
    __tablename__ = "mensagens"

    id: Mapped[int] = mapped_column(primary_key=True)
    conversa_id: Mapped[int] = mapped_column(ForeignKey("conversas.id"))
    papel: Mapped[str] = mapped_column(String(20))
    texto: Mapped[str] = mapped_column(Text)

    conversa: Mapped[Conversa] = relationship(back_populates="mensagens")


class Fonte(Base):
    __tablename__ = "fontes"

    id: Mapped[int] = mapped_column(primary_key=True)
    materia_id: Mapped[int] = mapped_column(ForeignKey("materias.id"))
    nome: Mapped[str] = mapped_column(String(150))
    tipo: Mapped[str] = mapped_column(String(80))
    tamanho: Mapped[int]
    dados: Mapped[bytes] = mapped_column(LargeBinary)

    materia: Mapped[Materia] = relationship(back_populates="fontes")
