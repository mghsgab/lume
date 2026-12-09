import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.preparar import preparar_banco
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
    preparar_banco(engine_teste)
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
        "categoria": "Bolsa",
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
    base = {"titulo": "Hackathon", "categoria": "Evento"}
    assert client.post("/oportunidades", json={**base, "link": "não é link"}).status_code == 422
    assert client.post("/oportunidades", json={**base, "categoria": ""}).status_code == 422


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
    assert client.get("/agenda").json()["conectado"] is False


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


# ---------- Desenvolvimento e Biblioteca ----------

def test_objetivo_com_materiais(client):
    objetivo = client.post("/objetivos", json={"titulo": "Aprender análise de dados"})
    assert objetivo.status_code == 201
    oid = objetivo.json()["id"]

    curso = client.post("/materiais", json={"titulo": "Curso de Excel", "tipo": "Curso", "objetivo_id": oid})
    assert curso.status_code == 201
    assert curso.json()["objetivo"]["titulo"] == "Aprender análise de dados"

    client.patch(f"/materiais/{curso.json()['id']}", json={"status": "concluido"})
    materiais = client.get(f"/objetivos/{oid}").json()["materiais"]
    assert [m["status"] for m in materiais] == ["concluido"]


def test_apagar_objetivo_mantem_material(client):
    oid = client.post("/objetivos", json={"titulo": "Estatística"}).json()["id"]
    mid = client.post("/materiais", json={"titulo": "Livro de estatística", "tipo": "Livro", "objetivo_id": oid}).json()["id"]

    assert client.delete(f"/objetivos/{oid}").status_code == 204
    material = client.get(f"/materiais/{mid}").json()
    assert material["objetivo_id"] is None


def test_material_invalido(client):
    assert client.post("/materiais", json={"titulo": "Algo", "tipo": ""}).status_code == 422
    assert client.post("/materiais", json={"titulo": "Algo", "tipo": "Livro", "objetivo_id": 999}).status_code == 404
    assert client.get("/objetivos/999").status_code == 404


# ---------- Assistente ----------







# ---------- Frentes ligadas ao Google Calendar ----------

ICS_CITI = b"""BEGIN:VCALENDAR
VERSION:2.0
X-WR-CALNAME:CITi
BEGIN:VEVENT
UID:c1
SUMMARY:Reuniao de squad
DTSTART:20261210T200000Z
DTEND:20261210T210000Z
END:VEVENT
END:VCALENDAR
"""


def test_frente_criada_pela_agenda_do_google(client, monkeypatch):
    from app.routers import agenda

    monkeypatch.delenv("LUME_ICAL_URL", raising=False)
    monkeypatch.setattr(agenda, "baixar_ics", lambda url: ICS_CITI)

    criada = client.post("/frentes", json={"categoria": "empresa_junior", "cor": "coral",
                                           "ical_url": "https://calendar.google.com/x/basic.ics"})
    assert criada.status_code == 201
    assert criada.json()["nome"] == "CITi"
    assert criada.json()["agenda_conectada"] is True
    assert "ical_url" not in criada.json()

    eventos = client.get("/agenda?inicio=2026-12-08&fim=2026-12-14").json()["eventos"]
    assert eventos[0]["titulo"] == "Reuniao de squad"
    assert eventos[0]["frente"] == {"id": criada.json()["id"], "nome": "CITi", "cor": "coral"}


def test_frente_sem_nome_e_sem_agenda_da_422(client):
    assert client.post("/frentes", json={"categoria": "pessoal"}).status_code == 422


def test_desconectar_agenda_da_frente(client, frente, monkeypatch):
    from app.routers import agenda

    monkeypatch.setattr(agenda, "baixar_ics", lambda url: ICS_CITI)
    client.patch(f"/frentes/{frente['id']}", json={"ical_url": "https://calendar.google.com/x/basic.ics"})
    assert client.get(f"/frentes/{frente['id']}").json()["agenda_conectada"] is True
    client.patch(f"/frentes/{frente['id']}", json={"ical_url": None, "cor": "sage"})
    resposta = client.get(f"/frentes/{frente['id']}").json()
    assert resposta["agenda_conectada"] is False
    assert resposta["cor"] == "sage"


