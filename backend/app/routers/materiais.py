from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from .objetivos import buscar_objetivo

router = APIRouter(prefix="/materiais", tags=["Biblioteca"])


def buscar_material(db: Session, material_id: int) -> models.Material:
    material = db.get(models.Material, material_id)
    if material is None:
        raise HTTPException(404, "Material não encontrado")
    return material


def para_banco(db: Session, dados: dict) -> dict:
    if dados.get("link") is not None:
        dados["link"] = str(dados["link"])
    if dados.get("objetivo_id") is not None:
        buscar_objetivo(db, dados["objetivo_id"])
    return dados


@router.get("", response_model=list[schemas.MaterialOut])
def listar(
    tipo: str | None = None,
    objetivo_id: int | None = None,
    db: Session = Depends(get_db),
):
    consulta = select(models.Material).order_by(models.Material.id.desc())
    if tipo is not None:
        consulta = consulta.where(models.Material.tipo == tipo)
    if objetivo_id is not None:
        consulta = consulta.where(models.Material.objetivo_id == objetivo_id)
    return db.scalars(consulta).all()


@router.get("/{material_id}", response_model=schemas.MaterialOut)
def obter(material_id: int, db: Session = Depends(get_db)):
    return buscar_material(db, material_id)


@router.post("", response_model=schemas.MaterialOut, status_code=201)
def criar(dados: schemas.MaterialCreate, db: Session = Depends(get_db)):
    material = models.Material(**para_banco(db, dados.model_dump()))
    db.add(material)
    db.commit()
    db.refresh(material)
    return material


@router.patch("/{material_id}", response_model=schemas.MaterialOut)
def editar(material_id: int, dados: schemas.MaterialUpdate, db: Session = Depends(get_db)):
    material = buscar_material(db, material_id)
    for campo, valor in para_banco(db, dados.model_dump(exclude_unset=True)).items():
        setattr(material, campo, valor)
    db.commit()
    db.refresh(material)
    return material


@router.delete("/{material_id}", status_code=204)
def apagar(material_id: int, db: Session = Depends(get_db)):
    db.delete(buscar_material(db, material_id))
    db.commit()
    return Response(status_code=204)
