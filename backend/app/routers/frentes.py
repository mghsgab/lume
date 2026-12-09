import httpx
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from . import agenda

router = APIRouter(prefix="/frentes", tags=["Frentes"])


def buscar_frente(db: Session, frente_id: int) -> models.Frente:
    frente = db.get(models.Frente, frente_id)
    if frente is None:
        raise HTTPException(404, "Frente não encontrada")
    return frente


def conferir_agenda(url: str) -> str | None:
    # Testa o link antes de salvar e devolve o nome da agenda no Google
    try:
        return agenda.nome_da_agenda(url)
    except (httpx.HTTPError, ValueError):
        raise HTTPException(422, "Não consegui ler essa agenda. Confira o endereço secreto no formato iCal.")


@router.get("", response_model=list[schemas.FrenteOut])
def listar(db: Session = Depends(get_db)):
    return db.scalars(select(models.Frente).order_by(models.Frente.nome)).all()


@router.get("/{frente_id}", response_model=schemas.FrenteOut)
def obter(frente_id: int, db: Session = Depends(get_db)):
    return buscar_frente(db, frente_id)


@router.post("", response_model=schemas.FrenteOut, status_code=201)
def criar(dados: schemas.FrenteCreate, db: Session = Depends(get_db)):
    valores = dados.model_dump()
    if dados.ical_url:
        valores["ical_url"] = str(dados.ical_url)
        nome_google = conferir_agenda(valores["ical_url"])
        valores["nome"] = valores["nome"] or nome_google
    if not valores["nome"]:
        raise HTTPException(422, "Dê um nome para a frente")

    frente = models.Frente(**valores)
    db.add(frente)
    db.commit()
    db.refresh(frente)
    return frente


@router.patch("/{frente_id}", response_model=schemas.FrenteOut)
def editar(frente_id: int, dados: schemas.FrenteUpdate, db: Session = Depends(get_db)):
    frente = buscar_frente(db, frente_id)
    mudancas = dados.model_dump(exclude_unset=True)

    if mudancas.get("ical_url"):
        mudancas["ical_url"] = str(mudancas["ical_url"])
        conferir_agenda(mudancas["ical_url"])
    if "nome" in mudancas and not mudancas["nome"]:
        del mudancas["nome"]

    for campo, valor in mudancas.items():
        setattr(frente, campo, valor)
    db.commit()
    db.refresh(frente)
    return frente


@router.delete("/{frente_id}", status_code=204)
def apagar(frente_id: int, db: Session = Depends(get_db)):
    db.delete(buscar_frente(db, frente_id))
    db.commit()
    return Response(status_code=204)
