import base64
import json
import os
import re
import time
from datetime import date, datetime
from typing import Literal

import httpx
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db

router = APIRouter(tags=["Assistente IA"])

API_GEMINI = "https://generativelanguage.googleapis.com/v1beta"
_modelo_escolhido: dict[str, str] = {}

TIPOS_ACEITOS = {"image/png", "image/jpeg", "image/webp", "image/heic", "application/pdf", "text/plain", "text/markdown"}
LIMITE_FONTE = 10 * 1024 * 1024
LIMITE_MATERIA = 20 * 1024 * 1024

INSTRUCOES = """Você é o assistente do LUME, uma plataforma que ajuda uma estudante universitária a organizar a graduação, as atividades extracurriculares e os estudos.

Como professor:
- Explique devagar, um conceito por vez, em português simples, como uma boa professora particular.
- Comece pela intuição com um exemplo do dia a dia; só depois a definição e a fórmula.
- Resolva um exemplo passo a passo, numerando os passos.
- Termine com 1 a 3 exercícios em ordem de dificuldade e peça para ela tentar antes de ver a resposta. Não dê as respostas na mesma mensagem.
- Quando ela mandar uma resposta, corrija com gentileza: diga o que acertou, onde errou e por quê, e proponha o próximo exercício.
- Se ela disser que não entendeu, explique de outro jeito, com outra analogia, e mais devagar.
- Escreva fórmulas com símbolos comuns (∫, √, x², ≤, π, →, Δ), sem LaTeX.

Fontes (como no NotebookLM):
- Quando houver fontes anexadas (fotos de caderno, PDFs, listas, slides), baseie as explicações e perguntas nelas e diga de qual fonte tirou.
- Se ela pedir perguntas sobre as fontes, faça uma pergunta por vez e espere a resposta.

Como organizador:
- Use os dados do LUME para responder sobre prazos, prioridades e o que estudar. Não invente atividades, datas ou materiais.
- Siga o plano de estudos da matéria quando houver, e diga em que ponto do plano ela está.

Use markdown: títulos curtos, listas, tabelas quando ajudarem e negrito. Seja acolhedora e direta, sem textos longos demais."""

PEDIDO_DE_PLANO = """Ela acabou de cadastrar esta matéria e respondeu o diagnóstico abaixo. Escreva, em markdown:

## Diagnóstico
3 ou 4 frases: o que ela já tem, onde estão os riscos e onde focar primeiro.

## Plano de estudos
Uma tabela semana a semana até a data da prova (ou 4 semanas, se não houver data), com conteúdos em ordem de pré-requisito e sessões curtas que caibam nas horas por semana dela. Reserve a última parte para revisão e exercícios de prova.

## Como vamos estudar
2 ou 3 frases sobre como você vai conduzir os estudos, considerando o jeito que ela prefere aprender.

## Para começar
Duas perguntas rápidas de nivelamento sobre o primeiro conteúdo do plano, para confirmar o nível dela. Peça para ela responder aqui.

Diagnóstico respondido:
{diagnostico}"""

NOMES = {
    "objetivo": {"prova": "passar na prova", "trabalho": "fazer um trabalho/projeto", "aprender": "aprender por conta própria", "revisar": "revisar o que já viu"},
    "nivel": {"nunca_vi": "nunca viu o conteúdo", "basico": "sabe o básico", "travo": "entende a teoria mas trava nos exercícios", "domino": "domina e quer aprofundar"},
}


class ErroGemini(Exception):
    pass


# ---------- Schemas ----------

class DiagnosticoIn(BaseModel):
    nome: str = Field(min_length=2, max_length=80)
    objetivo: Literal["prova", "trabalho", "aprender", "revisar"]
    data_prova: date | None = None
    horas_semana: int = Field(ge=1, le=60)
    nivel: Literal["nunca_vi", "basico", "travo", "domino"]
    conteudos: str | None = Field(default=None, max_length=3000)
    dificuldades: str | None = Field(default=None, max_length=3000)
    estilo: list[Literal["exemplos", "teoria", "exercicios", "resumos", "videos"]] = Field(default=[], max_length=5)


