from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/oportunidades", tags=["Oportunidades"])


def para_banco(dados: dict) -> dict:
    # o Pydantic valida o link como HttpUrl, mas o banco guarda texto
    if dados.get("link") is not None:
        dados["link"] = str(dados["link"])
    return dados


def buscar_oportunidade(db: Session, oportunidade_id: int) -> models.Oportunidade:
    oportunidade = db.get(models.Oportunidade, oportunidade_id)
    if oportunidade is None:
        raise HTTPException(404, "Oportunidade não encontrada")
    return oportunidade


@router.get("", response_model=list[schemas.OportunidadeOut])
def listar(db: Session = Depends(get_db)):
    consulta = select(models.Oportunidade).order_by(
        models.Oportunidade.prazo_inscricao.is_(None), models.Oportunidade.prazo_inscricao
    )
    return db.scalars(consulta).all()


@router.get("/{oportunidade_id}", response_model=schemas.OportunidadeOut)
def obter(oportunidade_id: int, db: Session = Depends(get_db)):
    return buscar_oportunidade(db, oportunidade_id)


@router.post("", response_model=schemas.OportunidadeOut, status_code=201)
def criar(dados: schemas.OportunidadeCreate, db: Session = Depends(get_db)):
    oportunidade = models.Oportunidade(**para_banco(dados.model_dump()))
    db.add(oportunidade)
    db.commit()
    db.refresh(oportunidade)
    return oportunidade


@router.patch("/{oportunidade_id}", response_model=schemas.OportunidadeOut)
def editar(oportunidade_id: int, dados: schemas.OportunidadeUpdate, db: Session = Depends(get_db)):
    oportunidade = buscar_oportunidade(db, oportunidade_id)
    for campo, valor in para_banco(dados.model_dump(exclude_unset=True)).items():
        setattr(oportunidade, campo, valor)
    db.commit()
    db.refresh(oportunidade)
    return oportunidade


@router.delete("/{oportunidade_id}", status_code=204)
def apagar(oportunidade_id: int, db: Session = Depends(get_db)):
    db.delete(buscar_oportunidade(db, oportunidade_id))
    db.commit()
    return Response(status_code=204)
