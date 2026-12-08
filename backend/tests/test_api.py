import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

engine_teste = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
SessionTeste = sessionmaker(bind=engine_teste, autoflush=False)


def get_db_teste():
    db = SessionTeste()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = get_db_teste


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine_teste)
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine_teste)


@pytest.fixture
def frente(client):
    return client.post("/frentes", json={"nome": "Cálculo 1", "categoria": "graduacao"}).json()


def nova_atividade(client, frente_id, **extra):
    dados = {"titulo": "Lista 3", "prazo": "2026-12-15", "frente_id": frente_id}
    dados.update(extra)
    return client.post("/atividades", json=dados)


# ---------- Atividades ----------

def test_criar_atividade_comeca_em_a_fazer(client, frente):
    resposta = nova_atividade(client, frente["id"])
    assert resposta.status_code == 201
    assert resposta.json()["status"] == "a_fazer"
    assert resposta.json()["frente"]["nome"] == "Cálculo 1"


def test_listar_e_buscar_atividade(client, frente):
    atividade = nova_atividade(client, frente["id"]).json()
    assert len(client.get("/atividades").json()) == 1
    assert client.get(f"/atividades/{atividade['id']}").json()["titulo"] == "Lista 3"


def test_mover_no_quadro(client, frente):
    atividade = nova_atividade(client, frente["id"]).json()
    resposta = client.patch(f"/atividades/{atividade['id']}", json={"status": "fazendo"})
    assert resposta.status_code == 200
    assert resposta.json()["status"] == "fazendo"
    assert resposta.json()["titulo"] == "Lista 3"


def test_filtrar_por_frente_e_status(client, frente):
    citi = client.post("/frentes", json={"nome": "CITi", "categoria": "empresa_junior"}).json()
    nova_atividade(client, frente["id"])
    nova_atividade(client, citi["id"], titulo="Discovery do cliente", status="fazendo")

    por_frente = client.get(f"/atividades?frente_id={citi['id']}").json()
    assert [a["titulo"] for a in por_frente] == ["Discovery do cliente"]
    assert len(client.get("/atividades?status=a_fazer").json()) == 1


def test_apagar_atividade(client, frente):
    atividade = nova_atividade(client, frente["id"]).json()
    assert client.delete(f"/atividades/{atividade['id']}").status_code == 204
    assert client.get(f"/atividades/{atividade['id']}").status_code == 404


def test_atividade_inexistente_da_404(client, frente):
    assert client.get("/atividades/999").status_code == 404
    assert client.patch("/atividades/999", json={"status": "feito"}).status_code == 404
    assert client.delete("/atividades/999").status_code == 404
    assert nova_atividade(client, 999).status_code == 404


def test_atividade_invalida_da_422(client, frente):
    assert nova_atividade(client, frente["id"], titulo="a").status_code == 422
    assert nova_atividade(client, frente["id"], status="parado").status_code == 422
    assert nova_atividade(client, frente["id"], prioridade="urgente").status_code == 422
    assert nova_atividade(client, frente["id"], prazo="amanhã").status_code == 422


# ---------- Frentes ----------

def test_frente_invalida_da_422(client):
    assert client.post("/frentes", json={"nome": "X", "categoria": "graduacao"}).status_code == 422
    assert client.post("/frentes", json={"nome": "Liga", "categoria": "festa"}).status_code == 422


def test_apagar_frente_apaga_atividades(client, frente):
    nova_atividade(client, frente["id"])
    assert client.delete(f"/frentes/{frente['id']}").status_code == 204
    assert client.get("/atividades").json() == []


# ---------- Oportunidades ----------

def test_crud_oportunidade(client):
    dados = {
        "titulo": "Bolsa de iniciação científica",
        "categoria": "bolsa",
        "prazo_inscricao": "2027-01-20",
        "link": "https://example.com/edital",
    }
    criada = client.post("/oportunidades", json=dados)
    assert criada.status_code == 201
    assert criada.json()["status"] == "avaliar"
    oid = criada.json()["id"]

    editada = client.patch(f"/oportunidades/{oid}", json={"status": "inscrita"})
    assert editada.json()["status"] == "inscrita"

    assert client.delete(f"/oportunidades/{oid}").status_code == 204
    assert client.get(f"/oportunidades/{oid}").status_code == 404


def test_oportunidade_invalida_da_422(client):
    base = {"titulo": "Hackathon", "categoria": "evento"}
    assert client.post("/oportunidades", json={**base, "link": "não é link"}).status_code == 422
    assert client.post("/oportunidades", json={**base, "categoria": "festa"}).status_code == 422


# ---------- Agenda ----------

ICS_EXEMPLO = b"""BEGIN:VCALENDAR
VERSION:2.0
BEGIN:VEVENT
UID:1
SUMMARY:Aula de Calculo
DTSTART:20261208T130000Z
DTEND:20261208T150000Z
RRULE:FREQ=WEEKLY;COUNT=3
END:VEVENT
BEGIN:VEVENT
UID:2
SUMMARY:Aula de Pitch
DTSTART;VALUE=DATE:20261209
DTEND;VALUE=DATE:20261210
END:VEVENT
END:VCALENDAR
"""


def test_agenda_sem_link_configurado(client, monkeypatch):
    monkeypatch.delenv("LUME_ICAL_URL", raising=False)
    assert client.get("/agenda").json() == {"conectado": False, "eventos": []}


def test_agenda_le_eventos_e_repeticoes(client, monkeypatch):
    from app.routers import agenda

    monkeypatch.setenv("LUME_ICAL_URL", "https://exemplo.com/agenda.ics")
    monkeypatch.setattr(agenda, "baixar_ics", lambda url: ICS_EXEMPLO)

    resposta = client.get("/agenda?inicio=2026-12-08&fim=2026-12-16").json()
    titulos = [e["titulo"] for e in resposta["eventos"]]
    assert resposta["conectado"] is True
    assert titulos.count("Aula de Calculo") == 2
    assert "Aula de Pitch" in titulos


def test_agenda_periodo_invertido_da_422(client, monkeypatch):
    monkeypatch.setenv("LUME_ICAL_URL", "https://exemplo.com/agenda.ics")
    assert client.get("/agenda?inicio=2026-12-10&fim=2026-12-01").status_code == 422