# ---------- Categorias ----------

def test_categorias_padrao_e_renomear(client):
    categorias = client.get("/categorias?area=oportunidade").json()
    assert "Estágio" in [c["nome"] for c in categorias]

    client.post("/oportunidades", json={"titulo": "Vaga de dados", "categoria": "Estágio"})
    estagio = next(c for c in categorias if c["nome"] == "Estágio")
    assert client.patch(f"/categorias/{estagio['id']}", json={"nome": "Estágio e trainee"}).status_code == 200
    assert client.get("/oportunidades").json()[0]["categoria"] == "Estágio e trainee"


def test_criar_apagar_categoria(client):
    nova = client.post("/categorias", json={"area": "material", "nome": "Podcast"})
    assert nova.status_code == 201
    assert client.post("/categorias", json={"area": "material", "nome": "Podcast"}).status_code == 409

    client.post("/materiais", json={"titulo": "Café com dados", "tipo": "Podcast"})
    assert client.delete(f"/categorias/{nova.json()['id']}").status_code == 204
    assert client.get("/materiais").json()[0]["tipo"] == "Sem categoria"
    assert client.delete("/categorias/999").status_code == 404


def test_agenda_nao_repete_eventos(client, monkeypatch):
    from app.routers import agenda

    monkeypatch.setenv("LUME_ICAL_URL", "https://calendar.google.com/x/principal.ics")
    monkeypatch.setattr(agenda, "baixar_ics", lambda url: ICS_CITI)
    client.post("/frentes", json={"categoria": "empresa_junior", "ical_url": "https://calendar.google.com/x/citi.ics"})

    eventos = client.get("/agenda?inicio=2026-12-08&fim=2026-12-14").json()["eventos"]
    assert len(eventos) == 1
    assert eventos[0]["frente"]["nome"] == "CITi"


def test_assistente_escolhe_modelo_flash(monkeypatch):
    from app.routers import assistente

    monkeypatch.delenv("LUME_GEMINI_MODELO", raising=False)
    assistente._modelo_escolhido.clear()
    monkeypatch.setattr(assistente, "modelos_disponiveis", lambda chave: [
        "gemini-2.5-flash", "gemini-3.7-flash-preview-11", "gemini-3.7-flash", "gemini-3.7-flash-lite",
        "gemini-3.7-pro", "gemini-3.7-flash-image",
    ])
    assert assistente.escolher_modelo("chave") == "gemini-3.7-flash"
    assert assistente.candidatos_de_modelo("chave")[:3] == ["gemini-3.7-flash", "gemini-2.5-flash", "gemini-3.7-flash-preview-11"]



# ---------- Assistente: matérias, conversas e fontes ----------

DIAGNOSTICO = {
    "nome": "Cálculo 1", "objetivo": "prova", "data_prova": "2026-12-20", "horas_semana": 6,
    "nivel": "travo", "conteudos": "derivadas e integrais", "dificuldades": "regra da cadeia", "estilo": ["exemplos", "exercicios"],
}


@pytest.fixture
def gemini(monkeypatch):
    """Troca o Gemini por uma resposta falsa e guarda o que foi enviado."""
    from app.routers import assistente

    monkeypatch.setenv("LUME_GEMINI_KEY", "chave-de-teste")
    enviado = {}

    def falso(instrucoes, conteudos):
        enviado["instrucoes"], enviado["conteudos"] = instrucoes, conteudos
        return "## Diagnóstico\nVamos com calma."

    monkeypatch.setattr(assistente, "chamar_gemini", falso)
    return enviado


def test_criar_materia_gera_plano_e_primeira_conversa(client, gemini):
    resposta = client.post("/materias", json=DIAGNOSTICO)
    assert resposta.status_code == 201
    dados = resposta.json()
    assert dados["materia"]["plano"].startswith("## Diagnóstico")
    assert "regra da cadeia" in gemini["conteudos"][-1]["parts"][-1]["text"]

    conversa = client.get(f"/conversas/{dados['conversa_id']}").json()
    assert conversa["titulo"] == "Plano de estudos"
    assert conversa["mensagens"][0]["papel"] == "assistente"


