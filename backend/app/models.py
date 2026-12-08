from datetime import date

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Frente(Base):
    __tablename__ = "frentes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(80))
    categoria: Mapped[str] = mapped_column(String(30))
    cor: Mapped[str] = mapped_column(String(20))

    atividades: Mapped[list["Atividade"]] = relationship(
        back_populates="frente", cascade="all, delete-orphan"
    )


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