class FonteIn(BaseModel):
    nome: str = Field(min_length=1, max_length=150)
    tipo: str
    dados_base64: str


class FonteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    tipo: str
    tamanho: int


class MateriaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    plano: str | None
    diagnostico: dict
    fontes: list[FonteOut]


class ConversaIn(BaseModel):
    materia_id: int | None = None


class ConversaUpdate(BaseModel):
    titulo: str = Field(min_length=1, max_length=80)


class MensagemIn(BaseModel):
    texto: str = Field(min_length=1, max_length=8000)


class MensagemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    papel: Literal["usuario", "assistente"]
    texto: str


class ConversaResumo(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    titulo: str
    materia_id: int | None
    atualizada_em: datetime


class ConversaOut(ConversaResumo):
    mensagens: list[MensagemOut]


# ---------- Gemini ----------

def explicar_erro(resposta: httpx.Response) -> str:
    try:
        mensagem = resposta.json()["error"]["message"]
    except (ValueError, KeyError, TypeError):
        mensagem = resposta.text[:200]
    if resposta.status_code == 429:
        return "Limite do plano gratuito do Gemini atingido. Espere um minuto e tente de novo."
    if resposta.status_code in (400, 401, 403) and "key" in mensagem.lower():
        return "A chave do Gemini não foi aceita. Confira o LUME_GEMINI_KEY no backend/.env."
    return f"O Gemini recusou ({resposta.status_code}): {mensagem}"


def modelos_disponiveis(chave: str) -> list[str]:
    resposta = httpx.get(f"{API_GEMINI}/models", headers={"x-goog-api-key": chave}, params={"pageSize": 200}, timeout=20)
    if resposta.is_error:
        raise ErroGemini(explicar_erro(resposta))
    return [
        m["name"].removeprefix("models/")
        for m in resposta.json().get("models", [])
        if "generateContent" in m.get("supportedGenerationMethods", [])
    ]


def versao(modelo: str) -> float:
    achado = re.search(r"gemini-(\d+(?:\.\d+)?)", modelo)
    return float(achado.group(1)) if achado else 0.0


def candidatos_de_modelo(chave: str) -> list[str]:
    """Modelos para tentar, em ordem: o do .env, depois os Flash do mais novo ao mais antigo, e os Flash Lite."""
    if chave not in _modelo_escolhido:
        texto = [m for m in modelos_disponiveis(chave) if "flash" in m
                 and not any(x in m for x in ("image", "tts", "audio", "live", "embedding"))]
        if not texto:
            raise ErroGemini("Nenhum modelo Gemini Flash disponível para essa chave.")
        ordem = lambda m: ("lite" in m, "preview" in m or "exp" in m, -versao(m), len(m))
        _modelo_escolhido[chave] = sorted(texto, key=ordem)
    fixo = os.getenv("LUME_GEMINI_MODELO")
    return ([fixo] if fixo else []) + [m for m in _modelo_escolhido[chave] if m != fixo]


def escolher_modelo(chave: str) -> str:
    return candidatos_de_modelo(chave)[0]


def chamar_gemini(instrucoes: str, conteudos: list[dict]) -> str:
    chave = os.getenv("LUME_GEMINI_KEY")
    if not chave:
        raise ErroGemini("Assistente sem chave: coloque LUME_GEMINI_KEY no backend/.env")
    corpo = {"systemInstruction": {"parts": [{"text": instrucoes}]}, "contents": conteudos}

    def enviar(modelo):
        return httpx.post(f"{API_GEMINI}/models/{modelo}:generateContent",
                          headers={"x-goog-api-key": chave}, json=corpo, timeout=120)

    try:
        # Modelo ocupado (503/500) ou sumido (404): espera um pouco e tenta o próximo da lista
        for tentativa, modelo in enumerate(candidatos_de_modelo(chave)[:4]):
            resposta = enviar(modelo)
            if resposta.status_code not in (404, 500, 503):
                break
            time.sleep(1 + tentativa)
    except httpx.HTTPError:
        raise ErroGemini("Não consegui falar com o Gemini. Confira sua internet e tente de novo.")
    if resposta.status_code in (500, 503):
        raise ErroGemini("Os modelos do Gemini estão sobrecarregados agora. Espere um minuto e tente de novo.")
    if resposta.is_error:
        raise ErroGemini(explicar_erro(resposta))

    candidatos = resposta.json().get("candidates") or []
    if not candidatos:
        raise ErroGemini("O Gemini não devolveu resposta para essa mensagem. Tente escrever de outro jeito.")
    partes = candidatos[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in partes)


# ---------- Contexto ----------

def contexto_do_lume(db: Session) -> str:
    linhas = [f"Hoje é {date.today().strftime('%d/%m/%Y')}."]
    frentes = db.scalars(select(models.Frente)).all()
    linhas.append("Frentes: " + (", ".join(f.nome for f in frentes) or "nenhuma"))

    abertas = db.scalars(
        select(models.Atividade).where(models.Atividade.status != "feito").order_by(models.Atividade.prazo)
    ).all()
    linhas.append("Atividades abertas:")
    for a in abertas:
        prazo = a.prazo.strftime("%d/%m") if a.prazo else "sem prazo"
        linhas.append(f"- {a.titulo} ({a.frente.nome}, {a.status}, prioridade {a.prioridade}, prazo {prazo})")

    for o in db.scalars(select(models.Objetivo).where(models.Objetivo.status == "ativo")).all():
        materiais = ", ".join(f"{m.titulo} [{m.status}]" for m in o.materiais) or "sem materiais"
        linhas.append(f"Objetivo de aprendizado: {o.titulo}. Materiais: {materiais}")
    return "\n".join(linhas)


def texto_do_diagnostico(diagnostico: dict) -> str:
    estilos = ", ".join(diagnostico.get("estilo", [])) or "não informado"
    return "\n".join([
        f"- Matéria: {diagnostico['nome']}",
        f"- Objetivo: {NOMES['objetivo'][diagnostico['objetivo']]}",
        f"- Data da prova/entrega: {diagnostico.get('data_prova') or 'não informada'}",
        f"- Horas por semana: {diagnostico['horas_semana']}",
        f"- Nível: {NOMES['nivel'][diagnostico['nivel']]}",
        f"- Conteúdos: {diagnostico.get('conteudos') or 'não informados'}",
        f"- O que já sabe e onde trava: {diagnostico.get('dificuldades') or 'não informado'}",
        f"- Prefere aprender com: {estilos}",
    ])


def instrucoes_para(db: Session, materia: models.Materia | None) -> str:
    texto = INSTRUCOES + "\n\nDados atuais do LUME:\n" + contexto_do_lume(db)
    if materia:
        texto += f"\n\nEsta conversa é da matéria {materia.nome}.\nDiagnóstico:\n"
        texto += texto_do_diagnostico(json.loads(materia.diagnostico))
        if materia.plano:
            texto += "\n\nPlano de estudos combinado:\n" + materia.plano[:6000]
        if materia.fontes:
            texto += "\n\nFontes anexadas: " + ", ".join(f.nome for f in materia.fontes)
    return texto


def partes_das_fontes(materia: models.Materia | None) -> list[dict]:
    partes = []
    for fonte in materia.fontes if materia else []:
        if fonte.tipo.startswith("text/"):
            partes.append({"text": f"Fonte \"{fonte.nome}\":\n{fonte.dados.decode('utf-8', errors='ignore')[:50000]}"})
        else:
            partes.append({"text": f"Fonte \"{fonte.nome}\":"})
            partes.append({"inlineData": {"mimeType": fonte.tipo, "data": base64.b64encode(fonte.dados).decode()}})
    return partes


# ---------- Rotas ----------

def buscar(db: Session, modelo, item_id: int, nome: str):
    item = db.get(modelo, item_id)
    if item is None:
        raise HTTPException(404, f"{nome} não encontrada")
    return item


def materia_out(materia: models.Materia) -> dict:
    return {
        "id": materia.id, "nome": materia.nome, "plano": materia.plano,
        "diagnostico": json.loads(materia.diagnostico),
        "fontes": [FonteOut.model_validate(f) for f in materia.fontes],
    }


@router.get("/assistente/status")
def status():
    return {"conectado": bool(os.getenv("LUME_GEMINI_KEY"))}


@router.get("/materias", response_model=list[MateriaOut])
def listar_materias(db: Session = Depends(get_db)):
    return [materia_out(m) for m in db.scalars(select(models.Materia).order_by(models.Materia.nome))]


@router.get("/materias/{materia_id}", response_model=MateriaOut)
def obter_materia(materia_id: int, db: Session = Depends(get_db)):
    return materia_out(buscar(db, models.Materia, materia_id, "Matéria"))


def gerar_plano(db: Session, materia: models.Materia) -> str:
    pedido = PEDIDO_DE_PLANO.format(diagnostico=texto_do_diagnostico(json.loads(materia.diagnostico)))
    partes = partes_das_fontes(materia) + [{"text": pedido}]
    return chamar_gemini(INSTRUCOES + "\n\nDados atuais do LUME:\n" + contexto_do_lume(db),
                         [{"role": "user", "parts": partes}])


@router.post("/materias", status_code=201)
def criar_materia(dados: DiagnosticoIn, db: Session = Depends(get_db)):
    materia = models.Materia(nome=dados.nome, diagnostico=dados.model_dump_json())
    db.add(materia)
    db.flush()

    conversa = models.Conversa(titulo="Plano de estudos", materia_id=materia.id)
    db.add(conversa)
    aviso = None
    try:
        materia.plano = gerar_plano(db, materia)
        conversa.mensagens.append(models.MensagemChat(papel="assistente", texto=materia.plano))
    except ErroGemini as erro:
        # a matéria é criada mesmo assim; o plano pode ser gerado depois
        aviso = f"Matéria criada, mas o plano não foi gerado: {erro}"
    db.commit()
    return {"materia": materia_out(materia), "conversa_id": conversa.id, "aviso": aviso}


@router.post("/materias/{materia_id}/plano", response_model=MateriaOut)
def refazer_plano(materia_id: int, db: Session = Depends(get_db)):
    materia = buscar(db, models.Materia, materia_id, "Matéria")
    try:
        materia.plano = gerar_plano(db, materia)
    except ErroGemini as erro:
        raise HTTPException(502, str(erro))
    db.add(models.Conversa(titulo="Plano de estudos (novo)", materia_id=materia.id,
                           mensagens=[models.MensagemChat(papel="assistente", texto=materia.plano)]))
    db.commit()
    return materia_out(materia)


@router.delete("/materias/{materia_id}", status_code=204)
def apagar_materia(materia_id: int, db: Session = Depends(get_db)):
    db.delete(buscar(db, models.Materia, materia_id, "Matéria"))
    db.commit()
    return Response(status_code=204)


@router.post("/materias/{materia_id}/fontes", response_model=FonteOut, status_code=201)
def adicionar_fonte(materia_id: int, dados: FonteIn, db: Session = Depends(get_db)):
    materia = buscar(db, models.Materia, materia_id, "Matéria")
    if dados.tipo not in TIPOS_ACEITOS:
        raise HTTPException(422, "Formato não aceito. Use imagem (PNG, JPG, WEBP), PDF ou texto.")
    try:
        conteudo = base64.b64decode(dados.dados_base64, validate=True)
    except ValueError:
        raise HTTPException(422, "Arquivo corrompido")
    if len(conteudo) > LIMITE_FONTE:
        raise HTTPException(422, "Arquivo maior que 10 MB")
    if sum(f.tamanho for f in materia.fontes) + len(conteudo) > LIMITE_MATERIA:
        raise HTTPException(422, "Esta matéria já tem 20 MB de fontes. Apague alguma antes.")

    fonte = models.Fonte(materia_id=materia.id, nome=dados.nome, tipo=dados.tipo, tamanho=len(conteudo), dados=conteudo)
    db.add(fonte)
    db.commit()
    db.refresh(fonte)
    return fonte


@router.delete("/fontes/{fonte_id}", status_code=204)
def apagar_fonte(fonte_id: int, db: Session = Depends(get_db)):
    db.delete(buscar(db, models.Fonte, fonte_id, "Fonte"))
    db.commit()
    return Response(status_code=204)


@router.get("/conversas", response_model=list[ConversaResumo])
def listar_conversas(db: Session = Depends(get_db)):
    return db.scalars(select(models.Conversa).order_by(models.Conversa.atualizada_em.desc())).all()


@router.post("/conversas", response_model=ConversaOut, status_code=201)
def criar_conversa(dados: ConversaIn, db: Session = Depends(get_db)):
    if dados.materia_id is not None:
        buscar(db, models.Materia, dados.materia_id, "Matéria")
    conversa = models.Conversa(materia_id=dados.materia_id)
    db.add(conversa)
    db.commit()
    db.refresh(conversa)
    return conversa


@router.get("/conversas/{conversa_id}", response_model=ConversaOut)
def obter_conversa(conversa_id: int, db: Session = Depends(get_db)):
    return buscar(db, models.Conversa, conversa_id, "Conversa")


@router.patch("/conversas/{conversa_id}", response_model=ConversaOut)
def renomear_conversa(conversa_id: int, dados: ConversaUpdate, db: Session = Depends(get_db)):
    conversa = buscar(db, models.Conversa, conversa_id, "Conversa")
    conversa.titulo = dados.titulo
    db.commit()
    db.refresh(conversa)
    return conversa


@router.delete("/conversas/{conversa_id}", status_code=204)
def apagar_conversa(conversa_id: int, db: Session = Depends(get_db)):
    db.delete(buscar(db, models.Conversa, conversa_id, "Conversa"))
    db.commit()
    return Response(status_code=204)


@router.post("/conversas/{conversa_id}/mensagens", response_model=ConversaOut, status_code=201)
def enviar_mensagem(conversa_id: int, dados: MensagemIn, db: Session = Depends(get_db)):
    conversa = buscar(db, models.Conversa, conversa_id, "Conversa")
    historico = [(m.papel, m.texto) for m in conversa.mensagens[-30:]] + [("usuario", dados.texto)]

    conteudos = [
        {"role": "user" if papel == "usuario" else "model", "parts": [{"text": texto}]}
        for papel, texto in historico
    ]
    # as fontes da matéria vão junto da última pergunta
    conteudos[-1]["parts"] = partes_das_fontes(conversa.materia) + conteudos[-1]["parts"]

    try:
        resposta = chamar_gemini(instrucoes_para(db, conversa.materia), conteudos)
    except ErroGemini as erro:
        raise HTTPException(502, str(erro))

    if not conversa.mensagens and conversa.titulo == "Nova conversa":
        conversa.titulo = dados.texto[:60] + ("..." if len(dados.texto) > 60 else "")
    conversa.mensagens.append(models.MensagemChat(papel="usuario", texto=dados.texto))
    conversa.mensagens.append(models.MensagemChat(papel="assistente", texto=resposta))
    conversa.atualizada_em = datetime.now()
    db.commit()
    db.refresh(conversa)
    return conversa