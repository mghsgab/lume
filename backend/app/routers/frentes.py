from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/frentes", tags=["Frentes"])


def buscar_frente(db: Session, frente_id: int) -> models.Frente:
    frente = db.get(models.Frente, frente_id)
    if frente is None:
        raise HTTPException(404, "Frente não encontrada")
    return frente


@router.get("", response_model=list[schemas.FrenteOut])
def listar(db: Session = Depends(get_db)):
    return db.scalars(select(models.Frente).order_by(models.Frente.nome)).all()


@router.get("/{frente_id}", response_model=schemas.FrenteOut)
def obter(frente_id: int, db: Session = Depends(get_db)):
    return buscar_frente(db, frente_id)


@router.post("", response_model=schemas.FrenteOut, status_code=201)
def criar(dados: schemas.FrenteCreate, db: Session = Depends(get_db)):
    frente = models.Frente(**dados.model_dump())
    db.add(frente)
    db.commit()
    db.refresh(frente)
    return frente


@router.put("/{frente_id}", response_model=schemas.FrenteOut)
def editar(frente_id: int, dados: schemas.FrenteCreate, db: Session = Depends(get_db)):
    frente = buscar_frente(db, frente_id)
    for campo, valor in dados.model_dump().items():
        setattr(frente, campo, valor)
    db.commit()
    db.refresh(frente)
    return frente


@router.delete("/{frente_id}", status_code=204)
def apagar(frente_id: int, db: Session = Depends(get_db)):
    db.delete(buscar_frente(db, frente_id))
    db.commit()
    return Response(status_code=204)
