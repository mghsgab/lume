import os
import time
from datetime import date, datetime, timedelta, timezone

import httpx
import icalendar
import recurring_ical_events
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db

router = APIRouter(prefix="/agenda", tags=["Agenda (Google Calendar)"])

CACHE_SEGUNDOS = 300
_cache: dict[str, tuple[float, bytes]] = {}


def baixar_ics(url: str) -> bytes:
    # Guarda cada agenda por 5 minutos para não baixar a cada clique
    guardado = _cache.get(url)
    if guardado and time.time() - guardado[0] < CACHE_SEGUNDOS:
        return guardado[1]
    resposta = httpx.get(url, timeout=10, follow_redirects=True)
    resposta.raise_for_status()
    _cache[url] = (time.time(), resposta.content)
    return resposta.content


def ler_agenda(url: str) -> icalendar.Calendar:
    return icalendar.Calendar.from_ical(baixar_ics(url))


def nome_da_agenda(url: str) -> str | None:
    nome = ler_agenda(url).get("X-WR-CALNAME")
    return str(nome) if nome else None


def eventos_da_agenda(url: str, inicio: date, fim: date, frente: models.Frente | None) -> list[dict]:
    calendario = ler_agenda(url)
    # Expande eventos que se repetem (ex.: aula toda terça) dentro do período
    ocorrencias = recurring_ical_events.of(calendario).between(inicio, fim + timedelta(days=1))
    eventos = []
    for evento in ocorrencias:
        comeco = evento["DTSTART"].dt
        termino = evento["DTEND"].dt if "DTEND" in evento else comeco
        eventos.append({
            "titulo": str(evento.get("SUMMARY", "Sem título")),
            "inicio": comeco.isoformat(),
            "fim": termino.isoformat(),
            "dia_inteiro": not isinstance(comeco, datetime),
            "local": str(evento["LOCATION"]) if "LOCATION" in evento else None,
            "frente": {"id": frente.id, "nome": frente.nome, "cor": frente.cor} if frente else None,
        })
    return eventos


@router.get("")
def listar_eventos(inicio: date | None = None, fim: date | None = None, db: Session = Depends(get_db)):
    inicio = inicio or date.today()
    fim = fim or inicio + timedelta(days=7)
    if fim < inicio:
        raise HTTPException(422, "A data final precisa ser depois da inicial")

    # A agenda principal vem do .env; cada frente pode ter a sua agenda do Google
    fontes = [(f.ical_url, f) for f in db.scalars(select(models.Frente).where(models.Frente.ical_url.is_not(None)))]
    principal = os.getenv("LUME_ICAL_URL")
    if principal and principal not in [url for url, _ in fontes]:
        fontes.insert(0, (principal, None))

    if not fontes:
        return {"conectado": False, "eventos": [], "falhas": []}

    eventos, falhas = [], []
    for url, frente in fontes:
        try:
            eventos += eventos_da_agenda(url, inicio, fim, frente)
        except (httpx.HTTPError, ValueError):
            falhas.append(frente.nome if frente else "Agenda principal")

    if len(falhas) == len(fontes):
        raise HTTPException(502, "Não consegui ler a agenda do Google Calendar")

    # O mesmo evento pode vir de duas agendas: fica o que tem frente
    unicos = {}
    for evento in sorted(eventos, key=lambda e: e["frente"] is None):
        unicos.setdefault((evento["titulo"], evento["inicio"]), evento)

    return {"conectado": True, "eventos": sorted(unicos.values(), key=momento), "falhas": falhas}


def momento(evento: dict) -> datetime:
    # Ordena juntando eventos com horário (com fuso) e de dia inteiro
    valor = datetime.fromisoformat(evento["inicio"])
    return valor if valor.tzinfo else valor.replace(tzinfo=timezone.utc)
