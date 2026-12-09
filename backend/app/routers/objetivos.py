from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/objetivos", tags=["Desenvolvimento"])


def buscar_objetivo(db: Session, objetivo_id: int) -> models.Objetivo:
    objetivo = db.get(models.Objetivo, objetivo_id)
    if objetivo is None:
        raise HTTPException(404, "Objetivo não encontrado")
    return objetivo


@router.get("", response_model=list[schemas.ObjetivoOut])
def listar(db: Session = Depends(get_db)):
    return db.scalars(select(models.Objetivo).order_by(models.Objetivo.id)).all()


@router.get("/{objetivo_id}", response_model=schemas.ObjetivoOut)
def obter(objetivo_id: int, db: Session = Depends(get_db)):
    return buscar_objetivo(db, objetivo_id)


@router.post("", response_model=schemas.ObjetivoOut, status_code=201)
def criar(dados: schemas.ObjetivoCreate, db: Session = Depends(get_db)):
    objetivo = models.Objetivo(**dados.model_dump())
    db.add(objetivo)
    db.commit()
    db.refresh(objetivo)
    return objetivo


@router.patch("/{objetivo_id}", response_model=schemas.ObjetivoOut)
def editar(objetivo_id: int, dados: schemas.ObjetivoUpdate, db: Session = Depends(get_db)):
    objetivo = buscar_objetivo(db, objetivo_id)
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(objetivo, campo, valor)
    db.commit()
    db.refresh(objetivo)
    return objetivo


@router.delete("/{objetivo_id}", status_code=204)
def apagar(objetivo_id: int, db: Session = Depends(get_db)):
    # os materiais continuam na biblioteca, só perdem o vínculo com o objetivo
    db.delete(buscar_objetivo(db, objetivo_id))
    db.commit()
    return Response(status_code=204)
