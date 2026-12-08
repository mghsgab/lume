from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from .frentes import buscar_frente

router = APIRouter(prefix="/atividades", tags=["Atividades"])


def buscar_atividade(db: Session, atividade_id: int) -> models.Atividade:
    atividade = db.get(models.Atividade, atividade_id)
    if atividade is None:
        raise HTTPException(404, "Atividade não encontrada")
    return atividade


@router.get("", response_model=list[schemas.AtividadeOut])
def listar(
    frente_id: int | None = None,
    status: schemas.Status | None = None,
    db: Session = Depends(get_db),
):
    consulta = select(models.Atividade).order_by(models.Atividade.prazo.is_(None), models.Atividade.prazo)
    if frente_id is not None:
        consulta = consulta.where(models.Atividade.frente_id == frente_id)
    if status is not None:
        consulta = consulta.where(models.Atividade.status == status)
    return db.scalars(consulta).all()


@router.get("/{atividade_id}", response_model=schemas.AtividadeOut)
def obter(atividade_id: int, db: Session = Depends(get_db)):
    return buscar_atividade(db, atividade_id)


@router.post("", response_model=schemas.AtividadeOut, status_code=201)
def criar(dados: schemas.AtividadeCreate, db: Session = Depends(get_db)):
    buscar_frente(db, dados.frente_id)
    atividade = models.Atividade(**dados.model_dump())
    db.add(atividade)
    db.commit()
    db.refresh(atividade)
    return atividade


@router.patch("/{atividade_id}", response_model=schemas.AtividadeOut)
def editar(atividade_id: int, dados: schemas.AtividadeUpdate, db: Session = Depends(get_db)):
    atividade = buscar_atividade(db, atividade_id)
    mudancas = dados.model_dump(exclude_unset=True)

    if "frente_id" in mudancas:
        buscar_frente(db, mudancas["frente_id"])

    for campo, valor in mudancas.items():
        setattr(atividade, campo, valor)

    db.commit()
    db.refresh(atividade)
    return atividade


@router.delete("/{atividade_id}", status_code=204)
def apagar(atividade_id: int, db: Session = Depends(get_db)):
    db.delete(buscar_atividade(db, atividade_id))
    db.commit()
    return Response(status_code=204)
