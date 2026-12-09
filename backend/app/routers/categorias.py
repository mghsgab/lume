from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/categorias", tags=["Categorias"])

SEM_CATEGORIA = "Sem categoria"


def coluna_da_area(area: str):
    # cada área guarda o nome da categoria numa coluna de texto
    if area == "oportunidade":
        return models.Oportunidade, models.Oportunidade.categoria
    return models.Material, models.Material.tipo


def buscar_categoria(db: Session, categoria_id: int) -> models.Categoria:
    categoria = db.get(models.Categoria, categoria_id)
    if categoria is None:
        raise HTTPException(404, "Categoria não encontrada")
    return categoria


def checar_repetida(db: Session, area: str, nome: str):
    repetida = db.scalar(
        select(models.Categoria).where(models.Categoria.area == area, models.Categoria.nome == nome)
    )
    if repetida:
        raise HTTPException(409, f'Já existe a categoria "{nome}"')


@router.get("", response_model=list[schemas.CategoriaOut])
def listar(area: schemas.AreaCategoria, db: Session = Depends(get_db)):
    return db.scalars(select(models.Categoria).where(models.Categoria.area == area).order_by(models.Categoria.id)).all()


@router.post("", response_model=schemas.CategoriaOut, status_code=201)
def criar(dados: schemas.CategoriaCreate, db: Session = Depends(get_db)):
    nome = dados.nome.strip()
    checar_repetida(db, dados.area, nome)
    categoria = models.Categoria(area=dados.area, nome=nome)
    db.add(categoria)
    db.commit()
    db.refresh(categoria)
    return categoria


@router.patch("/{categoria_id}", response_model=schemas.CategoriaOut)
def renomear(categoria_id: int, dados: schemas.CategoriaUpdate, db: Session = Depends(get_db)):
    categoria = buscar_categoria(db, categoria_id)
    novo = dados.nome.strip()
    if novo != categoria.nome:
        checar_repetida(db, categoria.area, novo)
        tabela, coluna = coluna_da_area(categoria.area)
        db.execute(update(tabela).where(coluna == categoria.nome).values({coluna.key: novo}))
        categoria.nome = novo
    db.commit()
    db.refresh(categoria)
    return categoria


@router.delete("/{categoria_id}", status_code=204)
def apagar(categoria_id: int, db: Session = Depends(get_db)):
    categoria = buscar_categoria(db, categoria_id)
    tabela, coluna = coluna_da_area(categoria.area)
    db.execute(update(tabela).where(coluna == categoria.nome).values({coluna.key: SEM_CATEGORIA}))
    db.delete(categoria)
    db.commit()
    return Response(status_code=204)
