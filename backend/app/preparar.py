from sqlalchemy import inspect, select, text, update
from sqlalchemy.orm import Session

from . import models
from .database import Base

CATEGORIAS_PADRAO = {
    "oportunidade": ["Estágio", "Bolsa", "Evento", "Curso", "Monitoria", "Extensão", "Liga", "Outro"],
    "material": ["Curso", "Livro", "Vídeo", "Artigo", "Tutorial", "Outro"],
}

# Nomes antigos (da primeira versão) -> nomes exibidos
NOMES_ANTIGOS = {
    "estagio": "Estágio", "bolsa": "Bolsa", "evento": "Evento", "curso": "Curso",
    "monitoria": "Monitoria", "extensao": "Extensão", "liga": "Liga", "outro": "Outro",
    "livro": "Livro", "video": "Vídeo", "artigo": "Artigo", "tutorial": "Tutorial",
}


def preparar_banco(engine):
    """Cria as tabelas que faltam e atualiza um lume.db de versões anteriores sem apagar dados."""
    Base.metadata.create_all(bind=engine)

    colunas = [c["name"] for c in inspect(engine).get_columns("frentes")]
    if "ical_url" not in colunas:
        with engine.begin() as conexao:
            conexao.execute(text("ALTER TABLE frentes ADD COLUMN ical_url VARCHAR(500)"))

    with Session(engine) as db:
        for antigo, novo in NOMES_ANTIGOS.items():
            db.execute(update(models.Oportunidade).where(models.Oportunidade.categoria == antigo).values(categoria=novo))
            db.execute(update(models.Material).where(models.Material.tipo == antigo).values(tipo=novo))

        for area, nomes in CATEGORIAS_PADRAO.items():
            existe = db.scalar(select(models.Categoria).where(models.Categoria.area == area))
            if existe is None:
                db.add_all(models.Categoria(area=area, nome=nome) for nome in nomes)
        db.commit()
