"""Preenche o banco com dados de EXEMPLO para demonstrar o LUME.

Uso (com a API parada ou rodando, tanto faz):
    python seed.py

Pede confirmação, apaga o que houver no lume.db e cria frentes, atividades e oportunidades fictícias,
com prazos contados a partir de hoje.
"""
from datetime import date, timedelta

from app.database import Base, SessionLocal, engine
from app.preparar import preparar_banco
from app.models import Atividade, Frente, Material, Objetivo, Oportunidade


def daqui(dias):
    return date.today() + timedelta(days=dias)


if input("Isso apaga TODOS os dados do lume.db. Digite SIM para continuar: ").strip() != "SIM":
    print("Cancelado.")
    raise SystemExit

Base.metadata.drop_all(bind=engine)
preparar_banco(engine)

with SessionLocal() as db:
    calculo = Frente(nome="Cálculo 1", categoria="graduacao", cor="lilac")
    citi = Frente(nome="CITi", categoria="empresa_junior", cor="butter")
    pesquisa = Frente(nome="Pesquisa", categoria="pesquisa", cor="mint")
    liga = Frente(nome="Liga acadêmica", categoria="liga", cor="rose")
    db.add_all([calculo, citi, pesquisa, liga])
    db.flush()

    db.add_all([
        Atividade(titulo="Lista 5 de integrais", prioridade="alta", prazo=daqui(2), frente_id=calculo.id),
        Atividade(titulo="Revisar integração por partes", prazo=daqui(5), frente_id=calculo.id),
        Atividade(titulo="Entrevistas de discovery", status="fazendo", prazo=daqui(3), frente_id=citi.id),
        Atividade(titulo="Ler artigo da pesquisa", status="fazendo", prazo=daqui(6), frente_id=pesquisa.id),
        Atividade(titulo="Relatório parcial", status="feito", prazo=daqui(-2), frente_id=pesquisa.id),
        Atividade(titulo="Preparar oficina", prioridade="baixa", prazo=daqui(12), frente_id=liga.id),
        Oportunidade(titulo="Bolsa de iniciação científica", organizacao="CIn-UFPE", categoria="Bolsa",
                     prazo_inscricao=daqui(9)),
        Oportunidade(titulo="Estágio em dados", categoria="Estágio", prazo_inscricao=daqui(30),
                     status="vou_me_inscrever"),
        Oportunidade(titulo="Hackathon de IA", categoria="Evento", prazo_inscricao=daqui(4)),
    ])
    dados = Objetivo(titulo="Aprender análise de dados", descricao="Base para estágio em dados e para a pesquisa")
    entrevistas = Objetivo(titulo="Preparação para entrevistas")
    db.add_all([dados, entrevistas])
    db.flush()

    db.add_all([
        Material(titulo="Curso de Excel", tipo="Curso", status="concluido", objetivo_id=dados.id),
        Material(titulo="Estatística básica", tipo="Vídeo", status="fazendo", objetivo_id=dados.id),
        Material(titulo="Practical Statistics for Data Scientists", tipo="Livro", objetivo_id=dados.id),
        Material(titulo="Introdução ao Power BI", tipo="Tutorial", objetivo_id=dados.id),
        Material(titulo="Perguntas comportamentais (STAR)", tipo="Artigo", objetivo_id=entrevistas.id),
        Material(titulo="Referências de dashboards", tipo="Outro"),
    ])
    db.commit()

print("Dados de exemplo criados.")