def test_materia_sem_chave_e_criada_com_aviso(client, monkeypatch):
    monkeypatch.delenv("LUME_GEMINI_KEY", raising=False)
    dados = client.post("/materias", json=DIAGNOSTICO).json()
    assert dados["materia"]["plano"] is None
    assert "não foi gerado" in dados["aviso"]


def test_diagnostico_invalido(client):
    assert client.post("/materias", json={**DIAGNOSTICO, "nivel": "mais_ou_menos"}).status_code == 422
    assert client.post("/materias", json={**DIAGNOSTICO, "horas_semana": 0}).status_code == 422


def test_conversa_guarda_historico_e_envia_fontes(client, gemini):
    import base64

    materia = client.post("/materias", json=DIAGNOSTICO).json()["materia"]
    foto = base64.b64encode(b"imagem-falsa").decode()
    fonte = client.post(f"/materias/{materia['id']}/fontes", json={"nome": "caderno.png", "tipo": "image/png", "dados_base64": foto})
    assert fonte.status_code == 201

    conversa = client.post("/conversas", json={"materia_id": materia["id"]}).json()
    resposta = client.post(f"/conversas/{conversa['id']}/mensagens", json={"texto": "Me faz perguntas sobre o caderno"})
    assert resposta.status_code == 201
    assert resposta.json()["titulo"] == "Me faz perguntas sobre o caderno"
    assert [m["papel"] for m in resposta.json()["mensagens"]] == ["usuario", "assistente"]

    partes = gemini["conteudos"][-1]["parts"]
    assert partes[1]["inlineData"]["mimeType"] == "image/png"
    assert "Cálculo 1" in gemini["instrucoes"]

    titulos = [c["titulo"] for c in client.get("/conversas").json()]
    assert "Me faz perguntas sobre o caderno" in titulos


def test_fonte_invalida(client, gemini):
    materia = client.post("/materias", json=DIAGNOSTICO).json()["materia"]
    url = f"/materias/{materia['id']}/fontes"
    assert client.post(url, json={"nome": "a.exe", "tipo": "application/x-msdownload", "dados_base64": "YQ=="}).status_code == 422
    assert client.post(url, json={"nome": "a.png", "tipo": "image/png", "dados_base64": "não é base64"}).status_code == 422
    assert client.post("/materias/999/fontes", json={"nome": "a.png", "tipo": "image/png", "dados_base64": "YQ=="}).status_code == 404


def test_erro_do_gemini_nao_salva_mensagem(client, monkeypatch):
    from app.routers import assistente

    def recusa(instrucoes, conteudos):
        raise assistente.ErroGemini("A chave do Gemini não foi aceita.")

    monkeypatch.setattr(assistente, "chamar_gemini", recusa)
    conversa = client.post("/conversas", json={}).json()
    resposta = client.post(f"/conversas/{conversa['id']}/mensagens", json={"texto": "oi"})
    assert resposta.status_code == 502
    assert resposta.json()["detail"] == "A chave do Gemini não foi aceita."
    assert client.get(f"/conversas/{conversa['id']}").json()["mensagens"] == []


def test_apagar_materia_apaga_conversas(client, gemini):
    dados = client.post("/materias", json=DIAGNOSTICO).json()
    assert client.delete(f"/materias/{dados['materia']['id']}").status_code == 204
    assert client.get(f"/conversas/{dados['conversa_id']}").status_code == 404


def test_gemini_ocupado_tenta_outro_modelo(monkeypatch):
    import httpx
    from app.routers import assistente

    monkeypatch.setenv("LUME_GEMINI_KEY", "chave")
    monkeypatch.delenv("LUME_GEMINI_MODELO", raising=False)
    monkeypatch.setattr(assistente.time, "sleep", lambda s: None)
    monkeypatch.setattr(assistente, "candidatos_de_modelo", lambda chave: ["ocupado", "livre"])
    tentados = []

    def post(url, **kwargs):
        tentados.append(url)
        if "ocupado" in url:
            return httpx.Response(503, json={"error": {"message": "high demand"}})
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "Oi!"}]}}]})

    monkeypatch.setattr(assistente.httpx, "post", post)
    assert assistente.chamar_gemini("instrucoes", [{"role": "user", "parts": [{"text": "oi"}]}]) == "Oi!"
    assert len(tentados) == 2